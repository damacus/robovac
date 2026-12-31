"""Select entities for RoboVac DPS-backed settings (clean type, mop level, fan speed)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ID, CONF_MODEL, CONF_NAME, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_call_later

from .const import CONF_VACS, DOMAIN
from .vacuums import ROBOVAC_MODELS, resolve_model_code
from .vacuums.base import RobovacCommand

if TYPE_CHECKING:
    from .vacuum import RoboVacEntity

_CLEAN_TYPE_LABELS_ALL = {
    "sweep_only": "Sweep only",
    "mop_only": "Mop only",
    "sweep_and_mop": "Vacuum and mop",
    "sweep_then_mop": "Vacuum then mop",
}
_DEFAULT_CLEAN_TYPE_KEYS = tuple(_CLEAN_TYPE_LABELS_ALL.keys())

_MOP_LEVEL_TO_OPTION = {"low": "Low", "middle": "Middle", "high": "High"}
_OPTION_TO_MOP_LEVEL = {v: k for k, v in _MOP_LEVEL_TO_OPTION.items()}
_CLEAN_WHOLE_HOUSE_OPTION = "Clean whole house"


class _RobovacSelectEntity(SelectEntity):
    """Base that bypasses SelectEntity cached_property for options/current_option.

    HA caches the first return value of options/current_option; our values are
    filled after the vacuum reports DPS, so we always read _attr_* directly.
    """

    @property
    def options(self) -> list[str]:
        return cast(list[str], self._attr_options)

    @property
    def current_option(self) -> str | None:
        return cast(str | None, self._attr_current_option)


def _vacuum_ready(vacuum_entity: RoboVacEntity | None) -> bool:
    """True when the vacuum object exists and can accept setting commands."""
    return bool(vacuum_entity and vacuum_entity.vacuum is not None)


def _match_fan_speed_option(current: str, options: list[str]) -> str | None:
    """Pick the fan_speed_list entry that matches the vacuum's displayed fan string."""
    cur = str(current).strip()
    if not cur:
        return None
    folded = cur.casefold()
    for opt in options:
        if opt == cur or str(opt).casefold() == folded:
            return opt
    return None


def _device_info(item: dict) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, item[CONF_ID])},
        name=item[CONF_NAME],
    )


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RoboVac select entities."""
    vacuums = config_entry.data[CONF_VACS]
    entities: list[SelectEntity] = []

    for key in vacuums:
        item = vacuums[key]
        model_code = resolve_model_code(item.get(CONF_MODEL) or "")
        model_class = ROBOVAC_MODELS.get(model_code)
        if model_class is None:
            continue
        commands = getattr(model_class, "commands", {})
        water_level = commands.get(RobovacCommand.WATER_LEVEL, {})
        if isinstance(water_level, dict) and water_level.get("values"):
            entities.append(
                RobovacWaterLevelSelect(
                    item, str(water_level["code"]), dict(water_level["values"])
                )
            )
        expose_config = getattr(model_class, "expose_config_entities", False)
        expose_clean_type = getattr(model_class, "expose_clean_type_select", False)
        expose_dps = getattr(model_class, "expose_dps_entities", False)
        expose_fan_speed = getattr(model_class, "expose_fan_speed_select", False)
        if (expose_config or expose_dps or expose_fan_speed) and RobovacCommand.FAN_SPEED in commands:
            entities.append(RobovacFanSpeedSelect(item))

        if not (expose_config or expose_clean_type):
            continue
        if RobovacCommand.CLEAN_PARAM in commands:
            dps = str(commands[RobovacCommand.CLEAN_PARAM]["code"])
            clean_keys: tuple[str, ...] = getattr(
                model_class, "clean_type_select_keys", _DEFAULT_CLEAN_TYPE_KEYS
            )
            labels = getattr(model_class, "clean_type_select_labels", {})
            entities.append(RobovacCleanTypeSelect(item, dps, clean_keys, labels))
            if expose_config:
                entities.append(RobovacMopLevelSelect(item, dps))
        if getattr(model_class, "expose_room_select", False):
            entities.append(RobovacRoomSelect(item))

    async_add_entities(entities)


class RobovacWaterLevelSelect(_RobovacSelectEntity):
    """Mop water level backed by one plain Tuya datapoint (e.g. T2276 DPS 105)."""

    _attr_has_entity_name = True
    _attr_should_poll = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:cup-water"

    def __init__(self, item: dict, dps_code: str, values: dict[str, str]) -> None:
        self.robovac_id = item[CONF_ID]
        self._dps_code = dps_code
        self._option_to_value = {
            key.replace("_", " ").title(): str(value) for key, value in values.items()
        }
        self._attr_unique_id = f"{item[CONF_ID]}_water_level_select"
        self._attr_name = "Water level"
        self._attr_device_info = _device_info(item)
        self._attr_options = list(self._option_to_value)
        self._attr_current_option: str | None = None

    def _vacuum(self) -> RoboVacEntity | None:
        try:
            return cast(
                "RoboVacEntity | None",
                self.hass.data[DOMAIN][CONF_VACS].get(self.robovac_id),
            )
        except KeyError:
            return None

    async def async_update(self) -> None:
        """Read the water level from the last device status."""
        vacuum_entity = self._vacuum()
        if not _vacuum_ready(vacuum_entity):
            self._attr_available = False
            self._attr_current_option = None
            return
        raw = (cast("RoboVacEntity", vacuum_entity).tuyastatus or {}).get(self._dps_code)
        if raw is None:
            self._attr_available = False
            self._attr_current_option = None
            return
        self._attr_available = True
        self._attr_current_option = next(
            (
                option
                for option, value in self._option_to_value.items()
                if value.casefold() == str(raw).strip().casefold()
            ),
            None,
        )

    async def async_select_option(self, option: str) -> None:
        """Write the chosen water level to the device."""
        vacuum_entity = self._vacuum()
        if not _vacuum_ready(vacuum_entity) or option not in self._option_to_value:
            return
        vacuum_entity = cast("RoboVacEntity", vacuum_entity)
        value = self._option_to_value[option]
        await cast(Any, vacuum_entity.vacuum).async_set({self._dps_code: value})
        if vacuum_entity.tuyastatus is not None:
            vacuum_entity.tuyastatus[self._dps_code] = value
        self._attr_current_option = option
        self._attr_available = True
        self.async_write_ha_state()
        async_call_later(self.hass, 2, self._delayed_refresh_after_write)

    async def _delayed_refresh_after_write(self, _: Any) -> None:
        await self.async_update()
        self.async_write_ha_state()


class RobovacCleanTypeSelect(_RobovacSelectEntity):
    """Select clean type (sweep / mop / both) via DPS 154 protobuf patch."""

    _attr_has_entity_name = True
    _attr_should_poll = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:broom"

    def __init__(
        self,
        item: dict,
        dps_code: str,
        clean_type_keys: tuple[str, ...],
        labels: dict[str, str] | None = None,
    ) -> None:
        self.robovac_id = item[CONF_ID]
        self._dps_code = dps_code
        self._snake_to_label = {
            k: (labels or {}).get(k, _CLEAN_TYPE_LABELS_ALL[k])
            for k in clean_type_keys
            if k in _CLEAN_TYPE_LABELS_ALL
        }
        self._label_to_snake = {v: k for k, v in self._snake_to_label.items()}
        self._attr_unique_id = f"{item[CONF_ID]}_clean_type_select"
        self._attr_name = "Clean type"
        self._attr_device_info = _device_info(item)
        self._attr_options = list(self._snake_to_label.values())

    async def async_update(self) -> None:
        try:
            vacuum_entity: RoboVacEntity | None = self.hass.data[DOMAIN][CONF_VACS].get(
                self.robovac_id
            )
        except KeyError:
            vacuum_entity = None
        if not _vacuum_ready(vacuum_entity):
            self._attr_available = False
            self._attr_current_option = None
            return
        vacuum_entity = cast("RoboVacEntity", vacuum_entity)
        self._attr_available = True
        ct = vacuum_entity.clean_type
        if ct is None:
            self._attr_current_option = None
            return
        key = str(ct).lower().replace(" ", "_").replace("-", "_")
        opt = self._snake_to_label.get(key)
        if opt is None and key == "sweep_then_mop" and "sweep_and_mop" in self._snake_to_label:
            opt = self._snake_to_label["sweep_and_mop"]
        self._attr_current_option = opt

    async def async_select_option(self, option: str) -> None:
        try:
            vacuum_entity: RoboVacEntity | None = self.hass.data[DOMAIN][CONF_VACS].get(
                self.robovac_id
            )
        except KeyError:
            vacuum_entity = None
        if not vacuum_entity:
            return
        snake = self._label_to_snake.get(option, option.lower().replace(" ", "_"))
        await vacuum_entity.async_set_clean_param(clean_type=snake)
        await self.async_update()
        self.async_write_ha_state()


class RobovacMopLevelSelect(_RobovacSelectEntity):
    """Select mop water level via DPS 154 protobuf patch."""

    _attr_has_entity_name = True
    _attr_should_poll = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:cup-water"

    def __init__(self, item: dict, dps_code: str) -> None:
        self.robovac_id = item[CONF_ID]
        self._dps_code = dps_code
        self._attr_unique_id = f"{item[CONF_ID]}_mop_level_select"
        self._attr_name = "Mop level"
        self._attr_device_info = _device_info(item)
        self._attr_options = list(_MOP_LEVEL_TO_OPTION.values())

    async def async_update(self) -> None:
        try:
            vacuum_entity: RoboVacEntity | None = self.hass.data[DOMAIN][CONF_VACS].get(
                self.robovac_id
            )
        except KeyError:
            vacuum_entity = None
        if not _vacuum_ready(vacuum_entity):
            self._attr_available = False
            self._attr_current_option = None
            return
        vacuum_entity = cast("RoboVacEntity", vacuum_entity)
        self._attr_available = True
        ml = vacuum_entity.mop_level
        if ml is None:
            self._attr_current_option = None
            return
        key = str(ml).lower().replace(" ", "_")
        opt = _MOP_LEVEL_TO_OPTION.get(key)
        self._attr_current_option = opt

    async def async_select_option(self, option: str) -> None:
        try:
            vacuum_entity: RoboVacEntity | None = self.hass.data[DOMAIN][CONF_VACS].get(
                self.robovac_id
            )
        except KeyError:
            vacuum_entity = None
        if not vacuum_entity:
            return
        snake = _OPTION_TO_MOP_LEVEL.get(option, option.lower())
        await vacuum_entity.async_set_mop_level(snake)
        await self.async_update()
        self.async_write_ha_state()


class RobovacFanSpeedSelect(_RobovacSelectEntity):
    """Fan / suction level (same DPS as the vacuum card, exposed under Configuration)."""

    _attr_has_entity_name = True
    _attr_should_poll = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:fan"

    def __init__(self, item: dict) -> None:
        self.robovac_id = item[CONF_ID]
        self._attr_unique_id = f"{item[CONF_ID]}_fan_speed_select"
        self._attr_name = "Fan speed"
        self._attr_device_info = _device_info(item)
        model_code = resolve_model_code(item.get(CONF_MODEL) or "")
        model_class = ROBOVAC_MODELS.get(model_code)
        values: dict[str, str] = {}
        if model_class is not None:
            command = getattr(model_class, "commands", {}).get(RobovacCommand.FAN_SPEED, {})
            values = command.get("values", {}) if isinstance(command, dict) else {}
        self._attr_options = [
            key.replace("_", " ").title()
            for key in values
        ]

    async def async_update(self) -> None:
        try:
            vacuum_entity: RoboVacEntity | None = self.hass.data[DOMAIN][CONF_VACS].get(
                self.robovac_id
            )
        except KeyError:
            vacuum_entity = None
        if not _vacuum_ready(vacuum_entity):
            self._attr_available = False
            self._attr_current_option = None
            return
        vacuum_entity = cast("RoboVacEntity", vacuum_entity)
        opts = list(vacuum_entity.fan_speed_list or self._attr_options)
        if not opts:
            self._attr_available = False
            self._attr_current_option = None
            return
        self._attr_options = opts
        self._attr_available = True
        cur = vacuum_entity.fan_speed
        if not cur:
            self._attr_current_option = None
            return
        self._attr_current_option = _match_fan_speed_option(str(cur), opts)

    async def async_select_option(self, option: str) -> None:
        try:
            vacuum_entity: RoboVacEntity | None = self.hass.data[DOMAIN][CONF_VACS].get(
                self.robovac_id
            )
        except KeyError:
            vacuum_entity = None
        if not vacuum_entity:
            return
        await vacuum_entity.async_set_fan_speed(option)
        await self.async_update()
        self.async_write_ha_state()


class RobovacRoomSelect(SelectEntity):
    """Select a known room target and start selected-room cleaning."""

    _attr_has_entity_name = True
    _attr_should_poll = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:floor-plan"

    def __init__(self, item: dict) -> None:
        self.robovac_id = item[CONF_ID]
        self._attr_unique_id = f"{item[CONF_ID]}_room_select"
        self._attr_name = "Room"
        self._attr_device_info = _device_info(item)
        self._attr_options = [_CLEAN_WHOLE_HOUSE_OPTION]
        self._attr_current_option: str | None = None
        self._room_lookup: dict[str, Any] = {}

    @property
    def options(self) -> list[str]:
        return self._attr_options

    @property
    def current_option(self) -> str | None:
        return self._attr_current_option

    async def async_update(self) -> None:
        vacuum_entity = self._vacuum()
        if not _vacuum_ready(vacuum_entity):
            self._attr_available = False
            return
        vacuum_entity = cast("RoboVacEntity", vacuum_entity)
        self._attr_available = True
        if hasattr(vacuum_entity, "async_get_segments"):
            segments = await vacuum_entity.async_get_segments()
        else:
            segments = []
        options = [_CLEAN_WHOLE_HOUSE_OPTION]
        lookup: dict[str, Any] = {}
        for segment in segments:
            if isinstance(segment, dict):
                segment_id = segment.get("id")
                segment_name = segment.get("name")
            else:
                segment_id = getattr(segment, "id", None)
                segment_name = getattr(segment, "name", None)
            label = str(segment_name or segment_id or "").strip()
            if not label:
                continue
            lookup[label] = segment_id
            options.append(label)
        self._room_lookup = lookup
        self._attr_options = options

    async def async_select_option(self, option: str) -> None:
        vacuum_entity = self._vacuum()
        if not vacuum_entity:
            return
        if option == _CLEAN_WHOLE_HOUSE_OPTION:
            await vacuum_entity.async_start()
        else:
            room_id = self._room_lookup.get(option)
            if room_id is None:
                raise HomeAssistantError(f"Invalid room option: {option}")
            await vacuum_entity.async_send_command(
                "roomClean",
                {"roomIds": [room_id], "count": 1},
            )
        self._attr_current_option = option
        await self.async_update()
        self.async_write_ha_state()

    def _vacuum(self) -> RoboVacEntity | None:
        try:
            return cast(
                "RoboVacEntity | None",
                self.hass.data[DOMAIN][CONF_VACS].get(self.robovac_id),
            )
        except KeyError:
            return None
