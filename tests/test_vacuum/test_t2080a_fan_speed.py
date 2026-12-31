"""S1 Pro suction controls must display device-confirmed settings."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.const import CONF_MODEL
from homeassistant.exceptions import HomeAssistantError

from custom_components.robovac.const import CONF_VACS, DOMAIN
from custom_components.robovac.select import async_setup_entry
from custom_components.robovac.vacuum import RoboVacEntity


@pytest.fixture
async def fan_control(mock_vacuum_data):
    data = {**mock_vacuum_data, CONF_MODEL: "T2080A"}
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    entity.vacuum._dps = {"8": 100, "158": "Quiet"}
    entity.vacuum.async_set = AsyncMock()
    entity.vacuum.async_get = AsyncMock()
    entity.hass = MagicMock()
    entity.hass.data = {DOMAIN: {CONF_VACS: {data["id"]: entity}}}
    entity.async_write_ha_state = MagicMock()

    async def run_job(function, *args):
        return function(*args)

    entity.hass.async_add_executor_job = AsyncMock(side_effect=run_job)
    session = MagicMock()
    session.get_device.return_value = {"isOnline": True, "dps": {"158": "Quiet"}}
    entity._build_tuya_session_sync = MagicMock(return_value=session)
    entity.update_entity_values()
    selects = []
    await async_setup_entry(entity.hass, SimpleNamespace(data={CONF_VACS: {"vac": data}}), selects.extend)
    select = next(control for control in selects if control.name == "Fan speed")
    select.hass = entity.hass
    select.async_write_ha_state = MagicMock()
    await select.async_update()
    return entity, select, session


@pytest.mark.parametrize("speed", ["Quiet", "Standard", "Turbo", "Max"])
async def test_fan_select_waits_for_confirmed_readback(fan_control, speed):
    entity, select, session = fan_control
    assert select.options == ["Quiet", "Standard", "Turbo", "Max"]
    await select.async_select_option(speed)
    entity.vacuum.async_set.assert_awaited_once_with({"158": speed})
    assert select.current_option == "Quiet"
    assert entity.vacuum._dps["158"] == "Quiet"

    session.get_device.return_value["dps"]["158"] = speed
    await entity.async_update()
    await select.async_update()
    assert entity.fan_speed == speed
    assert select.current_option == speed


@pytest.mark.parametrize("response", [
    {"isOnline": False, "dps": {"158": "Max"}},
    {"isOnline": True, "dps": {}},
    {"isOnline": True, "dps": {"158": 2}},
    {"isOnline": True, "dps": {"158": ""}},
])
async def test_cloud_poll_clears_stale_fan_and_recovers(fan_control, response):
    entity, select, session = fan_control
    session.get_device.return_value = response
    await entity.async_update()
    await select.async_update()
    assert not entity.fan_speed
    assert select.current_option is None
    session.get_device.return_value = {"isOnline": True, "dps": {"158": "Quiet"}}
    await entity.async_update()
    await select.async_update()
    assert select.current_option == "Quiet"
    entity._build_tuya_session_sync.assert_called_once_with()


@pytest.mark.parametrize("speed", ["Boost IQ", "Max Plus", "invalid"])
async def test_unsupported_fan_speed_does_not_write(fan_control, speed):
    entity, _, _ = fan_control
    with pytest.raises(HomeAssistantError):
        await entity.async_set_fan_speed(speed)
    entity.vacuum.async_set.assert_not_awaited()


async def test_failed_fan_write_preserves_reported_speed(fan_control):
    entity, select, _ = fan_control
    entity.vacuum.async_set.side_effect = HomeAssistantError("write failed")
    with pytest.raises(HomeAssistantError, match="write failed"):
        await select.async_select_option("Max")
    assert entity.fan_speed == "Quiet"
    assert select.current_option == "Quiet"


@pytest.mark.parametrize("failure", ["timeout", "no_session"])
async def test_cloud_failure_clears_settings(fan_control, failure):
    entity, select, session = fan_control
    if failure == "timeout":
        session.get_device.side_effect = TimeoutError("test timeout")
    else:
        entity._build_tuya_session_sync.return_value = None
    await entity.async_update()
    await select.async_update()
    assert not entity.fan_speed
    assert select.current_option is None
    assert entity._s1_status_session is None
