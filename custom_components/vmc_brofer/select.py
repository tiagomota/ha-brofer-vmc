"""Select platform for VMC Brofer."""

from __future__ import annotations

import asyncio

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from pybrofer import VENTILATION_SPEEDS
from pybrofer.exceptions import BroferAPIError, BroferAuthError, BroferConnectionError

from .const import POST_COMMAND_POLL_DELAY_SECONDS
from .coordinator import BroferVMCCoordinator
from .entity import BroferVMCEntity
from .types import BroferVMCConfigEntry

_ERRORS = (BroferAuthError, BroferAPIError, BroferConnectionError)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BroferVMCConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up VMC Brofer select entities."""
    async_add_entities([BroferVMCVentilationSpeedSelect(entry.runtime_data.coordinator)])


class BroferVMCVentilationSpeedSelect(BroferVMCEntity, SelectEntity):
    """Select entity to control the VMC ventilation speed."""

    _attr_options = list(VENTILATION_SPEEDS)
    _attr_translation_key = "ventilation_speed"
    _attr_icon = "mdi:fan"

    def __init__(self, coordinator: BroferVMCCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}-ventilation-speed"

    @property
    def current_option(self) -> str | None:
        return self.coordinator.data.ventilation_speed if self.coordinator.data else None

    async def async_select_option(self, option: str) -> None:
        try:
            await self.coordinator.client.set_ventilation_speed(self.coordinator.device_id, option)  # type: ignore[arg-type]
        except _ERRORS as err:
            raise HomeAssistantError(f"Failed to set ventilation speed: {err}") from err
        # Give the device time to apply the change before re-polling.
        await asyncio.sleep(POST_COMMAND_POLL_DELAY_SECONDS)
        await self.coordinator.async_request_refresh()
