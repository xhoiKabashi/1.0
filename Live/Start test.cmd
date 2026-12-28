@echo off
cd /d "%~dp0"
where node >nul 2>nul || (echo Install Node.js first: https://nodejs.org & pause & exit /b 1)
if not exist node_modules\tiktok-live-connector call npm ci || (pause & exit /b 1)
node helper.js --fake
pause
