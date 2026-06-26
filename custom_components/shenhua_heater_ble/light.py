"""Light platform for Shenhua Heater integration."""
from __future__ import annotations

from typing import Any

from homeassistant.components.light import LightEntity, ColorMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import DeviceInfo

from .const import (
    DOMAIN,
    CMD_FLAME_ON,
    CMD_FLAME_OFF,
    CMD_LIGHT_ON,
    CMD_LIGHT_OFF,
    CMD_SCREEN_ON,
    CMD_SCREEN_OFF,
)
from .device import ShenhuaHeaterDevice

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the light platform."""
    device: ShenhuaHeaterDevice = hass.data[DOMAIN][entry.entry_id]
    
    lights = [
        ShenhuaLight(device, "flame", "Flame", CMD_FLAME_ON, CMD_FLAME_OFF, "mdi:fire"),
        ShenhuaLight(device, "light", "Display Light", CMD_LIGHT_ON, CMD_LIGHT_OFF, "mdi:lightbulb", EntityCategory.CONFIG),
        ShenhuaLight(device, "screen", "Screen", CMD_SCREEN_ON, CMD_SCREEN_OFF, "mdi:monitor", EntityCategory.CONFIG),
    ]
    async_add_entities(lights)


class ShenhuaLight(LightEntity):
    """Representation of a Shenhua Heater light."""

    _attr_has_entity_name = True
    _attr_color_mode = ColorMode.ONOFF
    _attr_supported_color_modes = {ColorMode.ONOFF}

    def __init__(self, device: ShenhuaHeaterDevice, key: str, name: str, on_cmd: int, off_cmd: int, icon: str, category: EntityCategory | None = None) -> None:
        """Initialize the light."""
        self._device = device
        self._key = key
        self._attr_translation_key = key
        self._on_cmd = on_cmd
        self._off_cmd = off_cmd
        self._attr_icon = icon
        self._attr_entity_category = category
        self._attr_unique_id = f"{device.ble_device.address}_light_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device.ble_device.address)},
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
    def is_on(self) -> bool | None:
        """Return true if light is on."""
        return getattr(self._device.state, self._key, False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the entity on."""
        await self._device.send_command(self._on_cmd)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the entity off."""
        await self._device.send_command(self._off_cmd)
