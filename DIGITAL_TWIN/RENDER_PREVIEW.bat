@echo off
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "PY=SCRIPTS\.venv\Scripts\python.exe"
if not exist "%BL%" (echo Blender 5.3 nao encontrado em "%BL%". & pause & exit /b 1)
"%BL%" -b BLENDER\CASA_MASTER.blend --python BLENDER\filme\render.py -- previa 1280 720 24 .06
"%PY%" -X utf8 BLENDER\filme\montar.py previa
pause
