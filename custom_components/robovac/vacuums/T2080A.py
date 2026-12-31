"""RoboVac S1 Pro (T2080A)."""

from homeassistant.components.vacuum import VacuumEntityFeature

from .base import RobovacCommand, RobovacModelDetails
from .T2080 import T2080


class T2080A(RobovacModelDetails):
    """Model details for the alphanumeric T2080A S1 Pro."""

    homeassistant_features = (
        VacuumEntityFeature.STATE
        | VacuumEntityFeature.START
        | VacuumEntityFeature.PAUSE
        | VacuumEntityFeature.STOP
        | VacuumEntityFeature.RETURN_HOME
        | VacuumEntityFeature.FAN_SPEED
    )
    robovac_features = 0
    protocol_version = (3, 3)
    expose_fan_speed_select = True
    expose_clean_type_select = True
    clean_type_select_keys = ("sweep_only", "sweep_and_mop")
    clean_type_select_labels = {"sweep_only": "Vacuum only"}
    clean_param_uses_requests = True
    commands = {
        RobovacCommand.START_PAUSE: {
            # DPS 160 is Find Robot, not a cleaning toggle. DPS 152 accepts
            # length-prefixed ModeCtrlRequest protobufs: AutoClean once
            # (force_mapping=false), or PAUSE_TASK (method 13).
            "code": 152,
            "values": {"start": "BBoCCAE=", "pause": "AggN"},
        },
        RobovacCommand.RETURN_HOME: {
            # ModeCtrlRequest method 6 (START_GOHOME).
            "code": 152,
            "values": {"return": "AggG"},
        },
        RobovacCommand.STATUS: {
            # DPS 6 contains elapsed cleaning minutes on this S1 Pro.
            # DPS 153 carries the actual encoded work status.
            **T2080.commands[RobovacCommand.STATUS],
            "values": {
                **T2080.commands[RobovacCommand.STATUS]["values"],
                # Observed with an EB14 alert. Expose generic error activity;
                # the error number itself is not decoded from this payload.
                "EgoAEAIaAggBMgIIAToECAEQAQ==": "Error",
            },
        },
        RobovacCommand.FAN_SPEED: {
            "code": 158,
            "values": {
                "quiet": "Quiet",
                "standard": "Standard",
                "turbo": "Turbo",
                "max": "Max",
            },
        },
        RobovacCommand.BATTERY: {"code": 8},
        RobovacCommand.CLEAN_PARAM: {
            "code": 154,
            # CleanParamRequest: global (field 1) and area (field 2) clean_type.
            # Include the empty CleanType message for SWEEP_ONLY=0. Do not
            # echo CleanParamResponse's deprecated CleanTimes or running state.
            "values": {
                "sweep_only": "CAoCCgASAgoA",
                "sweep_and_mop": "DAoECgIIAhIECgIIAg==",
            },
        },
    }
    activity_mapping = dict(T2080.activity_mapping)
