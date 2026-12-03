# Otodata propane gauge (Bluetooth) for Home Assistant

> **Archived - use [jterrace/ha-otodata-ble](https://github.com/jterrace/ha-otodata-ble) instead.** It does the same thing better (automatic discovery, set up from the UI, listed in HACS, fuel-remaining sensor). This repo stays here for reference; it works, but won't be developed further.

Read your **Otodata propane tank monitor** locally over Bluetooth - **no cloud, no account, no internet**.

Otodata gauges (supplied by many propane companies; models like **TM5035, TM5040, TM774**, often sold under the Nee-Vo name) send your tank level to Otodata's cloud over cellular. They *also* broadcast it over Bluetooth every few seconds. This integration listens to those broadcasts through Home Assistant's Bluetooth: a local adapter, or any **ESPHome Bluetooth proxy** near the tank.

| Sensor | What it shows |
|---|---|
| `… level` | Tank level in % |
| `… status` | `normal`, or the gauge's status code |
| `… serial` | The serial number the gauge reports (matches the label) |
| `… last seen` | When the gauge was last heard (updated at most every 5 minutes) |

Tested on a **TM5035**. The format is also confirmed on the RC1010 and TM5040 by the community (see Credits). Reports from other models are welcome in the issues.

## Install

**HACS (recommended):** HACS → ⋮ → *Custom repositories* → add `https://github.com/jplabz/ha-otodata-ble`, type **Integration** → install **Otodata propane gauge (Bluetooth)** → restart Home Assistant.

**Manual:** copy `custom_components/otodata_ble` into your `config/custom_components/` folder and restart.

## Set up

Add to `configuration.yaml`, then restart:

```yaml
otodata_ble:
  address: AA:BB:CC:DD:EE:FF   # your gauge's Bluetooth address
  name: Propane tank           # optional
```

### Finding your gauge's address
Settings → Devices & services → **Bluetooth** → *Advertisement monitor*. Look for a device whose manufacturer data starts with company id **945 (0x03B1)**. Its address is the one to use.

You need Bluetooth reception near the tank. An ESP32 running ESPHome's `bluetooth_proxy` within ~10-30 m of the tank works well. Passive scanning is enough.

## How it works
The gauge's Bluetooth manufacturer data (company id 945) carries:
- `OTOTELE` frames: bytes 9-10 = tank level × 100 (uint16, little-endian); bytes 11-12 = status (0 = normal)
- `OTO3281` frames: bytes 7-10 = serial number (uint32, little-endian)

The decoder lives in `custom_components/otodata_ble/parser.py`, with tests in `tests/` (`python tests/test_parser.py`, no Home Assistant needed).

## Notes
- Gauges that fill to about **80%** are working correctly: propane tanks are filled to ~80% to leave room for expansion.
- The level is written only when it changes, so it can sit on one value for hours. `last seen` shows the gauge is still being heard.

## Roadmap
- v0.2: set up from the UI with automatic Bluetooth discovery (no YAML, no address hunting).

## Credits
- Advertisement format: the Home Assistant community thread **"Bluetooth propane tank monitor: ESPhome, Otodata, Nee-vo, Ferrellgas, BLE"**.
- An earlier attempt to add Otodata to `ble_monitor` (custom-components/ble_monitor PR #1521) helped confirm the format.

Not affiliated with Otodata. MIT licensed.
