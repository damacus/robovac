"""Tests for the cleanLevel (suction) clean-parameter helpers."""
import base64
import json

from custom_components.robovac.clean_level import (
    build_clean_level_payload,
    parse_clean_level,
)

# DPS 112 as pushed by a real LR30 Hybrid (T2193) after the suction was
# changed to Quiet in the Eufy app.
REPORT_QUIET = base64.b64encode(json.dumps({
    "dInfo": {"infoType": 112, "result": "O"},
    "value": [
        {"level": "Low", "mode": "waterMode"},
        {"level": "Quiet", "mode": "cleanLevel"},
        {"level": "1", "mode": "CollectMode"},
        {"level": "ChargeBase", "mode": "DockType"},
        {"level": "Sweep", "mode": "cleanMode"},
        {"level": "OFF", "mode": "autoUVC"},
        {"level": "WaterTank", "mode": "BoxType"},
    ],
}).encode()).decode()


def test_build_payload_matches_device_format() -> None:
    payload = build_clean_level_payload("Standard")
    assert json.loads(base64.b64decode(payload)) == {
        "dInfo": {"infoType": 112},
        "value": [{"level": "Standard", "mode": "cleanLevel"}],
    }


def test_build_payload_is_compact_json() -> None:
    raw = base64.b64decode(build_clean_level_payload("Max")).decode()
    assert " " not in raw


def test_parse_device_report() -> None:
    assert parse_clean_level(REPORT_QUIET) == "Quiet"


def test_parse_round_trip() -> None:
    for level in ("Quiet", "Standard", "Turbo", "Max"):
        assert parse_clean_level(build_clean_level_payload(level)) == level


def test_parse_accepts_decoded_dict() -> None:
    assert parse_clean_level(json.loads(base64.b64decode(REPORT_QUIET))) == "Quiet"


def test_parse_rejects_garbage() -> None:
    assert parse_clean_level(None) is None
    assert parse_clean_level("Quiet") is None
    assert parse_clean_level("not base64!!") is None
    assert parse_clean_level(base64.b64encode(b"[1,2]").decode()) is None
    assert parse_clean_level(base64.b64encode(b"not json").decode()) is None


def test_parse_ignores_empty_or_missing_level() -> None:
    no_level = base64.b64encode(json.dumps(
        {"value": [{"level": "", "mode": "cleanLevel"}, {"level": "Dry", "mode": "waterMode"}]}
    ).encode()).decode()
    assert parse_clean_level(no_level) is None
