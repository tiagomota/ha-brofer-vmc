<p align="center">
  <img src="https://raw.githubusercontent.com/tiagomota/ha-vmc-brofer/refs/heads/main/custom_components/vmc_brofer/brand/logo.png" width="600" />
</p>

# VMC Brofer - Home Assistant Integration

Home Assistant custom integration for [Brofer](https://www.broferwebservices.it) VMC (Ventilation with Heat Recovery) units, distributed via [HACS](https://hacs.xyz).

Controls and monitors your VMC Brofer unit through the Brofer Cloud API.

## Requirements

- Home Assistant 2026.10.0 or newer
- A Brofer Cloud account (set up via the Brofer app)
- Your device access token and device ID (from the Brofer app)

<!-- ha-marketplace:exclude-start -->
## Installation

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=tiagomota&repository=ha-vmc-brofer&category=integration)

Use the button above, or open the **Marketplace** in Home Assistant and add `https://github.com/tiagomota/ha-vmc-brofer` as a custom repository of type **Integration**, then install **VMC Brofer**.

To install manually, copy `custom_components/vmc_brofer` into your `<config>/custom_components/` folder and restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

## Configuration

Go to **Settings** → **Devices & Services** → **Add Integration** and search for **VMC Brofer**.

You will be asked for:

| Field | Description |
|---|---|
| **Email** | Your Brofer Cloud account email |
| **Password** | Your Brofer Cloud account password |
| **Device access token** | The device-specific token from the Brofer app |
| **Device ID** | The bridge/device identifier from the Brofer app |

The integration validates credentials and fetches the initial device state during setup. If Brofer Cloud rejects the credentials later, Home Assistant asks you to re-enter your password. To change the email, password or device access token, use **Reconfigure** on the integration.

## Entities

Each configured device exposes the following entities:

| Entity | Type | Description |
|---|---|---|
| Ventilation speed | Select | Set the ventilation mode: Away / Home / Timer / Party (Timer runs a temporary boost that reverts to the previous mode) |
| Indoor temperature | Sensor | Indoor temperature in °C |
| Outdoor temperature | Sensor | Outdoor temperature in °C |
| Online | Binary sensor (diagnostic) | Whether the VMC unit is reachable |
| Filter dirty | Binary sensor (diagnostic) | Turns on when the filter needs replacement |

State is polled every 2 minutes. To refresh on demand, call the `homeassistant.update_entity` action on any of its entities. A ventilation speed change shows immediately and is confirmed by a re-poll 3 seconds later. While Brofer Cloud reports the unit offline, all entities except Online are unavailable.

## License

MIT
