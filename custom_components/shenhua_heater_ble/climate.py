"""Climate platform for Shenhua Heater integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.components.climate.const import SWING_ON, SWING_OFF
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import DeviceInfo

from .const import (
    DOMAIN,
    CMD_TURN_ON,
    CMD_TURN_OFF,
    CMD_COLD_WIND,
    CMD_LOW_HEAT,
    CMD_HIGH_HEAT,
    CMD_TEMP_BASE,
    CMD_STOP_YAO_ON,
    CMD_STOP_YAO_OFF,
)
from .device import ShenhuaHeaterDevice

_LOGGER = logging.getLogger(__name__)

PRESET_LOW_HEAT = "low_heat"
PRESET_HIGH_HEAT = "high_heat"

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the climate platform."""
    device: ShenhuaHeaterDevice = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ShenhuaClimate(device, entry.title)])


class ShenhuaClimate(ClimateEntity):
    """Representation of a Shenhua Heater climate entity."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_translation_key = "shenhua_climate"
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE 
        | ClimateEntityFeature.PRESET_MODE
        | ClimateEntityFeature.SWING_MODE
    )
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT, HVACMode.FAN_ONLY, HVACMode.AUTO]
    _attr_preset_modes = [PRESET_LOW_HEAT, PRESET_HIGH_HEAT]
    _attr_swing_modes = [SWING_OFF, SWING_ON]
    _attr_min_temp = 15
    _attr_max_temp = 40
    _attr_target_temperature_step = 1
    _attr_precision = 1.0

    def __init__(self, device: ShenhuaHeaterDevice, name: str) -> None:
        """Initialize the climate entity."""
        self._device = device
        self._attr_unique_id = f"{device.ble_device.address}_climate"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device.ble_device.address)},
            name=name,
            manufacturer="Shenhua",
            model="Smart Voice Heater",
        )

    async def async_added_to_hass(self) -> None:
        """Run when entity about to be added to hass."""
        self.async_on_remove(
            self._device.register_callback(self._handle_device_update)
        )

    @callback
    def _handle_device_update(self) -> None:
        """Handle updated state from the device."""
        self.async_write_ha_state()

    @property
    def available(self) -> bool:
        """Return True if device is available."""
        return self._device.available

    @property
    def current_temperature(self) -> float | None:
        """Return the current temperature."""
        return self._device.state.current_temperature

    @property
    def target_temperature(self) -> float | None:
        """Return the temperature we try to reach."""
        return self._device.state.target_temperature

    @property
    def hvac_mode(self) -> HVACMode:
        """Return hvac operation ie. heat, cool mode."""
        if not self._device.state.power_on:
            return HVACMode.OFF
        if self._device.state.auto_mode_active:
            return HVACMode.AUTO
        if self._device.state.mode == "cold_wind":
            return HVACMode.FAN_ONLY
        return HVACMode.HEAT

    @property
    def preset_mode(self) -> str | None:
        """Return the current preset mode (Low or High heat)."""
        # Expose preset modes when heating or when in auto mode
        if self.hvac_mode in [HVACMode.HEAT, HVACMode.AUTO]:
            if self._device.state.mode == "low_heat":
                return PRESET_LOW_HEAT
            if self._device.state.mode == "high_heat":
                return PRESET_HIGH_HEAT
        return None

    @property
    def swing_mode(self) -> str | None:
        """Return the swing setting."""
        return SWING_ON if self._device.state.stop_yao else SWING_OFF

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new target hvac mode."""
        if hvac_mode == HVACMode.OFF:
            await self._device.send_command(CMD_TURN_OFF)
            return

        if not self._device.state.power_on:
            await self._device.send_command(CMD_TURN_ON)
            self._device.state.power_on = True
            self._device.state.mode = "low_heat"

        if hvac_mode == HVACMode.AUTO:
            # Setting to auto mode is equivalent to adjusting the temperature
            cmd_val = (self._device.state.target_temperature - 15) + CMD_TEMP_BASE
            await self._device.send_command(cmd_val)
            self._device.state.auto_mode_active = True
        elif hvac_mode == HVACMode.FAN_ONLY:
            await self._device.send_command(CMD_COLD_WIND)
            self._device.state.mode = "cold_wind"
            self._device.state.auto_mode_active = False
        elif hvac_mode == HVACMode.HEAT:
            if self._device.state.mode == "high_heat":
                await self._device.send_command(CMD_HIGH_HEAT)
                self._device.state.mode = "high_heat"
            else:
                await self._device.send_command(CMD_LOW_HEAT)
                self._device.state.mode = "low_heat"
            self._device.state.auto_mode_active = False
        
        self.async_write_ha_state()

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set new target temperature."""
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is not None:
            temp_int = int(temperature)
            if 15 <= temp_int <= 40:
                cmd_val = (temp_int - 15) + CMD_TEMP_BASE
                await self._device.send_command(cmd_val)
                self._device.state.auto_mode_active = True
                self.async_write_ha_state()

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        if not self._device.state.power_on:
            await self._device.send_command(CMD_TURN_ON)
            self._device.state.power_on = True
            self._device.state.mode = "low_heat"

        if preset_mode == PRESET_LOW_HEAT:
            await self._device.send_command(CMD_LOW_HEAT)
            self._device.state.auto_mode_active = False
        elif preset_mode == PRESET_HIGH_HEAT:
            await self._device.send_command(CMD_HIGH_HEAT)
            self._device.state.auto_mode_active = False
            
        self.async_write_ha_state()

    async def async_set_swing_mode(self, swing_mode: str) -> None:
        """Set new target swing operation."""
        if not self._device.state.power_on:
            await self._device.send_command(CMD_TURN_ON)
            self._device.state.power_on = True
            self._device.state.mode = "low_heat"

        if swing_mode == SWING_ON:
            await self._device.send_command(CMD_STOP_YAO_ON)
        else:
            await self._device.send_command(CMD_STOP_YAO_OFF)
        
        self.async_write_ha_state()
