"""Select platform for VMC Brofer."""

from __future__ import annotations

import dataclasses
from datetime import datetime
from typing import cast

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.core import CALLBACK_TYPE, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_call_later
from pybrofer import VENTILATION_SPEEDS, BroferError, VentilationSpeed

from .const import DOMAIN, POST_COMMAND_POLL_DELAY_SECONDS
from .coordinator import BroferVMCConfigEntry
from .entity import BroferVMCEntity

PARALLEL_UPDATES = 1

VENTILATION_SPEED = SelectEntityDescription(
    key="ventilation-speed",
    translation_key="ventilation_speed",
    options=list(VENTILATION_SPEEDS),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BroferVMCConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up VMC Brofer select entities."""
    async_add_entities([BroferVMCVentilationSpeedSelect(entry.runtime_data, VENTILATION_SPEED)])


class BroferVMCVentilationSpeedSelect(BroferVMCEntity, SelectEntity):
    """Select entity to control the VMC ventilation speed."""

    _cancel_refresh: CALLBACK_TYPE | None = None

    @property
    def current_option(self) -> str:
        return self.coordinator.data.ventilation_speed

    async def async_select_option(self, option: str) -> None:
        speed = cast(VentilationSpeed, option)  # HA only passes values from `options`
        try:
            await self.coordinator.client.set_ventilation_speed(self.coordinator.device_id, speed)
        except BroferError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="set_speed_failed",
                translation_placeholders={"error": str(err)},
            ) from err
        # Show the new speed right away, then confirm it once the device has applied it.
        self.coordinator.async_set_updated_data(
            dataclasses.replace(self.coordinator.data, ventilation_speed=option)
        )
        self._cancel_pending_refresh()
        self._cancel_refresh = async_call_later(
            self.hass, POST_COMMAND_POLL_DELAY_SECONDS, self._async_confirm
        )

    async def _async_confirm(self, _now: datetime) -> None:
        self._cancel_refresh = None
        await self.coordinator.async_request_refresh()

    def _cancel_pending_refresh(self) -> None:
        if self._cancel_refresh:
            self._cancel_refresh()
            self._cancel_refresh = None

    async def async_will_remove_from_hass(self) -> None:
        self._cancel_pending_refresh()
        await super().async_will_remove_from_hass()
