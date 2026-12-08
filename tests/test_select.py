"""Tests for the VMC Brofer ventilation speed select."""

from datetime import timedelta
from unittest.mock import AsyncMock

import pytest
from homeassistant.components.select import DOMAIN as SELECT_DOMAIN
from homeassistant.components.select import SERVICE_SELECT_OPTION
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from pybrofer import BroferConnectionError
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

ENTITY_ID = "select.vmc_brofer_ventilation_speed"


async def select(hass: HomeAssistant, option: str) -> None:
    await hass.services.async_call(
        SELECT_DOMAIN,
        SERVICE_SELECT_OPTION,
        {"entity_id": ENTITY_ID, "option": option},
        blocking=True,
    )


@pytest.fixture
async def loaded(hass: HomeAssistant, mock_client: AsyncMock, config_entry: MockConfigEntry):
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()


@pytest.mark.usefixtures("loaded")
async def test_select_is_optimistic_then_confirms(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    polls = mock_client.get_state.await_count

    await select(hass, "boost")

    mock_client.set_ventilation_speed.assert_awaited_once_with("dev1", "boost")
    assert hass.states.get(ENTITY_ID).state == "boost"
    assert mock_client.get_state.await_count == polls

    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=4))
    await hass.async_block_till_done()

    assert mock_client.get_state.await_count == polls + 1
    # The mock device still reports "home", so the confirmation poll wins.
    assert hass.states.get(ENTITY_ID).state == "home"


@pytest.mark.usefixtures("loaded")
async def test_select_error_keeps_state(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    mock_client.set_ventilation_speed.side_effect = BroferConnectionError("down")

    with pytest.raises(HomeAssistantError) as exc_info:
        await select(hass, "boost")

    assert exc_info.value.translation_key == "set_speed_failed"
    assert hass.states.get(ENTITY_ID).state == "home"
