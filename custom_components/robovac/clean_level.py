"""Suction ("cleanLevel") for models that keep it in a clean-parameter DPS.

Some legacy-JSON models (e.g. the LR30 Hybrid, T2193) report a fan-speed
value on DPS 130 that the motor ignores. The suction actually used is the
``cleanLevel`` entry of a base64-encoded JSON report on DPS 112, which the
device pushes whenever the setting changes or a clean starts::

    {"dInfo": {"infoType": 112, "result": "O"},
     "value": [{"level": "Low", "mode": "waterMode"},
               {"level": "Quiet", "mode": "cleanLevel"}, ...]}

Writing the same shape with only the ``cleanLevel`` entry changes it, exactly
as the Eufy app does: the device answers with a fresh DPS 112 report.

This module has no Home Assistant imports so it can be unit-tested alone.
"""
from __future__ import annotations

import base64
import binascii
import json
from typing import Any

CLEAN_LEVEL_MODE = "cleanLevel"


def build_clean_level_payload(level: str, info_type: int = 112) -> str:
    """Return the base64 DPS value that sets ``cleanLevel`` to ``level``."""
    message = {
        "dInfo": {"infoType": info_type},
        "value": [{"level": level, "mode": CLEAN_LEVEL_MODE}],
    }
    raw = json.dumps(message, separators=(",", ":")).encode("utf8")
    return base64.b64encode(raw).decode("ascii")


def parse_clean_level(raw: Any) -> str | None:
    """Return the ``cleanLevel`` from a clean-parameter DPS value, if present.

    ``raw`` is the DPS value as received: normally a base64 string of JSON,
    but an already-decoded dict is accepted too. Anything unparseable, or a
    report without a non-empty ``cleanLevel`` entry, returns None.
    """
    data: Any = raw
    if isinstance(raw, (str, bytes)):
        try:
            data = json.loads(base64.b64decode(raw, validate=True))
        except (binascii.Error, ValueError, UnicodeDecodeError):
            return None
    if not isinstance(data, dict):
        return None
    entries = data.get("value")
    if not isinstance(entries, list):
        return None
    for entry in entries:
        if isinstance(entry, dict) and entry.get("mode") == CLEAN_LEVEL_MODE:
            level = entry.get("level")
            if isinstance(level, str) and level:
                return level
    return None
