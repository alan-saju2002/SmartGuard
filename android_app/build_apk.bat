@echo off
title SmartGuard APK Builder
echo ============================================================
echo           SMARTGUARD ANDROID APK BUILD SCRIPT
echo ============================================================
echo.

set "JAVA_HOME=C:\Program Files\Android\Android Studio\jbr"
set "ANDROID_HOME=%LOCALAPPDATA%\Android\Sdk"
set "PATH=%JAVA_HOME%\bin;%PATH%"

if not exist "%JAVA_HOME%\bin\java.exe" (
    echo [ERROR] Java not found at %JAVA_HOME%
    pause
    exit /b 1
)

echo [*] Using Java: %JAVA_HOME%
echo [*] Using Android SDK: %ANDROID_HOME%
echo [*] Building SmartGuard Debug APK...
echo.

call gradlew.bat assembleDebug

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Gradle build failed! Check errors above.
    pause
    exit /b 1
)

copy /Y app\build\outputs\apk\debug\app-debug.apk SmartGuard.apk > nul

echo.
echo ============================================================
echo [SUCCESS] APK Built successfully!
echo Location: %~dp0SmartGuard.apk
echo ============================================================
echo.
pause
