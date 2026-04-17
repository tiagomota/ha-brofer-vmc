"""Button platform for VMC Brofer."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import BroferVMCCoordinator
from .entity import BroferVMCEntity
from .types import BroferVMCConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BroferVMCConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up VMC Brofer button entities."""
    async_add_entities([BroferVMCRefreshButton(entry.runtime_data.coordinator)])


class BroferVMCRefreshButton(BroferVMCEntity, ButtonEntity):
    """Button that triggers an immediate state refresh."""

    _attr_translation_key = "refresh"
    _attr_icon = "mdi:refresh"

    def __init__(self, coordinator: BroferVMCCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}-refresh"

    async def async_press(self) -> None:
        await self.coordinator.async_request_refresh()
