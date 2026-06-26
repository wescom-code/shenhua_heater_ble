# Shenhua Heater BLE for Home Assistant

English | [繁體中文](README.md)

[![version](https://img.shields.io/github/manifest-json/v/wescom-code/shenhua_heater_ble?filename=custom_components%2Fshenhua_heater_ble%2Fmanifest.json)](https://github.com/wescom-code/shenhua_heater_ble/releases/latest)
[![releases](https://img.shields.io/github/downloads/wescom-code/shenhua_heater_ble/total)](https://github.com/wescom-code/shenhua_heater_ble/releases)
[![stars](https://img.shields.io/github/stars/wescom-code/shenhua_heater_ble)](https://github.com/wescom-code/shenhua_heater_ble/stargazers)
[![issues](https://img.shields.io/github/issues/wescom-code/shenhua_heater_ble)](https://github.com/wescom-code/shenhua_heater_ble/issues)
[![HACS](https://img.shields.io/badge/HACS-Default-orange.svg)](https://hacs.xyz)

<img src="https://github.com/user-attachments/assets/5e20b236-603f-4f7a-a65e-38c98d9c9cfa" alt="Shenhua Heater banner" style="max-height:128px;" />

This project is a Custom Integration for Home Assistant to control Shenhua heaters and compatible smart heaters using the generic Bluetooth module (from the "Smart Voice Heater" WeChat miniprogram) locally via Bluetooth Low Energy (BLE).

<p>
  <img src="https://github.com/user-attachments/assets/28210625-d97c-47a8-801d-04f7a8b98b59" height="128" />
  <img src="https://github.com/user-attachments/assets/90dc4209-20e3-43de-af1d-18977ce7aa2b" height="128" />
  <img src="https://github.com/user-attachments/assets/021e7600-d84f-4ca6-9c49-e0b17e558db5" height="128" />
  <img src="https://github.com/user-attachments/assets/f0ed8380-611b-4389-9496-29e69f60e7b4" height="128" />
</p>

## Features

* **Local Control**: Communicates directly with the device via Bluetooth, without relying on any cloud services.
* **Low Latency Control**: Uses passive BLE broadcast listening and active connection commands to instantly sync hardware status.
* **Auto Discovery**: Automatically scans and identifies supported heater BLE broadcasts nearby (UUID: `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`).
* **Proxy Support**: Compatible with the host's built-in Bluetooth adapter as well as ESPHome Bluetooth Proxy.
* **Rich Entity Support**:
  * **Climate**: Target temperature adjustment (15-40°C), Fan Only/Low Heat/High Heat modes, Auto mode.
  * **Switches**: Child Lock, Humidifier, Anion, Oscillate Left/Right, Oscillate Up/Down, Eco Mode, Smart Mode.
  * **Lights/Displays**: Flame Light, Display Light, Screen.
  * **Number (Timer)**: Supports "Timer OFF" slider settings and real-time state sync (available when powered on, max 12h).

<div>
  <img src="https://github.com/user-attachments/assets/22398d1f-a1b0-422b-9f05-93418c0859a5" alt="HA Screenshot 1" height="360" />
  <img src="https://github.com/user-attachments/assets/6c3497c0-fc44-484b-9b95-e6cc6792b4b3" alt="HA Screenshot 2" height="360" />
  <img src="https://github.com/user-attachments/assets/89c32a11-ca72-4874-b6bf-e26578be585b" alt="HA Screenshot 3" height="360" />
</div>

## Installation
<a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=wescom-code&repository=shenhua_heater_ble&category=integration">
  <img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open in HACS">
</a>
<a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=shenhua_heater_ble">
  <img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Add Integration">
</a>

### Method 1: HACS (Recommended)
1. Open **HACS** in Home Assistant.
2. Click the top right menu and select **Custom repositories**.
3. Paste the URL of this GitHub repository, select **Integration** as the category, and click Add.
4. Search for `Shenhua Heater BLE` in HACS and install it.
5. **Restart Home Assistant**.

### Method 2: Manual Installation
1. Download the source code of this project.
2. Copy the `custom_components/shenhua_heater_ble` folder into your Home Assistant configuration directory under `custom_components`.
3. **Restart Home Assistant**.

## Configuration

1. Go to **Settings** -> **Devices & Services** in Home Assistant.
2. Click **Add Integration**, and search for `Shenhua Heater BLE`.
3. The system will automatically discover supported Bluetooth devices nearby. Select your heater from the dropdown menu.
4. Click submit to finish pairing.

## Supported Devices

**Devices deeply adapted and tested:**
- **Shenhua JJX-280YY 2000W Tower Electric Heater**

**Theoretically compatible devices:**
- Any Bluetooth heater device that uses the identical WeChat mini-program "智能语音取暖器 (Smart Voice Heater, AppID: `wxbadd4810d669d4fd`)".

## Notes

- **Bluetooth Disconnection and Reconnection**: If the device loses power or is unplugged, HA will mark the entities as `Unavailable` within tens of seconds. Once power is restored, HA will automatically initiate a background reconnection, and the entities will become available again.
- **Temperature Limit**: Due to inherent design limitations of the hardware's Bluetooth firmware (command code overlapping), the maximum temperature that can be set via Bluetooth is 40°C. If you set a temperature higher than 40°C directly from the physical panel, HA will correctly read and display it, but you cannot issue commands higher than 40°C from the HA interface.
- **Exclusive Connection**: The Bluetooth communication of this machine may use active connections. In some cases, if the WeChat mini-program on a smartphone is actively connected and controlling the device, HA might temporarily fail to send commands; and vice versa.

## Disclaimer

This project is a third-party open-source integration intended solely for non-profit academic research purposes. The hardware brand names and related product identifiers mentioned herein are the copyrights and trademarks of their original official entities or respective rights holders.

## License
This project is licensed under the MIT License.
