@echo off
title Analicer Bot Manager v2.0

echo.
echo ========================================
echo ANALICER BOT MANAGER v2.0
echo ========================================
echo Bot de Inteligencia de Mercado
echo Analisis BCV y Binance P2P
echo ========================================
echo.

cd /d "%~dp0"

echo Verificando entorno...
if not exist "venv\Scripts\python.exe" (
    echo Error: Entorno virtual no encontrado
    echo Por favor ejecuta setup_environment.bat primero
    pause
    exit /b 1
)

echo Entorno virtual encontrado
echo Iniciando Bot Manager...
echo.

venv\Scripts\python.exe start_bot_manager.py

if errorlevel 1 (
    echo.
    echo Error al iniciar el Bot Manager
    pause
    exit /b 1
)

echo.
echo Bot Manager terminado correctamente
pause
