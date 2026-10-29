# 🛡️ SmartGuard - Intelligent AI Surveillance & Emergency Response System

SmartGuard is an intelligent, multi-threat AI surveillance, monitoring, and emergency alerting system. Powered by YOLOv8 deep learning models and a robust Flask web architecture, SmartGuard provides real-time threat detection (weapons, fire, intruders), automated emergency dispatch alerts (WhatsApp & Email), live video streaming, and seamless Android mobile connectivity.

---

## 🌟 Key Features

- **🎯 Real-Time AI Threat Detection:** YOLOv8-powered object detection for weapons, fire, smoke, and unauthorized intrusions.
- **🚨 Instant Emergency Alerts:** Automated notification delivery through Meta WhatsApp API and Email alerts with captured visual evidence.
- **📹 Live Multi-Camera Feeds:** Real-time RTSP/webcam video streaming and multi-view dashboard monitoring.
- **📱 Companion Android Application:** Native Android wrapper and PWA with pull-to-refresh, remote server configuration, and mobile push notifications.
- **🌐 Secure Remote Access:** Cloudflare tunnel integration (`run_online_tunnel.bat`) allowing safe public access without port-forwarding.
- **📊 Comprehensive Incident Reporting:** Automated incident logging, analytics dashboard, and exportable security reports (PDF / DOCX).

---

## 🏗️ System Architecture

```
SmartGuard/
├── app/                        # Flask application package
│   ├── routes/                 # Endpoint controllers (auth, dashboard, cameras, alerts)
│   ├── services/               # AI inference, video processor, notification dispatchers
│   ├── static/                 # CSS, JavaScript, and UI assets
│   └── templates/              # Jinja2 dashboard templates
├── android_app/                # Native Android application & Gradle build
├── models/                     # AI detection models (YOLOv8 weights)
├── requirements.txt            # Python dependencies
├── run.py                      # Primary application entry point
├── config.py                   # Configuration management
├── .env.example                # Environment variables template
└── run_mobile_server.bat       # Quick-launch batch script for mobile server
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Android Studio (optional, for Android development)
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/alan-saju2002/SmartGuard.git
cd SmartGuard
```

### 2. Set Up Python Environment
```bash
python -m venv venv

# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
```
Fill in your Meta WhatsApp API credentials, email server details, and local emergency contact information.

### 4. Run the Server
```bash
python run.py
```
Access the web dashboard at: `http://127.0.0.1:5000`

---

## 📱 Android Application

The `android_app` directory contains the complete source code for the Android client.
- Pre-compiled APK: `android_app/SmartGuard.apk`
- Batch installer: Double click `android_app/install_on_device.bat` with USB debugging enabled.
- See [`android_app/README.md`](android_app/README.md) for detailed mobile setup instructions.

---

## 🔒 Security & Privacy

- Sensitive credentials, API keys, and environment variables are excluded via `.gitignore`.
- Always store production secrets securely and never commit `.env` files.

---

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.
