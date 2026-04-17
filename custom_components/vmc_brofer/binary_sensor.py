"""Binary sensor platform for VMC Brofer."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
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
    """Set up VMC Brofer binary sensors."""
    coordinator = entry.runtime_data.coordinator
    async_add_entities(
        [
            BroferVMCOnlineSensor(coordinator),
            BroferVMCFilterDirtySensor(coordinator),
        ]
    )


class BroferVMCOnlineSensor(BroferVMCEntity, BinarySensorEntity):
    """Binary sensor indicating whether the VMC bridge is reachable."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_translation_key = "online"

    def __init__(self, coordinator: BroferVMCCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}-online"

    @property
    def is_on(self) -> bool | None:
        return self.coordinator.data.is_online if self.coordinator.data else None


class BroferVMCFilterDirtySensor(BroferVMCEntity, BinarySensorEntity):
    """Binary sensor that turns on when the VMC filter needs replacement."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_translation_key = "filter_dirty"
    _attr_icon = "mdi:air-filter"

    def __init__(self, coordinator: BroferVMCCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}-filter-dirty"

    @property
    def is_on(self) -> bool | None:
        return self.coordinator.data.is_filter_dirty if self.coordinator.data else None
