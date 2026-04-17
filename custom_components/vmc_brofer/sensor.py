"""Sensor platform for VMC Brofer."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature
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
    """Set up VMC Brofer sensors."""
    coordinator = entry.runtime_data.coordinator
    async_add_entities(
        [
            BroferVMCIndoorTemperatureSensor(coordinator),
            BroferVMCOutdoorTemperatureSensor(coordinator),
        ]
    )


class BroferVMCIndoorTemperatureSensor(BroferVMCEntity, SensorEntity):
    """Sensor reporting the indoor temperature measured by the VMC unit."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_translation_key = "indoor_temperature"
    _attr_icon = "mdi:home-thermometer"

    def __init__(self, coordinator: BroferVMCCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}-indoor-temperature"

    @property
    def native_value(self) -> float | None:
        return self.coordinator.data.indoor_temperature if self.coordinator.data else None


class BroferVMCOutdoorTemperatureSensor(BroferVMCEntity, SensorEntity):
    """Sensor reporting the outdoor temperature measured by the VMC unit."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_translation_key = "outdoor_temperature"
    _attr_icon = "mdi:sun-thermometer"

    def __init__(self, coordinator: BroferVMCCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}-outdoor-temperature"

    @property
    def native_value(self) -> float | None:
        return self.coordinator.data.outdoor_temperature if self.coordinator.data else None
