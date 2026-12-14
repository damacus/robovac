"""Consumable reset payloads for legacy JSON-over-base64 models (T2193)."""

import base64
import json

import pytest

from custom_components.robovac.consumable_reset import (
    build_consumable_reset_payload,
    consumable_key,
)
from custom_components.robovac.vacuums.T2193 import T2193


def _decode(payload: str) -> dict:
    return json.loads(base64.b64decode(payload))


@pytest.mark.parametrize(
    ("part", "key"),
    [("filter", "FM"), ("rolling_brush", "RB"), ("side_brush", "SB"), ("sensors", "SS"),
     ("Side brush", "SB"), ("sb", "SB"), ("FM", "FM")],
)
def test_reset_payload(part: str, key: str) -> None:
    assert consumable_key(part) == key
    assert _decode(build_consumable_reset_payload(part)) == {"consumable": {"reset": [key]}}


def test_reset_payload_is_compact() -> None:
    raw = base64.b64decode(build_consumable_reset_payload("side_brush")).decode()
    assert raw == '{"consumable":{"reset":["SB"]}}'


def test_unknown_part_rejected() -> None:
    with pytest.raises(ValueError):
        build_consumable_reset_payload("mop")


def test_t2193_declares_reset_dps() -> None:
    assert T2193.consumable_reset_dps == "116"
