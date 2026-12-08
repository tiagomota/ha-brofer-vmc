"""Binary sensor platform for VMC Brofer."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.components.binary_sensor.const import BinarySensorDeviceClass
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from pybrofer import VMCState

from .coordinator import BroferVMCConfigEntry
from .entity import BroferVMCEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class BroferVMCBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes a VMC Brofer binary sensor."""

    value_fn: Callable[[VMCState], bool]


ONLINE = BroferVMCBinarySensorEntityDescription(
    key="online",
    translation_key="online",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
    entity_category=EntityCategory.DIAGNOSTIC,
    value_fn=lambda state: state.is_online,
)
FILTER_DIRTY = BroferVMCBinarySensorEntityDescription(
    key="filter-dirty",
    translation_key="filter_dirty",
    device_class=BinarySensorDeviceClass.PROBLEM,
    entity_category=EntityCategory.DIAGNOSTIC,
    value_fn=lambda state: state.is_filter_dirty,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BroferVMCConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up VMC Brofer binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            BroferVMCOnlineSensor(coordinator, ONLINE),
            BroferVMCBinarySensor(coordinator, FILTER_DIRTY),
        ]
    )


class BroferVMCBinarySensor(BroferVMCEntity, BinarySensorEntity):
    """Binary sensor reading one flag from the VMC state."""

    entity_description: BroferVMCBinarySensorEntityDescription

    @property
    def is_on(self) -> bool:
        return self.entity_description.value_fn(self.coordinator.data)


class BroferVMCOnlineSensor(BroferVMCBinarySensor):
    """Connectivity sensor: stays available while the unit is offline, to report it."""

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success
