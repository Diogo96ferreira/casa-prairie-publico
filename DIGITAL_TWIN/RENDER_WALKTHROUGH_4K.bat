@echo off
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "PY=SCRIPTS\.venv\Scripts\python.exe"
if not exist "%BL%" (echo Blender 5.3 nao encontrado em "%BL%". & pause & exit /b 1)
echo Filme 4K: 4836 imagens, cerca de 11 segundos cada. Podes fechar a janela a qualquer momento: retoma na ultima imagem pronta.
"%BL%" -b BLENDER\CASA_MASTER.blend --python BLENDER\filme\render.py -- 4k 3840 2160 64 .03
"%PY%" -X utf8 BLENDER\filme\montar.py 4k && "%PY%" -X utf8 BLENDER\filme\montar.py 1080 && "%PY%" -X utf8 BLENDER\filme\montar.py som
pause
