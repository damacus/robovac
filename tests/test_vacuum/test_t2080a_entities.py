"""Exercise S1 Pro controls through native Home Assistant services."""

from datetime import timedelta
from unittest.mock import patch

from homeassistant.const import CONF_ACCESS_TOKEN, CONF_ID, CONF_MODEL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.robovac.const import CONF_VACS, DOMAIN
from custom_components.robovac.robovac import RoboVac
from custom_components.robovac.vacuum import RoboVacEntity


async def test_t2080a_native_controls(hass: HomeAssistant, mock_vacuum_data: dict) -> None:
    data = {**mock_vacuum_data, CONF_MODEL: "T2080A", CONF_ACCESS_TOKEN: "0123456789abcdef"}
    assert await async_setup_component(hass, "homeassistant", {})
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_VACS: {data[CONF_ID]: data}})
    entry.add_to_hass(hass)
    cloud_dps = {"153": "BhADGgIIAQ==", "154": "FgoMCgIIAhIAGgAiAggCEgYIARABIAE=", "158": "Quiet"}

    async def read_local_status(robot: RoboVac) -> None:
        robot._dps = {"8": 100}

    with (
        patch("custom_components.robovac.TuyaLocalDiscovery.start"),
        patch("custom_components.robovac.PLATFORMS", [Platform.VACUUM, Platform.SENSOR, Platform.SELECT, Platform.SWITCH]),
        patch.object(RoboVac, "process_queue"),
        patch.object(RoboVac, "async_get", autospec=True, side_effect=read_local_status),
        patch.object(RoboVacEntity, "_fetch_s1_dps_from_cloud_sync", return_value=cloud_dps),
        patch.object(RoboVac, "async_set", autospec=True) as send,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        now = dt_util.utcnow()
        for minutes in (1, 2):
            async_fire_time_changed(hass, now + timedelta(minutes=minutes))
            await hass.async_block_till_done()
        assert hass.states.get("select.test_robovac_fan_speed").state == "Quiet"
        assert hass.states.get("select.test_robovac_clean_type").state == "Vacuum and mop"

        for service, payload in (
            ("start", {"152": "BBoCCAE="}),
            ("pause", {"152": "AggN"}),
            ("stop", {"152": "AggN"}),
            ("return_to_base", {"152": "AggG"}),
        ):
            send.reset_mock()
            await hass.services.async_call("vacuum", service, {"entity_id": "vacuum.test_robovac"}, blocking=True)
            send.assert_awaited_once()
            assert send.call_args.args[1] == payload

        for entity_id, option, payload, confirmed in (
            ("select.test_robovac_fan_speed", "Max", {"158": "Max"}, "Quiet"),
            ("select.test_robovac_clean_type", "Vacuum only", {"154": "CAoCCgASAgoA"}, "Vacuum and mop"),
        ):
            send.reset_mock()
            await hass.services.async_call("select", "select_option", {"entity_id": entity_id, "option": option}, blocking=True)
            send.assert_awaited_once()
            assert send.call_args.args[1] == payload
            assert hass.states.get(entity_id).state == confirmed

        cloud_dps.update({"158": "Max", "154": "FAoKCgASABoAIgIIAhIGCAEQASAB"})
        for minutes in (3, 4):
            async_fire_time_changed(hass, now + timedelta(minutes=minutes))
            await hass.async_block_till_done()
        assert hass.states.get("select.test_robovac_fan_speed").state == "Max"
        assert hass.states.get("select.test_robovac_clean_type").state == "Vacuum only"
        assert await hass.config_entries.async_unload(entry.entry_id)
