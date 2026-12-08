# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

`ha-vmc-brofer` is a Home Assistant custom integration for controlling VMC (Ventilation with Heat Recovery) units made by Brofer, via the Brofer Cloud API. It uses `pybrofer` as the API client and is distributed through HACS.

## Layout

```
custom_components/vmc_brofer/
  __init__.py          integration setup & entry point
  manifest.json        integration metadata & requirements
  const.py             constants (domain, intervals)
  coordinator.py       DataUpdateCoordinator (polls get_state()), ConfigEntry type alias
  entity.py            BroferVMCEntity base class (device info, availability)
  config_flow.py       setup (credentials + device ID), reauth and reconfigure flows
  diagnostics.py       redacted diagnostics
  binary_sensor.py     online (connectivity), filter_dirty (problem)
  sensor.py            indoor_temperature, outdoor_temperature
  select.py            ventilation_speed (away / home / boost / party)
  icons.json           entity icons
  brand/               icon and logo shown by Home Assistant and the Marketplace
  translations/
    en.json            English strings (custom integrations do not use strings.json)
tests/                 pytest-homeassistant-custom-component tests
```

## Key design constraints

- **Caller owns the session.** `pybrofer` never creates an `aiohttp.ClientSession` — the integration uses `async_get_clientsession(hass)` and passes it in.
- **Post-command poll delay.** After setting ventilation speed, the select updates its state optimistically and schedules a re-poll `POST_COMMAND_POLL_DELAY_SECONDS` (3 s) later, so the device has time to apply the change. The service call does not wait for it.
- **Token refresh lives in pybrofer.** `BroferClient` logs in and renews its Bearer token itself. A `BroferAuthError` reaching the integration means the credentials are rejected, so the coordinator raises `ConfigEntryAuthFailed`. Connection and API errors raise `UpdateFailed`.
- **Single device per entry.** One config entry = one device/bridge. The device ID is the unique identifier for both the config entry and the device registry.

## Tooling

- **Package manager:** `uv` (never pip directly).
  - Check latest versions: `uv tool run pip index versions <package>`
  - Add packages: `uv add <package>`

## Checks

```bash
uv run pytest                                   # tests
uv run ruff check custom_components tests       # lint
uv run mypy custom_components                   # type check
```

## CI

GitHub Actions runs these jobs on every push/PR:
- **HACS validation** — checks the repository structure meets HACS requirements.
- **Hassfest** — validates the integration manifest and platform files against HA standards.
- **Lint & tests**: ruff, mypy and pytest.
