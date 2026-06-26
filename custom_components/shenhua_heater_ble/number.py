"""Number platform for Shenhua Heater integration."""
from __future__ import annotations

import logging

from homeassistant.components.number import NumberEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTime, EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import DeviceInfo

from .const import (
    DOMAIN,
    CMD_TIMEOUT_OFF_CANCEL,
    CMD_TIMEOUT_OFF_BASE,
)
from .device import ShenhuaHeaterDevice

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the number platform."""
    device: ShenhuaHeaterDevice = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ShenhuaTimerNumber(device, entry.title)])

class ShenhuaTimerNumber(NumberEntity):
    """Representation of the heater timer number entity."""

    _attr_has_entity_name = True
    _attr_translation_key = "timer"
    _attr_native_min_value = 0
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_icon = "mdi:timer-outline"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, device: ShenhuaHeaterDevice, name: str) -> None:
        """Initialize the number entity."""
        self._device = device
        self._attr_unique_id = f"{device.ble_device.address}_timer"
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
        """Return True if device is available.
        Only allow setting timer if device is powered on.
        """
        return self._device.available and self._device.state.power_on

    @property
    def native_max_value(self) -> float:
        """Return the maximum value."""
        return 12

    @property
    def native_value(self) -> float | None:
        """Return the current value."""
        return self._device.state.timeout

    async def async_set_native_value(self, value: float) -> None:
        """Set new value."""
        # Note: We only allow setting the timer when power_on is True.
        # This handles Timer OFF logic.
        val_int = int(value)
        if val_int == 0:
            await self._device.send_command(CMD_TIMEOUT_OFF_CANCEL)
        elif 1 <= val_int <= 12:
            cmd = val_int + CMD_TIMEOUT_OFF_BASE
            await self._device.send_command(cmd)
        
        # Optimistic update
        self._device.state.timeout = val_int
        self.async_write_ha_state()
