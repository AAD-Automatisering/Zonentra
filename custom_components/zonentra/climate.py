"""Zonentra thermostat per zone (0.9), like Versatile Thermostat.

* Standard Home Assistant modes: ``heat`` (target = heating limit; the room
  only asks for heating), ``cool`` (target = cooling limit; only cooling),
  ``heat_cool`` (target range = the comfort band; both) and ``off`` (the room
  asks for nothing). A mode never forces the outdoor unit: the group weighs
  all rooms, and a heat-only room waits while its group cools.
* When every indoor unit offers ``auto``, the both-ways mode is shown as
  ``auto``; supported ``dry`` and ``fan_only`` modes are offered too. Fan speed
  is handled by room regulation; the thermostat advertises no fan-speed
  capability, so HomeKit does not create an additional fan control.
* Presets: ``comfort`` (presence and motion may lower it to eco/away) or a
  fixed eco / away. The thermostat shows the band that applies now: its
  preset becomes away when the building is absent and eco without motion, and
  its targets are that band's limits (the choice is kept as an attribute).
* Whether Zonentra really switches the room's indoor units is the separate
  "Room regulation" switch (off by default: simulation only).
"""

from homeassistant.components.climate import (
    ATTR_TARGET_TEMP_HIGH,
    ATTR_TARGET_TEMP_LOW,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature

from .entity import ZoneEntity, zone_context
from .floor_heating import floor_demand_percent
from .thermostat import FLOOR_ONLY_MODES, PRESETS, UNIT_MODES, single_target

BASE_FEATURES = (
    ClimateEntityFeature.TARGET_TEMPERATURE
    | ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
    | ClimateEntityFeature.PRESET_MODE
    | ClimateEntityFeature.TURN_ON
    | ClimateEntityFeature.TURN_OFF
)


def _zone_units(runtime, zone_id):
    return tuple(
        unit
        for item in runtime.building.equipment
        if item.zone_id == zone_id
        and item.kind in ("hvac", "floor_heating")
        and (
            unit := (
                runtime.indoor_units
                if item.kind == "hvac"
                else runtime.floor_observations
            ).get(item.id)
        )
        and unit.available
    )


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([ZonentraThermostat(entry, **zone_context(hass, entry))])


class ZonentraThermostat(ZoneEntity, ClimateEntity):
    _attr_name = None  # The thermostat carries the zone (device) name.
    _attr_translation_key = "thermostat"
    _attr_icon = "mdi:home-thermometer"
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_preset_modes = list(PRESETS)
    _attr_min_temp = 5
    _attr_max_temp = 35
    _attr_target_temperature_step = 0.5

    def __init__(self, entry, provider, signal, device) -> None:
        super().__init__(entry, provider, signal, device)
        self._attr_unique_id = f"{entry.entry_id}_thermostat"

    def _options(self) -> tuple[frozenset[str], tuple[str, ...]]:
        runtime = self.runtime
        if runtime is None:
            return frozenset(), ()
        return runtime.unit_options(self._zone_id)

    def _both(self, modes: frozenset[str]) -> HVACMode:
        """The both-ways mode under the name the room's units use."""
        if HVACMode.AUTO in modes and HVACMode.HEAT_COOL not in modes:
            return HVACMode.AUTO
        return HVACMode.HEAT_COOL

    @property
    def _floor_only(self) -> bool:
        runtime = self.runtime
        return (
            runtime is not None and self._zone_id in runtime.building.floor_only_zones
        )

    @property
    def _fixed_floor(self) -> bool:
        return (
            self._floor_only
            and self._zone_id not in self.runtime.building.floor_preset_zones
        )

    @property
    def supported_features(self) -> ClimateEntityFeature:
        if self._fixed_floor:
            return ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF
        if self._floor_only:
            return BASE_FEATURES & ~ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
        return BASE_FEATURES

    @property
    def hvac_modes(self) -> list[HVACMode]:
        if self._floor_only:
            return [HVACMode(mode) for mode in FLOOR_ONLY_MODES]
        modes, _ = self._options()
        return [
            self._both(modes),
            HVACMode.HEAT,
            HVACMode.COOL,
            *(HVACMode(mode) for mode in UNIT_MODES if mode in modes),
            HVACMode.OFF,
        ]

    @property
    def hvac_mode(self) -> HVACMode:
        mode = self.thermostat.hvac_mode
        if mode == "heat_cool":
            return self._both(self._options()[0])
        return HVACMode(mode)

    @property
    def preset_mode(self) -> str:
        """The active band, also while a temporary manual target applies."""
        return self.runtime.zone_bands[self._zone_id][0]

    def _band(self) -> str:
        return self.runtime.zone_bands[self._zone_id][0]

    @property
    def native_current_temperature(self) -> float | None:
        return self.runtime.zone_snapshots[self._zone_id].temperature.value

    @property
    def native_target_temperature(self) -> float | None:
        """Single target in heat or cool mode: the limit that applies."""
        mode = self.thermostat.hvac_mode
        if mode == "heat":
            return self.native_target_temperature_low
        if mode == "cool":
            return self.native_target_temperature_high
        return None

    @property
    def native_target_temperature_low(self) -> float | None:
        """Heating limit of the band that applies now (comfort, eco, away)."""
        return self.runtime.zone_snapshots[self._zone_id].heating_limit.value

    @property
    def native_target_temperature_high(self) -> float | None:
        return self.runtime.zone_snapshots[self._zone_id].cooling_limit.value

    # Home Assistant 2026.10 still reads the legacy names. Only expose those
    # overrides on versions without the native climate API.
    if not hasattr(ClimateEntity, "native_temperature_unit"):
        _attr_temperature_unit = _attr_native_temperature_unit
        current_temperature = native_current_temperature
        target_temperature = native_target_temperature
        target_temperature_low = native_target_temperature_low
        target_temperature_high = native_target_temperature_high

    def _floor_demand(self):
        zone = next(z for z in self.runtime.building.zones if z.id == self._zone_id)
        if not zone.floor_demand_entity or not any(
            item.zone_id == self._zone_id and item.kind == "floor_heating"
            for item in self.runtime.building.equipment
        ):
            return False, None
        return True, floor_demand_percent(
            self.hass.states.get(zone.floor_demand_entity)
        )

    @property
    def hvac_action(self) -> HVACAction | None:
        mode = self.thermostat.hvac_mode
        if mode == "off":
            return HVACAction.OFF
        runtime = self.runtime
        units = _zone_units(runtime, self._zone_id)
        configured, floor_demand = self._floor_demand()
        actions = {
            unit.reported_action
            if unit.activity is not None
            else "idle"
            if unit.equipment_id in runtime.floor_observations
            else {
                "heat": "heating",
                "cool": "cooling",
                "dry": "drying",
                "fan_only": "fan",
                "off": "off",
            }.get(unit.selected_mode, "idle")
            for unit in units
            if not configured or unit.equipment_id not in runtime.floor_observations
        }
        if configured and floor_demand is not None:
            actions.add("heating" if floor_demand > 0 else "idle")
        if actions & {"heating", "preheating", "defrosting"}:
            return HVACAction.HEATING
        if "cooling" in actions:
            return HVACAction.COOLING
        if "drying" in actions:
            return HVACAction.DRYING
        if "fan" in actions:
            return HVACAction.FAN
        if configured and floor_demand is None:
            return None
        return HVACAction.IDLE

    @property
    def extra_state_attributes(self) -> dict:
        runtime = self.runtime
        demand = runtime.zone_demands[self._zone_id]
        zone = next(z for z in runtime.building.zones if z.id == self._zone_id)
        thermostat = self.thermostat
        units = _zone_units(runtime, self._zone_id)
        reported = sum(unit.activity is not None for unit in units)
        configured, floor_demand = self._floor_demand()
        aircos = [
            unit
            for unit in units
            if unit.equipment_id not in runtime.floor_observations
        ]
        attrs = {
            "activity_source": (
                "thermostat_off"
                if thermostat.hvac_mode == "off"
                else "unavailable"
                if configured and floor_demand is None and not aircos
                else "mixed"
                if configured and aircos
                else "floor_demand_sensor"
                if configured
                else "unavailable"
                if not units
                else "reported"
                if reported == len(units)
                else "mixed"
                if reported
                else "selected_mode"
            ),
            "hvac_demand_reason": runtime.hvac_demands.get(
                self._zone_id, demand
            ).reason,
            "floor_regulation": thermostat.floor_regulation,
            "floor_valve_percent": floor_demand if configured else None,
            "zone_demand": demand.demand,
            "zone_demand_reason": demand.reason,
            "room_regulation": runtime.regulated(self._zone_id),
            "off_until": thermostat.off_until,
            "window": runtime.windows.get(self._zone_id),
            "safety": runtime.safety.get(self._zone_id, ("unknown",))[0],
        }
        if self._fixed_floor:
            return {**attrs, "floor_heating_target_c": zone.floor_heating_limit}
        band, reason = runtime.zone_bands[self._zone_id]
        snapshot = runtime.zone_snapshots[self._zone_id]
        return {
            **attrs,
            "active_band": band,
            "active_band_reason": reason,
            "chosen_preset": thermostat.preset,
            "preset_until": thermostat.preset_until,
            "manual": thermostat.manual,
            "manual_until": thermostat.manual_until,
            "fan_until": thermostat.fan_until,
            "comfort_heating_limit": runtime.comfort[self._zone_id][0].value,
            "active_heating_limit": snapshot.heating_limit.value,
            **(
                {}
                if self._floor_only
                else {
                    "comfort_cooling_limit": runtime.comfort[self._zone_id][1].value,
                    "active_cooling_limit": snapshot.cooling_limit.value,
                }
            ),
            "comfort_source": "building"
            if zone.use_building_limits
            else "thermostat"
            if thermostat.has_band
            else "zone",
        }

    async def async_set_temperature(self, **kwargs) -> None:
        changes = {}
        if hvac_mode := kwargs.get("hvac_mode"):
            changes["hvac_mode"] = self._stored(hvac_mode)
        mode = changes.get("hvac_mode", self.thermostat.hvac_mode)
        low = kwargs.get(ATTR_TARGET_TEMP_LOW)
        high = kwargs.get(ATTR_TARGET_TEMP_HIGH)
        if low is None and high is None and ATTR_TEMPERATURE in kwargs:
            # heat sets the heating limit, cool the cooling limit; in heat_cool
            # a single target is taken as the heating limit.
            zone = next(z for z in self.runtime.building.zones if z.id == self._zone_id)
            low, high = single_target(
                "cool" if mode == "cool" else "heat",
                kwargs[ATTR_TEMPERATURE],
                self.native_target_temperature_low,
                self.native_target_temperature_high,
                zone.hysteresis,
            )
        low = self.native_target_temperature_low if low is None else low
        high = self.native_target_temperature_high if high is None else high
        # A one-off manual deviation, not configuration (that is on the
        # device): it holds until a preset is chosen or the band changes.
        changes |= {
            "manual_heating_limit": low,
            "manual_cooling_limit": high,
            "manual_band": self._band(),
        }
        self._change(**changes)

    @staticmethod
    def _stored(hvac_mode) -> str:
        mode = str(hvac_mode)
        return "heat_cool" if mode == HVACMode.AUTO else mode

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        self._change(hvac_mode=self._stored(hvac_mode))

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        self._change(preset=preset_mode)

    async def async_turn_on(self) -> None:
        self._change(hvac_mode="heat" if self._floor_only else "heat_cool")

    async def async_turn_off(self) -> None:
        self._change(hvac_mode="off")
