"""Config flow for VMC Brofer."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pybrofer import BroferClient, authenticate
from pybrofer.exceptions import BroferAuthError, BroferConnectionError

from .const import BASE_URL, CONF_ACCESS_TOKEN, CONF_DEVICE_ID, DOMAIN

_LOGGER = logging.getLogger(__name__)

USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): str,
        vol.Required(CONF_ACCESS_TOKEN): str,
        vol.Required(CONF_DEVICE_ID): str,
    }
)

REAUTH_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_PASSWORD): str,
    }
)


class BroferVMCConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for VMC Brofer."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial setup step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            username = user_input[CONF_USERNAME]
            password = user_input[CONF_PASSWORD]
            access_token = user_input[CONF_ACCESS_TOKEN]
            device_id = user_input[CONF_DEVICE_ID]

            try:
                session = async_get_clientsession(self.hass)
                token = await authenticate(session, BASE_URL, username, password, access_token)
                client = BroferClient(session, token)
                await client.get_state(device_id)
            except BroferAuthError:
                errors["base"] = "invalid_auth"
            except BroferConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error during setup")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"VMC Brofer ({device_id})",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=USER_SCHEMA,
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> ConfigFlowResult:
        """Handle reauth triggered by expired/invalid credentials."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the reauth confirmation step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            reauth_entry = self._get_reauth_entry()
            username = reauth_entry.data[CONF_USERNAME]
            access_token = reauth_entry.data[CONF_ACCESS_TOKEN]
            password = user_input[CONF_PASSWORD]

            try:
                session = async_get_clientsession(self.hass)
                await authenticate(session, BASE_URL, username, password, access_token)
            except BroferAuthError:
                errors["base"] = "invalid_auth"
            except BroferConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error during reauth")
                errors["base"] = "unknown"
            else:
                return self.async_update_reload_and_abort(
                    reauth_entry,
                    data={**reauth_entry.data, CONF_PASSWORD: password},
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=REAUTH_SCHEMA,
            errors=errors,
        )
