"""Sensor platform for VMC Brofer."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from pybrofer import VMCState

from .coordinator import BroferVMCConfigEntry
from .entity import BroferVMCEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class BroferVMCSensorEntityDescription(SensorEntityDescription):
    """Describes a VMC Brofer sensor."""

    value_fn: Callable[[VMCState], float]


SENSORS = (
    BroferVMCSensorEntityDescription(
        key="indoor-temperature",
        translation_key="indoor_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        value_fn=lambda state: state.indoor_temperature,
    ),
    BroferVMCSensorEntityDescription(
        key="outdoor-temperature",
        translation_key="outdoor_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        value_fn=lambda state: state.outdoor_temperature,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BroferVMCConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up VMC Brofer sensors."""
    async_add_entities(BroferVMCSensor(entry.runtime_data, description) for description in SENSORS)


class BroferVMCSensor(BroferVMCEntity, SensorEntity):
    """Sensor reading one value from the VMC state."""

    entity_description: BroferVMCSensorEntityDescription

    @property
    def native_value(self) -> float:
        return self.entity_description.value_fn(self.coordinator.data)
