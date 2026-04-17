"""Constants for the VMC Brofer integration."""

DOMAIN = "vmc_brofer"
MANUFACTURER = "Brofer"

CONF_ACCESS_TOKEN = "access_token"
CONF_DEVICE_ID = "device_id"

BASE_URL = "https://api.broferwebservices.it"

UPDATE_INTERVAL_SECONDS = 120

# Delay (seconds) after a command before re-polling — gives the device time to apply the change.
POST_COMMAND_POLL_DELAY_SECONDS = 3
