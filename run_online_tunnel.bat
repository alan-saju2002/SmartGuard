@echo off
title SmartGuard Cloudflare Tunnel
echo ============================================================
echo      SMARTGUARD ONLINE ACCESS (4G/5G & ANY WI-FI)
echo ============================================================
echo.
echo [*] Starting Cloudflare Tunnel to http://localhost:5000 ...
echo [*] Look for the "https://....trycloudflare.com" URL below!
echo [*] Paste that URL into your SmartGuard Android App Settings.
echo ============================================================
echo.

cd /d "%~dp0"
cloudflared.exe tunnel --protocol http2 --url http://127.0.0.1:5000

pause
