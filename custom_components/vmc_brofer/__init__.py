"""VMC Brofer integration for Home Assistant."""

from __future__ import annotations

import asyncio

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pybrofer import BroferClient, authenticate
from pybrofer.exceptions import BroferAuthError, BroferConnectionError

from .const import BASE_URL, CONF_ACCESS_TOKEN, CONF_DEVICE_ID
from .coordinator import BroferVMCCoordinator
from .types import BroferVMCConfigEntry, BroferVMCData

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.SELECT,
    Platform.SENSOR,
]


async def async_setup_entry(hass: HomeAssistant, entry: BroferVMCConfigEntry) -> bool:
    """Set up VMC Brofer from a config entry."""
    session = async_get_clientsession(hass)
    username = entry.data[CONF_USERNAME]
    password = entry.data[CONF_PASSWORD]
    access_token = entry.data[CONF_ACCESS_TOKEN]
    device_id = entry.data[CONF_DEVICE_ID]

    try:
        token = await authenticate(session, BASE_URL, username, password, access_token)
    except BroferAuthError as err:
        raise ConfigEntryAuthFailed("Authentication failed") from err
    except BroferConnectionError as err:
        raise ConfigEntryNotReady("Cannot connect to Brofer Cloud") from err

    client = BroferClient(session, token)
    coordinator = BroferVMCCoordinator(hass, entry, client, device_id, asyncio.Lock())
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = BroferVMCData(client=client, coordinator=coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: BroferVMCConfigEntry) -> bool:
    """Unload a VMC Brofer config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
