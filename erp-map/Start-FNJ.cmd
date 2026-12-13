@echo off
setlocal
cd /d "%~dp0"
where.exe node.exe >nul 2>&1
if errorlevel 1 (
 echo Node.js 24 is needed. See README.md
 pause
 exit /b 1
)
if not defined FNJ_PORT set "FNJ_PORT=47821"
echo FNJ ERP Map - http://127.0.0.1:%FNJ_PORT%/
echo Keep this window open while using the server. Press Ctrl+C to stop.
node.exe server.cjs
if errorlevel 1 pause
