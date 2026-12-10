@echo off
setlocal

rem Ir a la carpeta del proyecto (donde esta este .bat)
cd /d "%~dp0"

rem Silenciar logs de TensorFlow
set TF_CPP_MIN_LOG_LEVEL=2
set TF_ENABLE_ONEDNN_OPTS=0

echo Levantando el backend (Flask + modelo)...
start "TP Final - Backend" cmd /k "cd /d "%~dp0backend" && py -3.12 app.py"

rem Esperar a que el servidor arranque
timeout /t 4 /nobreak >nul

echo Abriendo el navegador...
start "" "http://127.0.0.1:5000"

echo.
echo Si el navegador muestra error, espera unos segundos y recarga (F5).
echo Para detener el servidor: cerra la ventana "TP Final - Backend".
pause