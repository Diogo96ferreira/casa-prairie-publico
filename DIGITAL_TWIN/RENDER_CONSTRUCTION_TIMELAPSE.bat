@echo off
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "PY=SCRIPTS\.venv\Scripts\python.exe"
if not exist "%BL%" (echo Blender 5.3 nao encontrado em "%BL%". & pause & exit /b 1)
node SCRIPTS\10_timelapse.ts
"%BL%" -b --factory-startup --python BLENDER\obra\obra.py -- obra 1920 1080 32
"%BL%" -b BLENDER\CASA_MASTER.blend --python BLENDER\obra\obra.py -- casa 1920 1080 48
"%PY%" -X utf8 BLENDER\filme\montar.py obra
pause
