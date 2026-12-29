"""Tests for T2259 command mappings and DPS codes."""

import pytest
from typing import Any
from unittest.mock import patch

from custom_components.robovac.robovac import RoboVac
from custom_components.robovac.vacuums.base import RobovacCommand


@pytest.fixture
def mock_t2259_robovac() -> RoboVac:
    """Create a mock T2259 RoboVac instance for testing."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2259",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
        return robovac


def test_t2259_mode_command_values(mock_t2259_robovac) -> None:
    """Test T2259 MODE command value mappings."""
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.MODE, "auto") == "Auto"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.MODE, "small_room") == "SmallRoom"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.MODE, "spot") == "Spot"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.MODE, "edge") == "Edge"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.MODE, "nosweep") == "Nosweep"

    # Unknown returns as-is
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.MODE, "unknown") == "unknown"


def test_t2259_mode_case_insensitive(mock_t2259_robovac) -> None:
    """Test T2259 MODE command accepts case-insensitive values via getRoboVacHumanReadableValue."""
    # Case-insensitive matching should work for device responses
    assert mock_t2259_robovac.getRoboVacHumanReadableValue(RobovacCommand.MODE, "auto") == "Auto"
    assert mock_t2259_robovac.getRoboVacHumanReadableValue(RobovacCommand.MODE, "Auto") == "Auto"
    assert mock_t2259_robovac.getRoboVacHumanReadableValue(RobovacCommand.MODE, "AUTO") == "Auto"


def test_t2259_fan_speed_command_values(mock_t2259_robovac) -> None:
    """Test T2259 FAN_SPEED value mapping."""
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.FAN_SPEED, "standard") == "Standard"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.FAN_SPEED, "turbo") == "Turbo"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.FAN_SPEED, "max") == "Max"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.FAN_SPEED, "boost_iq") == "Boost_IQ"
    assert mock_t2259_robovac.getRoboVacCommandValue(RobovacCommand.FAN_SPEED, "unknown") == "unknown"


def test_t2259_error_code_mapping(mock_t2259_robovac) -> None:
    """Test T2259 error code 0 maps to 'No error'."""
    assert mock_t2259_robovac.getRoboVacHumanReadableValue(RobovacCommand.ERROR, "0") == "No error"


def test_t2259_model_has_commands(mock_t2259_robovac) -> None:
    """Test that T2259 model has required commands defined."""
    commands = mock_t2259_robovac.model_details.commands

    assert RobovacCommand.MODE in commands
    assert RobovacCommand.STATUS in commands
    assert RobovacCommand.RETURN_HOME in commands
    assert RobovacCommand.FAN_SPEED in commands
    assert RobovacCommand.LOCATE in commands
    assert RobovacCommand.BATTERY in commands
    assert RobovacCommand.ERROR in commands


def test_t2259_cleaning_stat_dps_codes(mock_t2259_robovac) -> None:
    """Test T2259 cleaning time and area datapoints used by the DPS sensors."""
    commands = mock_t2259_robovac.model_details.commands

    assert commands[RobovacCommand.CLEANING_TIME]["code"] == 109
    assert commands[RobovacCommand.CLEANING_AREA]["code"] == 110


def test_t2259_exposes_dps_entities_only() -> None:
    """Test T2259 opts in to DPS entities without the config-only room and mop selects."""
    from custom_components.robovac.vacuums import ROBOVAC_MODELS

    model = ROBOVAC_MODELS["T2259"]
    assert model.expose_dps_entities is True
    assert not getattr(model, "expose_config_entities", False)
    assert not getattr(model, "expose_room_select", False)


def test_t2259_fan_speed_case_insensitive(mock_t2259_robovac) -> None:
    """Test T2259 FAN_SPEED device responses match case-insensitively."""
    assert mock_t2259_robovac.getRoboVacHumanReadableValue(RobovacCommand.FAN_SPEED, "boost_iq") == "Boost_IQ"
    assert mock_t2259_robovac.getRoboVacHumanReadableValue(RobovacCommand.FAN_SPEED, "Boost_IQ") == "Boost_IQ"
    assert mock_t2259_robovac.getRoboVacHumanReadableValue(RobovacCommand.FAN_SPEED, "BOOST_IQ") == "Boost_IQ"


def test_t2259_fan_speed_list(mock_t2259_robovac) -> None:
    """Test the four fan speeds offered in the UI."""
    assert mock_t2259_robovac.getFanSpeeds() == ["Standard", "Turbo", "Max", "Boost IQ"]
