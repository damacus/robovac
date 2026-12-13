"""S1 Pro cleaning mode selection from captured DPS 154 telemetry."""

import base64
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.const import CONF_MODEL
from homeassistant.exceptions import HomeAssistantError

from custom_components.robovac.const import CONF_VACS, DOMAIN
from custom_components.robovac.proto_decode import _parse_proto
from custom_components.robovac.select import async_setup_entry
from custom_components.robovac.vacuum import RoboVacEntity


CAPTURED_PARAMS = "FgoMCgIIAhIAGgAiAggCEgYIARABIAE="


@pytest.fixture
def mode_entity(mock_vacuum_data):
    data = {**mock_vacuum_data, CONF_MODEL: "T2080A"}
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        entity = RoboVacEntity(data)
    entity.vacuum._dps = {"154": CAPTURED_PARAMS, "8": 100}
    entity.vacuum.async_set = AsyncMock()
    entity.vacuum.async_get = AsyncMock()
    entity.hass = MagicMock()
    entity.hass.data = {DOMAIN: {CONF_VACS: {data["id"]: entity}}}
    entity.async_write_ha_state = MagicMock()
    entity.update_entity_values()
    return entity, data


@pytest.mark.asyncio
async def test_mode_select_reads_capture_and_only_exposes_requested_modes(mode_entity):
    entity, data = mode_entity
    selects = []
    await async_setup_entry(entity.hass, SimpleNamespace(data={CONF_VACS: {"vac": data}}), selects.extend)
    select = next(control for control in selects if control.name == "Clean type")
    select.hass = entity.hass
    await select.async_update()
    assert select.name == "Clean type"
    assert select.options == ["Vacuum only", "Vacuum and mop"]
    assert select.current_option == "Vacuum and mop"
    assert entity.mop_level == "high"


@pytest.mark.asyncio
async def test_select_translates_the_ui_option_and_waits_for_device_readback(mode_entity):
    entity, data = mode_entity
    selects = []
    await async_setup_entry(entity.hass, SimpleNamespace(data={CONF_VACS: {"vac": data}}), selects.extend)
    select = next(control for control in selects if control.name == "Clean type")
    select.hass = entity.hass
    select.async_write_ha_state = MagicMock()
    await select.async_select_option("Vacuum only")
    entity.vacuum.async_set.assert_awaited_once_with({"154": "CAoCCgASAgoA"})
    assert select.current_option == "Vacuum and mop"
    # Simulate a report acknowledging Vacuum only, retaining other settings.
    entity.vacuum._dps["154"] = "FAoKCgASABoAIgIIAhIGCAEQASAB"
    entity.update_entity_values()
    await select.async_update()
    assert select.current_option == "Vacuum only"


@pytest.mark.asyncio
@pytest.mark.parametrize("mode,number", [("sweep_only", 0), ("sweep_and_mop", 2)])
async def test_mode_write_is_a_request_not_a_copied_response(mode_entity, mode, number):
    entity, _ = mode_entity
    await entity.async_set_clean_param(clean_type=mode)
    entity.vacuum.async_set.assert_awaited_once()
    payload = entity.vacuum.async_set.await_args.args[0]
    assert set(payload) == {"154"}  # Does not start cleaning or change fan DPS.
    raw = base64.b64decode(payload["154"], validate=True)
    assert raw[0] == len(raw) - 1
    request = _parse_proto(raw[1:])
    # CleanParamRequest fields 1/2 are global/area, unlike Response 1/3/4.
    assert set(request) == {1, 2}
    for params in request.values():
        fields = _parse_proto(params)
        assert set(fields) == {1}  # Only clean_type; no water/carpet/fan writes.
        assert _parse_proto(fields[1]).get(1, 0) == number
    # A command being accepted is not confirmation of the device setting.
    assert entity.vacuum._dps["154"] == CAPTURED_PARAMS
    assert entity.clean_type == "sweep_and_mop"


@pytest.mark.asyncio
@pytest.mark.parametrize("kwargs", [
    {"clean_type": "mop_only"},
    {"clean_type": "sweep_then_mop"},
    {"clean_type": "invalid"},
    {"clean_type": "sweep_only", "mop_level": "low"},
])
async def test_unsupported_settings_do_not_write(mode_entity, kwargs):
    entity, _ = mode_entity
    with pytest.raises(HomeAssistantError):
        await entity.async_set_clean_param(**kwargs)
    entity.vacuum.async_set.assert_not_awaited()


@pytest.mark.asyncio
async def test_failed_mode_write_does_not_change_display(mode_entity):
    entity, _ = mode_entity
    entity.vacuum.async_set.side_effect = HomeAssistantError("write failed")
    with pytest.raises(HomeAssistantError, match="write failed"):
        await entity.async_set_clean_param(clean_type="sweep_only")
    assert entity.clean_type == "sweep_and_mop"
    assert entity.vacuum._dps["154"] == CAPTURED_PARAMS


@pytest.mark.asyncio
@pytest.mark.parametrize("unavailable", [
    {"isOnline": False, "dps": {"154": CAPTURED_PARAMS}},
    {"isOnline": True, "dps": {}},
    {"isOnline": True, "dps": {"154": 2}},
])
async def test_cloud_poll_reads_mode_and_clears_it_when_unavailable(mode_entity, unavailable):
    entity, _ = mode_entity
    entity.vacuum._dps = {"8": 100}
    session = MagicMock()
    session.get_device.return_value = {"isOnline": True, "dps": {"153": "BhADGgIIAQ==", "154": CAPTURED_PARAMS}}
    entity._build_tuya_session_sync = MagicMock(return_value=session)

    async def run_job(function, *args):
        return function(*args)

    entity.hass.async_add_executor_job = AsyncMock(side_effect=run_job)
    await entity.async_update()
    assert entity.clean_type == "sweep_and_mop"
    assert entity.vacuum._dps["154"] == CAPTURED_PARAMS

    session.get_device.return_value = unavailable
    await entity.async_update()
    assert entity.clean_type is None
    assert entity.vacuum._dps["154"] is None

    session.get_device.return_value = {"isOnline": True, "dps": {"154": CAPTURED_PARAMS}}
    await entity.async_update()
    assert entity.clean_type == "sweep_and_mop"  # Same payload must decode after recovery.
    entity._build_tuya_session_sync.assert_called_once_with()
