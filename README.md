# Shenhua Heater BLE for Home Assistant

[English](README_en.md) | 繁體中文

[![HACS](https://img.shields.io/badge/HACS-Default-orange.svg)](https://hacs.xyz)

<img src="https://github.com/user-attachments/assets/6dd929aa-aff9-4365-8166-99f6d5d6b0a9" alt="Shenhua Heater banner" style="max-height:128px;" />

本專案為 Home Assistant 的自訂整合（Custom Integration），透過本地藍牙（Bluetooth Low Energy）控制神華 (Shenhua) 及相容之公版藍牙模組智慧取暖器。

<p>
  <img src="https://github.com/user-attachments/assets/eb2f80e3-1b3b-4154-a370-667702e9f138" height="128" />
  <img src="https://github.com/user-attachments/assets/888dd4d1-a02e-4bd9-883f-f70089909cd4" height="128" />
  <img src="https://github.com/user-attachments/assets/131632ca-c77f-4f47-bb2d-3f111b45f96c" height="128" />
  <img src="https://github.com/user-attachments/assets/85c20ef3-a5f5-4803-a33b-a4a6f0a0eb29" height="128" />
</p>

## 功能特點

* **本地控制**：透過藍牙直接與設備連線通訊，無需依賴雲端服務。
* **低延遲控制**：使用藍牙廣播被動監聽與主動連線發送指令，即時同步硬體狀態。
* **設備自動識別**：自動掃描並識別附近的取暖器藍牙廣播 (UUID: `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`)。
* **代理支援**：相容於主機內建藍牙模組以及 ESPHome Bluetooth Proxy。
* **豐富的實體支援**：
  * **溫控 (Climate)**：目標溫度調整 (15-40°C)、冷風/低溫/高溫模式、自動模式。
  * **開關 (Switch)**：童鎖、加濕、負離子、左右擺風、上下擺風、節能模式、智能模式。
  * **燈光/螢幕 (Light)**：火焰燈、顯示燈、螢幕開關。
  * **計時器 (Number)**：支援「定時關機」(開機時可用，上限 12h) 的滑桿設定與狀態即時同步。

<div>
  <img src="https://github.com/user-attachments/assets/7a006ded-1f79-4a58-bbcd-ceda07d537e2" alt="HA Screenshot 1" height="360" />
  <img src="https://github.com/user-attachments/assets/cb835d94-5b98-49d7-83a1-1a6e02aeb30d" alt="HA Screenshot 2" height="360" />
  <img src="https://github.com/user-attachments/assets/0611f180-f7c2-430e-98b1-8b3f4647e2ed" alt="HA Screenshot 3" height="360" />
</div>

## 安裝方式
<a href="https://my.home-assistant.io/redirect/hacs_repository/?category=integration">
  <img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open in HACS">
</a>
<a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=shenhua_heater_ble">
  <img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Add Integration">
</a>

### 方法一：透過 HACS (推薦)
1. 進入 Home Assistant 的 **HACS** 面板。
2. 點選右上角選單，選擇 **自訂儲存庫 (Custom repositories)**。
3. 貼上本 GitHub 專案網址，類別選擇 **整合 (Integration)**，點擊新增。
4. 於 HACS 中搜尋 `Shenhua Heater BLE` 並進行安裝。
5. **重新啟動 Home Assistant**。

### 方法二：手動安裝
1. 下載本專案原始碼。
2. 將 `custom_components/shenhua_heater_ble` 資料夾複製至 Home Assistant 設定目錄下的 `custom_components` 資料夾內。
3. **重新啟動 Home Assistant**。

## 設置方式

1. 進入 Home Assistant 的 **設定** -> **裝置與服務**。
2. 點擊 **新增整合**，搜尋 `Shenhua Heater`。
3. 系統將自動搜尋附近支援的藍牙設備，請從下拉選單中選擇您的取暖器。
4. 點擊送出完成配對。

## 支援設備

**目前已進行深度適配與測試的設備：**
- **申花 Shenhua JJX-280YY 2000W Tower Electric Heater**

**理論上相容之其他設備：**
- 所有使用同一套微信小程序「智能語音取暖器 (AppID: `wxbadd4810d669d4fd`)」控制的藍牙取暖器設備。

## 注意事項

- **藍牙斷聯與重連**：若機器斷電或拔掉插頭，HA 會在數十秒內將實體標記為 `Unavailable (不可用)`。當機器重新通電後，HA 將會在背景自動發起重連，實體會自動恢復可用狀態。
- **溫度上限限制**：因機器藍牙韌體的先天設計限制 (指令碼重疊)，透過藍牙所能設定的最高溫度為 40°C。若從實體面板設定大於 40°C，HA 仍可正確讀取並顯示，但無法從 HA 介面直接下達大於 40°C 的指令。
- **獨佔性連接**：本機器的藍牙通訊可能採主動連線，部分情況下若手機微信小程序正在連線控制，HA 可能無法同時發送指令；反之亦然。

## 免責聲明

本專案為第三方開源整合，僅供非盈利學術研究用途。文中提及之硬體品牌名稱及其相關產品識別，版權及商標權均屬於原官方或其各自之權利人所有。

## 授權條款
本專案採用 MIT License 授權。
