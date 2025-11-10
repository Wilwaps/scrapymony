@echo off
title Analicer Bot v2.0 - FUNCIONANDO

echo.
echo ========================================
echo    ANALICER BOT v2.0 - FUNCIONANDO
echo ========================================
echo.
echo Bot de Telegram con comando /bcv mejorado
echo.
echo COMANDOS DISPONIBLES:
echo /bcv     - Analisis completo (BCV + Binance + Promedio)
echo /comprar - Analisis de vendedores Binance P2P  
echo /vender  - Analisis de compradores Binance P2P
echo /help    - Mostrar ayuda
echo.
echo ========================================
echo El bot esta ACTIVO y funcionando
echo Puedes usar los comandos en Telegram
echo.
echo Para DETENER el bot: Presiona Ctrl+C
echo ========================================
echo.

cd /d "%~dp0"

venv\Scripts\python.exe -m src.analicer_telegram.standalone_bot

echo.
echo Bot detenido.
pause
