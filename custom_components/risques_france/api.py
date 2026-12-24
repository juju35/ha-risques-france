"""A small client for Géorisques, the public service of the French State on the risks of a place. No key is needed."""

from __future__ import annotations

import json
from typing import Any

import aiohttp

URL = "https://georisques.gouv.fr/api/v1"
# The report of a place is put together on demand: it can take a while.
TIMEOUT = aiohttp.ClientTimeout(total=90)
MAX_JSON = 20 * 1024 * 1024
PAGE_SIZE = 100
MAX_PAGES = 20


class GeorisquesError(Exception):
    """Géorisques could not be read."""


class GeorisquesNotFound(GeorisquesError):
    """Géorisques knows nothing of this place."""


class GeorisquesRefused(GeorisquesError):
    """Géorisques does not accept the question."""


class GeorisquesApi:
    """The questions the integration asks."""

    def __init__(self, session: aiohttp.ClientSession, url: str = URL) -> None:
        self._session = session
        self._url = url

    async def _async_get(self, path: str, **params: Any) -> dict[str, Any]:
        # The errors of aiohttp hold the address asked, with the coordinates of the home: none goes further.
        try:
            async with self._session.get(f"{self._url}/{path}", params=params, timeout=TIMEOUT) as answer:
                if answer.status == 404:
                    raise GeorisquesNotFound(f"{path}: HTTP 404")
                if answer.status in (400, 422):
                    raise GeorisquesRefused(f"{path}: HTTP {answer.status}")
                if answer.status != 200:
                    raise GeorisquesError(f"{path}: HTTP {answer.status}")
                body = await answer.content.read(MAX_JSON + 1)
                while len(body) <= MAX_JSON and (more := await answer.content.read(MAX_JSON + 1)):
                    body += more
        except TimeoutError:
            raise GeorisquesError(f"{path}: no answer in time") from None
        except aiohttp.ClientError as err:
            raise GeorisquesError(f"{path}: {type(err).__name__}") from None
        if len(body) > MAX_JSON:
            raise GeorisquesError(f"{path}: the answer is too large")
        try:
            data = json.loads(body) if body.strip() else {}
        except ValueError:
            raise GeorisquesError(f"{path}: the answer is not JSON") from None
        if not isinstance(data, dict):
            raise GeorisquesError(f"{path}: unexpected answer")
        return data

    async def _async_pages(self, path: str, **params: Any) -> list[dict[str, Any]]:
        """Every item of a list. The `next` link names an internal server: the pages are asked by their number."""
        items: list[dict[str, Any]] = []
        for page in range(1, MAX_PAGES + 1):
            answer = await self._async_get(path, **params, page=page, page_size=PAGE_SIZE)
            found = answer.get("data") or []
            items += [item for item in found if isinstance(item, dict)]
            if not found or page >= int(answer.get("total_pages") or 1):
                break
        return items

    @staticmethod
    def _place(latitude: float, longitude: float) -> str:
        return f"{longitude:.6f},{latitude:.6f}"

    async def async_report(self, latitude: float, longitude: float) -> dict[str, Any]:
        """The report of a place: its commune, and each risk there and in the commune."""
        return await self._async_get("resultats_rapport_risque", latlon=self._place(latitude, longitude))

    async def async_clay(self, latitude: float, longitude: float) -> dict[str, Any]:
        """How much the clay of the ground shrinks and swells at a place."""
        return await self._async_get("rga", latlon=self._place(latitude, longitude))

    async def async_radon(self, commune: str) -> list[dict[str, Any]]:
        """The radon potential of a commune."""
        return await self._async_pages("radon", code_insee=commune)

    async def async_seismic(self, commune: str) -> list[dict[str, Any]]:
        """The seismic zone of a commune."""
        return await self._async_pages("zonage_sismique", code_insee=commune)

    async def async_orders(self, commune: str) -> list[dict[str, Any]]:
        """The natural disaster orders of a commune."""
        return await self._async_pages("gaspar/catnat", code_insee=commune)

    async def async_sites(self, latitude: float, longitude: float, radius: float) -> list[dict[str, Any]]:
        """The classified sites around a place, within a radius in kilometres."""
        return await self._async_pages(
            "installations_classees", latlon=self._place(latitude, longitude), rayon=round(radius * 1000)
        )
