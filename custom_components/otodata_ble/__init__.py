"""Otodata propane tank gauges over Bluetooth - read locally, no cloud.

Otodata tank monitors (sold by many propane suppliers, e.g. as Nee-Vo / TM5035 / TM5040 / TM774) report to Otodata's
cloud over cellular, but they ALSO broadcast their readings as Bluetooth advertisements (company id 0x03B1 = 945).
This integration listens to those broadcasts through Home Assistant's Bluetooth stack - a local adapter or any
ESPHome Bluetooth proxy - so the tank level is available locally, with no account and no internet.

configuration.yaml:
    otodata_ble:
      address: AA:BB:CC:DD:EE:FF      # the gauge's Bluetooth address (see README: "Finding your gauge")
      name: Propane tank              # optional
"""
from __future__ import annotations

import voluptuous as vol

from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.discovery import async_load_platform

DOMAIN = "otodata_ble"
CONFIG_SCHEMA = vol.Schema({DOMAIN: vol.Schema({vol.Required("address"): cv.string,
                                                vol.Optional("name", default="Propane tank"): cv.string})},
                           extra=vol.ALLOW_EXTRA)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    conf = config.get(DOMAIN)
    if conf:
        hass.async_create_task(async_load_platform(hass, "sensor", DOMAIN, dict(conf), config))
    return True
