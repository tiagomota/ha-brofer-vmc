"""Data update coordinator for VMC Brofer."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pybrofer import (
    BroferAPIError,
    BroferAuthError,
    BroferClient,
    BroferConnectionError,
    VMCState,
)

from .const import CONF_DEVICE_ID, DOMAIN, UPDATE_INTERVAL_SECONDS

_LOGGER = logging.getLogger(__name__)

type BroferVMCConfigEntry = ConfigEntry[BroferVMCCoordinator]


class BroferVMCCoordinator(DataUpdateCoordinator[VMCState]):
    """Polls the device state. Token renewal is handled by the client."""

    config_entry: BroferVMCConfigEntry

    def __init__(self, hass: HomeAssistant, config_entry: BroferVMCConfigEntry) -> None:
        self.device_id: str = config_entry.data[CONF_DEVICE_ID]
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=f"{DOMAIN}_{self.device_id}",
            update_interval=timedelta(seconds=UPDATE_INTERVAL_SECONDS),
        )
        self.client = BroferClient(
            async_get_clientsession(hass),
            config_entry.data[CONF_USERNAME],
            config_entry.data[CONF_PASSWORD],
            config_entry.data[CONF_ACCESS_TOKEN],
        )

    async def _async_update_data(self) -> VMCState:
        try:
            return await self.client.get_state(self.device_id)
        except BroferAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="invalid_auth"
            ) from err
        except BroferConnectionError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
                translation_placeholders={"error": str(err)},
            ) from err
        except BroferAPIError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="api_error",
                translation_placeholders={"error": str(err)},
            ) from err
