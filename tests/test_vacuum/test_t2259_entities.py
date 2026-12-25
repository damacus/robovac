"""Exercise the G32 Pro (T2259) native entities through Home Assistant."""

from datetime import timedelta
from unittest.mock import patch

from homeassistant.const import CONF_ACCESS_TOKEN, CONF_ID, CONF_MODEL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.robovac.const import CONF_VACS, DOMAIN
from custom_components.robovac.robovac import RoboVac


async def test_t2259_native_entities(
    hass: HomeAssistant, mock_vacuum_data: dict
) -> None:
    """Read and control the fan speed select and cleaning stat sensors."""
    robot_data = {
        **mock_vacuum_data,
        CONF_MODEL: "T2259",
        CONF_ACCESS_TOKEN: "0123456789abcdef",
    }
    assert await async_setup_component(hass, "homeassistant", {})
    entry = MockConfigEntry(
        domain=DOMAIN, data={CONF_VACS: {robot_data[CONF_ID]: robot_data}}
    )
    entry.add_to_hass(hass)
    status: dict = {}

    async def read_status(robot: RoboVac) -> None:
        robot._dps = status.copy()

    async def write_setting(robot: RoboVac, payload: dict) -> None:
        robot._dps.update(payload)
        status.update(payload)

    with (
        patch("custom_components.robovac.TuyaLocalDiscovery.start"),
        # The test environment installs HA core without the camera platform extras.
        patch(
            "custom_components.robovac.PLATFORMS",
            [Platform.VACUUM, Platform.SENSOR, Platform.SELECT, Platform.SWITCH],
        ),
        patch.object(RoboVac, "process_queue"),
        patch.object(RoboVac, "async_get", autospec=True, side_effect=read_status),
        patch.object(RoboVac, "async_set", autospec=True, side_effect=write_setting) as send,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        now = dt_util.utcnow()
        async_fire_time_changed(hass, now + timedelta(minutes=1))
        await hass.async_block_till_done()
        assert hass.states.get("sensor.test_robovac_cleaning_area").state == "unavailable"

        # Values captured from a real G32 Pro while it was cleaning.
        status.update(
            {
                "15": "Running",
                "102": "Boost_IQ",
                "104": 19,
                "109": 240,
                "110": 4,
            }
        )
        # The vacuum and auxiliary platforms can poll in either order.
        for minutes in (2, 3):
            async_fire_time_changed(hass, now + timedelta(minutes=minutes))
            await hass.async_block_till_done()

        readings = {
            "sensor.test_robovac_cleaning_area": ("4", "m²"),
            "sensor.test_robovac_cleaning_time": ("240", "s"),
            "select.test_robovac_fan_speed": ("Boost IQ", None),
        }
        for entity_id, (expected_state, unit) in readings.items():
            state = hass.states.get(entity_id)
            assert state.state == expected_state
            assert state.attributes.get("unit_of_measurement") == unit

        fan_speed = hass.states.get("select.test_robovac_fan_speed")
        assert fan_speed.attributes["options"] == ["Standard", "Turbo", "Max", "Boost IQ"]

        # The G32 Pro does not report these datapoints, so no entities for them.
        for missing in (
            "sensor.test_robovac_volume",
            "sensor.test_robovac_cleaning_type",
            "select.test_robovac_water_level",
            "switch.test_robovac_do_not_disturb",
            "switch.test_robovac_boostiq",
        ):
            assert hass.states.get(missing) is None

        controls = (
            ("Max", {"102": "Max"}),
            ("Turbo", {"102": "Turbo"}),
            ("Boost IQ", {"102": "Boost_IQ"}),
            ("Standard", {"102": "Standard"}),
        )
        for option, payload in controls:
            await hass.services.async_call(
                "select",
                "select_option",
                {"entity_id": "select.test_robovac_fan_speed", "option": option},
                blocking=True,
            )
            assert send.call_args.args[1] == payload
            assert hass.states.get("select.test_robovac_fan_speed").state == option

        async_fire_time_changed(hass, now + timedelta(minutes=4))
        await hass.async_block_till_done()
        assert await hass.config_entries.async_unload(entry.entry_id)
