"""RoboVac 30C (T2118)"""

from homeassistant.components.vacuum import VacuumActivity, VacuumEntityFeature
from .base import RoboVacEntityFeature, RobovacCommand, RobovacModelDetails


class T2118(RobovacModelDetails):

    homeassistant_features = (
        VacuumEntityFeature.CLEAN_SPOT
        | VacuumEntityFeature.FAN_SPEED
        | VacuumEntityFeature.LOCATE
        | VacuumEntityFeature.PAUSE
        | VacuumEntityFeature.RETURN_HOME
        | VacuumEntityFeature.SEND_COMMAND
        | VacuumEntityFeature.START
        | VacuumEntityFeature.STATE
        | VacuumEntityFeature.STOP
    )
    robovac_features = RoboVacEntityFeature.EDGE | RoboVacEntityFeature.SMALL_ROOM
    # Keys are the translated STATUS names below. Without this, names the generic
    # fallback does not know ("Returning to Dock", "Standby") show as cleaning.
    activity_mapping = {
        "Running": VacuumActivity.CLEANING,
        "Returning to Dock": VacuumActivity.RETURNING,
        "Recharge needed": VacuumActivity.RETURNING,
        "Charging": VacuumActivity.DOCKED,
        "Completed": VacuumActivity.DOCKED,
        "Standby": VacuumActivity.IDLE,
        "Sleeping": VacuumActivity.IDLE,
    }
    commands = {
        RobovacCommand.START_PAUSE: {
            "code": 2,
            "values": {"start": True, "pause": False},
        },
        RobovacCommand.DIRECTION: {
            "code": 3,
            "values": {
                "forward": "Forward",
                "back": "Back",
                "left": "Left",
                "right": "Right",
            },
        },
        RobovacCommand.MODE: {
            "code": 5,
            "values": {
                "auto": "auto",
                "small_room": "SmallRoom",
                "spot": "Spot",
                "edge": "Edge",
                "nosweep": "Nosweep",
            },
        },
        RobovacCommand.STATUS: {
            "code": 15,
            "values": {
                "Charging": "Charging",
                "completed": "Completed",
                "Running": "Running",
                "standby": "Standby",
                "Recharge": "Returning to Dock",
                "Sleeping": "Sleeping",
                "recharge_needed": "Recharge needed",
            },
        },
        RobovacCommand.RETURN_HOME: {
            "code": 101,
            # DPS 101 is a boolean on this model; without a value the text
            # "return" is sent and the vacuum ignores it
            "values": {"return": True},
        },
        RobovacCommand.FAN_SPEED: {
            "code": 102,
            "values": {
                "no_suction": "No_suction",
                "standard": "Standard",
                "boost_iq": "Boost_IQ",
                "max": "Max",
            },
        },
        RobovacCommand.LOCATE: {
            "code": 103,
        },
        RobovacCommand.BATTERY: {
            "code": 104,
        },
        RobovacCommand.ERROR: {
            "code": 106,
            "values": {
                "0": "No error",
            },
        },
    }
