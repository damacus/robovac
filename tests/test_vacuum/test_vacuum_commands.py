"""Tests for the RoboVac vacuum entity commands."""

import base64
import json

import pytest
from typing import Any
from unittest.mock import patch, MagicMock, AsyncMock, call

from homeassistant.const import (
    CONF_ACCESS_TOKEN,
    CONF_DESCRIPTION,
    CONF_ID,
    CONF_IP_ADDRESS,
    CONF_MAC,
    CONF_MODEL,
    CONF_NAME,
)
from homeassistant.exceptions import HomeAssistantError

from custom_components.robovac.proto_decode import decode_clean_param_response
from custom_components.robovac.robovac import RoboVac
from custom_components.robovac.vacuum import RoboVacEntity
from custom_components.robovac.vacuums.base import RobovacCommand


@pytest.mark.asyncio
async def test_async_locate(mock_robovac, mock_vacuum_data) -> None:
    """Models without locate_auto_off_seconds only toggle the locate DPS."""
    # Arrange
    mock_robovac.model_details.locate_auto_off_seconds = None
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Initialize the entity's tuyastatus attribute
        mock_robovac._dps = {"103": False}
        entity.tuyastatus = mock_robovac._dps

        # Act
        await entity.async_locate()

        # Assert
        mock_robovac.async_set.assert_called_once_with({"103": True})

        # Reset mock
        mock_robovac.async_set.reset_mock()

        # Test when locate is on
        mock_robovac._dps = {"103": True}
        entity.tuyastatus = mock_robovac._dps

        # Act
        await entity.async_locate()

        # Assert
        mock_robovac.async_set.assert_called_once_with({"103": False})


@pytest.mark.asyncio
async def test_async_return_to_base(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_return_to_base method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Act
        await entity.async_return_to_base()

        # Assert
        mock_robovac.async_set.assert_called_once_with({"101": "return"})


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("model_code", "expected_payload"),
    [
        ("T2190", {"101": True}),
        ("T2193", {"101": True}),
        ("T2194", {"101": True}),
        ("T2259", {"101": True}),
        ("T2275", {"153": "AggB"}),
        ("T2351", {"153": True}),
    ],
)
async def test_async_return_to_base_uses_model_specific_value(
    mock_vacuum_data,
    model_code,
    expected_payload,
) -> None:
    """Test return-to-base sends each model's device-specific DPS value."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code=model_code,
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    model_data = {**mock_vacuum_data, CONF_MODEL: model_code}
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(model_data)
        await entity.async_return_to_base()

    robovac.async_set.assert_awaited_once_with(expected_payload)


@pytest.mark.asyncio
async def test_async_start(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_start method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Act
        await entity.async_start()

        # Assert
        assert entity._attr_mode == "auto"
        mock_robovac.async_set.assert_called_once_with({"5": "Auto"})


@pytest.mark.asyncio
async def test_async_start_model_specific(mock_robovac, mock_vacuum_data: Any, mock_l60, mock_l60_data) -> None:
    """Test that async_start uses the correct code for different models."""
    # Test with standard model (should use code "5")
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)
        await entity.async_start()
        mock_robovac.async_set.assert_called_once_with({"5": "Auto"})
        mock_robovac.async_set.reset_mock()

    # Test with L60 model (should use code "152")
    # Mock should return "152" for the MODE code
    mock_l60.getDpsCodes.return_value = {"MODE": "152"}
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_l60):
        entity = RoboVacEntity(mock_l60_data)
        await entity.async_start()
        # Now that we've updated the implementation, L60 should send base64 value "BBoCCAE="
        # instead of "auto" for the MODE command
        mock_l60.async_set.assert_called_once_with({"152": "BBoCCAE="})


@pytest.mark.asyncio
async def test_async_start_sends_start_pause_for_boolean_models(
    mock_vacuum_data,
) -> None:
    """Test async_start also sends START_PAUSE for models with boolean toggle.

    GH-303: Models like T2128 use boolean START_PAUSE (True=start, False=pause).
    async_start must send both MODE and START_PAUSE for these models.
    """
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2128",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(mock_vacuum_data)
        await entity.async_start()

        robovac.async_set.assert_called_once_with({"5": "Auto", "2": True})


@pytest.mark.asyncio
async def test_async_start_ignores_unmapped_t2267_start_pause(
    mock_vacuum_data,
) -> None:
    """T2267 must retain its MODE-only start payload."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2267",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity({**mock_vacuum_data, CONF_MODEL: "T2267"})
        await entity.async_start()

    robovac.async_set.assert_awaited_once_with({"152": "BBoCCAE="})


@pytest.mark.asyncio
async def test_async_start_sends_t2080a_start_dps(
    mock_vacuum_data,
) -> None:
    """Test S1 Pro starts through DPS 160 instead of ignored standard codes."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2080A",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    t2080a_data = {**mock_vacuum_data, CONF_MODEL: "T2080A"}
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(t2080a_data)
        await entity.async_start()

        robovac.async_set.assert_called_once_with({"160": True})


@pytest.mark.asyncio
async def test_async_set_fan_speed_sends_t2080a_fan_dps(
    mock_vacuum_data,
) -> None:
    """Test S1 Pro fan speed writes DPS 158 values from GH-443."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2080A",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)
    robovac._dps = {"158": "Quiet"}

    t2080a_data = {**mock_vacuum_data, CONF_MODEL: "T2080A"}
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(t2080a_data)
        entity.tuyastatus = robovac._dps
        await entity.async_set_fan_speed("Standard")

        robovac.async_set.assert_called_once_with({"158": "Standard"})


@pytest.mark.asyncio
async def test_t2181_return_to_base_sends_boolean_dps_101(mock_vacuum_data) -> None:
    """The LR30 Hybrid+ returns home when DPS 101 receives true (GH-632)."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2181",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity({**mock_vacuum_data, CONF_MODEL: "T2181"})
        await entity.async_return_to_base()

    robovac.async_set.assert_awaited_once_with({"101": True})


@pytest.mark.asyncio
@pytest.mark.parametrize("model_code", ["T2277", "T2278"])
async def test_async_return_to_base_does_not_overwrite_shared_dps_code(
    mock_vacuum_data,
    model_code,
) -> None:
    """When RETURN_HOME and START_PAUSE share a DPS code, keep return payload.

    Some models use DPS 152 for RETURN_HOME, MODE, and START_PAUSE. Adding
    another command on the same key would overwrite return_home.
    """
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code=model_code,
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    model_data = {**mock_vacuum_data, "model": model_code}
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(model_data)
        await entity.async_return_to_base()

        return_home_code = entity.get_dps_code("RETURN_HOME")
        expected_return_value = robovac.getRoboVacCommandValue(RobovacCommand.RETURN_HOME, "return")
        assert return_home_code == entity.get_dps_code("MODE")
        assert return_home_code == entity.get_dps_code("START_PAUSE")
        robovac.async_set.assert_called_once_with({return_home_code: expected_return_value})


@pytest.mark.asyncio
@pytest.mark.parametrize("model_code", ["T2277", "T2278"])
async def test_async_start_does_not_overwrite_shared_dps_code(
    mock_vacuum_data,
    model_code,
) -> None:
    """When MODE and START_PAUSE share a DPS code, keep mode payload for start."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code=model_code,
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    model_data = {**mock_vacuum_data, "model": model_code}
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(model_data)
        await entity.async_start()

        mode_code = entity.get_dps_code("MODE")
        expected_auto_value = robovac.getRoboVacCommandValue(RobovacCommand.MODE, "auto")
        assert mode_code == entity.get_dps_code("START_PAUSE")
        robovac.async_set.assert_called_once_with({mode_code: expected_auto_value})


@pytest.mark.asyncio
async def test_async_pause_sends_boolean_for_toggle_models(
    mock_vacuum_data,
) -> None:
    """Test async_pause sends boolean False for models with boolean START_PAUSE.

    GH-303: Models like T2128 need False (not string 'pause') sent to DPS code 2.
    """
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2128",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(mock_vacuum_data)
        await entity.async_pause()

        robovac.async_set.assert_called_once_with({"2": False})


@pytest.mark.asyncio
async def test_async_pause_sends_mode_payload_when_model_requires_it(
    mock_vacuum_data,
) -> None:
    """Test async_pause sends model-specific mode payloads with boolean pause."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2320",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(mock_vacuum_data)
        await entity.async_pause()

        robovac.async_set.assert_called_once_with({"2": False, "152": "AggN"})


@pytest.mark.asyncio
async def test_async_return_to_base_sends_mode_payload_when_model_requires_it(
    mock_vacuum_data,
) -> None:
    """Test return-to-base updates mode DPS for models with encoded mode payloads."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2320",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(mock_vacuum_data)
        await entity.async_return_to_base()

        robovac.async_set.assert_called_once_with({"153": True, "152": "AggG"})


@pytest.mark.asyncio
async def test_async_set_clean_param_uses_model_default_before_dps154_read() -> None:
    """Test T2320 clean-param settings can be changed before DPS 154 is read."""
    data = {
        CONF_NAME: "Test X9",
        CONF_ID: "test_x9_id",
        CONF_MODEL: "T2320",
        CONF_IP_ADDRESS: "192.168.1.100",
        CONF_ACCESS_TOKEN: "test_key",
        CONF_DESCRIPTION: "X9 Pro",
        CONF_MAC: "aa:bb:cc:dd:ee:99",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None
    entity.vacuum._dps = {}
    entity.tuyastatus = {}
    entity.vacuum.async_set = AsyncMock(return_value=True)

    await entity.async_set_clean_param(clean_type="mop_only", mop_level="low")

    entity.vacuum.async_set.assert_called_once()
    payload = entity.vacuum.async_set.call_args.args[0]
    assert list(payload) == ["154"]
    clean_param = decode_clean_param_response(payload["154"])["clean_param"]
    assert clean_param["clean_type"] == "mop_only"
    assert clean_param["mop_level"] == "low"
    assert entity.tuyastatus["154"] == payload["154"]
    assert entity.vacuum._dps["154"] == payload["154"]
    assert entity.clean_type == "mop_only"
    assert entity.mop_level == "low"


@pytest.mark.asyncio
async def test_update_entity_values_does_not_display_default_before_dps154_read() -> None:
    """Test T2320 clean-param display values wait for a real DPS 154 read."""
    data = {
        CONF_NAME: "Test X9",
        CONF_ID: "test_x9_id",
        CONF_MODEL: "T2320",
        CONF_IP_ADDRESS: "192.168.1.100",
        CONF_ACCESS_TOKEN: "test_key",
        CONF_DESCRIPTION: "X9 Pro",
        CONF_MAC: "aa:bb:cc:dd:ee:99",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None
    entity.vacuum._dps = {
        "151": True,
        "156": True,
        "158": "Standard",
        "159": True,
        "160": False,
        "161": 80,
        "163": 29,
    }

    entity.update_entity_values()

    assert entity.clean_type is None
    assert entity.mop_level is None
    assert entity.edge_hugging_mopping is None


@pytest.mark.asyncio
async def test_update_entity_values_preserves_clean_params_on_partial_update() -> None:
    """Test battery-only updates do not clear the last real DPS 154 decode."""
    data = {
        CONF_NAME: "Test X9",
        CONF_ID: "test_x9_id",
        CONF_MODEL: "T2320",
        CONF_IP_ADDRESS: "192.168.1.100",
        CONF_ACCESS_TOKEN: "test_key",
        CONF_DESCRIPTION: "X9 Pro",
        CONF_MAC: "aa:bb:cc:dd:ee:99",
    }
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    assert entity.vacuum is not None
    entity.vacuum._dps = {
        "154": "JgoOCgIIAhIAGgAiAggCKgASABoAIhAKAggCGgAiAggCKgAyAggB",
        "163": 29,
    }

    entity.update_entity_values()
    assert entity.clean_type == "sweep_and_mop"
    assert entity.edge_hugging_mopping is False

    entity.vacuum._dps = {"163": 30}
    entity.update_entity_values()

    assert entity.clean_type == "sweep_and_mop"
    assert entity.edge_hugging_mopping is False


@pytest.mark.asyncio
async def test_async_pause(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_pause method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Act
        await entity.async_pause()

        # Assert
        mock_robovac.async_set.assert_called_once_with({"2": "pause"})


@pytest.mark.asyncio
async def test_async_stop(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_stop method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Mock the async_pause method
        with patch.object(entity, "async_pause") as mock_pause:
            # Act
            await entity.async_stop()

            # Assert
            mock_pause.assert_awaited_once_with()


@pytest.mark.asyncio
async def test_async_clean_spot(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_clean_spot method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Act
        await entity.async_clean_spot()

        # Assert
        mock_robovac.async_set.assert_called_once_with({"5": "Spot"})


@pytest.mark.asyncio
async def test_async_set_fan_speed(mock_robovac, mock_vacuum_data) -> None:
    """Models without clean_level_dps use the normal fan-speed DPS."""
    # Arrange
    # A MagicMock would otherwise invent a truthy clean_level_dps.
    mock_robovac.model_details.clean_level_dps = None
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Test cases for fan speed conversion
        test_cases = [
            ("Turbo", "Turbo"),                # Input normalized to "turbo" -> maps to "Turbo"
            ("Max", "Max"),                    # Input normalized to "max" -> maps to "Max"
            ("Standard", "Standard"),          # Input normalized to "standard" -> maps to "Standard"
            ("Quiet", "quiet"),                # Input normalized to "quiet" -> not in mapping, returns input
            ("Boost_IQ", "Boost IQ"),          # Input normalized to "boost_iq" -> maps to "Boost IQ"
            ("No_suction", "No Suction"),  # Input normalized to "no_suction" -> maps to "No Suction"
        ]

        for input_speed, expected_output in test_cases:
            # Reset mock
            mock_robovac.async_set.reset_mock()

            # Act
            await entity.async_set_fan_speed(input_speed)

            # Assert
            mock_robovac.async_set.assert_called_once_with({"102": expected_output})


@pytest.mark.asyncio
async def test_async_send_command(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_send_command method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Test edge clean command
        await entity.async_send_command("edgeClean")
        mock_robovac.async_set.assert_called_once_with({"5": "Edge"})
        mock_robovac.async_set.reset_mock()

        # Test small room clean command
        await entity.async_send_command("smallRoomClean")
        mock_robovac.async_set.assert_called_once_with({"5": "SmallRoom"})
        mock_robovac.async_set.reset_mock()

        # Test auto clean command
        await entity.async_send_command("autoClean")
        mock_robovac.async_set.assert_called_once_with({"5": "Auto"})
        mock_robovac.async_set.reset_mock()

        # Test auto return command (when off - should toggle to on)
        entity._attr_auto_return = False
        await entity.async_send_command("autoReturn")
        mock_robovac.async_set.assert_called_once_with({"135": True})
        mock_robovac.async_set.reset_mock()

        # Test auto return command (when on - should toggle to off)
        entity._attr_auto_return = True
        await entity.async_send_command("autoReturn")
        mock_robovac.async_set.assert_called_once_with({"135": False})
        mock_robovac.async_set.reset_mock()

        # Test do not disturb command (when off - should toggle to on)
        entity._attr_do_not_disturb = False
        await entity.async_send_command("doNotDisturb")
        mock_robovac.async_set.assert_called_once_with({"107": True})
        mock_robovac.async_set.reset_mock()

        # Test do not disturb command (when on - should toggle to off)
        entity._attr_do_not_disturb = True
        await entity.async_send_command("doNotDisturb")
        mock_robovac.async_set.assert_called_once_with({"107": False})
        mock_robovac.async_set.reset_mock()

        # Test boost IQ command (when off - should toggle to on)
        entity._attr_boost_iq = False
        await entity.async_send_command("boostIQ")
        mock_robovac.async_set.assert_called_once_with({"118": True})
        mock_robovac.async_set.reset_mock()

        # Test boost IQ command (when on - should toggle to off)
        entity._attr_boost_iq = True
        await entity.async_send_command("boostIQ")
        mock_robovac.async_set.assert_called_once_with({"118": False})


@pytest.mark.asyncio
@pytest.mark.parametrize("command", ["edgeClean", "smallRoomClean"])
async def test_async_send_command_rejects_unsupported_t2258_modes(
    mock_vacuum_data,
    command,
) -> None:
    """Test T2258 does not send undocumented cleaning modes."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2258",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)
    t2258_data = {
        **mock_vacuum_data,
        CONF_MODEL: "T2258",
        CONF_DESCRIPTION: "RoboVac G20 Hybrid",
    }

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(t2258_data)

    with pytest.raises(HomeAssistantError, match="does not support mode"):
        await entity.async_send_command(command)

    robovac.async_set.assert_not_called()


@pytest.mark.asyncio
async def test_async_set_fan_speed_sends_t2258_boost_iq_value(
    mock_vacuum_data,
) -> None:
    """Test T2258 sends documented BoostIQ as a fan-speed value."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2258",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)
    robovac._dps = {}
    t2258_data = {
        **mock_vacuum_data,
        CONF_MODEL: "T2258",
        CONF_DESCRIPTION: "RoboVac G20 Hybrid",
    }

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(t2258_data)

    await entity.async_set_fan_speed("Boost IQ")
    robovac.async_set.assert_called_once_with({"102": "Boost_IQ"})


@pytest.mark.asyncio
async def test_async_send_command_rejects_t2258_boost_iq_setting(
    mock_vacuum_data,
) -> None:
    """Test T2258 does not send an unverified BoostIQ setting command."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2258",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)
    t2258_data = {
        **mock_vacuum_data,
        CONF_MODEL: "T2258",
        CONF_DESCRIPTION: "RoboVac G20 Hybrid",
    }

    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(t2258_data)

    with pytest.raises(HomeAssistantError, match="does not support BoostIQ setting"):
        await entity.async_send_command("boostIQ")

    robovac.async_set.assert_not_called()


@pytest.mark.asyncio
async def test_room_clean_includes_map_id(mock_robovac, mock_vacuum_data) -> None:
    """Test roomClean forwards the configured map ID when provided."""
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

    await entity.async_send_command(
        "roomClean",
        {
            "room_ids": [2],
            "map_id": 3,
            "count": 2,
        },
    )

    first_call = mock_robovac.async_set.await_args_list[0]
    payload = first_call.args[0]["124"]
    method_call = json.loads(base64.b64decode(payload).decode("utf8"))

    assert method_call["method"] == "selectRoomsClean"
    assert method_call["data"] == {
        "roomIds": [2],
        "cleanTimes": 2,
        "mapId": 3,
    }


@pytest.mark.asyncio
async def test_room_clean_accepts_list_params_with_map_id(
    mock_robovac, mock_vacuum_data
) -> None:
    """Test roomClean merges Home Assistant list params and preserves map ID."""
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

    await entity.async_send_command(
        "roomClean",
        [{"roomIds": [2]}, {"mapId": 0}, {"count": 2}],
    )

    first_call = mock_robovac.async_set.await_args_list[0]
    payload = first_call.args[0]["124"]
    method_call = json.loads(base64.b64decode(payload).decode("utf8"))

    assert method_call["method"] == "selectRoomsClean"
    assert method_call["data"] == {
        "roomIds": [2],
        "cleanTimes": 2,
        "mapId": 0,
    }


@pytest.mark.asyncio
async def test_room_clean_accepts_room_id_list(mock_robovac, mock_vacuum_data) -> None:
    """Test roomClean accepts a direct list of room IDs."""
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

    await entity.async_send_command("roomClean", [2, 3])

    first_call = mock_robovac.async_set.await_args_list[0]
    payload = first_call.args[0]["124"]
    method_call = json.loads(base64.b64decode(payload).decode("utf8"))

    assert method_call["data"] == {
        "roomIds": [2, 3],
        "cleanTimes": 1,
    }


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("model_code", "needs_start"),
    [("T2193", False), ("T2276", True), ("T2194", True)],
)
async def test_room_clean_start_trigger_is_model_specific(
    mock_vacuum_data, model_code, needs_start
) -> None:
    """T2193 starts on room selection; other legacy models still need DPS 2."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code=model_code,
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity({**mock_vacuum_data, CONF_MODEL: model_code})

    with patch("custom_components.robovac.vacuum.asyncio.sleep", new_callable=AsyncMock) as sleep:
        await entity.async_send_command("roomClean", {"roomIds": [2], "count": 2})

    payload = robovac.async_set.await_args_list[0].args[0]
    assert set(payload) == {"124"}
    assert json.loads(base64.b64decode(payload["124"]))["data"] == {
        "roomIds": [2], "cleanTimes": 2
    }
    if needs_start:
        sleep.assert_awaited_once_with(1)
        assert robovac.async_set.await_args_list[1] == call({"2": True})
        assert robovac.async_set.await_count == 2
    else:
        sleep.assert_not_awaited()
        robovac.async_set.assert_awaited_once()


@pytest.mark.asyncio
async def test_room_clean_ignores_unexpected_params(
    mock_robovac, mock_vacuum_data
) -> None:
    """Test roomClean ignores unsupported parameter shapes."""
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

    await entity.async_send_command("roomClean", "bad params")

    mock_robovac.async_set.assert_not_awaited()


@pytest.mark.asyncio
async def test_async_update(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_update method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Act - normal update
        await entity.async_update()

        # Assert
        mock_robovac.async_get.assert_called_once()

        # Reset mock
        mock_robovac.async_get.reset_mock()

        # Test with unsupported model
        entity.error_code = "UNSUPPORTED_MODEL"
        await entity.async_update()
        mock_robovac.async_get.assert_not_called()

        # Reset error code
        entity.error_code = None

        # Test with empty IP address
        entity._attr_ip_address = ""
        await entity.async_update()
        assert entity.error_code == "IP_ADDRESS"
        mock_robovac.async_get.assert_not_called()


@pytest.mark.asyncio
async def test_async_will_remove_from_hass(mock_robovac, mock_vacuum_data) -> None:
    """Test the async_will_remove_from_hass method."""
    # Arrange
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac):
        entity = RoboVacEntity(mock_vacuum_data)

        # Act
        await entity.async_will_remove_from_hass()

        # Assert
        mock_robovac.async_disable.assert_called_once()


@pytest.mark.asyncio
async def test_async_locate_auto_off(mock_robovac, mock_vacuum_data) -> None:
    """Locate switches itself off after the model's locate_auto_off_seconds.

    Locate is an on/off DPS: the robot keeps beeping until it is switched off,
    so a single press must not leave it on.
    """
    from custom_components.robovac import vacuum as vacuum_module

    mock_robovac.model_details.locate_auto_off_seconds = 10
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac), \
            patch.object(vacuum_module, "async_call_later") as call_later:
        unsub = MagicMock()
        call_later.return_value = unsub
        entity = RoboVacEntity(mock_vacuum_data)
        entity.hass = MagicMock()
        mock_robovac._dps = {"103": False}
        entity.tuyastatus = mock_robovac._dps
        mock_robovac.async_set = AsyncMock()

        await entity.async_locate()

        mock_robovac.async_set.assert_awaited_once_with({"103": True})
        assert mock_robovac._dps["103"] is True
        call_later.assert_called_once()
        assert call_later.call_args.args[1] == 10

        # The timer fires: locate goes off without a second press.
        mock_robovac.async_set.reset_mock()
        await call_later.call_args.args[2](None)
        mock_robovac.async_set.assert_awaited_once_with({"103": False})
        assert mock_robovac._dps["103"] is False


@pytest.mark.asyncio
async def test_async_locate_second_press_cancels_auto_off(mock_robovac, mock_vacuum_data) -> None:
    """Pressing locate again turns it off at once and cancels the pending timer."""
    from custom_components.robovac import vacuum as vacuum_module

    mock_robovac.model_details.locate_auto_off_seconds = 10
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=mock_robovac), \
            patch.object(vacuum_module, "async_call_later") as call_later:
        unsub = MagicMock()
        call_later.return_value = unsub
        entity = RoboVacEntity(mock_vacuum_data)
        entity.hass = MagicMock()
        mock_robovac._dps = {"103": False}
        entity.tuyastatus = mock_robovac._dps
        mock_robovac.async_set = AsyncMock()

        await entity.async_locate()
        # The robot has not echoed DPS 103 yet; the recorded state still lets
        # the second press toggle off instead of sending "on" again.
        await entity.async_locate()

        assert mock_robovac.async_set.await_args_list[-1].args[0] == {"103": False}
        unsub.assert_called_once()
        assert call_later.call_count == 1


def _real_robovac(model_code: str) -> RoboVac:
    """Build a RoboVac with real model details and no connection."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code=model_code,
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac._dps = {}
    robovac.async_set = AsyncMock()
    robovac.async_set_immediately = AsyncMock()
    robovac.async_disable = AsyncMock()
    return robovac


@pytest.mark.asyncio
async def test_t2351_locate_has_no_auto_off(mock_vacuum_data) -> None:
    """T2351 shares DPS 153 with return-to-dock, so locate must not send a later off."""
    from custom_components.robovac import vacuum as vacuum_module

    robovac = _real_robovac("T2351")
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac), \
            patch.object(vacuum_module, "async_call_later") as call_later:
        entity = RoboVacEntity({**mock_vacuum_data, CONF_MODEL: "T2351"})
        entity.hass = MagicMock()
        entity.tuyastatus = robovac._dps

        await entity.async_locate()
        await entity.async_will_remove_from_hass()

    robovac.async_set.assert_awaited_once_with({"153": True})
    call_later.assert_not_called()
    robovac.async_set_immediately.assert_not_called()
    assert robovac._dps == {}


@pytest.mark.asyncio
@pytest.mark.parametrize("send_error", [None, TimeoutError(), OSError("offline")])
async def test_t2193_unload_switches_active_locate_off(mock_vacuum_data, send_error) -> None:
    """Unloading while locate beeps sends off before disabling, even if that fails."""
    from custom_components.robovac import vacuum as vacuum_module

    robovac = _real_robovac("T2193")
    robovac.async_set_immediately.side_effect = send_error
    calls = MagicMock()
    calls.attach_mock(robovac.async_set_immediately, "send")
    calls.attach_mock(robovac.async_disable, "disable")
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac), \
            patch.object(vacuum_module, "async_call_later") as call_later:
        entity = RoboVacEntity({**mock_vacuum_data, CONF_MODEL: "T2193"})
        entity.hass = MagicMock()
        entity.tuyastatus = robovac._dps

        await entity.async_locate()
        await entity.async_will_remove_from_hass()

    assert call_later.call_args.args[1] == 10
    call_later.return_value.assert_called_once()
    assert calls.mock_calls == [call.send({"103": False}), call.disable()]


@pytest.mark.asyncio
async def test_async_set_immediately_bypasses_queue() -> None:
    """The message is sent at once, as async_disable would drop a queued one."""
    robovac = _real_robovac("T2193")
    del robovac.async_set, robovac.async_set_immediately
    robovac.version = (3, 3)
    robovac.device_id = "test_id"
    robovac._queue = []
    robovac._async_send = AsyncMock()

    await robovac.async_set_immediately({"103": False})

    assert robovac._queue == []
    robovac._async_send.assert_awaited_once()
    message = robovac._async_send.await_args.args[0]
    assert json.loads(message.payload)["dps"] == {"103": False}

    await robovac.async_set({"103": True})
    assert len(robovac._queue) == 1
    robovac._async_send.assert_awaited_once()
