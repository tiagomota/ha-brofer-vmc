"""Runtime data types for the VMC Brofer integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from pybrofer import BroferClient

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from .coordinator import BroferVMCCoordinator


@dataclass
class BroferVMCData:
    """Runtime data stored in the config entry."""

    client: BroferClient
    coordinator: BroferVMCCoordinator


type BroferVMCConfigEntry = ConfigEntry[BroferVMCData]
