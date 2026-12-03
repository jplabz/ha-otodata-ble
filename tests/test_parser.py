"""Run with:  python -m pytest tests   (or just: python tests/test_parser.py) - no Home Assistant needed."""
import importlib.util
import pathlib
import struct

_p = pathlib.Path(__file__).parents[1] / "custom_components" / "otodata_ble" / "parser.py"
_spec = importlib.util.spec_from_file_location("parser", _p)
parser = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(parser)


def tele(level_x100: int, status: int = 0) -> bytes:
    return b"OTOTELE" + b"\x00\x00" + struct.pack("<HH", level_x100, status) + b"\x00\x00"


def test_level_and_status():
    assert parser.decode(tele(7944)) == {"level": 79.44, "status": "normal"}


def test_status_code():
    assert parser.decode(tele(2000, 3))["status"] == "code 3"


def test_out_of_range_level_dropped():
    assert "level" not in parser.decode(tele(12000))


def test_serial():
    assert parser.decode(b"OTO3281" + struct.pack("<I", 12345678) + b"\x00") == {"serial": "12345678"}


def test_other_and_short_frames_ignored():
    assert parser.decode(b"OTOSTAT" + b"\x00" * 10) == {}
    assert parser.decode(b"OTOTELE\x00") == {}
    assert parser.decode(None) == {}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("all tests passed")
