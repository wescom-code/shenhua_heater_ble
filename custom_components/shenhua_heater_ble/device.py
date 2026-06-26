import asyncio
import logging
from dataclasses import dataclass
from typing import Callable

from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData
from bleak_retry_connector import BleakClientWithServiceCache, establish_connection

from .const import (
    RX_CHAR_UUID,
    SERVICE_UUID,
    TX_CHAR_UUID,
)

_LOGGER = logging.getLogger(__name__)

@dataclass
class ShenhuaHeaterState:
    power_on: bool = False
    mode: str = "cold_wind"  # "cold_wind", "low_heat", "high_heat"
    timeout: int = 0
    target_temperature: int = 15
    current_temperature: int = 15
    light: bool = False
    stop_yao: bool = False
    left_right: bool = False
    up_down: bool = False
    baiye: bool = False
    smart_mode: bool = False
    eco_mode: bool = False
    anion: bool = False
    flame: bool = False
    screen: bool = False
    humidify: bool = False
    child_lock: bool = False
    auto_mode_active: bool = False

class ShenhuaHeaterDevice:
    """Manages the BLE connection and state of the heater."""

    def __init__(self, ble_device: BLEDevice) -> None:
        self.ble_device = ble_device
        self.state = ShenhuaHeaterState()
        self.callbacks: list[Callable[[], None]] = []
        self._client: BleakClientWithServiceCache | None = None
        self._is_connecting = False
        self._disconnect_timer = None
        self._expected_disconnect = False
        self._reconnect_task = None

    @property
    def available(self) -> bool:
        """Return True if connected to the device."""
        return self._client is not None and self._client.is_connected

    def register_callback(self, callback: Callable[[], None]) -> Callable[[], None]:
        """Register a callback for state updates."""
        self.callbacks.append(callback)
        def unregister():
            self.callbacks.remove(callback)
        return unregister

    def _fire_callbacks(self) -> None:
        for callback in self.callbacks:
            callback()

    async def connect(self) -> bool:
        """Establish BLE connection to the heater."""
        if self._is_connecting:
            return False
        if self.available:
            return True
            
        self._is_connecting = True
        _LOGGER.debug("Connecting to %s", self.ble_device.address)
        try:
            self._client = await establish_connection(
                BleakClientWithServiceCache,
                self.ble_device,
                self.ble_device.address,
                disconnected_callback=self._handle_disconnect,
            )
            await self._client.start_notify(RX_CHAR_UUID, self._handle_notification)
            _LOGGER.debug("Connected to %s", self.ble_device.address)
            self._fire_callbacks()
            return True
        except Exception as e:
            _LOGGER.error("Failed to connect to %s: %s", self.ble_device.address, e)
            return False
        finally:
            self._is_connecting = False

    def _handle_disconnect(self, client) -> None:
        _LOGGER.debug("Disconnected from %s", self.ble_device.address)
        self._client = None
        self._fire_callbacks()
        if not self._expected_disconnect:
            loop = asyncio.get_running_loop()
            if self._reconnect_task is None or self._reconnect_task.done():
                self._reconnect_task = loop.create_task(self._reconnect_loop())

    async def _reconnect_loop(self) -> None:
        """Background task to continuously attempt reconnection."""
        # Wait a brief moment before starting reconnection attempts
        await asyncio.sleep(2)
        while not self._expected_disconnect and not self.available:
            _LOGGER.debug("Attempting background reconnect to %s", self.ble_device.address)
            connected = await self.connect()
            if not connected:
                await asyncio.sleep(15)
            else:
                _LOGGER.debug("Background reconnect successful.")
                break

    async def disconnect(self) -> None:
        """Disconnect from the heater."""
        self._expected_disconnect = True
        if self._client and self._client.is_connected:
            await self._client.disconnect()
        self._client = None

    def _handle_notification(self, sender, data: bytearray) -> None:
        """Parse incoming BLE notification data."""
        hex_str = data.hex().upper()
        _LOGGER.debug("Received notification: %s", hex_str)

        if len(hex_str) < 22:
            return

        try:
            # Byte 3 (index 6,7)
            new_power_on = hex_str[6:8] == "01"
            if not self.state.power_on and new_power_on:
                self.state.auto_mode_active = False
            self.state.power_on = new_power_on
            
            # Byte 4 (index 8,9)
            mode_hex = hex_str[8:10]
            new_mode = self.state.mode
            if mode_hex == "01":
                new_mode = "cold_wind"
            elif mode_hex == "02":
                new_mode = "low_heat"
            elif mode_hex == "03":
                new_mode = "high_heat"

            # Byte 5 (index 10,11)
            self.state.timeout = int(hex_str[10:12], 16)

            # Byte 6 (index 12,13)
            # The app does val - 15 to get an array index. The hex value is the temperature directly.
            new_target_temperature = int(hex_str[12:14], 16)

            if new_target_temperature != self.state.target_temperature:
                self.state.auto_mode_active = True
            if new_mode != self.state.mode:
                self.state.auto_mode_active = False

            self.state.mode = new_mode
            self.state.target_temperature = new_target_temperature

            # Byte 7 (index 14,15)
            self.state.light = hex_str[14:16] == "01"

            # Byte 8 (index 16,17) - bits reversed in app logic
            byte_8 = int(hex_str[16:18], 16)
            self.state.stop_yao = bool(byte_8 & 0x01)
            self.state.left_right = bool(byte_8 & 0x02)
            self.state.up_down = bool(byte_8 & 0x04)
            self.state.baiye = bool(byte_8 & 0x08)

            # Byte 9 (index 18,19)
            byte_9 = int(hex_str[18:20], 16)
            self.state.smart_mode = bool(byte_9 & 0x01)
            self.state.eco_mode = bool(byte_9 & 0x02)
            self.state.anion = bool(byte_9 & 0x04)
            self.state.flame = bool(byte_9 & 0x08)
            self.state.screen = bool(byte_9 & 0x10)
            self.state.humidify = bool(byte_9 & 0x20)
            self.state.child_lock = bool(byte_9 & 0x40)

            # Fix for flame state: device might send flame=1 when powered off, but flame physically turns off.
            # Only reset flame since other features (like oscillation) have memory.
            if not self.state.power_on:
                self.state.flame = False

            # Byte 10 (index 20,21)
            current_temp_str = hex_str[20:22]
            if current_temp_str != "FF":
                self.state.current_temperature = int(current_temp_str, 16)
            else:
                self.state.current_temperature = 0

            self._fire_callbacks()
        except Exception as e:
            _LOGGER.error("Error parsing notification: %s - %s", hex_str, e)

    async def send_command(self, cmd_byte: int) -> None:
        """Send a command to the heater."""
        if not self._client or not self._client.is_connected:
            _LOGGER.warning("Cannot send command, not connected.")
            await self.connect()
            if not self._client or not self._client.is_connected:
                return

        checksum = (0x02 + 0x03 + cmd_byte) & 0xFF
        payload = bytearray([0x80, 0x02, 0x03, cmd_byte, checksum])
        _LOGGER.debug("Sending command: %s", payload.hex())
        try:
            await self._client.write_gatt_char(TX_CHAR_UUID, payload, response=True)
        except Exception as e:
            _LOGGER.error("Error writing command: %s", e)
