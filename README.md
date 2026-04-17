<p align="center">
  <img src="https://raw.githubusercontent.com/tiagomota/ha-vmc-brofer/refs/heads/main/custom_components/vmc_brofer/brand/logo.png" width="600" />
</p>

# VMC Brofer - Home Assistant Integration

Home Assistant custom integration for [Brofer](https://www.broferwebservices.it) VMC (Ventilation with Heat Recovery) units, distributed via [HACS](https://hacs.xyz).

Controls and monitors your VMC Brofer unit through the Brofer Cloud API.

## Requirements

- Home Assistant 2025.1.0 or newer
- A Brofer Cloud account (set up via the Brofer app)
- Your device access token and device ID (from the Brofer app)

## Installation

### Via HACS (recommended)

1. Open HACS in Home Assistant.
2. Go to **Integrations** → **⋮** → **Custom repositories**.
3. Add `https://github.com/tiagomota/ha-vmc-brofer` as an **Integration**.
4. Search for **VMC Brofer** and install it.
5. Restart Home Assistant.

### Manual

Copy the `custom_components/brofer_vmc` directory into your `<config>/custom_components/` folder and restart Home Assistant.

## Configuration

Go to **Settings** → **Devices & Services** → **Add Integration** and search for **VMC Brofer**.

You will be asked for:

| Field | Description |
|---|---|
| **Email** | Your Brofer Cloud account email |
| **Password** | Your Brofer Cloud account password |
| **Device access token** | The device-specific token from the Brofer app |
| **Device ID** | The bridge/device identifier from the Brofer app |

The integration validates credentials and fetches the initial device state during setup. If authentication fails later, Home Assistant will prompt you to re-enter your password.

## Entities

Each configured device exposes the following entities:

| Entity | Type | Description |
|---|---|---|
| Ventilation speed | Select | Set the ventilation mode: Away / Home / Boost / Party |
| Indoor temperature | Sensor | Indoor temperature in °C |
| Outdoor temperature | Sensor | Outdoor temperature in °C |
| Online | Binary sensor | Whether the VMC bridge is reachable |
| Filter dirty | Binary sensor | Turns on when the filter needs replacement |
| Refresh | Button | Triggers an immediate state refresh |

State is polled every 2 minutes. After changing ventilation speed, the integration waits 3 seconds before re-polling to give the device time to apply the change.

## License

MIT
