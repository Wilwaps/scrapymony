@echo off
title Analicer Bot - Telegram

echo.
echo ========================================
echo ANALICER BOT - TELEGRAM
echo ========================================
echo Bot con comando /bcv mejorado
echo BCV + Binance + Promedio
echo ========================================
echo.

cd /d "%~dp0"

echo Verificando entorno...
if not exist "venv\Scripts\python.exe" (
    echo Error: Entorno virtual no encontrado
    echo Ejecuta setup_environment.bat primero
    pause
    exit /b 1
)

echo Iniciando bot de Telegram...
echo.
echo COMANDOS DISPONIBLES:
echo /bcv - Analisis completo (BCV + Binance + Promedio)
echo /comprar - Analisis de vendedores Binance P2P
echo /vender - Analisis de compradores Binance P2P
echo.
echo Para detener el bot, presiona Ctrl+C
echo ========================================
echo.

venv\Scripts\python.exe -m src.analicer_telegram.dynamic_bot

pause
