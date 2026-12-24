"""Reads Géorisques twice a day, and keeps which orders were declared to the insurer."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from . import analysis
from .api import GeorisquesApi, GeorisquesError, GeorisquesNotFound
from .const import CONF_RADIUS, DEFAULT_RADIUS, DOMAIN, KEPT, RETRY_INTERVAL, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

type RisquesConfigEntry = ConfigEntry[RisquesCoordinator]


@dataclass
class RisquesData:
    """What the sensors show. None: not known."""

    insee: str = ""
    commune: str = ""
    clay: str | None = None
    flood: str | None = None
    radon: str | None = None
    seismic: str | None = None
    others: list[dict[str, Any]] = field(default_factory=list)
    sites: list[dict[str, Any]] | None = None
    orders: list[dict[str, Any]] | None = None


def store_of(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    """The orders said declared."""
    return Store(hass, 1, f"{DOMAIN}.{entry_id}")


class RisquesCoordinator(DataUpdateCoordinator[RisquesData]):
    """The risks of a place."""

    config_entry: RisquesConfigEntry

    def __init__(self, hass: HomeAssistant, entry: RisquesConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        self.api = GeorisquesApi(async_get_clientsession(hass))
        self.latitude: float = entry.data[CONF_LATITUDE]
        self.longitude: float = entry.data[CONF_LONGITUDE]
        self.radius: float = entry.options.get(CONF_RADIUS, DEFAULT_RADIUS)
        self._store = store_of(hass, entry.entry_id)
        self._done: set[str] = set()
        self._read_at: datetime | None = None
        # The readings that failed in a row, wholly or in part.
        self._misses = 0
        self._missed = False

    async def async_load(self) -> None:
        """Read the orders said declared."""
        self._done = set((await self._store.async_load() or {}).get("done", ()))

    async def _async_part[T](self, ask: Callable[[], Awaitable[Any]], read: Callable[[Any], T], before: T) -> T:
        """A part of the answers; one that fails keeps what was known, the others go on."""
        try:
            return read(await ask())
        except GeorisquesError as err:
            _LOGGER.debug("Géorisques: %s", err)
            self._missed = True
            return before

    async def _async_update_data(self) -> RisquesData:
        self._missed = False
        try:
            data = await self._async_read()
            self._read_at = dt_util.utcnow()
        except UpdateFailed as err:
            self._missed = True
            if self._read_at is None or dt_util.utcnow() - self._read_at >= KEPT:
                raise
            _LOGGER.debug("%s: what was known is kept", err)
            data = self.data
        finally:
            self._misses = self._misses + 1 if self._missed else 0
            self.update_interval = (
                min(RETRY_INTERVAL * 2 ** min(self._misses - 1, 5), UPDATE_INTERVAL)
                if self._misses
                else UPDATE_INTERVAL
            )
        return data

    async def _async_read(self) -> RisquesData:
        here = self.latitude, self.longitude
        try:
            report = await self.api.async_report(*here)
        except GeorisquesError as err:
            raise UpdateFailed(f"Géorisques could not be read ({err})") from err
        if (commune := analysis.commune_of(report)) is None:
            raise UpdateFailed("Géorisques gave no commune for this place")
        insee, name = commune
        old = self.data or RisquesData()

        async def clay() -> dict[str, Any]:
            # A place without clay may be answered « not found ».
            try:
                return await self.api.async_clay(*here)
            except GeorisquesNotFound:
                return {}

        # One question after the other: the service is shared by everyone.
        return RisquesData(
            insee=insee,
            commune=name,
            flood=analysis.flood_of(report),
            others=analysis.others_of(report),
            clay=await self._async_part(clay, analysis.clay_of, old.clay),
            radon=await self._async_part(lambda: self.api.async_radon(insee), analysis.radon_of, old.radon),
            seismic=await self._async_part(lambda: self.api.async_seismic(insee), analysis.seismic_of, old.seismic),
            orders=await self._async_part(lambda: self.api.async_orders(insee), analysis.orders_of, old.orders),
            sites=await self._async_part(
                lambda: self.api.async_sites(*here, self.radius), lambda x: analysis.sites_of(x, *here), old.sites
            ),
        )

    @property
    def claims(self) -> list[dict[str, Any]]:
        """The orders to declare, as of today."""
        return analysis.claims_of(self.data.orders or [], self._done, dt_util.now().date())

    async def async_done(self) -> None:
        """The most urgent claim is made."""
        if not (claims := self.claims):
            return
        # What can no longer be declared needs no memory.
        recent = {
            order["id"]
            for order in self.data.orders or []
            if (last := analysis.deadline_of(order)) and last >= dt_util.now().date() - timedelta(days=1)
        }
        self._done = (self._done & recent) | {claims[0]["id"]}
        await self._store.async_save({"done": sorted(self._done)})
        self.async_update_listeners()
