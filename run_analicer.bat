@echo off
title Analicer Bot Manager v2.0
color 0A

echo.
echo ========================================
echo    🤖 ANALICER BOT MANAGER v2.0 🤖
echo ========================================
echo.
echo 🚀 Iniciando interfaz de gestión...
echo.

REM Activar entorno virtual
call .\venv\Scripts\activate

REM Instalar dependencias si es necesario
echo 📦 Verificando dependencias...
pip install -r requirements.txt --quiet

echo.
echo ✅ Lanzando Bot Manager...
echo.

REM Ejecutar el gestor del bot
python start_bot_manager.py

echo.
echo ========================================
echo      🛑 ANALICER BOT FINALIZADO
echo ========================================
echo.
pause
