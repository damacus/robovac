"""Consumable counter reset for legacy JSON-over-base64 RoboVac models.

Models such as the LR30 Hybrid (T2193) report part wear on DPS 116 as base64
JSON ``{"consumable": {"duration": {"FM": h, "RB": h, "SB": h, "SS": h}}}`` and
accept ``{"consumable": {"reset": ["<key>"]}}`` on the same DPS to zero one
counter (format as used by jeppesens/eufy-clean for legacy Tuya robots;
verified on a T2193: SB went from 36 to 0 and the robot replied result "O").
"""
from __future__ import annotations

import base64
import json

# Friendly names accepted by the resetConsumable command -> device keys.
CONSUMABLE_KEYS: dict[str, str] = {
    "filter": "FM",
    "rolling_brush": "RB",
    "side_brush": "SB",
    "sensors": "SS",
}


def consumable_key(part: str) -> str:
    """Return the device key for a part name or key; raise ValueError if unknown."""
    normalized = str(part).strip()
    if normalized.upper() in CONSUMABLE_KEYS.values():
        return normalized.upper()
    key = CONSUMABLE_KEYS.get(normalized.casefold().replace(" ", "_"))
    if key is None:
        raise ValueError(
            f"Unknown part {part!r}; use one of {', '.join(CONSUMABLE_KEYS)}"
        )
    return key


def build_consumable_reset_payload(part: str) -> str:
    """Build the base64 DPS value that resets one consumable counter."""
    doc = {"consumable": {"reset": [consumable_key(part)]}}
    raw = json.dumps(doc, separators=(",", ":")).encode("utf8")
    return base64.b64encode(raw).decode("ascii")
