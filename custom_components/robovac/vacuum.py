# Copyright 2022 Brendan McCluskey
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Eufy Robovac vacuum platform.

This module provides the vacuum entity integration for Eufy Robovac devices.
"""
from __future__ import annotations
import asyncio
import base64
from dataclasses import dataclass
from datetime import timedelta
import json
import logging
import time
from typing import Any, cast

from homeassistant.components.vacuum import (
    Segment,
    StateVacuumEntity,
    VacuumActivity,
    VacuumEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_ACCESS_TOKEN,
    CONF_CLIENT_ID,
    CONF_COUNTRY_CODE,
    CONF_DESCRIPTION,
    CONF_ID,
    CONF_IP_ADDRESS,
    CONF_MAC,
    CONF_MODEL,
    CONF_NAME,
    CONF_PASSWORD,
    CONF_REGION,
    CONF_TIME_ZONE,
    CONF_USERNAME,
)
from homeassistant.core import CALLBACK_TYPE, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_call_later

from .const import (
    CONF_ROOM_SEGMENT_MAP_ID,
    CONF_ROOM_SEGMENTS,
    CONF_VACS,
    DOMAIN,
    PING_RATE,
    REFRESH_RATE,
    TIMEOUT,
)
from .clean_level import build_clean_level_payload, parse_clean_level
from .consumable_reset import build_consumable_reset_payload
from .errors import getErrorMessage
from .eufywebapi import EufyLogon
from .proto_decode import (
    build_t2320_room_clean_mode,
    decode_clean_param_response,
    decode_t2320_room_meta,
    merge_clean_param_layers,
    patch_clean_param_dps154,
)
from .vacuums.base import RobovacCommand, RoboVacEntityFeature, TuyaCodes, TUYA_CONSUMABLES_CODES
from .robovac import ModelNotSupportedException, RoboVac
from .tuyalocalapi import InvalidKey, TuyaException
from .tuyawebapi import TuyaAPISession

ATTR_BATTERY_ICON = "battery_icon"
ATTR_ERROR = "error"
ATTR_FAN_SPEED = "fan_speed"
ATTR_FAN_SPEED_LIST = "fan_speed_list"
ATTR_STATUS = "status"
ATTR_ERROR_CODE = "error_code"
ATTR_MODEL_CODE = "model_code"
ATTR_CLEANING_AREA = "cleaning_area"
ATTR_CLEANING_TIME = "cleaning_time"
ATTR_AUTO_RETURN = "auto_return"
ATTR_DO_NOT_DISTURB = "do_not_disturb"
ATTR_BOOST_IQ = "boost_iq"
ATTR_CONSUMABLES = "consumables"
ATTR_MODE = "mode"
ATTR_CLEAN_TYPE = "clean_type"
ATTR_CLEAN_TYPE_LABEL = "clean_type_label"
ATTR_MOP_LEVEL = "mop_level"
ATTR_EDGE_HUGGING_MOPPING = "edge_hugging_mopping"
ATTR_CLEAN_CARPET = "clean_carpet"
ATTR_ROOM_NAMES = "room_names"
ATTR_ROOMS = "rooms"
ATTR_SEGMENTS = "segments"

_CLEAN_TYPE_LABELS = {
    "sweep_only": "Sweep only",
    "mop_only": "Mop only",
    "sweep_and_mop": "Vacuum and mop",
    "sweep_then_mop": "Vacuum then mop",
}


def _is_error_code(value: int | str | None) -> bool:
    """Return True when an error value represents an active error."""
    return value not in (None, 0, "no_error", "No error")


def _clean_type_label(clean_type: str | None) -> str | None:
    if not clean_type:
        return None
    if clean_type in _CLEAN_TYPE_LABELS:
        return _CLEAN_TYPE_LABELS[clean_type]
    return clean_type.replace("_", " ").title()


def _lookup_activity(
    mapping: dict[str, VacuumActivity], state: Any
) -> VacuumActivity | None:
    """Map Tuya human-readable status to VacuumActivity; keys may differ by case."""
    s = str(state)
    if s in mapping:
        return mapping[s]
    folded = s.casefold()
    for key, activity in mapping.items():
        if str(key).casefold() == folded:
            return activity
    return None


def _activity_from_mode(mode: str | None) -> VacuumActivity | None:
    """Map decoded mode DPS to VacuumActivity when status DPS is idle/station-only."""
    if not mode:
        return None
    normalized = str(mode).casefold()
    if normalized in {"auto", "cleaning"}:
        return VacuumActivity.CLEANING
    if normalized in {"pause", "paused"}:
        return VacuumActivity.PAUSED
    if normalized in {"return", "returning", "docking"}:
        return VacuumActivity.RETURNING
    if normalized in {"standby", "stop", "idle"}:
        return VacuumActivity.IDLE
    return None


# Base-station housekeeping. The robot is parked in the dock while the station
# runs these, so they are reported as DOCKED rather than reaching the catch-all
# in RoboVacEntity.activity, which reads an unrecognised status as CLEANING.
_STATION_MAINTENANCE_STATES = frozenset(
    {
        "rollautocleaning",
        "dustcollecting",
        "selfcleaning",
        "mopwashing",
        "drying",
    }
)


def _activity_from_station_maintenance(
    state: int | str | None,
) -> VacuumActivity | None:
    """Map a base-station maintenance status to DOCKED."""
    if not state:
        return None
    if str(state).casefold() in _STATION_MAINTENANCE_STATES:
        return VacuumActivity.DOCKED
    return None


def _activity_from_return_progress(progress: str | None) -> VacuumActivity | None:
    """Map decoded return/dock progress to VacuumActivity."""
    if not progress:
        return None
    normalized = str(progress).casefold()
    if normalized in {"docked", "charging"}:
        return VacuumActivity.DOCKED
    if normalized in {"cleaning", "auto"}:
        return VacuumActivity.CLEANING
    if normalized in {"returning", "return"}:
        return VacuumActivity.RETURNING
    return None


_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(seconds=REFRESH_RATE)
UPDATE_RETRIES = 3
# Longest an unload waits to switch off a locate that is still beeping.
LOCATE_UNLOAD_TIMEOUT = 5

ROOM_DISCOVERY_STRATEGIES: dict[str, dict[str, str]] = {
    "T2320": {
        "local_dps_key": "ROOM_META",
        "local_dps_fallback": "165",
        "local_decoder": "_decode_t2320_room_meta",
        "cloud_dps_fetcher": "_fetch_t2320_dps_from_cloud_sync",
    }
}

# ⚡ Bolt optimization: Pre-calculate valid VacuumActivity values into a set
# to avoid O(n) list comprehension on every property getter access
VACUUM_ACTIVITY_VALUES = {activity.value for activity in VacuumActivity}


@dataclass(frozen=True)
class RoomSegment:
    """Cleanable room segment for a RoboVac map."""

    id: int
    name: str


@dataclass(frozen=True)
class RoomSegmentMap:
    """Cleanable room segments and map id for a RoboVac."""

    map_id: int
    segments: tuple[RoomSegment, ...]


def _parse_room_segments(raw_segments: str | None) -> tuple[RoomSegment, ...]:
    """Parse configured room segments from 'id:name' comma-separated text."""
    if not raw_segments:
        return ()

    segments: list[RoomSegment] = []
    for raw_segment in raw_segments.split(","):
        segment = raw_segment.strip()
        if not segment:
            continue
        raw_id, separator, name = segment.partition(":")
        if not separator:
            _LOGGER.warning("Ignoring room segment without ':' separator: %s", segment)
            continue
        try:
            segment_id = int(raw_id.strip())
        except ValueError:
            _LOGGER.warning("Ignoring room segment with invalid id: %s", segment)
            continue
        name = name.strip()
        if not name:
            _LOGGER.warning("Ignoring room segment without name: %s", segment)
            continue
        segments.append(RoomSegment(segment_id, name))

    return tuple(segments)


def _parse_room_segment_map_id(raw_map_id: Any) -> int:
    """Parse configured room segment map id, falling back to the default map."""
    if raw_map_id in (None, ""):
        return 1
    try:
        return int(raw_map_id)
    except (TypeError, ValueError):
        _LOGGER.warning("Ignoring invalid room segment map id: %s", raw_map_id)
        return 1


def _parse_clean_count(raw_count: Any) -> int:
    """Parse room clean repeat count, falling back to one pass."""
    try:
        return max(1, int(raw_count))
    except (TypeError, ValueError):
        _LOGGER.warning("Ignoring invalid room clean count: %s", raw_count)
        return 1


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Initialize my test integration 2 config entry."""
    vacuums = config_entry.data[CONF_VACS]
    for item in vacuums:
        item = dict(vacuums[item])
        for key in (
            CONF_USERNAME,
            CONF_PASSWORD,
            CONF_CLIENT_ID,
            CONF_REGION,
            CONF_COUNTRY_CODE,
            CONF_TIME_ZONE,
        ):
            if key in config_entry.data:
                item[key] = config_entry.data[key]
        entity = RoboVacEntity(item)
        hass.data[DOMAIN][CONF_VACS][item[CONF_ID]] = entity
        async_add_entities([entity])


class RoboVacEntity(StateVacuumEntity):
    """Home Assistant vacuum entity for Tuya-based robotic vacuum cleaners.

    This class implements the Home Assistant VacuumEntity interface for controlling
    and monitoring Tuya-based robotic vacuum cleaners. It provides support for
    standard vacuum operations like start/stop/pause, cleaning modes, fan speeds,
    and status reporting.

    The entity automatically maps device-specific values to Home Assistant standards
    and handles model-specific features and command mappings.
    """

    _attr_should_poll = True

    _attr_access_token: str | None = None
    _attr_ip_address: str | None = None
    _attr_model_code: str | None = None
    _attr_cleaning_area: str | None = None
    _attr_cleaning_time: str | None = None
    _attr_auto_return: str | None = None
    _attr_do_not_disturb: str | None = None
    _attr_boost_iq: str | None = None
    _attr_consumables: str | None = None
    _locate_off_unsub: CALLBACK_TYPE | None = None
    _attr_mode: str | None = None
    _attr_robovac_supported: int | None = None
    _attr_activity_mapping: dict[str, VacuumActivity] | None = None
    _attr_error_code: int | str | None = None
    _attr_tuya_state: int | str | None = None
    _attr_room_names: dict[str, dict[str, Any]] | None = None
    _attr_room_map_id: int | None = None

    @property
    def robovac_supported(self) -> int | None:
        """Return the supported features of the vacuum cleaner."""
        return self._attr_robovac_supported

    @property
    def activity_mapping(self) -> dict[str, VacuumActivity] | None:
        """Return the mapping of statuses to Home Assistant VacuumActivity."""
        return self._attr_activity_mapping

    @property
    def mode(self) -> str | None:
        """Return the cleaning mode of the vacuum cleaner."""
        return self._attr_mode

    @property
    def consumables(self) -> str | None:
        """Return the consumables status of the vacuum cleaner."""
        return self._attr_consumables

    @property
    def cleaning_area(self) -> str | None:
        """Return the cleaning area of the vacuum cleaner."""
        return self._attr_cleaning_area

    @property
    def cleaning_time(self) -> str | None:
        """Return the cleaning time of the vacuum cleaner."""
        return self._attr_cleaning_time

    @property
    def auto_return(self) -> str | None:
        """Return the auto_return mode of the vacuum cleaner."""
        return self._attr_auto_return

    @property
    def do_not_disturb(self) -> str | None:
        """Return the do_not_disturb mode of the vacuum cleaner."""
        return self._attr_do_not_disturb

    @property
    def boost_iq(self) -> str | None:
        """Return the boost_iq mode of the vacuum cleaner."""
        return self._attr_boost_iq

    @property
    def tuya_state(self) -> str | int | None:
        """Return the state of the vacuum cleaner.

        This property is for backward compatibility with tests.
        """
        return self._attr_tuya_state

    @tuya_state.setter
    def tuya_state(self, value: str | int | None) -> None:
        """Set the state of the vacuum cleaner.

        This setter is for backward compatibility with tests.
        """
        self._attr_tuya_state = value

    @property
    def error_code(self) -> int | str | None:
        """Return the error code of the vacuum cleaner.

        This property is for backward compatibility with tests.
        """
        return self._attr_error_code

    @error_code.setter
    def error_code(self, value: int | str | None) -> None:
        """Set the error code of the vacuum cleaner.

        This setter is for backward compatibility with tests.
        """
        self._attr_error_code = value

    @property
    def model_code(self) -> str | None:
        """Return the model code of the vacuum cleaner."""
        return self._attr_model_code

    @property
    def access_token(self) -> str | None:
        """Return the fan speed of the vacuum cleaner."""
        return self._attr_access_token

    @property
    def ip_address(self) -> str | None:
        """Return the ip address of the vacuum cleaner."""
        return self._attr_ip_address

    def _is_value_true(self, value: Any) -> bool:
        """Check if a value is considered 'true', either as a boolean or string.

        Args:
            value: The value to check.

        Returns:
            bool: True if the value is considered 'true', False otherwise.
        """
        if value is True:
            return True
        if isinstance(value, str):
            return value == "True" or value.lower() == "true"
        return False

    def _supports_command_value(self, command: RobovacCommand, value: str) -> bool:
        """Return whether the current model supports a command value."""
        if self.vacuum is None:
            return False

        supports_value = getattr(self.vacuum, "supportsRoboVacCommandValue", None)
        if not callable(supports_value):
            return True

        supported = supports_value(command, value)
        return supported if isinstance(supported, bool) else True

    def _get_mode_command_data(self, mode: str) -> dict[str, str | bool] | None:
        """Helper method to get mode command data for the vacuum.

        Converts a human-readable cleaning mode to the appropriate DPS command
        data structure for sending to the vacuum device.

        Args:
            mode: The cleaning mode to set (e.g., "auto", "spot", "edge", "small_room")

        Returns:
            dict[str, str | bool] | None: Dictionary with DPS code as key and model-specific
                                          command value as value, or None if vacuum not initialized
        """
        if self.vacuum is None:
            return None

        if not self._supports_command_value(RobovacCommand.MODE, mode):
            raise HomeAssistantError(f"{self.model_code} does not support mode {mode}")

        return {
            self.get_dps_code("MODE"): self.vacuum.getRoboVacCommandValue(RobovacCommand.MODE, mode)
        }

    # ------------------------------------------------------------------
    # Lightweight protobuf helpers for models that use binary-encoded
    # commands on DPS 152 (e.g. T2278).  Only varint (wire-type 0) and
    # length-delimited (wire-type 2) fields are needed.
    # ------------------------------------------------------------------

    @staticmethod
    def _encode_varint(value: int) -> bytes:
        """Encode an integer as a protobuf varint."""
        result = []
        while value > 0x7F:
            result.append((value & 0x7F) | 0x80)
            value >>= 7
        result.append(value & 0x7F)
        return bytes(result)

    @classmethod
    def _pb_field_varint(cls, field_num: int, value: int) -> bytes:
        """Encode a protobuf varint field (wire type 0)."""
        return cls._encode_varint((field_num << 3) | 0) + cls._encode_varint(value)

    @classmethod
    def _pb_field_bytes(cls, field_num: int, data: bytes) -> bytes:
        """Encode a protobuf length-delimited field (wire type 2)."""
        return cls._encode_varint((field_num << 3) | 2) + cls._encode_varint(len(data)) + data

    @classmethod
    def _build_protobuf_room_clean(cls, room_ids: list[int], clean_times: int = 1) -> str:
        """Build a ModeCtrlRequest protobuf to start room cleaning.

        The schema comes from the eufy-clean project's control.proto.
        Field 1 selects the method (1 = START_SELECT_ROOMS_CLEAN) and
        field 4 carries the SelectRoomsClean payload with room IDs.
        The result is length-prefixed and base64-encoded, matching the
        convention used by all DPS 152 values on protobuf models.

        Args:
            room_ids: List of room IDs to clean.
            clean_times: Number of cleaning passes (default 1).

        Returns:
            Base64-encoded command string ready to send on DPS 152.
        """
        rooms_data = b""
        for order, rid in enumerate(room_ids):
            room_msg = cls._pb_field_varint(1, rid) + cls._pb_field_varint(2, order)
            rooms_data += cls._pb_field_bytes(1, room_msg)

        select_rooms = rooms_data + cls._pb_field_varint(2, clean_times)

        mode_ctrl = cls._pb_field_varint(1, 1)       # START_SELECT_ROOMS_CLEAN
        mode_ctrl += cls._pb_field_bytes(4, select_rooms)

        msg = cls._encode_varint(len(mode_ctrl)) + mode_ctrl
        return base64.b64encode(msg).decode("utf8")

    @property
    def activity(self) -> VacuumActivity | None:
        """Return the activity of the vacuum cleaner.

        This property is used by Home Assistant to determine the state of the vacuum.
        As of Home Assistant Core 2025.1, this property should be used instead of directly
        setting the state property.
        """
        mode_activity = _activity_from_mode(self._attr_mode)
        return_progress_activity = self._return_progress_activity()
        if (
            return_progress_activity == VacuumActivity.RETURNING
            and mode_activity not in (None, VacuumActivity.RETURNING)
        ):
            return_progress_activity = None
        error_code = self.error_code
        if _is_error_code(error_code) and error_code is not None:
            _LOGGER.debug(
                "State changed to error. Error message: {}".format(
                    getErrorMessage(error_code)
                )
            )
            return VacuumActivity.ERROR
        if return_progress_activity == VacuumActivity.DOCKED:
            return return_progress_activity
        if (
            self.model_code == "T2258"
            and self._attr_tuya_state == VacuumActivity.CLEANING
            and self.tuyastatus is not None
            and self.tuyastatus.get("15") == "Recharge"
        ):
            return VacuumActivity.RETURNING
        # These models translate DPS 15 before it reaches this property. Their
        # MODE remains "auto" after pause/return, so status must take precedence.
        if self.model_code in {"T2118", "T2181", "T2193", "T2261"} and self._attr_tuya_state is not None:
            status = str(self._attr_tuya_state).casefold()
            if status == "standby":
                if (
                    self.tuyastatus is not None
                    and self.tuyastatus.get(self.get_dps_code("START_PAUSE")) is False
                    and mode_activity == VacuumActivity.CLEANING
                ):
                    return VacuumActivity.PAUSED
                return VacuumActivity.IDLE
            # "Recharge needed" is reported when the battery runs low and the
            # robot heads back to its dock.
            if status in ("returning to dock", "recharge needed"):
                return VacuumActivity.RETURNING
        if self._attr_tuya_state is None or self._attr_tuya_state == 0:
            if return_progress_activity is not None:
                _LOGGER.debug(
                    "Using return progress activity %s without status state",
                    return_progress_activity,
                )
                return return_progress_activity
            if mode_activity is not None:
                _LOGGER.debug("Using mode activity %s without status state", mode_activity)
                return mode_activity
            fallback_activity = self._fallback_state_from_partial_dps()
            if fallback_activity == VacuumActivity.IDLE:
                return fallback_activity
            # 0 is a default set when we don't have a state
            return None
        elif self._attr_tuya_state in VACUUM_ACTIVITY_VALUES:
            if return_progress_activity is not None:
                _LOGGER.debug(
                    "Using return progress activity %s over activity state %s",
                    return_progress_activity,
                    self._attr_tuya_state,
                )
                return return_progress_activity
            if self._attr_tuya_state == VacuumActivity.IDLE and mode_activity not in (
                None,
                VacuumActivity.IDLE,
            ):
                _LOGGER.debug(
                    "Using mode activity %s over idle activity state",
                    mode_activity,
                )
                return mode_activity
            # Particularly at system startup, the state may be set to a
            # VacuumActivity value directly, so we can return it as is.
            return cast(VacuumActivity, self._attr_tuya_state)
        elif self.activity_mapping is not None:
            # Use the activity mapping from the model details
            activity = _lookup_activity(self.activity_mapping, self._attr_tuya_state)
            mode_activity = _activity_from_mode(self._attr_mode)

            if return_progress_activity is not None:
                _LOGGER.debug(
                    "Using return progress activity %s over status %s",
                    return_progress_activity,
                    self._attr_tuya_state,
                )
                return return_progress_activity
            if activity == VacuumActivity.IDLE and mode_activity not in (None, VacuumActivity.IDLE):
                _LOGGER.debug(
                    "Using mode activity %s over idle status %s",
                    mode_activity,
                    self._attr_tuya_state,
                )
                return mode_activity
            if activity is not None:
                _LOGGER.debug(
                    "Used activity mapping, changing status %s to activity %s",
                    self._attr_tuya_state,
                    activity
                )
                return activity
            else:
                _LOGGER.debug(
                    "Activity mapping lookup failed for status %s - no mapping found",
                    self._attr_tuya_state
                )
                return None
        elif self._attr_tuya_state == "Charging" or self._attr_tuya_state == "completed" or self._attr_tuya_state == "Completed" or self._attr_tuya_state == "recharging":
            return VacuumActivity.DOCKED
        elif self._attr_tuya_state == "Recharge" or self._attr_tuya_state == "going_to_recharge":
            return VacuumActivity.RETURNING
        elif self._attr_tuya_state == "Sleeping" or self._attr_tuya_state == "standby":
            return VacuumActivity.IDLE
        elif self._attr_tuya_state == "Paused":
            return VacuumActivity.PAUSED
        else:
            station_activity = _activity_from_station_maintenance(
                self._attr_tuya_state
            )
            if station_activity is not None:
                _LOGGER.debug(
                    "Station maintenance status %s - reporting docked",
                    self._attr_tuya_state,
                )
                return station_activity
            _LOGGER.debug(
                "State changed to cleaning. Raw Tuya state: %s",
                self._attr_tuya_state
            )
            return VacuumActivity.CLEANING

    def _return_progress_activity(self) -> VacuumActivity | None:
        """Return activity from models that expose return/dock progress on RETURN_HOME DPS."""
        if self.tuyastatus is None or self.vacuum is None:
            return None
        raw = self.tuyastatus.get(self.get_dps_code("RETURN_HOME"))
        if raw is None or isinstance(raw, bool):
            return None
        progress = self.vacuum.getRoboVacHumanReadableValue(RobovacCommand.RETURN_HOME, raw)
        return _activity_from_return_progress(progress)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the device-specific state attributes of this vacuum."""
        data: dict[str, Any] = {}

        error_code = self._attr_error_code
        if _is_error_code(error_code) and error_code is not None:
            data[ATTR_ERROR] = getErrorMessage(error_code)
        if (
            self.robovac_supported is not None
            and self.robovac_supported & RoboVacEntityFeature.CLEANING_AREA
            and self.cleaning_area
        ):
            data[ATTR_CLEANING_AREA] = self.cleaning_area
        if (
            self.robovac_supported is not None
            and self.robovac_supported & RoboVacEntityFeature.CLEANING_TIME
            and self.cleaning_time
        ):
            data[ATTR_CLEANING_TIME] = self.cleaning_time
        if (
            self.robovac_supported is not None
            and self.robovac_supported & RoboVacEntityFeature.AUTO_RETURN
            and self.auto_return
        ):
            data[ATTR_AUTO_RETURN] = self.auto_return
        if (
            self.robovac_supported is not None
            and self.robovac_supported & RoboVacEntityFeature.DO_NOT_DISTURB
            and self.do_not_disturb
        ):
            data[ATTR_DO_NOT_DISTURB] = self.do_not_disturb
        if (
            self.robovac_supported is not None
            and self.robovac_supported & RoboVacEntityFeature.BOOST_IQ
            and self.boost_iq
        ):
            data[ATTR_BOOST_IQ] = self.boost_iq
        if (
            self.robovac_supported is not None
            and self.robovac_supported & RoboVacEntityFeature.CONSUMABLES
            and self.consumables
        ):
            data[ATTR_CONSUMABLES] = self.consumables
        if self.mode:
            data[ATTR_MODE] = self.mode
        if self._attr_clean_type is not None:
            data[ATTR_CLEAN_TYPE] = self._attr_clean_type
        if self._attr_clean_type_label is not None:
            data[ATTR_CLEAN_TYPE_LABEL] = self._attr_clean_type_label
        if self._attr_mop_level is not None:
            data[ATTR_MOP_LEVEL] = self._attr_mop_level
        if self._attr_edge_hugging_mopping is not None:
            data[ATTR_EDGE_HUGGING_MOPPING] = self._attr_edge_hugging_mopping
        if self._attr_clean_carpet is not None:
            data[ATTR_CLEAN_CARPET] = self._attr_clean_carpet
        if self._attr_room_names:
            data[ATTR_ROOM_NAMES] = self._attr_room_names
            data[ATTR_ROOMS] = {
                key: value["label"]
                for key, value in self._attr_room_names.items()
                if isinstance(value.get("label"), str)
            }
            data[ATTR_SEGMENTS] = [
                {"id": value.get("id", key), "name": value.get("label", key)}
                for key, value in self._attr_room_names.items()
            ]
            if self._attr_room_map_id is not None:
                data["room_map_id"] = self._attr_room_map_id
        return data

    def __init__(self, item: dict[str, Any]) -> None:
        """Initialize the RoboVac vacuum entity.

        Establishes connection to the physical vacuum device via Tuya local API
        and configures the Home Assistant entity with model-specific features.

        Args:
            item: Configuration dictionary containing vacuum connection details:
                  - id: Unique identifier for the vacuum
                  - name: Display name for the vacuum
                  - model: Model code (e.g., "T2080", "L60")
                  - ip_address: Local IP address of the vacuum
                  - access_token: Tuya access token for authentication
                  - device_id: Tuya device identifier
        """
        super().__init__()

        # Initialize basic attributes
        self._attr_name = item[CONF_NAME]
        self._attr_unique_id = item[CONF_ID]
        self._attr_model_code = item[CONF_MODEL]
        self._attr_ip_address = item[CONF_IP_ADDRESS]
        self._attr_access_token = item[CONF_ACCESS_TOKEN]
        configured_segments = _parse_room_segments(item.get(CONF_ROOM_SEGMENTS))
        self._room_segment_map = RoomSegmentMap(
            map_id=_parse_room_segment_map_id(item.get(CONF_ROOM_SEGMENT_MAP_ID)),
            segments=configured_segments,
        )
        self.vacuum: RoboVac | None = None
        self.update_failures = 0
        self.tuyastatus: dict[str, Any] | None = None
        self._last_no_data_warning_time: float = 0
        self._no_data_warning_logged: bool = False
        self._has_seen_data_points: bool = False
        self._consumables_codes_cache: list[str] | None = None
        self._dps_codes_memo: dict[str, str] = {}
        self._last_consumable_data: str | None = None
        self._last_clean_param_data: str | None = None
        self._last_room_meta_raw: Any = None
        self._room_discovery_strategy_cache: dict[str, str] | None | bool = False
        self._room_name_registry: dict[str, dict[str, Any]] = {}
        self._eufy_username: str | None = item.get(CONF_USERNAME)
        self._eufy_password: str | None = item.get(CONF_PASSWORD)
        self._eufy_client_id: str | None = item.get(CONF_CLIENT_ID)
        self._eufy_region: str | None = item.get(CONF_REGION)
        self._eufy_country_code: str | None = item.get(CONF_COUNTRY_CODE)
        self._eufy_time_zone: str | None = item.get(CONF_TIME_ZONE)
        self._cloud_room_lookup_attempted = False
        self._s1_status_session: TuyaAPISession | None = None

        # Initialize the RoboVac connection
        if not self.access_token:
            _LOGGER.error(
                "Cannot initialize %s: Tuya denied access to the local key. "
                "Re-link the vacuum in the Eufy app or check account and "
                "region permissions, then reload the integration.",
                self._attr_name,
            )
            self._attr_error_code = "LOCAL_KEY_UNAVAILABLE"
        else:
            try:
                # Create the RoboVac instance
                self.vacuum = RoboVac(
                    device_id=self.unique_id,
                    host=self.ip_address,
                    local_key=self.access_token,
                    timeout=TIMEOUT,
                    ping_interval=PING_RATE,
                    model_code=self.model_code or "",
                    update_entity_state=self.pushed_update_handler,
                )
                _LOGGER.debug(
                    "Initialized RoboVac connection for %s (model: %s)",
                    self._attr_name,
                    self._attr_model_code
                )
            except ModelNotSupportedException:
                _LOGGER.error(
                    "Model %s is not supported",
                    self._attr_model_code
                )
                self._attr_error_code = "UNSUPPORTED_MODEL"
            except InvalidKey:
                _LOGGER.error(
                    "Cannot initialize %s: Tuya returned an invalid local key. "
                    "Re-link the vacuum in the Eufy app or check account and "
                    "region permissions, then reload the integration.",
                    self._attr_name,
                )
                self._attr_error_code = "INVALID_LOCAL_KEY"

        # Set supported features if vacuum was initialized successfully
        if self.vacuum is not None:
            # Get the supported features from the vacuum
            features = int(self.vacuum.getHomeAssistantFeatures())
            if self._room_segment_map.segments:
                features |= int(VacuumEntityFeature.CLEAN_AREA)
            self._attr_supported_features = VacuumEntityFeature(features)
            self._attr_robovac_supported = self.vacuum.getRoboVacFeatures()
            self._attr_activity_mapping = self.vacuum.getRoboVacActivityMapping()
            self._attr_fan_speed_list = self.vacuum.getFanSpeeds()

            _LOGGER.debug(
                "Vacuum %s supports features: %s",
                self._attr_name,
                self._attr_supported_features
            )
        else:
            # Set default values if vacuum initialization failed
            self._attr_supported_features = VacuumEntityFeature(0)
            self._attr_robovac_supported = 0
            self._attr_fan_speed_list = []
            _LOGGER.warning(
                "Vacuum %s initialization failed, features not available",
                self._attr_name
            )

        # Initialize additional attributes
        self._attr_mode = None
        self._attr_consumables = None
        self._attr_clean_type: str | None = None
        self._attr_clean_type_label: str | None = None
        self._attr_mop_level: str | None = None
        self._attr_edge_hugging_mopping: bool | None = None
        self._attr_clean_carpet: str | None = None
        self._attr_room_names = None
        self._attr_room_map_id = None

        # Set up device info for Home Assistant device registry
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, item[CONF_ID])},
            name=item[CONF_NAME],
            manufacturer="Eufy",
            model=item[CONF_DESCRIPTION],
            connections={
                (CONNECTION_NETWORK_MAC, item[CONF_MAC]),
            },
        )

    async def async_update(self) -> None:
        """Synchronize state from the vacuum.

        This method is called periodically by Home Assistant to update the entity state.
        It retrieves the current state from the vacuum via the Tuya API and updates
        the entity attributes accordingly.

        If the vacuum is not supported or the IP address is not set, the method returns
        early. If the update fails, it increments a failure counter and sets an error
        code after a certain number of retries.
        """
        # Skip update if the model is not supported
        if self._attr_error_code == "UNSUPPORTED_MODEL":
            _LOGGER.debug("Skipping update for unsupported model: %s", self._attr_model_code)
            return

        if self._supports_room_discovery() and not self._attr_room_names:
            await self._async_fetch_rooms_from_cloud_once()

        # Skip update if the IP address is not set
        if not self.ip_address:
            _LOGGER.warning("Cannot update vacuum %s: IP address not set", self._attr_name)
            self._attr_error_code = "IP_ADDRESS"
            return

        # Skip update if vacuum object is not initialized
        if self.vacuum is None:
            _LOGGER.warning("Cannot update %s: vacuum not initialized", self._attr_name)
            self._attr_error_code = "INITIALIZATION_FAILED"
            return

        # Try to update the vacuum state
        try:
            await self.vacuum.async_get()
            if self.vacuum.model_code == "T2080A":
                status = await self.hass.async_add_executor_job(
                    self._fetch_s1_status_from_cloud_sync
                )
                # Local 3.3 telemetry omits work status. Clear stale status
                # after a failed cloud read rather than retaining docked.
                self.vacuum._dps["153"] = status
            self.update_failures = 0
            self.update_entity_values()
            _LOGGER.debug("Successfully updated vacuum %s", self._attr_name)
        except TuyaException as e:
            self.update_failures += 1
            _LOGGER.warning(
                "Failed to update vacuum %s. Failure count: %d/%d. Error: %s",
                self._attr_name,
                self.update_failures,
                UPDATE_RETRIES,
                str(e)
            )

            # Set error code after maximum retries
            if self.update_failures >= UPDATE_RETRIES:
                self._attr_error_code = "CONNECTION_FAILED"
                _LOGGER.error(
                    "Maximum update retries reached for vacuum %s. Marking as unavailable",
                    self._attr_name
                )

    async def pushed_update_handler(self) -> None:
        """Handle updates pushed from the vacuum.

        This method is called when the vacuum sends an update via the Tuya API.
        It updates the entity values and writes the state to Home Assistant.
        """
        self.update_entity_values()
        self.async_write_ha_state()

    def update_entity_values(self) -> None:
        """Update entity values from the vacuum's data points.

        This method updates all the entity attributes based on the current
        state of the vacuum's data points (DPS). It handles different vacuum models
        and ensures that all values are properly typed and formatted.

        The method is called both during periodic updates and when pushed updates
        are received from the vacuum.
        """
        # Skip if vacuum is not initialized
        if self.vacuum is None:
            _LOGGER.warning("Cannot update entity values: vacuum not initialized")
            return

        # Get the current data points from the vacuum
        self.tuyastatus = self.vacuum._dps

        if self.tuyastatus is None or not self.tuyastatus:
            if not self._has_seen_data_points:
                _LOGGER.debug("Vacuum %s has no data points available yet", self.name)
                return
            current_time = time.time()
            # Only log warning when state changes or after 5 minutes
            if not self._no_data_warning_logged or (current_time - self._last_no_data_warning_time) >= 300:
                _LOGGER.warning("Vacuum %s has no data points available", self.name)
                self._last_no_data_warning_time = current_time
                self._no_data_warning_logged = True
            return

        self._has_seen_data_points = True

        # Reset warning state when data is available
        if self._no_data_warning_logged:
            _LOGGER.info("Data points now available, resuming normal updates")
            self._no_data_warning_logged = False

        _LOGGER.debug("Updating entity values from data points: %s", self.tuyastatus)

        # Update common attributes for all models
        self._update_state_and_error()
        self._update_mode_and_fan_speed()
        self._update_clean_param_attributes()

        # Update model-specific attributes
        self._update_cleaning_stats()
        self._update_room_names_from_device_payload()

    def get_dps_code(self, code_name: str | TuyaCodes) -> str:
        """Get the DPS code for a specific function.

        First checks for model-specific DPS codes, then falls back to defaults.

        Args:
            code_name: The name of the code to retrieve, e.g., "BATTERY" or "BATTERY_LEVEL"
                       or a TuyaCodes enum member.

        Returns:
            The DPS code as a string
        """
        # If passed an enum member, get its name
        if isinstance(code_name, TuyaCodes):
            lookup_name = code_name.name
        else:
            # Map aliases to standard DPS names used in TuyaCodes and model dps_codes
            mapping = {
                "BATTERY": "BATTERY_LEVEL",
                "ERROR": "ERROR_CODE",
            }
            lookup_name = mapping.get(code_name, code_name)

        # ⚡ Bolt optimization: The DPS code string for a given lookup_name is static
        # for a specific model. By caching the extracted DPS string, we avoid rebuilding the
        # dictionary and performing the lookup on every data update and command dispatch.
        if lookup_name in self._dps_codes_memo:
            return self._dps_codes_memo[lookup_name]

        result = ""
        if self.vacuum is not None:
            try:
                model_dps_codes = self.vacuum.getDpsCodes()
                if isinstance(model_dps_codes, dict) and lookup_name in model_dps_codes:
                    result = str(model_dps_codes[lookup_name])
            except Exception as ex:
                _LOGGER.debug("Error getting model-specific DPS code for %s: %s", lookup_name, ex)

        if not result:
            # Fallback to defaults in TuyaCodes
            try:
                enum_value = getattr(TuyaCodes, lookup_name, None)
                if enum_value:
                    result = str(enum_value.value)
            except Exception:
                pass

        self._dps_codes_memo[lookup_name] = result
        return result

    def _get_consumables_codes(self) -> list[str]:
        """Get the consumables DPS codes.

        First checks for model-specific codes, then falls back to defaults.

        Returns:
            A list of DPS codes for consumables
        """
        # ⚡ Bolt optimization: Use cached consumables codes to avoid rebuilding the list
        # and splitting strings on every update cycle.
        if self._consumables_codes_cache is not None:
            return self._consumables_codes_cache

        if self.vacuum is None:
            return TUYA_CONSUMABLES_CODES

        # Get model-specific DPS codes
        model_dps_codes = self.vacuum.getDpsCodes()

        # Return model-specific code if available, otherwise use default
        if "CONSUMABLES" in model_dps_codes:
            # Model-specific consumables can be a list or comma-separated string
            consumables = model_dps_codes["CONSUMABLES"]
            if isinstance(consumables, str):
                self._consumables_codes_cache = [code.strip() for code in consumables.split(",")]
            else:
                self._consumables_codes_cache = list(consumables)
            return self._consumables_codes_cache

        # Fall back to default codes
        self._consumables_codes_cache = TUYA_CONSUMABLES_CODES
        return TUYA_CONSUMABLES_CODES

    def _update_state_and_error(self) -> None:
        """Update the state and error code attributes."""
        if self.tuyastatus is None:
            return

        # Get state and error code from data points using model-specific DPS codes
        tuya_state = self.tuyastatus.get(self.get_dps_code("STATUS"))
        error_code = self.tuyastatus.get(self.get_dps_code("ERROR_CODE"))

        # Update state attribute
        if tuya_state is not None and self.vacuum is not None:
            self._attr_tuya_state = self.vacuum.getRoboVacHumanReadableValue(RobovacCommand.STATUS, tuya_state)
            _LOGGER.debug(
                "in _update_state_and_error, tuya_state: %s, self._attr_tuya_state: %s.",
                tuya_state,
                self._attr_tuya_state
            )
        else:
            self._attr_tuya_state = self._fallback_state_from_partial_dps()

        # Update error code attribute
        if error_code is not None and self.vacuum is not None:
            self._attr_error_code = self.vacuum.getRoboVacHumanReadableValue(RobovacCommand.ERROR, error_code)
            _LOGGER.debug(
                "in _update_state_and_error, error_code: %s, self._attr_error_code: %s.",
                error_code,
                self._attr_error_code
            )
        else:
            self._attr_error_code = 0

    def _update_clean_param_attributes(self) -> None:
        """Decode DPS 154 (clean params) for vacuum card / automations."""
        if self.tuyastatus is None or self.vacuum is None:
            return
        if RobovacCommand.CLEAN_PARAM not in self.vacuum.getSupportedCommands():
            self._attr_clean_type = None
            self._attr_clean_type_label = None
            self._attr_mop_level = None
            self._attr_edge_hugging_mopping = None
            self._attr_clean_carpet = None
            return

        raw = self.tuyastatus.get(self.get_dps_code("CLEAN_PARAM"))
        if raw is None or raw == "":
            return

        try:
            raw_str = raw if isinstance(raw, str) else str(raw)
            # ⚡ Bolt optimization: Avoid redundant decodes by memoizing the payload
            if raw_str == self._last_clean_param_data:
                return
            self._last_clean_param_data = raw_str

            decoded = decode_clean_param_response(raw_str)
            params = merge_clean_param_layers(decoded)
            clean_type = params.get("clean_type")
            if clean_type is None:
                return
            self._attr_clean_type = str(clean_type)
            self._attr_clean_type_label = _clean_type_label(str(clean_type))
            if "mop_level" in params:
                self._attr_mop_level = str(params["mop_level"])
            if "edge_hugging_mopping" in params:
                self._attr_edge_hugging_mopping = bool(params["edge_hugging_mopping"])
            if "clean_carpet" in params:
                self._attr_clean_carpet = str(params["clean_carpet"])
        except Exception as ex:
            _LOGGER.debug("Clean param decode failed for %s: %s", self.name, ex)

    def _fallback_state_from_partial_dps(self) -> VacuumActivity | int:
        """Infer a usable state from partial model DPS returned after startup."""
        if self.tuyastatus is None:
            return 0

        known_state_codes = {
            self.get_dps_code("STATUS"),
            self.get_dps_code("MODE"),
            self.get_dps_code("RETURN_HOME"),
        }
        battery_code = self.get_dps_code("BATTERY")
        # ⚡ Bolt optimization: Avoid creating full sets in hot paths.
        # Replace O(N) set comprehension with an early-exit count loop to
        # minimize allocations on every property access.
        informative_count = 0
        for code, value in self.tuyastatus.items():
            if value is not None and code and code != battery_code:
                informative_count += 1
                if informative_count >= 2:
                    break

        # Some vacuums return partial availability/config DPS after restart
        # without an explicit status DPS. Treat that as idle so HA leaves
        # unknown, but do not infer state from single-field updates.
        # ⚡ Bolt optimization: Replace expensive intersection (creates new set) with isdisjoint
        if informative_count >= 2 and known_state_codes.isdisjoint(self.tuyastatus):
            return VacuumActivity.IDLE

        return 0

    def _clean_level_dps(self) -> str | None:
        """DPS holding the suction (cleanLevel) clean parameter, if the model has one."""
        if self.vacuum is None:
            return None
        dps = getattr(self.vacuum.model_details, "clean_level_dps", None)
        return str(dps) if dps is not None else None

    def _update_mode_and_fan_speed(self) -> None:
        """Update the mode and fan speed attributes."""
        if self.tuyastatus is None:
            return

        # Get mode and fan speed from data points using model-specific DPS codes
        mode = self.tuyastatus.get(self.get_dps_code("MODE"))
        fan_speed = self.tuyastatus.get(self.get_dps_code("FAN_SPEED"))

        # Models whose motor follows cleanLevel report the real suction there.
        # The clean-parameter DPS is only pushed on change or at clean start,
        # so fall back to the FAN_SPEED DPS until the first report arrives.
        clean_level_dps = self._clean_level_dps()
        if clean_level_dps is not None:
            clean_level = parse_clean_level(self.tuyastatus.get(clean_level_dps))
            if clean_level is not None:
                fan_speed = clean_level

        # Update mode attribute
        if mode is not None and self.vacuum is not None:
            self._attr_mode = self.vacuum.getRoboVacHumanReadableValue(RobovacCommand.MODE, mode)
            _LOGGER.debug(
                "in _update_mode_and_fan_speed, mode: %s, self._attr_mode: %s.",
                mode,
                self._attr_mode
            )
        else:
            self._attr_mode = ""

        # Update fan speed attribute
        self._attr_fan_speed = fan_speed if fan_speed is not None else ""

        # Format fan speed for display
        if isinstance(self.fan_speed, str):
            if self.fan_speed == "No_suction":
                self._attr_fan_speed = "No Suction"
            elif self.fan_speed == "Boost_IQ":
                self._attr_fan_speed = "Boost IQ"
            elif self.fan_speed == "Quiet":
                self._attr_fan_speed = (
                    "Pure" if "Pure" in self._attr_fan_speed_list else "Quiet"
                )

    def _update_cleaning_stats(self) -> None:
        """Update cleaning statistics and settings attributes.

        Note: auto_return, do_not_disturb, and boost_iq are device settings that
        exist independently of cleaning_time. They are updated unconditionally
        whenever tuyastatus is available.
        """
        if self.tuyastatus is None:
            return

        # Update cleaning area using model-specific DPS code
        cleaning_area = self.tuyastatus.get(self.get_dps_code("CLEANING_AREA"))
        if cleaning_area is not None:
            self._attr_cleaning_area = str(cleaning_area)

        # Update cleaning time using model-specific DPS code
        cleaning_time = self.tuyastatus.get(self.get_dps_code("CLEANING_TIME"))
        if cleaning_time is not None:
            self._attr_cleaning_time = str(cleaning_time)

        # Update device settings — these are independent of cleaning_time and
        # must not be nested inside the cleaning_time block or they will only
        # update when cleaning_time is present in the payload.
        auto_return = self.tuyastatus.get(self.get_dps_code("AUTO_RETURN"))
        self._attr_auto_return = str(auto_return) if auto_return is not None else None

        do_not_disturb = self.tuyastatus.get(self.get_dps_code("DO_NOT_DISTURB"))
        self._attr_do_not_disturb = str(do_not_disturb) if do_not_disturb is not None else None

        boost_iq = self.tuyastatus.get(self.get_dps_code("BOOST_IQ"))
        self._attr_boost_iq = str(boost_iq) if boost_iq is not None else None

        # Handle consumables
        if (
            isinstance(self.robovac_supported, int)
            and self.robovac_supported & RoboVacEntityFeature.CONSUMABLES
            and self.tuyastatus is not None
        ):
            # Use model-specific consumables codes
            for CONSUMABLE_CODE in self._get_consumables_codes():
                if (
                    CONSUMABLE_CODE in self.tuyastatus
                    and self.tuyastatus.get(CONSUMABLE_CODE) is not None
                ):
                    consumable_data = self.tuyastatus.get(CONSUMABLE_CODE)
                    if isinstance(consumable_data, str):
                        # ⚡ Bolt optimization: Avoid expensive base64 decode and json.loads on
                        # every state update by memoizing the parsed result based on the raw base64 string.
                        if self._last_consumable_data != consumable_data:
                            self._last_consumable_data = consumable_data
                            try:
                                consumables = json.loads(
                                    base64.b64decode(consumable_data).decode("ascii")
                                )
                                if (
                                    isinstance(consumables, dict)
                                    and isinstance(consumables.get("consumable"), dict)
                                    and "duration" in consumables["consumable"]
                                ):
                                    self._attr_consumables = consumables["consumable"]["duration"]
                            except Exception as e:
                                _LOGGER.warning("Failed to decode consumable data: %s", str(e))

    def _get_room_discovery_strategy(self) -> dict[str, str] | None:
        """Return the room discovery strategy for the current model."""
        if self._room_discovery_strategy_cache is not False:
            return cast(dict[str, str] | None, self._room_discovery_strategy_cache)

        if not self.model_code:
            self._room_discovery_strategy_cache = None
            return None

        for model_prefix, strategy in ROOM_DISCOVERY_STRATEGIES.items():
            if str(self.model_code).startswith(model_prefix):
                self._room_discovery_strategy_cache = strategy
                return strategy

        self._room_discovery_strategy_cache = None
        return None

    def _supports_room_discovery(self) -> bool:
        """Return whether this model has configured room discovery."""
        return self._get_room_discovery_strategy() is not None

    def _supports_t2320_rooms(self) -> bool:
        return self._supports_room_discovery() and bool(
            self.model_code and str(self.model_code).startswith("T2320")
        )

    @staticmethod
    def _decode_t2320_room_meta(raw: Any) -> dict[str, Any]:
        """Decode T2320 room metadata with the shared protobuf decoder."""
        return decode_t2320_room_meta(str(raw)) if raw else {"map_id": None, "rooms": []}

    def _room_meta_raw_from_dps(
        self, dps: dict[str, Any], strategy: dict[str, str]
    ) -> Any:
        """Return raw room metadata from a DPS map using a discovery strategy."""
        dps_key_name = strategy.get("local_dps_key", "ROOM_META")
        dps_code = self.get_dps_code(dps_key_name)
        raw = dps.get(dps_code)
        fallback = strategy.get("local_dps_fallback")
        if raw is None and fallback and fallback != dps_code:
            raw = dps.get(fallback)
        return raw

    def _decode_room_meta(self, raw: Any, strategy: dict[str, str]) -> dict[str, Any]:
        """Decode room metadata using a configured decoder method."""
        decoder_name = strategy.get("local_decoder")
        decoder = getattr(self, decoder_name, None) if decoder_name else None
        if not callable(decoder):
            return {"map_id": None, "rooms": []}
        decoded = decoder(raw)
        return decoded if isinstance(decoded, dict) else {"map_id": None, "rooms": []}

    def _discover_room_meta_from_local_dps(self) -> dict[str, Any] | None:
        """Discover room metadata from local DPS values. Returns None if unchanged."""
        strategy = self._get_room_discovery_strategy()
        if not strategy or self.tuyastatus is None:
            return {"map_id": None, "rooms": []}
        raw = self._room_meta_raw_from_dps(self.tuyastatus, strategy)

        # ⚡ Bolt optimization: Avoid expensive protobuf/base64 parsing on every
        # state update if the raw metadata hasn't changed.
        if raw == self._last_room_meta_raw:
            return None
        self._last_room_meta_raw = raw

        return self._decode_room_meta(raw, strategy)

    def _merge_room_meta(self, meta: dict[str, Any], source: str) -> bool:
        """Merge decoded T2320 room metadata into exported attributes."""
        changed = False
        map_id = meta.get("map_id")
        if isinstance(map_id, int) and map_id != self._attr_room_map_id:
            self._attr_room_map_id = map_id
            changed = True

        rooms = meta.get("rooms")
        if not isinstance(rooms, list):
            rooms = []
        for room in rooms:
            if not isinstance(room, dict):
                continue
            room_id = room.get("id")
            if room_id is None:
                continue
            label = str(room.get("label") or room_id)
            key = str(room_id)
            entry = {"id": room_id, "key": key, "label": label, "source": source}
            if self._room_name_registry.get(key) != entry:
                self._room_name_registry[key] = entry
                changed = True

        if changed:
            self._attr_room_names = {
                key: self._room_name_registry[key]
                for key in sorted(self._room_name_registry, key=lambda item: int(item) if item.isdigit() else item)
            }
        return changed

    def _update_room_names_from_device_payload(self) -> None:
        """Update room names from local DPS metadata when it is present."""
        if not self._supports_room_discovery() or self.tuyastatus is None:
            return
        try:
            meta = self._discover_room_meta_from_local_dps()
            if meta is not None:
                self._merge_room_meta(meta, "device")
        except Exception as ex:
            _LOGGER.debug("Room metadata decode failed for %s: %s", self.name, ex)

    def _build_tuya_session_sync(self) -> TuyaAPISession | None:
        """Authenticate to Tuya cloud using stored Eufy credentials."""
        if not self._eufy_username or not self._eufy_password:
            return None

        client_id = self._eufy_client_id
        region = self._eufy_region or "EU"
        country_code = self._eufy_country_code or "44"
        time_zone = self._eufy_time_zone or "Europe/London"

        if not client_id:
            eufy_session = EufyLogon(self._eufy_username, self._eufy_password)
            response = eufy_session.get_user_info()
            if response is None or response.status_code != 200:
                return None
            user_response = response.json()
            if user_response.get("res_code") != 1:
                return None
            user_info = user_response.get("user_info", {})
            client_id = user_info.get("id")
            region = self._eufy_region or region
            country_code = user_info.get("phone_code") or country_code
            time_zone = user_info.get("timezone") or time_zone
            request_host = user_info.get("request_host")
            access_token = user_response.get("access_token")
            if request_host and client_id and access_token:
                settings_response = eufy_session.get_user_settings(
                    request_host, client_id, access_token
                )
                if settings_response is not None and settings_response.status_code == 200:
                    settings = settings_response.json()
                    region = (
                        settings.get("setting", {})
                        .get("home_setting", {})
                        .get("tuya_home", {})
                        .get("tuya_region_code", region)
                    )

        if not client_id:
            return None
        return TuyaAPISession(
            username=f"eh-{client_id}",
            region=region,
            timezone=time_zone,
            phone_code=country_code,
        )

    def _fetch_s1_status_from_cloud_sync(self) -> str | None:
        """Read S1 Pro work status omitted from local protocol 3.3 telemetry."""
        try:
            if self._s1_status_session is None:
                self._s1_status_session = self._build_tuya_session_sync()
            if self._s1_status_session is None:
                return None
            device = self._s1_status_session.get_device(str(self.unique_id))
            if not device.get("isOnline", False):
                return None
            status = device.get("dps", {}).get("153")
            return status if isinstance(status, str) and status else None
        except Exception:
            self._s1_status_session = None
            _LOGGER.warning("S1 Pro cloud status unavailable for %s", self.name)
            return None

    def _fetch_t2320_dps_from_cloud_sync(self) -> dict[str, Any]:
        session = self._build_tuya_session_sync()
        if session is None:
            return {}
        try:
            return session._request(
                action="tuya.m.device.dp.get",
                version="1.0",
                data={"devId": str(self.unique_id)},
            )
        except Exception as ex:
            _LOGGER.debug("T2320 cloud DPS fetch failed for %s: %s", self.name, ex)
            return {}

    @staticmethod
    def _cloud_dps_map(response: dict[str, Any]) -> dict[str, Any]:
        """Return a Tuya DPS map from either flat or {'dps': {...}} responses."""
        nested = response.get("dps")
        return nested if isinstance(nested, dict) else response

    def _fetch_t2320_rooms_from_cloud_sync(self) -> dict[str, Any]:
        return self._fetch_room_meta_from_cloud_sync()

    def _fetch_room_meta_from_cloud_sync(self) -> dict[str, Any]:
        """Fetch room metadata from cloud DPS values using a strategy."""
        strategy = self._get_room_discovery_strategy()
        if not strategy:
            return {"map_id": None, "rooms": []}
        fetcher_name = strategy.get("cloud_dps_fetcher")
        fetcher = getattr(self, fetcher_name, None) if fetcher_name else None
        if not callable(fetcher):
            return {"map_id": None, "rooms": []}
        dps = self._cloud_dps_map(fetcher())
        raw = self._room_meta_raw_from_dps(dps, strategy)
        return self._decode_room_meta(raw, strategy)

    async def _async_fetch_rooms_from_cloud_once(self) -> None:
        """Bootstrap room metadata from cloud one time."""
        if not self._supports_room_discovery():
            return
        if self._cloud_room_lookup_attempted or self.hass is None:
            return
        self._cloud_room_lookup_attempted = True
        meta = await self.hass.async_add_executor_job(
            self._fetch_room_meta_from_cloud_sync
        )
        if self._merge_room_meta(meta, "cloud"):
            self.async_write_ha_state()

    async def _async_fetch_t2320_rooms_from_cloud_once(self) -> None:
        await self._async_fetch_rooms_from_cloud_once()

    def _t2320_room_id_for_label(self, room_label: str) -> int | None:
        label = room_label.casefold()
        for entry in self._room_name_registry.values():
            if str(entry.get("label", "")).casefold() == label:
                room_id = entry.get("id")
                room_id_str = str(room_id)
                return int(room_id_str) if room_id_str.isdigit() else None
        return None

    async def async_get_segments(self) -> list[Segment]:
        """Return cleanable segments for Home Assistant clean-area mapping."""
        if self._room_segment_map.segments:
            return [
                Segment(id=str(segment.id), name=segment.name)
                for segment in self._room_segment_map.segments
            ]

        if not self._attr_room_names:
            await self._async_fetch_rooms_from_cloud_once()
        if not self._attr_room_names:
            return []
        return [
            Segment(id=str(entry["id"]), name=str(entry["label"]))
            for entry in self._attr_room_names.values()
        ]

    async def async_clean_segments(self, segment_ids: list[str], **kwargs: Any) -> None:
        """Clean Home Assistant native clean-area segments."""
        clean_count = kwargs.get("count", kwargs.get("repeats", 1))

        if self._room_segment_map.segments:
            known_room_ids = {segment.id for segment in self._room_segment_map.segments}
            room_ids: list[int] = []
            for segment_id in segment_ids:
                try:
                    room_id = int(segment_id)
                except (TypeError, ValueError):
                    _LOGGER.warning(
                        "Ignoring invalid segment id for %s: %s",
                        self.name,
                        segment_id,
                    )
                    continue
                if room_id not in known_room_ids:
                    _LOGGER.warning(
                        "Ignoring unknown segment id for %s: %s",
                        self.name,
                        segment_id,
                    )
                    continue
                room_ids.append(room_id)

            if not room_ids:
                _LOGGER.warning(
                    "No valid segment ids supplied for %s: %s",
                    self.name,
                    segment_ids,
                )
                return

            await self.async_send_command(
                "roomClean",
                {
                    "room_ids": room_ids,
                    "map_id": self._room_segment_map.map_id,
                    "count": _parse_clean_count(clean_count),
                },
            )
            return

        await self.async_send_command(
            "roomClean",
            {"roomIds": segment_ids, "count": clean_count},
        )

    async def async_locate(self, **kwargs: Any) -> None:
        """Locate the vacuum cleaner.

        Args:
            **kwargs: Additional arguments passed from Home Assistant.
        """
        _LOGGER.debug("Locate Pressed")
        if self.vacuum is None:
            _LOGGER.error("Cannot locate vacuum: vacuum not initialized")
            return

        locate_code = self.get_dps_code("LOCATE")
        locate_on = not (
            self.tuyastatus is not None and self.tuyastatus.get(locate_code)
        )
        # Only models with a verified on/off locate DPS opt in. Others may share
        # it with another command (T2351 also uses DPS 153 to return to dock).
        auto_off_seconds = getattr(
            self.vacuum.model_details, "locate_auto_off_seconds", None
        )
        if auto_off_seconds is None:
            await self.vacuum.async_set({locate_code: locate_on})
            return

        self._cancel_locate_auto_off()
        await self._async_set_locate(locate_code, locate_on)
        if locate_on and self.hass is not None:
            self._locate_off_unsub = async_call_later(
                self.hass, auto_off_seconds, self._async_locate_auto_off
            )

    async def _async_set_locate(self, locate_code: str, on: bool) -> None:
        """Send the locate state and record it, as the robot may not echo it."""
        if self.vacuum is None:
            return
        await self.vacuum.async_set({locate_code: on})
        # Without this, a second press before the robot reports the DPS would
        # send "on" again instead of toggling off.
        self.vacuum._dps[locate_code] = on

    async def _async_locate_auto_off(self, _now: Any) -> None:
        """Switch locate off once the model's auto-off time has passed."""
        self._locate_off_unsub = None
        if self.vacuum is None:
            return
        _LOGGER.debug("Locate auto-off")
        await self._async_set_locate(self.get_dps_code("LOCATE"), False)

    def _cancel_locate_auto_off(self) -> None:
        """Cancel a pending locate auto-off, if any."""
        if self._locate_off_unsub is not None:
            self._locate_off_unsub()
            self._locate_off_unsub = None

    async def async_return_to_base(self, **kwargs: Any) -> None:
        """Set the vacuum cleaner to return to the dock.

        Args:
            **kwargs: Additional arguments passed from Home Assistant.
        """
        _LOGGER.debug("Return home Pressed")
        if self.vacuum is None:
            _LOGGER.error("Cannot return to base: vacuum not initialized")
            return

        return_home_code = self.get_dps_code("RETURN_HOME")
        payload: dict[str, Any] = {
            return_home_code: self.vacuum.getRoboVacCommandValue(RobovacCommand.RETURN_HOME, "return")
        }

        mode_code = self.get_dps_code("MODE")
        mode_return_value = self.vacuum.getRoboVacCommandValue(RobovacCommand.MODE, "return")
        if mode_return_value != "return" and mode_code not in payload:
            payload[mode_code] = mode_return_value

        await self.vacuum.async_set(payload)

    async def async_start(self, **kwargs: Any) -> None:
        """Start the vacuum cleaner in auto mode.

        Args:
            **kwargs: Additional arguments passed from Home Assistant.
        """
        if self.vacuum is None:
            _LOGGER.error("Cannot start vacuum: vacuum not initialized")
            return

        supported_commands = self.vacuum.getSupportedCommands()

        payload: dict[str, Any] = {}
        if RobovacCommand.MODE in supported_commands:
            self._attr_mode = "auto"
            mode_code = self.get_dps_code("MODE")
            payload[mode_code] = self.vacuum.getRoboVacCommandValue(
                RobovacCommand.MODE, "auto"
            )

        if RobovacCommand.START_PAUSE in supported_commands:
            start_pause_code = self.get_dps_code("START_PAUSE")
            start_value = self.vacuum.getRoboVacCommandValue(
                RobovacCommand.START_PAUSE, "start"
            )
            if start_value != "start" and start_pause_code not in payload:
                payload[start_pause_code] = start_value

        if not payload:
            _LOGGER.error("%s does not declare a start command", self.model_code)
            return

        await self.vacuum.async_set(payload)

    async def async_pause(self, **kwargs: Any) -> None:
        """Pause the vacuum cleaner.

        Args:
            **kwargs: Additional arguments passed from Home Assistant.
        """
        if self.vacuum is None:
            _LOGGER.error("Cannot pause vacuum: vacuum not initialized")
            return

        payload: dict[str, Any] = {
            self.get_dps_code("START_PAUSE"): self.vacuum.getRoboVacCommandValue(RobovacCommand.START_PAUSE, "pause")
        }

        mode_pause_value = self.vacuum.getRoboVacCommandValue(RobovacCommand.MODE, "pause")
        if mode_pause_value != "pause":
            payload[self.get_dps_code("MODE")] = mode_pause_value

        await self.vacuum.async_set(payload)

    async def async_stop(self, **kwargs: Any) -> None:
        """Stop the vacuum cleaner.

        Args:
            **kwargs: Additional arguments passed from Home Assistant.
        """
        await self.async_pause(**kwargs)

    async def async_clean_spot(self, **kwargs: Any) -> None:
        """Perform a spot clean.

        Args:
            **kwargs: Additional arguments passed from Home Assistant.
        """
        _LOGGER.debug("Spot Clean Pressed")
        if self.vacuum is None:
            _LOGGER.error("Cannot clean spot: vacuum not initialized")
            return

        await self.vacuum.async_set({
            self.get_dps_code("MODE"): self.vacuum.getRoboVacCommandValue(RobovacCommand.MODE, "spot")
        })

    async def async_set_fan_speed(self, fan_speed: str, **kwargs: Any) -> None:
        """Set fan speed.

        Args:
            fan_speed: The fan speed to set.
            **kwargs: Additional arguments passed from Home Assistant.
        """
        _LOGGER.debug("Fan Speed Selected: %s", fan_speed)
        if self.vacuum is None:
            _LOGGER.error("Cannot set fan speed: vacuum not initialized")
            return

        normalized_fan_speed = fan_speed.lower().replace(" ", "_")

        _LOGGER.debug("Normalized Fan Speed: %s", normalized_fan_speed)

        value = self.vacuum.getRoboVacCommandValue(
            RobovacCommand.FAN_SPEED, normalized_fan_speed
        )
        clean_level_dps = self._clean_level_dps()
        if clean_level_dps is not None:
            # The motor follows cleanLevel in the clean-parameter DPS, not the
            # FAN_SPEED DPS, so write it the same way the Eufy app does.
            payload = build_clean_level_payload(str(value))
            await self.vacuum.async_set({clean_level_dps: payload})
            # The device doesn't always echo DPS 112 after a write (seen on a
            # T2193 while its cloud link was down, although the new level was
            # applied), so record what was sent until the next report replaces it.
            self.vacuum._dps[clean_level_dps] = payload
        else:
            await self.vacuum.async_set({self.get_dps_code("FAN_SPEED"): value})
        self.update_entity_values()
        if self.hass:
            self.async_write_ha_state()

    @property
    def clean_type(self) -> str | None:
        """Decoded global clean type from DPS 154 (snake_case), if available."""
        return self._attr_clean_type

    @property
    def mop_level(self) -> str | None:
        """Decoded mop water level from DPS 154, if available."""
        return self._attr_mop_level

    @property
    def edge_hugging_mopping(self) -> bool | None:
        """Edge-hugging mop mode from DPS 154, if present in the last decode."""
        return self._attr_edge_hugging_mopping

    async def async_set_clean_param(
        self,
        *,
        clean_type: str | None = None,
        mop_level: str | None = None,
        edge_hugging_mopping: bool | None = None,
    ) -> None:
        """Write DPS 154 by patching the current protobuf payload."""
        if self.vacuum is None:
            raise HomeAssistantError("Vacuum not initialized")
        if RobovacCommand.CLEAN_PARAM not in self.vacuum.getSupportedCommands():
            raise HomeAssistantError("Clean parameters are not supported on this model")
        dps = self.get_dps_code("CLEAN_PARAM")
        raw = self.tuyastatus.get(dps) if self.tuyastatus else None
        if raw is None or raw == "":
            raw = getattr(self.vacuum.model_details, "default_clean_param_dps154", None)
        if raw is None or raw == "":
            raise HomeAssistantError("Clean parameter DPS is empty; wait for the next poll")
        raw_str = raw if isinstance(raw, str) else str(raw)
        try:
            new_b64 = patch_clean_param_dps154(
                raw_str,
                clean_type=clean_type,
                mop_level=mop_level,
                edge_hugging_mopping=edge_hugging_mopping,
            )
        except ValueError as err:
            raise HomeAssistantError(str(err)) from err
        await self.vacuum.async_set({dps: new_b64})
        if self.tuyastatus is None:
            self.tuyastatus = {}
        self.tuyastatus[dps] = new_b64
        if hasattr(self.vacuum, "_dps"):
            self.vacuum._dps[dps] = new_b64
        self.update_entity_values()
        if self.hass:
            self.async_write_ha_state()

    async def async_set_mop_level(self, mop_level: str) -> None:
        """Set mop water level (low / middle / high) via DPS 154."""
        await self.async_set_clean_param(mop_level=mop_level)

    async def _async_reset_consumable(self, params: dict[str, Any] | list | None) -> None:
        """Reset one part's wear counter on the robot (send_command resetConsumable)."""
        if self.vacuum is None:
            return
        dps = getattr(self.vacuum.model_details, "consumable_reset_dps", None)
        if dps is None:
            raise HomeAssistantError(
                f"Resetting consumables is not supported for model {self.model_code}"
            )
        part = None
        if isinstance(params, dict):
            part = params.get("part")
        elif isinstance(params, list) and params:
            part = params[0]
        if not part:
            raise HomeAssistantError(
                "resetConsumable needs params: {part: filter|rolling_brush|side_brush|sensors}"
            )
        try:
            payload = build_consumable_reset_payload(str(part))
        except ValueError as err:
            raise HomeAssistantError(str(err)) from err
        _LOGGER.debug("Resetting consumable %s", part)
        await self.vacuum.async_set({str(dps): payload})

    async def async_send_command(
        self,
        command: str,
        params: dict[str, Any] | list | None = None,
        **kwargs: Any
    ) -> None:
        """Send a command to a vacuum cleaner.

        Args:
            command: The command to send.
            params: Optional parameters for the command.
            **kwargs: Additional arguments passed from Home Assistant.
        """
        _LOGGER.debug("Send Command %s Pressed", command)
        if self.vacuum is None:
            _LOGGER.error("Cannot send command: vacuum not initialized")
            return

        if params is None and "params" in kwargs:
            params = kwargs["params"]

        # Mode commands
        mode_commands = {
            "edgeClean": "edge",
            "smallRoomClean": "small_room",
            "autoClean": "auto"
        }

        if command in mode_commands:
            if command == "smallRoomClean" and self._supports_t2320_rooms():
                raise HomeAssistantError(
                    "T2320 selected-room cleaning requires the roomClean command"
                )
            command_data = self._get_mode_command_data(mode_commands[command])
            if command_data:
                await self.vacuum.async_set(command_data)
        elif command == "resetConsumable":
            await self._async_reset_consumable(params)
        elif command == "autoReturn":
            # Toggle the auto return setting
            new_value = not self._is_value_true(self.auto_return)
            await self.vacuum.async_set({
                self.get_dps_code("AUTO_RETURN"): new_value
            })
        elif command == "doNotDisturb":
            # Toggle the do not disturb setting
            new_value = not self._is_value_true(self.do_not_disturb)
            await self.vacuum.async_set({
                self.get_dps_code("DO_NOT_DISTURB"): new_value
            })
        elif command == "boostIQ":
            if not self.robovac_supported or not (
                self.robovac_supported & RoboVacEntityFeature.BOOST_IQ
            ):
                raise HomeAssistantError(
                    f"{self.model_code} does not support BoostIQ setting"
                )
            # Toggle the boost IQ setting
            new_value = not self._is_value_true(self.boost_iq)
            await self.vacuum.async_set({
                self.get_dps_code("BOOST_IQ"): new_value
            })
        elif command in ("roomClean", "room_clean", "app_segment_clean") and params is not None:
            map_id: Any | None = None
            if isinstance(params, list):
                # HA may pass params as a list of single-key dicts.
                if all(isinstance(item, dict) for item in params):
                    merged: dict[str, Any] = {}
                    for item in params:
                        merged.update(item)
                    params = merged
                    room_ids = params.get("roomIds") or params.get("room_ids", [1])
                    count = params.get("count", 1)
                    map_id = (
                        params["mapId"] if "mapId" in params else params.get("map_id")
                    )
                else:
                    room_ids = params
                    count = 1
            elif isinstance(params, dict):
                room_ids = params.get("roomIds") or params.get("room_ids", [1])
                count = params.get("count", 1)
                map_id = params["mapId"] if "mapId" in params else params.get("map_id")
            else:
                _LOGGER.error("roomClean: unexpected params type %s", type(params).__name__)
                return
            if self._supports_t2320_rooms():
                if not self._attr_room_names:
                    await self._async_fetch_t2320_rooms_from_cloud_once()
                normalized_room_ids: list[int] = []
                for room_id in room_ids:
                    if isinstance(room_id, str) and not room_id.isdigit():
                        resolved = self._t2320_room_id_for_label(room_id)
                        if resolved is None:
                            raise HomeAssistantError(f"Unknown room {room_id!r}")
                        normalized_room_ids.append(resolved)
                    else:
                        normalized_room_ids.append(int(room_id))
                try:
                    clean_times = max(1, int(count))
                except (TypeError, ValueError):
                    clean_times = 1
                map_id = self._attr_room_map_id
                if map_id is None:
                    if self.hass is None:
                        raise HomeAssistantError("T2320 room map ID is unavailable")
                    self._merge_room_meta(
                        await self.hass.async_add_executor_job(
                            self._fetch_room_meta_from_cloud_sync
                        ),
                        "cloud",
                    )
                    map_id = self._attr_room_map_id
                if map_id is None:
                    raise HomeAssistantError("T2320 room map ID is unavailable")
                payload = build_t2320_room_clean_mode(
                    normalized_room_ids,
                    map_id=map_id,
                    clean_times=clean_times,
                )
                _LOGGER.info(
                    "T2320 roomClean: rooms=%s map_id=%s payload=%s",
                    normalized_room_ids,
                    map_id,
                    payload,
                )
                await self.vacuum.async_set({self.get_dps_code("MODE"): payload})
                return

            mode_dps = self.get_dps_code("MODE")
            auto_val = self.vacuum.getRoboVacCommandValue(RobovacCommand.MODE, "auto")

            # Protobuf models (e.g. T2278) encode room IDs directly in a
            # ModeCtrlRequest on the MODE DPS code. Legacy models use a
            # JSON payload on DPS 124 followed by a start command on DPS 2.
            if auto_val not in ("auto", "Auto") and mode_dps != TuyaCodes.ROOM_CLEAN:
                proto_cmd = self._build_protobuf_room_clean(room_ids, count)
                _LOGGER.debug("roomClean protobuf: room_ids=%s", room_ids)
                await self.vacuum.async_set({mode_dps: proto_cmd})
            else:
                clean_request = {"roomIds": room_ids, "cleanTimes": count}
                if map_id is not None:
                    clean_request["mapId"] = map_id
                method_call = {
                    "method": "selectRoomsClean",
                    "data": clean_request,
                    "timestamp": round(time.time() * 1000),
                }
                json_str = json.dumps(method_call, separators=(",", ":"))
                base64_str = base64.b64encode(json_str.encode("utf8")).decode("utf8")
                _LOGGER.debug("roomClean JSON: %s", json_str)
                await self.vacuum.async_set({TuyaCodes.ROOM_CLEAN: base64_str})
                # T2193 starts room cleaning on DPS 124; DPS 2 switches it to auto.
                # Other legacy models need a separate start after room selection.
                if self.model_code != "T2193":
                    await asyncio.sleep(1)
                    await self.vacuum.async_set({TuyaCodes.START_PAUSE: True})

    async def async_will_remove_from_hass(self) -> None:
        """Handle removal from Home Assistant."""
        locate_active = self._locate_off_unsub is not None
        self._cancel_locate_auto_off()
        if self.vacuum is None:
            _LOGGER.debug("Cannot disable vacuum: vacuum not initialized")
            return

        if locate_active:
            # The timer is gone, so switch locate off now or it keeps beeping.
            # Send it directly: async_disable drops queued messages.
            try:
                async with asyncio.timeout(LOCATE_UNLOAD_TIMEOUT):
                    await self.vacuum.async_set_immediately(
                        {self.get_dps_code("LOCATE"): False}
                    )
            except Exception as err:
                _LOGGER.warning("Could not switch locate off on unload: %r", err)

        await self.vacuum.async_disable()
