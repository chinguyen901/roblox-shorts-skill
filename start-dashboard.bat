@echo off
rem Xuong phim Roblox - double-click to start (http://127.0.0.1:8766)
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3.12 dashboard\server.py) else (python dashboard\server.py)
pause
