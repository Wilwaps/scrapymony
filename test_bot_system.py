#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Pruebas para el Bot Manager 2.0
Verifica que todos los componentes funcionen correctamente
"""

import json
import logging
import sys
import time
from pathlib import Path

# Agregar src al path para imports
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from analicer_core.config_loader import get_config_path, load_bot_config
from analicer_core.logging_setup import configure_logging

TEST_LOG = Path(__file__).resolve().parent / 'logs' / 'test_results.log'
TEST_LOG.parent.mkdir(exist_ok=True)
logger = configure_logging(__name__, handlers=[
    logging.FileHandler(TEST_LOG, encoding='utf-8'),
    logging.StreamHandler()
])

class BotSystemTester:
    """Clase para probar todos los componentes del sistema"""
    
    def __init__(self):
        self.project_dir = Path(__file__).resolve().parent
        self.config_file = get_config_path('bot_config.json')
        self.test_results = {}
        
    def test_config_loading(self):
        """Prueba la carga de configuración"""
        logger.info("🔧 Probando carga de configuración...")
        
        try:
            if not self.config_file.exists():
                raise FileNotFoundError(f"Archivo de configuración no encontrado: {self.config_file}")

            config = load_bot_config()
            
            # Verificar estructura básica
            required_keys = ['telegram_token', 'commands', 'scraping_settings']
            for key in required_keys:
                if key not in config:
                    raise KeyError(f"Clave requerida '{key}' no encontrada en configuración")
            
            # Verificar comandos
            commands = config['commands']
            if not commands:
                raise ValueError("No hay comandos configurados")
            
            active_commands = [cmd for cmd, data in commands.items() if data.get('active', False)]
            logger.info(f"✅ Configuración cargada correctamente")
            logger.info(f"📋 Comandos activos: {', '.join(active_commands)}")
            
            self.test_results['config_loading'] = {
                'status': 'PASS',
                'commands_count': len(commands),
                'active_commands': len(active_commands),
                'commands': list(commands.keys())
            }
            
        except Exception as e:
            logger.error(f"❌ Error en carga de configuración: {e}")
            self.test_results['config_loading'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_dynamic_bot_import(self):
        """Prueba la importación del bot dinámico"""
        logger.info("🤖 Probando importación del bot dinámico...")
        
        try:
            from analicer_telegram.dynamic_bot import DynamicBotEngine

            bot_engine = DynamicBotEngine()
            required_methods = ['build_command_handler', 'register_commands', 'run']
            for method in required_methods:
                if not hasattr(bot_engine, method):
                    raise AttributeError(f"Método '{method}' no encontrado en DynamicBotEngine")

            logger.info("✅ Bot dinámico importado correctamente")
            self.test_results['dynamic_bot_import'] = {
                'status': 'PASS',
                'methods_found': required_methods
            }

        except Exception as e:
            logger.error(f"❌ Error en importación del bot dinámico: {e}")
            self.test_results['dynamic_bot_import'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_bot_manager_import(self):
        """Prueba la importación del gestor de bot"""
        logger.info("🖥️ Probando importación del gestor de bot...")
        
        try:
            from analicer_gui.manager_app import BotManagerAdvanced

            if not issubclass(BotManagerAdvanced, object):
                raise TypeError("BotManagerAdvanced no es una clase válida")

            logger.info("✅ Gestor de bot importado correctamente")
            self.test_results['bot_manager_import'] = {
                'status': 'PASS'
            }

        except Exception as e:
            logger.error(f"❌ Error en importación del gestor de bot: {e}")
            self.test_results['bot_manager_import'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_dependencies(self):
        """Prueba que todas las dependencias estén instaladas"""
        logger.info("📦 Probando dependencias...")
        
        required_packages = [
            'telegram',
            'selenium',
            'seleniumwire',
            'webdriver_manager',
            'customtkinter',
            'requests'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package)
                logger.info(f"✅ {package} - OK")
            except ImportError:
                logger.error(f"❌ {package} - FALTA")
                missing_packages.append(package)
        
        if missing_packages:
            self.test_results['dependencies'] = {
                'status': 'FAIL',
                'missing_packages': missing_packages
            }
        else:
            self.test_results['dependencies'] = {
                'status': 'PASS',
                'all_packages_found': True
            }
    
    def test_file_structure(self):
        """Prueba que todos los archivos necesarios existan"""
        logger.info("📁 Probando estructura de archivos...")
        
        required_files = [
            get_config_path('bot_config.json'),
            self.project_dir / 'src' / 'analicer_telegram' / 'dynamic_bot.py',
            self.project_dir / 'src' / 'analicer_gui' / 'manager_app.py',
            self.project_dir / 'requirements.txt'
        ]
        
        missing_files = []
        
        for path in required_files:
            if path.exists():
                logger.info(f"✅ {path} - OK")
            else:
                logger.error(f"❌ {path} - FALTA")
                missing_files.append(str(path))
        
        if missing_files:
            self.test_results['file_structure'] = {
                'status': 'FAIL',
                'missing_files': missing_files
            }
        else:
            self.test_results['file_structure'] = {
                'status': 'PASS',
                'all_files_found': True
            }
    
    def run_all_tests(self):
        """Ejecuta todas las pruebas"""
        logger.info("🚀 Iniciando pruebas del sistema Bot Manager 2.0")
        logger.info("=" * 60)
        
        # Ejecutar todas las pruebas
        self.test_file_structure()
        self.test_dependencies()
        self.test_config_loading()
        self.test_dynamic_bot_import()
        self.test_bot_manager_import()
        
        # Generar reporte final
        self.generate_report()
    
    def generate_report(self):
        """Genera un reporte final de las pruebas"""
        logger.info("=" * 60)
        logger.info("📊 REPORTE FINAL DE PRUEBAS")
        logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result['status'] == 'PASS')
        failed_tests = total_tests - passed_tests
        
        logger.info(f"Total de pruebas: {total_tests}")
        logger.info(f"Pruebas exitosas: {passed_tests}")
        logger.info(f"Pruebas fallidas: {failed_tests}")
        logger.info(f"Porcentaje de éxito: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            logger.info("\n❌ PRUEBAS FALLIDAS:")
            for test_name, result in self.test_results.items():
                if result['status'] == 'FAIL':
                    logger.info(f"  - {test_name}: {result.get('error', 'Error desconocido')}")
        
        # Guardar reporte en JSON
        report_file = self.project_dir / 'test_report.json'
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'summary': {
                    'total_tests': total_tests,
                    'passed_tests': passed_tests,
                    'failed_tests': failed_tests,
                    'success_rate': (passed_tests/total_tests)*100
                },
                'detailed_results': self.test_results
            }, f, indent=2, ensure_ascii=False)
        
        logger.info(f"\n📄 Reporte detallado guardado en: {report_file}")
        
        if failed_tests == 0:
            logger.info("\n🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!")
            return True
        else:
            logger.info(f"\n⚠️ {failed_tests} pruebas fallaron. Revisar errores arriba.")
            return False

if __name__ == "__main__":
    tester = BotSystemTester()
    success = tester.run_all_tests()
    
    # Código de salida para scripts
    sys.exit(0 if success else 1)
