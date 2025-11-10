#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analicer Bot Manager - Launcher Principal
Versión: 2.0.0
Script de inicio que verifica el sistema y lanza la interfaz gráfica
"""

import os
import sys
import logging
import subprocess
from pathlib import Path

from analicer_core.config_loader import get_config_path, load_bot_config
from analicer_core.logging_setup import configure_logging

# Configurar logging
launcher_log = Path(__file__).resolve().parent / 'logs' / 'launcher.log'
launcher_log.parent.mkdir(exist_ok=True)
configure_logging(__name__, handlers=[
    logging.FileHandler(launcher_log, encoding='utf-8'),
    logging.StreamHandler()
])
logger = logging.getLogger(__name__)

class BotManagerLauncher:
    """Launcher principal del Bot Manager"""
    
    def __init__(self):
        self.project_dir = Path(__file__).resolve().parent
        self.venv_python = self.project_dir / 'venv' / 'Scripts' / 'python.exe'
        
    def check_system_requirements(self):
        """Verificar requisitos del sistema"""
        logger.info("🔍 Verificando requisitos del sistema...")
        
        # Verificar Python
        if not self.venv_python.exists():
            logger.error("❌ Entorno virtual no encontrado")
            return False
        
        # Verificar archivos principales
        required_modules = [
            get_config_path('bot_config.json'),
            self.project_dir / 'src' / 'analicer_gui' / 'manager_app.py',
            self.project_dir / 'src' / 'analicer_telegram' / 'dynamic_bot.py',
        ]

        for path in required_modules:
            if not path.exists():
                logger.error(f"❌ Archivo requerido no encontrado: {path}")
                return False
        
        # Verificar configuración
        try:
            config = load_bot_config()
            if not config.get('telegram_token'):
                logger.warning("⚠️ Token de Telegram no configurado")
                return False
        except Exception as e:
            logger.error(f"❌ Error al leer configuración: {e}")
            return False
        
        logger.info("✅ Todos los requisitos del sistema están OK")
        return True
    
    def install_dependencies(self):
        """Instalar dependencias si es necesario"""
        logger.info("📦 Verificando dependencias...")
        
        try:
            # Verificar si las dependencias están instaladas
            result = subprocess.run([
                str(self.venv_python), '-c',
                'import telegram, selenium, seleniumwire, customtkinter; print("OK")'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                logger.info("✅ Todas las dependencias están instaladas")
                return True
            
        except Exception:
            pass
        
        # Instalar dependencias
        logger.info("🔧 Instalando dependencias...")
        try:
            subprocess.run([
                str(self.venv_python), '-m', 'pip', 'install',
                'python-telegram-bot', 'selenium', 'selenium-wire',
                'webdriver-manager', 'customtkinter'
            ], check=True, timeout=300)
            
            logger.info("✅ Dependencias instaladas correctamente")
            return True
            
        except subprocess.TimeoutExpired:
            logger.error("❌ Timeout instalando dependencias")
            return False
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Error instalando dependencias: {e}")
            return False
    
    def launch_gui(self):
        """Lanzar la interfaz gráfica"""
        logger.info("🚀 Iniciando Bot Manager GUI...")
        
        try:
            # Lanzar el gestor de bot
            process = subprocess.Popen([
                str(self.venv_python), '-m', 'src.analicer_gui.manager_app'
            ], cwd=str(self.project_dir))
            
            logger.info("✅ Bot Manager GUI iniciado correctamente")
            logger.info(f"📋 PID del proceso: {process.pid}")
            
            return process
            
        except Exception as e:
            logger.error(f"❌ Error al iniciar GUI: {e}")
            return None
    
    def show_welcome_message(self):
        """Mostrar mensaje de bienvenida"""
        print("\n" + "="*60)
        print("🤖 ANALICER BOT MANAGER v2.0")
        print("="*60)
        print("Bot de Inteligencia de Mercado con Interfaz Gráfica")
        print("Desarrollado para análisis BCV y Binance P2P")
        print("="*60)
        print()
    
    def show_usage_instructions(self):
        """Mostrar instrucciones de uso"""
        print("📋 INSTRUCCIONES DE USO:")
        print("1. Se abrirá la interfaz gráfica del Bot Manager")
        print("2. Configura tu token de Telegram si es necesario")
        print("3. Activa/desactiva comandos según tus necesidades")
        print("4. Haz clic en 'Iniciar Bot' para comenzar")
        print("5. El bot estará disponible en Telegram")
        print()
        print("🔧 COMANDOS DISPONIBLES:")
        print("• /bcv - Consultar tasa oficial del BCV")
        print("• /comprar - Analizar vendedores en Binance P2P")
        print("• /vender - Analizar compradores en Binance P2P")
        print()
        print("⚠️  IMPORTANTE:")
        print("• Mantén esta ventana abierta mientras uses el bot")
        print("• Para detener el bot, cierra la interfaz gráfica")
        print("• Los logs se guardan en 'launcher.log'")
        print("="*60)
        print()
    
    def run(self):
        """Ejecutar el launcher"""
        self.show_welcome_message()
        
        # Verificar sistema
        if not self.check_system_requirements():
            logger.error("💥 Falló la verificación del sistema")
            input("Presiona Enter para salir...")
            return False
        
        # Instalar dependencias
        if not self.install_dependencies():
            logger.error("💥 Falló la instalación de dependencias")
            input("Presiona Enter para salir...")
            return False
        
        # Mostrar instrucciones
        self.show_usage_instructions()
        
        # Lanzar GUI
        process = self.launch_gui()
        if not process:
            logger.error("💥 Falló el inicio de la GUI")
            input("Presiona Enter para salir...")
            return False
        
        # Esperar a que termine el proceso
        try:
            logger.info("⏳ Esperando a que termine la aplicación...")
            process.wait()
            logger.info("✅ Aplicación terminada correctamente")
            
        except KeyboardInterrupt:
            logger.info("⏹️ Deteniendo aplicación...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            logger.info("✅ Aplicación detenida")
        
        return True

def main():
    """Función principal"""
    try:
        launcher = BotManagerLauncher()
        success = launcher.run()
        
        if not success:
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"💥 Error crítico: {e}")
        print(f"\n❌ Error crítico: {e}")
        input("Presiona Enter para salir...")
        sys.exit(1)

if __name__ == "__main__":
    main()
