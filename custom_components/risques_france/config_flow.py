"""Config flow: the place, then how far around it the industrial sites are looked for."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow, OptionsFlowWithReload
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    LocationSelector,
    LocationSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)

from .analysis import commune_of
from .api import GeorisquesApi, GeorisquesError, GeorisquesNotFound, GeorisquesRefused
from .const import CONF_RADIUS, DEFAULT_RADIUS, DOMAIN

_LOGGER = logging.getLogger(__name__)

PLACE_SCHEMA = vol.Schema({vol.Required(CONF_LOCATION): LocationSelector(LocationSelectorConfig(radius=False))})
RADIUS_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_RADIUS, default=DEFAULT_RADIUS): NumberSelector(
            NumberSelectorConfig(min=1, max=10, step=0.5, unit_of_measurement="km", mode=NumberSelectorMode.SLIDER)
        )
    }
)


class RisquesConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a place."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """The radius."""
        return RisquesOptionsFlow()

    async def _async_find(self, place: dict[str, float]) -> tuple[str, dict[str, str]]:
        """The commune of a place, or what is wrong."""
        try:
            report = await GeorisquesApi(async_get_clientsession(self.hass)).async_report(
                place[CONF_LATITUDE], place[CONF_LONGITUDE]
            )
        except (GeorisquesNotFound, GeorisquesRefused):
            return "", {CONF_LOCATION: "not_in_france"}
        except GeorisquesError as err:
            _LOGGER.debug("Géorisques: %s", err)
            return "", {"base": "cannot_connect"}
        if (commune := commune_of(report)) is None:
            return "", {CONF_LOCATION: "not_in_france"}
        return commune[1], {}

    def _form(self, step: str, place: dict[str, float], errors: dict[str, str]) -> ConfigFlowResult:
        return self.async_show_form(
            step_id=step,
            data_schema=self.add_suggested_values_to_schema(PLACE_SCHEMA, {CONF_LOCATION: place}),
            errors=errors,
        )

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The place: the home, unless another one is chosen."""
        errors: dict[str, str] = {}
        config = self.hass.config
        place = {CONF_LATITUDE: config.latitude, CONF_LONGITUDE: config.longitude}
        if user_input is not None:
            place = {key: user_input[CONF_LOCATION][key] for key in place}
            self._async_abort_entries_match(place)
            commune, errors = await self._async_find(place)
            if not errors:
                return self.async_create_entry(title=commune, data=place)
        return self._form("user", place, errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Another place."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        place = dict(entry.data)
        if user_input is not None:
            place = {key: user_input[CONF_LOCATION][key] for key in (CONF_LATITUDE, CONF_LONGITUDE)}
            commune, errors = await self._async_find(place)
            if not errors:
                return self.async_update_reload_and_abort(entry, title=commune, data=place)
        return self._form("reconfigure", place, errors)


class RisquesOptionsFlow(OptionsFlowWithReload):
    """The radius."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """How far the industrial sites are looked for."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(RADIUS_SCHEMA, self.config_entry.options),
        )
