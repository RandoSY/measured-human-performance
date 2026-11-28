@echo off
cd /d "%~dp0"
python -m platformio run -e m5stack-sticks3
if errorlevel 1 exit /b 1
python -m platformio run -e m5stack-sticks3 -t upload
if errorlevel 1 exit /b 1
pause
