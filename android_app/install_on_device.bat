@echo off
title SmartGuard APK Installer
echo ============================================================
echo           SMARTGUARD APK INSTALLER (ADB)
echo ============================================================
echo.

set ADB=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe

if not exist "%ADB%" (
    echo [ERROR] ADB not found at %ADB%
    pause
    exit /b 1
)

if not exist "%~dp0SmartGuard.apk" (
    echo [!] SmartGuard.apk not found. Running build_apk.bat first...
    call "%~dp0build_apk.bat"
)

echo [*] Checking connected Android devices...
"%ADB%" devices
echo.
echo [*] Installing SmartGuard.apk to connected device/emulator...
"%ADB%" install -r "%~dp0SmartGuard.apk"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================================
    echo [SUCCESS] SmartGuard installed on your device!
    echo Launching app...
    echo ============================================================
    "%ADB%" shell am start -n com.smartguard.app/.MainActivity
) else (
    echo.
    echo [ERROR] Installation failed. Ensure USB Debugging is ON or emulator is running.
)

echo.
pause
