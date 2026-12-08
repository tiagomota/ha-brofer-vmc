"""Base entity for VMC Brofer."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import BroferVMCCoordinator


class BroferVMCEntity(CoordinatorEntity[BroferVMCCoordinator]):
    """Base class for all VMC Brofer entities.

    Entities are unavailable while the cloud reports the unit offline, since the
    values it returns are then stale.
    """

    _attr_has_entity_name = True

    def __init__(self, coordinator: BroferVMCCoordinator, description: EntityDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.device_id}-{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name="VMC Brofer",
            manufacturer=MANUFACTURER,
            model="VMC Bridge",
        )

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data.is_online
