"""Switch platform for Shenhua Heater integration."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import DeviceInfo

from .const import (
    DOMAIN,
    CMD_CHILD_LOCK_ON,
    CMD_CHILD_LOCK_OFF,
    CMD_HUMIDIFY_ON,
    CMD_HUMIDIFY_OFF,
    CMD_ANION_ON,
    CMD_ANION_OFF,
    CMD_LEFT_RIGHT_ON,
    CMD_LEFT_RIGHT_OFF,
    CMD_UP_DOWN_ON,
    CMD_UP_DOWN_OFF,
    CMD_STOP_YAO_ON,
    CMD_STOP_YAO_OFF,
    CMD_ECO_ON,
    CMD_ECO_OFF,
    CMD_SMART_ON,
    CMD_SMART_OFF,
)
from .device import ShenhuaHeaterDevice

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the switch platform."""
    device: ShenhuaHeaterDevice = hass.data[DOMAIN][entry.entry_id]
    
    switches = [
        ShenhuaSwitch(device, "child_lock", "Child Lock", CMD_CHILD_LOCK_ON, CMD_CHILD_LOCK_OFF, "mdi:lock", EntityCategory.CONFIG),
        ShenhuaSwitch(device, "humidify", "Humidifier", CMD_HUMIDIFY_ON, CMD_HUMIDIFY_OFF, "mdi:air-humidifier"),
        ShenhuaSwitch(device, "anion", "Anion", CMD_ANION_ON, CMD_ANION_OFF, "mdi:atom"),
        ShenhuaSwitch(device, "left_right", "Oscillate Left/Right", CMD_LEFT_RIGHT_ON, CMD_LEFT_RIGHT_OFF, "mdi:arrow-left-right"),
        ShenhuaSwitch(device, "up_down", "Oscillate Up/Down", CMD_UP_DOWN_ON, CMD_UP_DOWN_OFF, "mdi:arrow-up-down"),
        ShenhuaSwitch(device, "eco_mode", "Eco Mode", CMD_ECO_ON, CMD_ECO_OFF, "mdi:leaf", EntityCategory.CONFIG),
        ShenhuaSwitch(device, "smart_mode", "Smart Mode", CMD_SMART_ON, CMD_SMART_OFF, "mdi:home-thermometer", EntityCategory.CONFIG),
    ]
    async_add_entities(switches)


class ShenhuaSwitch(SwitchEntity):
    """Representation of a Shenhua Heater switch."""

    _attr_has_entity_name = True

    def __init__(self, device: ShenhuaHeaterDevice, key: str, name: str, on_cmd: int, off_cmd: int, icon: str, category: EntityCategory | None = None) -> None:
        """Initialize the switch."""
        self._device = device
        self._key = key
        self._attr_translation_key = key
        self._on_cmd = on_cmd
        self._off_cmd = off_cmd
        self._attr_icon = icon
        self._attr_entity_category = category
        self._attr_unique_id = f"{device.ble_device.address}_switch_{key}"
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
    def icon(self) -> str | None:
        """Return the icon of this switch."""
        if self._key == "child_lock":
            return "mdi:lock" if self.is_on else "mdi:lock-open-variant"
        if self._key == "humidify":
            return "mdi:air-humidifier" if self.is_on else "mdi:air-humidifier-off"
        return self._attr_icon

    @property
    def is_on(self) -> bool:
        """Return true if switch is on."""
        return getattr(self._device.state, self._key, False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the entity on."""
        await self._device.send_command(self._on_cmd)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the entity off."""
        await self._device.send_command(self._off_cmd)
