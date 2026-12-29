"""Reported status transitions on the RoboVac 30C, X8 Hybrid and LR30 Hybrid+."""

from unittest.mock import patch

import pytest
from homeassistant.components.vacuum import VacuumActivity
from homeassistant.const import (
    CONF_ACCESS_TOKEN,
    CONF_DESCRIPTION,
    CONF_ID,
    CONF_IP_ADDRESS,
    CONF_MAC,
    CONF_MODEL,
    CONF_NAME,
)

from custom_components.robovac.vacuum import RoboVacEntity


@pytest.mark.parametrize("model", ["T2118", "T2181", "T2261"])
def test_translated_status_transitions(model: str) -> None:
    """Use the actual model translation of DPS 15, not raw device strings."""
    data = {
        CONF_NAME: "Test vacuum",
        CONF_ID: "test-vacuum",
        CONF_MODEL: model,
        CONF_IP_ADDRESS: "192.0.2.1",
        CONF_ACCESS_TOKEN: "test-key",
        CONF_DESCRIPTION: "Test vacuum",
        CONF_MAC: "00:00:00:00:00:00",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None

    for raw_status, running, expected in (
        ("Running", True, VacuumActivity.CLEANING),
        ("standby", False, VacuumActivity.PAUSED),
        ("Recharge", False, VacuumActivity.RETURNING),
        ("Charging", False, VacuumActivity.DOCKED),
        ("completed", False, VacuumActivity.DOCKED),
    ):
        entity.vacuum._dps = {"2": running, "5": "auto", "15": raw_status}
        entity.update_entity_values()
        assert entity.activity == expected, (model, raw_status, entity.tuya_state)


@pytest.mark.parametrize("model", ["T2118", "T2181", "T2261"])
def test_standby_without_pause_signal_remains_idle(model: str) -> None:
    data = {
        CONF_NAME: "Test vacuum",
        CONF_ID: "test-vacuum",
        CONF_MODEL: model,
        CONF_IP_ADDRESS: "192.0.2.1",
        CONF_ACCESS_TOKEN: "test-key",
        CONF_DESCRIPTION: "Test vacuum",
        CONF_MAC: "00:00:00:00:00:00",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None
    entity.vacuum._dps = {"5": "auto", "15": "standby"}
    entity.update_entity_values()
    assert entity.activity == VacuumActivity.IDLE


def test_t2118_stopped_after_spot_clean_is_idle() -> None:
    """A 30C stopped off the dock reports "standby", which was shown as cleaning.

    DPS as reported by a real T2118 after a spot clean finished away from the dock.
    """
    data = {
        CONF_NAME: "Test vacuum",
        CONF_ID: "test-vacuum",
        CONF_MODEL: "T2118",
        CONF_IP_ADDRESS: "192.0.2.1",
        CONF_ACCESS_TOKEN: "test-key",
        CONF_DESCRIPTION: "Test vacuum",
        CONF_MAC: "00:00:00:00:00:00",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None
    entity.vacuum._dps = {
        "1": True,
        "2": False,
        "3": "back",
        "5": "Nosweep",
        "15": "standby",
        "101": False,
        "102": "Max",
        "103": False,
        "104": 67,
        "106": "no_error",
    }
    entity.update_entity_values()
    assert entity.tuya_state == "Standby"
    assert entity.activity == VacuumActivity.IDLE


def test_t2118_recharge_needed_is_returning() -> None:
    """A 30C low on battery reports "Recharge needed" and heads for its dock.

    It was shown as cleaning, like the other translated statuses.
    """
    data = {
        CONF_NAME: "Test vacuum",
        CONF_ID: "test-vacuum",
        CONF_MODEL: "T2118",
        CONF_IP_ADDRESS: "192.0.2.1",
        CONF_ACCESS_TOKEN: "test-key",
        CONF_DESCRIPTION: "Test vacuum",
        CONF_MAC: "00:00:00:00:00:00",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None
    entity.vacuum._dps = {"2": False, "5": "auto", "15": "recharge_needed"}
    entity.update_entity_values()
    assert entity.tuya_state == "Recharge needed"
    assert entity.activity == VacuumActivity.RETURNING


@pytest.mark.parametrize("model", ["T2118", "T2181", "T2261"])
def test_sleeping_with_stale_auto_mode_is_idle(model: str) -> None:
    """MODE keeps its last value "auto" while the vacuum sleeps; it is not cleaning."""
    data = {
        CONF_NAME: "Test vacuum",
        CONF_ID: "test-vacuum",
        CONF_MODEL: model,
        CONF_IP_ADDRESS: "192.0.2.1",
        CONF_ACCESS_TOKEN: "test-key",
        CONF_DESCRIPTION: "Test vacuum",
        CONF_MAC: "00:00:00:00:00:00",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None
    entity.vacuum._dps = {"2": False, "5": "auto", "15": "Sleeping"}
    entity.update_entity_values()
    assert entity.tuya_state == "Sleeping"
    assert entity.activity == VacuumActivity.IDLE
