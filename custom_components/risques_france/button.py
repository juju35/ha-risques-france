"""Says that the claim shown is made."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import RisquesConfigEntry, RisquesCoordinator
from .entity import RisquesEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: RisquesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the button."""
    async_add_entities([ClaimButton(entry.runtime_data)])


class ClaimButton(RisquesEntity, ButtonEntity):
    """Takes the most urgent claim away."""

    def __init__(self, coordinator: RisquesCoordinator) -> None:
        super().__init__(coordinator, "claim_done")

    async def async_press(self) -> None:
        await self.coordinator.async_done()
