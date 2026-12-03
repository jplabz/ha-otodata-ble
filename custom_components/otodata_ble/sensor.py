"""Sensors for an Otodata gauge: tank level (%), status, serial number and when it was last heard.

Advertisement format (manufacturer data for company id 945, after the id):
  "OTOTELE" frames: bytes 9-10  = tank level x 100 (uint16, little-endian); bytes 11-12 = status (0 = normal)
  "OTO3281" frames: bytes 7-10  = the gauge's serial number (uint32, little-endian) - matches the label
  "OTOSTAT" frames are ignored.
Decoding credit: the Home Assistant community thread "Bluetooth propane tank monitor: ESPhome, Otodata, Nee-vo,
Ferrellgas, BLE". Confirmed on a TM5035 (and in that thread on RC1010 / TM5040).
"""
from __future__ import annotations

from datetime import datetime

from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothCallbackMatcher, BluetoothScanningMode
from homeassistant.components.sensor import RestoreSensor, SensorDeviceClass, SensorStateClass
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, PERCENTAGE, EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .parser import COMPANY_ID, decode
SEEN_EVERY = 300          # write "last seen" at most every 5 minutes, so the history isn't flooded


class _OtodataSensor(RestoreSensor):
    """One value from the gauge. Restores its last value at startup; writes only when the value changes."""

    _attr_should_poll = False

    def __init__(self, address: str, name: str, key: str, label: str) -> None:
        self._attr_unique_id = f"otodata_{address.replace(':', '').lower()}_{key}"
        self._attr_name = f"{name} {label}"
        # No device_info: Home Assistant drops devices for entities that have no config entry (YAML setup).

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_sensor_data()
        if last is not None and last.native_value is not None:
            self._attr_native_value = last.native_value

    @callback
    def set_value(self, value) -> None:
        # The gauge broadcasts every few seconds; only a real change is written.
        if value != self._attr_native_value:
            self._attr_native_value = value
            self.async_write_ha_state()


async def async_setup_platform(hass: HomeAssistant, config, add_entities, discovery_info=None) -> None:
    if not discovery_info:
        return
    address, name = discovery_info["address"].upper(), discovery_info["name"]

    level = _OtodataSensor(address, name, "level", "level")
    level._attr_native_unit_of_measurement = PERCENTAGE
    level._attr_state_class = SensorStateClass.MEASUREMENT
    level._attr_icon = "mdi:propane-tank"
    level._attr_suggested_display_precision = 1

    status = _OtodataSensor(address, name, "status", "status")
    status._attr_entity_category = EntityCategory.DIAGNOSTIC

    serial = _OtodataSensor(address, name, "serial", "serial")
    serial._attr_entity_category = EntityCategory.DIAGNOSTIC

    # The level can sit on one value for hours; "last seen" shows the gauge is still being heard.
    seen = _OtodataSensor(address, name, "last_seen", "last seen")
    seen._attr_device_class = SensorDeviceClass.TIMESTAMP
    seen._attr_entity_category = EntityCategory.DIAGNOSTIC
    seen._attr_native_value = None

    add_entities([level, status, serial, seen])

    @callback
    def _on_advertisement(info: bluetooth.BluetoothServiceInfoBleak, _change) -> None:
        data = info.manufacturer_data.get(COMPANY_ID)
        if not data:
            return
        now = dt_util.utcnow()
        last = seen._attr_native_value
        if not isinstance(last, datetime) or (now - last).total_seconds() >= SEEN_EVERY:   # a restored value may be text
            seen._attr_native_value = now
            seen.async_write_ha_state()
        values = decode(data)
        if "level" in values:
            level.set_value(values["level"])
        if "status" in values:
            status.set_value(values["status"])
        if "serial" in values:
            serial.set_value(values["serial"])

    unsub = bluetooth.async_register_callback(hass, _on_advertisement, BluetoothCallbackMatcher(address=address),
                                              BluetoothScanningMode.PASSIVE)
    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, lambda _event: unsub())
