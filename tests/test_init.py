"""Tests for VMC Brofer setup, polling and entities."""

import dataclasses
from unittest.mock import AsyncMock

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from pybrofer import BroferAPIError, BroferAuthError, BroferConnectionError
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.diagnostics import (
    get_diagnostics_for_config_entry,
)
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from .conftest import STATE


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_setup_creates_entities(
    hass: HomeAssistant, mock_client: AsyncMock, config_entry: MockConfigEntry
) -> None:
    await setup(hass, config_entry)

    assert config_entry.state is ConfigEntryState.LOADED
    states = {s.entity_id: s.state for s in hass.states.async_all() if "vmc_brofer" in s.entity_id}
    assert states == {
        "binary_sensor.vmc_brofer_online": "on",
        "binary_sensor.vmc_brofer_filter_dirty": "off",
        "select.vmc_brofer_ventilation_speed": "home",
        "sensor.vmc_brofer_indoor_temperature": "21.0",
        "sensor.vmc_brofer_outdoor_temperature": "7.5",
    }

    assert await hass.config_entries.async_unload(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.NOT_LOADED


async def test_rejected_credentials_start_reauth(
    hass: HomeAssistant, mock_client: AsyncMock, config_entry: MockConfigEntry
) -> None:
    mock_client.get_state.side_effect = BroferAuthError("rejected", 401)
    await setup(hass, config_entry)

    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert [f["context"]["source"] for f in flows] == ["reauth"]


@pytest.mark.parametrize(
    "error", [BroferConnectionError("down"), BroferAPIError("bad gateway", 502)]
)
async def test_outage_retries_setup_without_reauth(
    hass: HomeAssistant, mock_client: AsyncMock, config_entry: MockConfigEntry, error: Exception
) -> None:
    mock_client.get_state.side_effect = error
    await setup(hass, config_entry)

    assert config_entry.state is ConfigEntryState.SETUP_RETRY
    assert hass.config_entries.flow.async_progress() == []


async def test_offline_unit_marks_entities_unavailable(
    hass: HomeAssistant, mock_client: AsyncMock, config_entry: MockConfigEntry
) -> None:
    mock_client.get_state.return_value = dataclasses.replace(STATE, is_online=False)
    await setup(hass, config_entry)

    assert hass.states.get("binary_sensor.vmc_brofer_online").state == "off"
    for entity_id in (
        "binary_sensor.vmc_brofer_filter_dirty",
        "select.vmc_brofer_ventilation_speed",
        "sensor.vmc_brofer_indoor_temperature",
    ):
        assert hass.states.get(entity_id).state == STATE_UNAVAILABLE


async def test_failed_poll_marks_all_entities_unavailable(
    hass: HomeAssistant, mock_client: AsyncMock, config_entry: MockConfigEntry
) -> None:
    await setup(hass, config_entry)
    mock_client.get_state.side_effect = BroferConnectionError("down")

    await config_entry.runtime_data.async_refresh()
    await hass.async_block_till_done()

    assert hass.states.get("binary_sensor.vmc_brofer_online").state == STATE_UNAVAILABLE
    assert hass.states.get("sensor.vmc_brofer_indoor_temperature").state == STATE_UNAVAILABLE


async def test_diagnostics_redact_credentials(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    mock_client: AsyncMock,
    config_entry: MockConfigEntry,
) -> None:
    await setup(hass, config_entry)

    diag = await get_diagnostics_for_config_entry(hass, hass_client, config_entry)

    assert diag["entry_data"] == {
        "username": "**REDACTED**",
        "password": "**REDACTED**",
        "access_token": "**REDACTED**",
        "device_id": "dev1",
    }
    assert diag["state"]["ventilation_speed"] == "home"
