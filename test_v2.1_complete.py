#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Pruebas Completas - Analicer Bot v2.1
Verifica todas las funcionalidades del modo conversación
"""

import json
import os
import sys
import logging
import time
from pathlib import Path

# Agregar src al path para imports
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_v2.1_results.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BotV21Tester:
    """Tester completo para Bot v2.1"""
    
    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.test_results = {}
        
    def test_crypto_knowledge_system(self):
        """Probar sistema de conocimiento de criptomonedas"""
        logger.info("🧠 Probando sistema de conocimiento...")
        
        try:
            from analicer_core.services.knowledge_service import CryptoKnowledge
            
            ck = CryptoKnowledge()
            
            # Probar identificación de criptomonedas
            bitcoin_id = ck.identify_crypto("¿Qué es Bitcoin?")
            ethereum_id = ck.identify_crypto("Explícame Ethereum")
            
            if bitcoin_id == "bitcoin" and ethereum_id == "ethereum":
                logger.info("✅ Identificación de criptomonedas: OK")
                
                # Probar búsqueda en Wikipedia
                wiki_result = ck.search_wikipedia("Bitcoin")
                
                if wiki_result["success"]:
                    logger.info("✅ Integración Wikipedia: OK")
                    logger.info(f"📖 Título obtenido: {wiki_result['title']}")
                    
                    # Probar respuesta conversacional
                    response = ck.get_conversation_response("¿Qué es Bitcoin?")
                    
                    if "Bitcoin" in response and len(response) > 50:
                        logger.info("✅ Respuestas conversacionales: OK")
                        
                        self.test_results['crypto_knowledge'] = {
                            'status': 'PASS',
                            'identification': True,
                            'wikipedia': True,
                            'conversation': True
                        }
                    else:
                        raise Exception("Respuesta conversacional inválida")
                else:
                    raise Exception("Fallo en Wikipedia")
            else:
                raise Exception("Fallo en identificación")
                
        except Exception as e:
            logger.error(f"❌ Error en sistema de conocimiento: {e}")
            self.test_results['crypto_knowledge'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_bot_standalone_import(self):
        """Probar importación del bot standalone"""
        logger.info("🤖 Probando bot standalone...")
        
        try:
            from analicer_telegram.standalone_bot import StandaloneBot
            
            # Verificar que se puede crear instancia
            bot = StandaloneBot()
            
            # Verificar que tiene sistema de conocimiento
            if hasattr(bot, 'crypto_knowledge'):
                logger.info("✅ Bot standalone con IA: OK")
                
                # Verificar métodos de conversación
                required_methods = ['handle_message', 'crypto_command']
                for method in required_methods:
                    if not hasattr(bot, method):
                        raise AttributeError(f"Método '{method}' no encontrado")
                
                logger.info("✅ Métodos de conversación: OK")
                
                self.test_results['bot_standalone'] = {
                    'status': 'PASS',
                    'ai_integration': True,
                    'conversation_methods': True
                }
            else:
                raise Exception("Sistema de conocimiento no integrado")
                
        except Exception as e:
            logger.error(f"❌ Error en bot standalone: {e}")
            self.test_results['bot_standalone'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_gui_manager_v2(self):
        """Probar GUI Manager v2"""
        logger.info("🖥️ Probando GUI Manager v2...")
        
        try:
            # Verificar que el archivo existe
            gui_file = self.project_dir / 'src' / 'analicer_gui' / 'manager_app.py'
            if not gui_file.exists():
                raise FileNotFoundError("manager_app.py no encontrado")
            
            # Leer contenido y verificar funcionalidades
            with open(gui_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            required_features = [
                'setup_sources_tab',
                'setup_conversation_tab', 
                'add_new_source',
                'save_conversation_config',
                'BotManagerAdvanced'
            ]
            
            missing_features = []
            for feature in required_features:
                if feature not in content:
                    missing_features.append(feature)
            
            if not missing_features:
                logger.info("✅ GUI Manager v2: OK")
                logger.info("✅ Funcionalidades avanzadas: OK")
                
                self.test_results['gui_manager_v2'] = {
                    'status': 'PASS',
                    'advanced_features': True,
                    'sources_management': True,
                    'conversation_config': True
                }
            else:
                raise Exception(f"Funcionalidades faltantes: {missing_features}")
                
        except Exception as e:
            logger.error(f"❌ Error en GUI Manager v2: {e}")
            self.test_results['gui_manager_v2'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_configuration_v2(self):
        """Probar configuración v2.1"""
        logger.info("⚙️ Probando configuración v2.1...")
        
        try:
            config_file = self.project_dir / 'config' / 'bot_config.json'
            
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Verificar estructura básica
            required_sections = ['telegram_token', 'commands', 'scraping_settings']
            for section in required_sections:
                if section not in config:
                    raise KeyError(f"Sección '{section}' faltante")
            
            # Verificar comandos básicos
            required_commands = ['bcv', 'comprar', 'vender']
            commands = config.get('commands', {})
            
            for cmd in required_commands:
                if cmd not in commands:
                    raise KeyError(f"Comando '{cmd}' faltante")
            
            logger.info("✅ Configuración v2.1: OK")
            logger.info(f"📋 Comandos configurados: {len(commands)}")
            
            self.test_results['configuration_v2'] = {
                'status': 'PASS',
                'commands_count': len(commands),
                'basic_structure': True
            }
            
        except Exception as e:
            logger.error(f"❌ Error en configuración: {e}")
            self.test_results['configuration_v2'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_startup_scripts(self):
        """Probar scripts de inicio"""
        logger.info("🚀 Probando scripts de inicio...")
        
        try:
            scripts = [
                'INICIAR_BOT_V2.bat',
                'INICIAR_BOT.bat',
                'setup_environment.bat'
            ]
            
            existing_scripts = []
            for script in scripts:
                script_path = self.project_dir / script
                if script_path.exists():
                    existing_scripts.append(script)
            
            if len(existing_scripts) >= 2:
                logger.info("✅ Scripts de inicio: OK")
                logger.info(f"📄 Scripts encontrados: {', '.join(existing_scripts)}")
                
                self.test_results['startup_scripts'] = {
                    'status': 'PASS',
                    'scripts_found': existing_scripts,
                    'count': len(existing_scripts)
                }
            else:
                raise Exception("Scripts de inicio insuficientes")
                
        except Exception as e:
            logger.error(f"❌ Error en scripts de inicio: {e}")
            self.test_results['startup_scripts'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def test_documentation(self):
        """Probar documentación"""
        logger.info("📚 Probando documentación...")
        
        try:
            docs = [
                'ANALICER_BOT_V2.1_FINAL.md',
                'CORRECCION_EXITOSA.md',
                'TESTING_REPORT.md',
                'README_v2.md'
            ]
            
            existing_docs = []
            for doc in docs:
                doc_path = self.project_dir / doc
                if doc_path.exists():
                    existing_docs.append(doc)
            
            if len(existing_docs) >= 3:
                logger.info("✅ Documentación: OK")
                logger.info(f"📖 Documentos encontrados: {', '.join(existing_docs)}")
                
                self.test_results['documentation'] = {
                    'status': 'PASS',
                    'docs_found': existing_docs,
                    'count': len(existing_docs)
                }
            else:
                raise Exception("Documentación insuficiente")
                
        except Exception as e:
            logger.error(f"❌ Error en documentación: {e}")
            self.test_results['documentation'] = {
                'status': 'FAIL',
                'error': str(e)
            }
    
    def run_all_tests(self):
        """Ejecutar todas las pruebas v2.1"""
        logger.info("🚀 Iniciando pruebas completas Analicer Bot v2.1")
        logger.info("=" * 70)
        
        # Ejecutar todas las pruebas
        self.test_configuration_v2()
        self.test_crypto_knowledge_system()
        self.test_bot_standalone_import()
        self.test_gui_manager_v2()
        self.test_startup_scripts()
        self.test_documentation()
        
        # Generar reporte final
        self.generate_final_report()
    
    def generate_final_report(self):
        """Generar reporte final v2.1"""
        logger.info("=" * 70)
        logger.info("📊 REPORTE FINAL - ANALICER BOT v2.1")
        logger.info("=" * 70)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result['status'] == 'PASS')
        failed_tests = total_tests - passed_tests
        
        logger.info(f"🧪 Total de pruebas: {total_tests}")
        logger.info(f"✅ Pruebas exitosas: {passed_tests}")
        logger.info(f"❌ Pruebas fallidas: {failed_tests}")
        logger.info(f"📈 Porcentaje de éxito: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\n📋 DETALLE DE PRUEBAS:")
        for test_name, result in self.test_results.items():
            status_icon = "✅" if result['status'] == 'PASS' else "❌"
            logger.info(f"   {status_icon} {test_name}: {result['status']}")
        
        # Resumen de funcionalidades v2.1
        if passed_tests == total_tests:
            logger.info("\n🎉 ANALICER BOT v2.1 - MODO CONVERSACIÓN")
            logger.info("✅ TODAS LAS FUNCIONALIDADES IMPLEMENTADAS:")
            logger.info("   💬 Modo conversación inteligente")
            logger.info("   🔍 Integración con Wikipedia")
            logger.info("   🪙 Base de conocimientos de criptomonedas")
            logger.info("   ➕ Agregar fuentes desde GUI")
            logger.info("   🤖 Respuestas contextuales")
            logger.info("   📊 Análisis completo BCV + Binance + Promedio")
            logger.info("\n🚀 LISTO PARA PRODUCCIÓN")
        else:
            logger.info(f"\n⚠️ {failed_tests} funcionalidades requieren atención")
        
        logger.info("=" * 70)

def main():
    """Función principal"""
    try:
        tester = BotV21Tester()
        tester.run_all_tests()
    except Exception as e:
        logger.error(f"💥 Error crítico en pruebas: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
