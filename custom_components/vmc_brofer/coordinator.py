"""Data update coordinator for VMC Brofer."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pybrofer import BroferClient, VMCState, authenticate
from pybrofer.exceptions import BroferAPIError, BroferAuthError, BroferConnectionError

from .const import BASE_URL, CONF_ACCESS_TOKEN, DOMAIN, UPDATE_INTERVAL_SECONDS

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)


class BroferVMCCoordinator(DataUpdateCoordinator[VMCState]):
    """Coordinator: polls device state and handles token refresh."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: BroferClient,
        device_id: str,
        token_lock: asyncio.Lock,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=f"{DOMAIN}_{device_id}",
            update_interval=timedelta(seconds=UPDATE_INTERVAL_SECONDS),
        )
        self._client = client
        self._device_id = device_id
        self._token_lock = token_lock
        self._stale_token: str | None = None

    @property
    def client(self) -> BroferClient:
        return self._client

    @property
    def device_id(self) -> str:
        return self._device_id

    async def _async_update_data(self) -> VMCState:
        try:
            return await self._client.get_state(self._device_id)
        except BroferAuthError:
            # Avoid infinite refresh loops: only refresh if the token hasn't already been refreshed
            if self._client.access_token == self._stale_token:
                raise ConfigEntryAuthFailed(
                    "Re-authentication required — token is no longer valid."
                )
            self._stale_token = self._client.access_token
            await self._refresh_token()
            return await self._client.get_state(self._device_id)
        except BroferConnectionError as err:
            raise UpdateFailed(f"Connection error: {err}") from err
        except BroferAPIError as err:
            raise UpdateFailed(f"API error: {err}") from err

    async def _refresh_token(self) -> None:
        async with self._token_lock:
            session = async_get_clientsession(self.hass)
            username = self.config_entry.data[CONF_USERNAME]
            password = self.config_entry.data[CONF_PASSWORD]
            access_token = self.config_entry.data[CONF_ACCESS_TOKEN]
            try:
                new_token = await authenticate(session, BASE_URL, username, password, access_token)
                self._client.update_token(new_token)
                _LOGGER.debug("Token refreshed successfully")
            except BroferAuthError as err:
                raise ConfigEntryAuthFailed(
                    "Re-authentication failed — credentials may have changed."
                ) from err
