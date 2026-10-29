# 📱 SmartGuard Mobile Application

SmartGuard has been transformed into a full **Android Mobile Application (WebView & Native Android Wrapper)** with support for local Wi-Fi streaming, AI alerts, real-time cameras, and Progressive Web App (PWA) installation.

---

## 🚀 Quick Start (1-Minute Setup)

### Step 1: Start the SmartGuard Server
Double-click `run_mobile_server.bat` in the project root (or run `python run.py`).

The console will display:
```
============================================================
        🛡️  SMARTGUARD AI SECURITY & MOBILE SERVER
============================================================
 * Local Desktop Web:    http://127.0.0.1:5000
 * Mobile App (Wi-Fi):   http://172.16.238.79:5000
 * Android Emulator:     http://10.0.2.2:5000
============================================================
```

### Step 2: Install the App on Your Android Device

You have 3 easy ways to run the mobile app:

#### Option A: Direct APK Install (Recommended)
1. The ready-to-use APK is compiled and waiting at:
   `d:\Projects\SmartGuard\android_app\SmartGuard.apk`
2. Send this file to your Android phone via WhatsApp, USB file transfer, or Google Drive.
3. Tap on **SmartGuard.apk** on your phone and choose **Install** (allow *Install from Unknown Sources* if prompted).

#### Option B: 1-Click ADB Installer
If your Android phone is plugged in via USB (with USB Debugging turned ON) or you are running an Android Emulator:
- Double-click `android_app\install_on_device.bat`.
- It will automatically install and launch SmartGuard on your connected phone/emulator!

#### Option C: Open in Android Studio
1. Open **Android Studio** (`C:\Program Files\Android\Android Studio`).
2. Choose **Open** and select the folder `d:\Projects\SmartGuard\android_app`.
3. Click the green **Run (▶️)** button to launch on your device or emulator.

---

## ⚙️ Connecting the App to Your Server

1. Open **SmartGuard** on your phone.
2. Tap the **⚙️ (Settings)** icon in the top app bar.
3. Enter your PC's IP address:
   `http://172.16.238.79:5000` (or tap the **Auto Local IP** button).
4. Tap **Test Ping** to confirm the server is reachable.
5. Tap **Connect & Save**. The app will remember your setting!

---

## 🛠️ Features Built Into SmartGuard Mobile

| Feature | Description |
| :--- | :--- |
| **Native Android Wrapper** | Built with AndroidX, Material Design, and targeted for Android 14+ (API 34/36). |
| **Sleek Mobile Navigation** | Off-canvas sliding drawer with hamburger menu (`☰`) and quick-access topbar. |
| **Pull-to-Refresh** | Pull down anywhere to refresh camera streams, AI detections, and security stats. |
| **Media & File Chooser** | Full `WebChromeClient` file upload picker for camera recordings and incident evidence. |
| **Hardware Back Navigation** | Back button navigates through pages smoothly, with double-tap confirmation to exit. |
| **Network Security Config** | Allows unencrypted HTTP for local LAN IPs (`192.168.*`, `172.16.*`, `10.0.2.2`). |
| **Offline Fallback Screen** | Built-in native error recovery screen with 1-tap retry and server switcher. |
| **Progressive Web App (PWA)** | Includes `manifest.json`, high-res icons, and service worker for direct browser install. |

---

## 📂 Project Structure

```
android_app/
├── SmartGuard.apk             <- Ready-to-install Android APK (6.5 MB)
├── build_apk.bat              <- 1-click batch script to rebuild APK
├── install_on_device.bat      <- 1-click script to install APK via ADB
├── app/
│   ├── src/main/
│   │   ├── AndroidManifest.xml
│   │   ├── java/com/smartguard/app/
│   │   │   └── MainActivity.java
│   │   └── res/
│   │       ├── layout/activity_main.xml
│   │       ├── layout/dialog_server_config.xml
│   │       ├── xml/network_security_config.xml
│   │       └── mipmap-*/ic_launcher.png
│   └── build.gradle
├── build.gradle
├── settings.gradle
└── local.properties
```
