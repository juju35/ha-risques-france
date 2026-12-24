"""Diagnostics: what is known, without the place."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .const import VERSION
from .coordinator import RisquesConfigEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: RisquesConfigEntry) -> dict[str, Any]:
    """The levels and the counts. No coordinates, commune, site or order: they tell where the home is."""
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "version": VERSION,
        "last_update_success": coordinator.last_update_success,
        "last_error": type(coordinator.last_exception).__name__ if coordinator.last_exception else None,
        "radius": coordinator.radius,
        "clay": data.clay,
        "flood": data.flood,
        "radon": data.radon,
        "seismic": data.seismic,
        "others": [risk["kind"] for risk in data.others],
        "sites": None if data.sites is None else len(data.sites),
        "orders": None if data.orders is None else [order["kind"] for order in data.orders],
        "claims": len(coordinator.claims),
    }
