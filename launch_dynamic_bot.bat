@echo off
title Analicer Bot V2 - Dynamic (Comandos Dinámicos)

echo.
echo ========================================
echo  ANALICER BOT V2 - DYNAMIC ENGINE
echo  Sistema de Comandos Dinámicos
echo ========================================
echo.
echo 🔧 Bot Dinámico con:
echo    ⚡ Comandos desde configuración JSON
echo    📊 Scrapers modulares
echo    🔄 Recarga en caliente (/reload)
echo    🎯 Comandos personalizables
echo.
echo COMANDOS PREDEFINIDOS:
echo    /bcv     - Análisis completo tasas
echo    /comprar - Vendedores Binance P2P
echo    /vender  - Compradores Binance P2P
echo    /reload  - Recargar configuración
echo.
echo ========================================
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo ❌ Error: Entorno virtual no encontrado
    echo Por favor ejecuta setup_environment.bat primero
    pause
    exit /b 1
)

echo 🚀 Iniciando Dynamic Bot V2...
echo.

venv\Scripts\python.exe -m src.analicer_telegram.dynamic_bot

if errorlevel 1 (
    echo.
    echo ❌ Error al iniciar el bot
    pause
    exit /b 1
)

echo.
echo ✅ Bot detenido correctamente
pause
