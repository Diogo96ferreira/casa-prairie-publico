@echo off
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "PY=SCRIPTS\.venv\Scripts\python.exe"
if not exist "%BL%" (echo Blender 5.3 nao encontrado em "%BL%". & pause & exit /b 1)
echo Reconstroi a base de dados, o modelo BIM, o IFC e o GLB a partir dos documentos originais.
for %%s in (02_modelo 03_exportar 04_interferencias 05_inventario 06_validar 07_plantas 08_postos 21_luzes 09_acabamentos 11_documentos) do (echo --- %%s & "%PY%" -X utf8 SCRIPTS\%%s.py || (echo Falhou %%s & pause & exit /b 1))
node SCRIPTS\10_timelapse.ts || (pause & exit /b 1)
pushd APPLICATION & call npm run build & popd
pause
