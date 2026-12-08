"""Fixtures for VMC Brofer tests."""

from collections.abc import Generator
from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

import pytest
from pybrofer import VMCState
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.vmc_brofer.const import DOMAIN

USER_INPUT = {
    "username": "user@example.com",
    "password": "secret",
    "access_token": "device-token",
    "device_id": "dev1",
}

STATE = VMCState(
    read_at=datetime(2026, 12, 1, 10, tzinfo=UTC),
    is_online=True,
    filter_dirty=0,
    outdoor_temperature=7.5,
    indoor_temperature=21.0,
    ventilation_speed="home",
)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable custom integrations in every test."""


@pytest.fixture
def mock_client() -> Generator[AsyncMock]:
    """Patch BroferClient everywhere the integration creates one."""
    client = AsyncMock()
    client.get_state.return_value = STATE
    with (
        patch("custom_components.vmc_brofer.coordinator.BroferClient", return_value=client),
        patch("custom_components.vmc_brofer.config_flow.BroferClient", return_value=client),
    ):
        yield client


@pytest.fixture
def config_entry() -> MockConfigEntry:
    """A config entry for device dev1."""
    return MockConfigEntry(
        domain=DOMAIN, unique_id="dev1", title="VMC Brofer (dev1)", data=USER_INPUT
    )
