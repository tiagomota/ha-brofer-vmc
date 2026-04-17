"""Base entity for VMC Brofer."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import BroferVMCCoordinator


class BroferVMCEntity(CoordinatorEntity[BroferVMCCoordinator]):
    """Base class for all VMC Brofer entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: BroferVMCCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name="VMC Brofer",
            manufacturer=MANUFACTURER,
            model="VMC Bridge",
        )
