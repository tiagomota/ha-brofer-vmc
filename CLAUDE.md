# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

`ha-vmc-brofer` is a Home Assistant custom integration for controlling VMC (Ventilation with Heat Recovery) units made by Brofer, via the Brofer Cloud API. It uses `pybrofer` as the API client and is distributed through HACS.

## Layout

```
custom_components/vmc_brofer/
  __init__.py          integration setup & entry point
  manifest.json        integration metadata & requirements
  strings.json         i18n key templates
  const.py             constants (domain, URLs, intervals)
  types.py             ConfigEntry type alias, BroferVMCData dataclass
  entity.py            BroferVMCEntity base class
  coordinator.py       DataUpdateCoordinator — polls get_state(), handles token refresh
  config_flow.py       setup UI (credentials + device ID) and reauth flow
  binary_sensor.py     online (connectivity), filter_dirty (problem)
  sensor.py            indoor_temperature, outdoor_temperature
  select.py            ventilation_speed (away / home / boost / party)
  button.py            refresh (triggers immediate coordinator refresh)
  translations/
    en.json            English strings
```

## Key design constraints

- **Caller owns the session.** `pybrofer` never creates an `aiohttp.ClientSession` — the integration uses `async_get_clientsession(hass)` and passes it in.
- **Post-command poll delay.** After setting ventilation speed, the select waits `POST_COMMAND_POLL_DELAY_SECONDS` (3 s) before re-polling so the device has time to apply the change.
- **Token refresh.** The coordinator automatically re-authenticates on `BroferAuthError` using a lock to prevent concurrent refreshes. A second consecutive auth failure raises `ConfigEntryAuthFailed`.
- **Single device per entry.** One config entry = one device/bridge. The device ID is the unique identifier for both the config entry and the device registry.

## Tooling

- **Package manager:** `uv` (never pip directly).
  - Check latest versions: `uv tool run pip index versions <package>`
  - Add packages: `uv add <package>`

## CI

GitHub Actions runs two jobs on every push/PR:
- **HACS validation** — checks the repository structure meets HACS requirements.
- **Hassfest** — validates the integration manifest and platform files against HA standards.
