@echo off
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "PY=SCRIPTS\.venv\Scripts\python.exe"
pushd APPLICATION
echo --- calculo & node --test ..\TESTS\motor.test.ts
echo --- tipos & call npx tsc --noEmit
popd
echo --- aplicacao (precisa do Chrome; usa um servidor e um ficheiro de escolhas so para testes)
set "ESCOLHAS=%TEMP%\escolhas_teste.json"
if exist "%ESCOLHAS%" del "%ESCOLHAS%"
set "PORTA=5299"
set "BASE=http://127.0.0.1:5299/"
start "testes" /min node APPLICATION\servir.mjs
timeout /t 2 /nobreak >nul
node TESTS\visita.test.mjs
node TESTS\app.test.mjs
node TESTS\logistica.test.mjs
taskkill /fi "windowtitle eq testes*" /f >nul 2>nul
pause
