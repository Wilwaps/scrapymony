#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot Telegram Independiente - Versión Corregida
Ejecuta el bot sin conflictos de event loop
"""

import os
import sys
import logging
import subprocess
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_bot():
    """Ejecutar el bot de forma independiente"""
    project_dir = Path(__file__).parent
    bot_script = project_dir / 'telegram_bot_dynamic.py'
    venv_python = project_dir / 'venv' / 'Scripts' / 'python.exe'
    
    if not venv_python.exists():
        logger.error("❌ Entorno virtual no encontrado")
        return False
    
    if not bot_script.exists():
        logger.error("❌ Script del bot no encontrado")
        return False
    
    logger.info("🚀 Iniciando bot de Telegram...")
    logger.info("📋 Comandos disponibles:")
    logger.info("   • /bcv - Análisis completo de tasas (BCV + Binance + Promedio)")
    logger.info("   • /comprar - Análisis de vendedores Binance P2P")
    logger.info("   • /vender - Análisis de compradores Binance P2P")
    logger.info("")
    logger.info("⚠️  Para detener el bot, presiona Ctrl+C")
    logger.info("=" * 60)
    
    try:
        # Ejecutar el bot en un proceso separado
        result = subprocess.run([
            str(venv_python),
            str(bot_script)
        ], cwd=str(project_dir))
        
        if result.returncode == 0:
            logger.info("✅ Bot terminado correctamente")
        else:
            logger.error(f"❌ Bot terminó con error (código: {result.returncode})")
        
        return result.returncode == 0
        
    except KeyboardInterrupt:
        logger.info("⏹️ Bot detenido por el usuario")
        return True
    except Exception as e:
        logger.error(f"❌ Error ejecutando bot: {e}")
        return False

if __name__ == "__main__":
    success = run_bot()
    if not success:
        input("Presiona Enter para salir...")
        sys.exit(1)
