@echo off
title Analicer Bot v2.1 - Modo Conversacion

echo.
echo ========================================
echo    ANALICER BOT v2.1 - MODO CONVERSACION
echo ========================================
echo.
echo Bot de Telegram con IA y Wikipedia
echo.
echo NUEVAS FUNCIONALIDADES:
echo - Modo conversacion inteligente
echo - Integracion con Wikipedia
echo - Base de conocimientos de criptomonedas
echo - Agregar fuentes personalizadas
echo.
echo COMANDOS DISPONIBLES:
echo /bcv     - Analisis completo (BCV + Binance + Promedio)
echo /comprar - Analisis de vendedores Binance P2P  
echo /vender  - Analisis de compradores Binance P2P
echo /crypto  - Busqueda de criptomonedas
echo /help    - Mostrar ayuda
echo.
echo CONVERSACION:
echo Ahora puedes preguntarle directamente:
echo "Que es Bitcoin?"
echo "Explicame Ethereum"
echo "Cuanto vale el USDT?"
echo.
echo ========================================
echo El bot esta ACTIVO y funcionando
echo Puedes usar comandos y conversar en Telegram
echo.
echo Para DETENER el bot: Presiona Ctrl+C
echo ========================================
echo.

cd /d "%~dp0"

venv\Scripts\python.exe -m src.analicer_telegram.standalone_bot

echo.
echo Bot detenido.
pause
