"""Whether an order can still be declared to the insurer."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change

from .coordinator import RisquesConfigEntry, RisquesCoordinator
from .entity import RisquesEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: RisquesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the sensor."""
    async_add_entities([ClaimSensor(entry.runtime_data)])


class ClaimSensor(RisquesEntity, BinarySensorEntity):
    """On from the publication of an order to the last day to declare it, or until it is said done."""

    def __init__(self, coordinator: RisquesCoordinator) -> None:
        super().__init__(coordinator, "claim")

    async def async_added_to_hass(self) -> None:
        """The days left change at midnight."""
        await super().async_added_to_hass()

        @callback
        def midnight(_now: datetime) -> None:
            self.async_write_ha_state()

        self.async_on_remove(async_track_time_change(self.hass, midnight, hour=0, minute=0, second=5))

    @property
    def is_on(self) -> bool | None:
        return None if self.coordinator.data.orders is None else bool(self.coordinator.claims)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The most urgent claim, and how many there are."""
        claims = self.coordinator.claims
        shown = ("kind", "label", "start", "end", "published", "deadline", "days_left")
        return {"count": len(claims), **({key: claims[0][key] for key in shown} if claims else {})}
