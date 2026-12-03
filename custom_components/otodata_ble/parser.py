"""Decode an Otodata gauge's Bluetooth advertisement (no Home Assistant imports, so it can be tested on its own).

Manufacturer data for company id 945 (0x03B1), after the id:
  "OTOTELE": bytes 9-10 = tank level x 100 (uint16, little-endian); bytes 11-12 = status (0 = normal)
  "OTO3281": bytes 7-10 = serial number (uint32, little-endian)
Anything else (e.g. "OTOSTAT") -> {}.
"""
from __future__ import annotations

COMPANY_ID = 945


def decode(data: bytes | None) -> dict:
    if not data or len(data) < 11:
        return {}
    if data[:7] == b"OTOTELE" and len(data) >= 13:
        out = {}
        pct = (data[9] | (data[10] << 8)) / 100
        if 0 <= pct <= 100:
            out["level"] = round(pct, 2)
        code = data[11] | (data[12] << 8)
        out["status"] = "normal" if code == 0 else f"code {code}"
        return out
    if data[:7] == b"OTO3281":
        return {"serial": str(data[7] | (data[8] << 8) | (data[9] << 16) | (data[10] << 24))}
    return {}
