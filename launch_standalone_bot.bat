@echo off
title Analicer Bot V2 - Standalone (Modo Conversación)

echo.
echo ========================================
echo  ANALICER BOT V2.1 - STANDALONE
echo  Modo Conversación + Wikipedia + IA
echo ========================================
echo.
echo 🤖 Bot Independiente con:
echo    💬 Modo conversación inteligente
echo    🔍 Integración Wikipedia
echo    📊 Análisis BCV + Binance + Promedio
echo    🪙 Base de conocimientos cripto
echo.
echo COMANDOS:
echo    /bcv     - Análisis completo tasas
echo    /comprar - Vendedores Binance P2P
echo    /vender  - Compradores Binance P2P
echo    /crypto  - Buscar criptomonedas
echo    /help    - Ayuda completa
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

echo 🚀 Iniciando Standalone Bot V2...
echo.

venv\Scripts\python.exe -m src.analicer_telegram.standalone_bot

if errorlevel 1 (
    echo.
    echo ❌ Error al iniciar el bot
    pause
    exit /b 1
)

echo.
echo ✅ Bot detenido correctamente
pause
