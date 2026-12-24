"""The risks of the place, one sensor each, the industrial sites around and the natural disaster orders."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .analysis import CLAY, FLOOD, RADON, SEISMIC
from .const import MAX_ORDERS, MAX_SITES
from .coordinator import RisquesConfigEntry, RisquesCoordinator
from .entity import RisquesEntity


@dataclass(frozen=True, kw_only=True)
class RisquesSensorDescription(SensorEntityDescription):
    """A sensor and where its value comes from."""

    value: Callable[[RisquesCoordinator], int | str | None]
    more: Callable[[RisquesCoordinator], dict[str, Any]] | None = None


def _sites(coordinator: RisquesCoordinator) -> dict[str, Any]:
    sites = coordinator.data.sites or []
    return {
        "radius": coordinator.radius,
        "seveso": sum(site["seveso"] is not None for site in sites),
        "sites": sites[:MAX_SITES],
    }


def _orders(coordinator: RisquesCoordinator) -> dict[str, Any]:
    orders = coordinator.data.orders or []
    shown = ("kind", "label", "start", "end", "published")
    return {"orders": [{key: order[key] for key in shown} for order in orders[:MAX_ORDERS]]}


def _count(items: list[Any] | None) -> int | None:
    return None if items is None else len(items)


def _level(key: str, options: tuple[str, ...], value: Callable[[RisquesCoordinator], str | None]) -> Any:
    return RisquesSensorDescription(key=key, device_class=SensorDeviceClass.ENUM, options=list(options), value=value)


SENSORS = (
    _level("clay", CLAY, lambda c: c.data.clay),
    _level("flood", FLOOD, lambda c: c.data.flood),
    _level("radon", RADON, lambda c: c.data.radon),
    _level("seismic", SEISMIC, lambda c: c.data.seismic),
    RisquesSensorDescription(
        key="other_risks",
        value=lambda c: len(c.data.others),
        more=lambda c: {"risks": c.data.others},
    ),
    RisquesSensorDescription(
        key="industrial_sites",
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda c: _count(c.data.sites),
        more=_sites,
    ),
    RisquesSensorDescription(
        key="disaster_orders",
        state_class=SensorStateClass.TOTAL,
        value=lambda c: _count(c.data.orders),
        more=_orders,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: RisquesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the sensors."""
    async_add_entities(RisquesSensor(entry.runtime_data, description) for description in SENSORS)


class RisquesSensor(RisquesEntity, SensorEntity):
    """A risk, or a count."""

    entity_description: RisquesSensorDescription
    # The lists are for the card: kept out of the history.
    _unrecorded_attributes = frozenset({"sites", "orders", "risks"})

    def __init__(self, coordinator: RisquesCoordinator, description: RisquesSensorDescription) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> int | str | None:
        return self.entity_description.value(self.coordinator)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        more = self.entity_description.more
        return more(self.coordinator) if more else None
