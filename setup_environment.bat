@echo off
chcp 65001 >nul
title Configuración Inicial - Analicer Bot Manager

echo.
echo ========================================
echo 🔧 CONFIGURACIÓN INICIAL
echo Analicer Bot Manager v2.0
echo ========================================
echo.

cd /d "%~dp0"

echo 🐍 Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no está instalado o no está en PATH
    echo Por favor instala Python 3.11+ desde python.org
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python %PYTHON_VERSION% encontrado

echo.
echo 📦 Creando entorno virtual...
if exist "venv" (
    echo ⚠️  Entorno virtual ya existe, eliminando...
    rmdir /s /q "venv"
)

python -m venv venv
if errorlevel 1 (
    echo ❌ Error creando entorno virtual
    pause
    exit /b 1
)

echo ✅ Entorno virtual creado

echo.
echo 📥 Instalando dependencias...
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Error instalando dependencias básicas
    pause
    exit /b 1
)

echo.
echo 🤖 Instalando dependencias del bot...
venv\Scripts\python.exe -m pip install python-telegram-bot selenium selenium-wire webdriver-manager customtkinter

if errorlevel 1 (
    echo ❌ Error instalando dependencias del bot
    pause
    exit /b 1
)

echo ✅ Todas las dependencias instaladas

echo.
echo 🔧 Verificando configuración...
if not exist "bot_config.json" (
    echo ⚠️  Archivo de configuración no encontrado
    echo Copiando configuración de ejemplo...
    copy "bot_config_example.json" "bot_config.json" >nul
    if errorlevel 1 (
        echo ❌ Error copiando configuración
        pause
        exit /b 1
    )
    echo ✅ Configuración de ejemplo copiada
    echo.
    echo ⚠️  IMPORTANTE: Edita bot_config.json y agrega tu token de Telegram
)

echo.
echo 🧪 Ejecutando pruebas del sistema...
venv\Scripts\python.exe test_bot_system.py
if errorlevel 1 (
    echo ❌ Algunas pruebas fallaron
    echo Revisa los logs para más detalles
) else (
    echo ✅ Todas las pruebas pasaron
)

echo.
echo ========================================
echo ✅ CONFIGURACIÓN COMPLETADA
echo ========================================
echo.
echo 📋 PRÓXIMOS PASOS:
echo 1. Edita bot_config.json con tu token de Telegram
echo 2. Ejecuta start_analicer.bat para iniciar el bot
echo 3. Usa la interfaz gráfica para gestionar el bot
echo.
echo 🔗 OBTENER TOKEN DE TELEGRAM:
echo 1. Habla con @BotFather en Telegram
echo 2. Usa /newbot para crear un nuevo bot
echo 3. Copia el token y pégalo en bot_config.json
echo.
echo ========================================
pause
