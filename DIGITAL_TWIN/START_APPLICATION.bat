@echo off
setlocal
cd /d "%~dp0"
set "BL=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "PY=SCRIPTS\.venv\Scripts\python.exe"
where node >nul 2>nul || (echo Falta o Node.js 22 ou mais recente. & pause & exit /b 1)
if not exist APPLICATION\dist\index.html (pushd APPLICATION & call npm install & call npm run build & popd)
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:5200"
echo Deixa esta janela aberta enquanto usas a aplicacao. Fecha-a para terminar.
node APPLICATION\servir.mjs
pause
