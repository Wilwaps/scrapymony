#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram Bot Dynamic - Motor Dinámico del Analicer Bot
Versión: 2.0.0
Carga comandos dinámicamente desde configuración JSON
"""

import logging
import asyncio
import re
import time
import json
import gzip
from datetime import datetime
from typing import Dict, Any, Optional

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from selenium import webdriver
from seleniumwire import webdriver as wire_webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Configuración de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DynamicBotEngine:
    """Motor dinámico del bot que carga comandos desde configuración"""
    
    def __init__(self):
        self.config = self.load_config()
        self.application = None
        self.scrapers = {
            'bcv': self.scrape_bcv,
            'binance_buy': self.scrape_binance_buy,
            'binance_sell': self.scrape_binance_sell,
            'generic': self.scrape_generic
        }
        
    def load_config(self) -> Dict[str, Any]:
        """Cargar configuración desde archivo JSON"""
        try:
            with open('bot_config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
                logger.info("✅ Configuración cargada correctamente")
                return config
        except FileNotFoundError:
            logger.error("❌ Archivo bot_config.json no encontrado")
            raise Exception("Configuración no encontrada. Ejecuta primero bot_manager.py")
        except json.JSONDecodeError as e:
            logger.error(f"❌ Error al parsear configuración: {e}")
            raise Exception("Configuración JSON inválida")
    
    def escape_markdown_v2(self, text: str) -> str:
        """Escapar caracteres especiales para MarkdownV2"""
        escape_chars = r'_*[]()~`>#+-=|{}.!'
        return re.sub(f'([\\{re.escape(escape_chars)}])', r'\\\1', text)
    
    def get_chrome_options(self) -> webdriver.ChromeOptions:
        """Obtener opciones de Chrome configuradas"""
        options = webdriver.ChromeOptions()
        
        # Configuración desde JSON
        scraping_settings = self.config.get('scraping_settings', {})
        
        if scraping_settings.get('headless', True):
            options.add_argument('--headless')
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--log-level=3')
        
        user_agent = scraping_settings.get('user_agent', 
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        options.add_argument(f'user-agent={user_agent}')
        
        return options
    
    def scrape_bcv(self) -> Dict[str, Any]:
        """Scraper especializado para BCV (mantiene funcionalidad original)"""
        logger.info("🏦 Iniciando scraper para BCV...")
        
        options = self.get_chrome_options()
        driver = None
        
        try:
            service = ChromeService(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            driver.get("https://www.bcv.org.ve/")
            
            timeout = self.config.get('scraping_settings', {}).get('timeout', 30)
            wait = WebDriverWait(driver, timeout)
            
            # Esperar a que el elemento esté presente
            usd_element = wait.until(EC.presence_of_element_located((By.ID, 'dolar')))
            content = usd_element.text
            
            logger.info("✅ BCV scrapeado exitosamente")
            return {"success": True, "text": content, "source": "BCV"}
            
        except Exception as e:
            logger.error(f"❌ Error scrapeando BCV: {e}")
            return {"success": False, "error": f"Error durante el scraping del BCV: {e}"}
        finally:
            if driver:
                driver.quit()
    
    def scrape_binance_buy(self) -> Dict[str, Any]:
        """Scraper para Binance P2P (comprar) - mantiene funcionalidad original"""
        return self.scrape_binance_api('buy')
    
    def scrape_binance_sell(self) -> Dict[str, Any]:
        """Scraper para Binance P2P (vender) - mantiene funcionalidad original"""
        return self.scrape_binance_api('sell')
    
    def scrape_binance_api(self, trade_type: str) -> Dict[str, Any]:
        """Motor de scraping para Binance P2P (funcionalidad original preservada)"""
        url = f"https://p2p.binance.com/es/trade/{trade_type}/USDT?fiat=VES"
        logger.info(f"🔄 Iniciando interceptor para Binance P2P ({trade_type.upper()})...")
        
        options = wire_webdriver.ChromeOptions()
        scraping_settings = self.config.get('scraping_settings', {})
        
        if scraping_settings.get('headless', True):
            options.add_argument('--headless')
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--log-level=3')
        
        user_agent = scraping_settings.get('user_agent', 
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        options.add_argument(f'user-agent={user_agent}')
        
        driver = None
        try:
            service = ChromeService(ChromeDriverManager().install())
            driver = wire_webdriver.Chrome(service=service, options=options)
            driver.get(url)
            
            timeout = scraping_settings.get('timeout', 30)
            request = driver.wait_for_request('/bapi/c2c/v2/friendly/c2c/adv/search', timeout=timeout)
            
            if not (request and request.response):
                return {"success": False, "error": "No se interceptó respuesta de la API."}

            if 'gzip' in request.response.headers.get('Content-Encoding', ''):
                decompressed_body = gzip.decompress(request.response.body)
                response_text = decompressed_body.decode('utf-8')
            else:
                response_text = request.response.body.decode('utf-8')
            
            data = json.loads(response_text)
            if data.get("success") and data.get("data") is not None:
                logger.info(f"✅ Binance P2P ({trade_type}) scrapeado exitosamente")
                return {"success": True, "data": data["data"], "source": f"Binance P2P {trade_type}"}
            
            return {"success": False, "error": "La respuesta de la API no fue exitosa."}

        except Exception as e:
            logger.error(f"❌ Error interceptando Binance P2P ({trade_type}): {e}")
            return {"success": False, "error": f"Error interceptando la API de Binance: {e}"}
        finally:
            if driver:
                driver.quit()
    
    def scrape_generic(self, url: str, selector: str) -> Dict[str, Any]:
        """Scraper genérico para sitios web configurables"""
        logger.info(f"🌐 Scrapeando sitio genérico: {url}")
        
        options = self.get_chrome_options()
        driver = None
        
        try:
            service = ChromeService(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            driver.get(url)
            
            timeout = self.config.get('scraping_settings', {}).get('timeout', 30)
            wait = WebDriverWait(driver, timeout)
            
            # Intentar encontrar el elemento
            try:
                if selector.startswith('#'):
                    # ID selector
                    element = wait.until(EC.presence_of_element_located((By.ID, selector[1:])))
                elif selector.startswith('.'):
                    # Class selector
                    element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, selector[1:])))
                else:
                    # CSS selector genérico
                    element = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                
                content = element.text.strip()
                
                if content:
                    logger.info(f"✅ Scraping genérico exitoso: {url}")
                    return {"success": True, "text": content, "source": url}
                else:
                    return {"success": False, "error": "Elemento encontrado pero sin contenido"}
                    
            except Exception as e:
                logger.warning(f"⚠️ Selector específico falló, intentando obtener texto de la página")
                # Fallback: obtener texto general de la página
                body = driver.find_element(By.TAG_NAME, "body")
                content = body.text[:500]  # Primeros 500 caracteres
                
                if content:
                    return {"success": True, "text": content, "source": url, "fallback": True}
                else:
                    return {"success": False, "error": "No se pudo extraer contenido"}
            
        except Exception as e:
            logger.error(f"❌ Error en scraping genérico ({url}): {e}")
            return {"success": False, "error": f"Error durante el scraping: {e}"}
        finally:
            if driver:
                driver.quit()
    
    def process_bcv_request(self) -> str:
        """Procesar solicitud BCV con datos adicionales (Binance y Promedio)"""
        # Obtener datos del BCV
        bcv_result = self.scrape_bcv()
        if not bcv_result['success']:
            return f"❌ Error consultando BCV: {bcv_result['error']}"
        
        # Extraer tasa BCV
        match = re.search(r'(\d+,\d+)', bcv_result['text'])
        if not match:
            return "❌ No se pudo encontrar la tasa del USD en la página del BCV."
        
        bcv_rate_text = match.group(1).replace(',', '.')
        try:
            bcv_rate = float(bcv_rate_text)
        except ValueError:
            return "❌ Error procesando tasa del BCV."
        
        # Obtener datos de Binance P2P (compradores - para referencia de precio)
        binance_result = self.scrape_binance_api('sell')  # Usar 'sell' para obtener precios de compradores
        binance_rate = None
        
        if binance_result['success'] and binance_result['data']:
            ads = binance_result['data']
            # Filtrar anuncios con más de 100 transacciones
            relevant_ads = [ad for ad in ads if int(ad['advertiser']['monthOrderCount']) >= 100]
            
            if len(relevant_ads) >= 2:
                # Tomar el SEGUNDO anuncio (índice 1) para evitar anuncios promocionados
                # El primer anuncio suele ser promocionado y más caro
                second_ad = relevant_ads[1]
                binance_rate = float(second_ad['adv']['price'])
                
                logger.info(f"💰 Binance: Usando 2do anuncio (evitando promocionado) - Precio: {binance_rate:.2f}")
            elif len(relevant_ads) == 1:
                # Si solo hay un anuncio, usarlo como fallback
                binance_rate = float(relevant_ads[0]['adv']['price'])
                logger.warning("⚠️ Solo 1 anuncio disponible, usando ese precio")
        
        # Calcular promedio general
        if binance_rate:
            average_rate = (bcv_rate + binance_rate) / 2
            
            # Formatear mensaje completo
            bcv_formatted = f"{bcv_rate:.2f}".replace('.', ',')
            binance_formatted = f"{binance_rate:.2f}".replace('.', ',')
            average_formatted = f"{average_rate:.2f}".replace('.', ',')
            
            message = f"""💰 *Análisis de Tasas USD/VES*

🏦 *BCV:* Bs\\. {self.escape_markdown_v2(bcv_formatted)}
📊 *Binance:* Bs\\. {self.escape_markdown_v2(binance_formatted)}
📈 *Promedio:* Bs\\. {self.escape_markdown_v2(average_formatted)}

_Binance: 2do anuncio \\(evita promocionados\\)_
_Promedio: Media entre BCV y Binance_"""
            
            return message
        else:
            # Si no hay datos de Binance, mostrar solo BCV
            bcv_formatted = f"{bcv_rate:.2f}".replace('.', ',')
            return f"💵 *USD Oficial BCV:* Bs\\. {self.escape_markdown_v2(bcv_formatted)}\n\n⚠️ _Datos de Binance no disponibles_"
    
    def process_binance_request(self, trade_type: str) -> str:
        """Procesar solicitud Binance (funcionalidad original mejorada)"""
        result = self.scrape_binance_api(trade_type)
        if not result['success']:
            return f"❌ Error: {result['error']}"

        all_ads = result.get("data", [])
        if not all_ads:
            return f"❌ No se encontraron anuncios de {'venta' if trade_type == 'buy' else 'compra'}."

        # Filtro de calidad: más de 100 transacciones
        relevant_ads = [ad for ad in all_ads if int(ad['advertiser']['monthOrderCount']) >= 100]
        if not relevant_ads:
            return f"❌ No se encontraron {'vendedores' if trade_type == 'buy' else 'compradores'} con volumen suficiente (≥100 transacciones)."

        # Encontrar extremos
        lowest = min(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))
        highest = max(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))

        def format_ad(ad_data, title):
            adv = ad_data['adv']
            advertiser = ad_data['advertiser']
            
            safe_name = self.escape_markdown_v2(advertiser['nickName'])
            safe_price = self.escape_markdown_v2(f"{float(adv['price']):.2f}")
            safe_methods = self.escape_markdown_v2(', '.join([m['payType'] for m in adv['tradeMethods']]))
            transactions = advertiser['monthOrderCount']
            link = f"https://c2c.binance.com/es/advertiserDetail?advertiserNo={advertiser['userNo']}"

            role = "Anunciante" if trade_type == 'buy' else "Comprador"
            return (
                f"*{title}*\n"
                f"👤 *{role}:* {safe_name}\n"
                f"📈 *{'Precio' if trade_type == 'buy' else 'Tasa'}:* {safe_price} VES\n"
                f"📊 *Transacciones:* {transactions} órdenes\n"
                f"💳 *{'Métodos de Pago' if trade_type == 'buy' else 'Recibe por'}:* {safe_methods}\n"
                f"🔗 [Ver Anuncio]({link})"
            )

        if trade_type == 'buy':
            title_h = self.escape_markdown_v2("📈 Vendedor con el PRECIO MÁS ALTO (para COMPRAR)")
            title_l = self.escape_markdown_v2("📉 Vendedor con el PRECIO MÁS BAJO (para COMPRAR)")
        else:
            title_h = "📈 Comprador que PAGA MÁS"
            title_l = "📉 Comprador que PAGA MENOS"

        highest_f = format_ad(highest, title_h)
        lowest_f = format_ad(lowest, title_l)
        
        price_diff = float(highest['adv']['price']) - float(lowest['adv']['price'])
        safe_price_diff = self.escape_markdown_v2(f"{price_diff:.2f}")
        diff_f = f"💰 *Diferencia de {'Precio' if trade_type == 'buy' else 'Tasa'}:* {safe_price_diff} VES"

        return f"{highest_f}\n\n{lowest_f}\n\n{diff_f}"
    
    def process_generic_request(self, cmd_name: str, cmd_data: Dict[str, Any]) -> str:
        """Procesar solicitud genérica para comandos dinámicos"""
        url = cmd_data.get('url')
        selector = cmd_data.get('selector')
        description = cmd_data.get('description', 'Información')
        
        if not url or not selector:
            return f"❌ Error: Configuración incompleta para el comando /{cmd_name}"
        
        result = self.scrape_generic(url, selector)
        
        if not result['success']:
            return f"❌ Error al obtener {description.lower()}: {result['error']}"
        
        # Formatear respuesta
        content = result['text'][:500]  # Limitar a 500 caracteres
        safe_content = self.escape_markdown_v2(content)
        
        fallback_note = ""
        if result.get('fallback'):
            fallback_note = "\n\n⚠️ *Nota:* Selector específico no encontrado, mostrando contenido general"
        
        return f"📊 *{description}*\n\n{safe_content}{fallback_note}\n\n🔗 [Fuente]({url})"
    
    async def create_command_handler(self, cmd_name: str, cmd_data: Dict[str, Any]):
        """Crear manejador dinámico para un comando"""
        async def command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
            try:
                # Mensaje de inicio
                await update.message.reply_text(f'🔍 Consultando {cmd_data.get("description", "información")}...')
                
                # Determinar tipo de scraper
                if cmd_name == 'bcv':
                    result = await asyncio.to_thread(self.process_bcv_request)
                elif cmd_name == 'comprar':
                    result = await asyncio.to_thread(self.process_binance_request, 'buy')
                elif cmd_name == 'vender':
                    result = await asyncio.to_thread(self.process_binance_request, 'sell')
                else:
                    # Comando genérico
                    result = await asyncio.to_thread(self.process_generic_request, cmd_name, cmd_data)
                
                # Enviar respuesta
                await update.message.reply_text(result, parse_mode='MarkdownV2')
                
                logger.info(f"✅ Comando /{cmd_name} ejecutado exitosamente")
                
            except Exception as e:
                error_msg = f"❌ Error ejecutando comando /{cmd_name}: {str(e)}"
                logger.error(error_msg)
                await update.message.reply_text(
                    self.escape_markdown_v2(f"Error interno. Por favor intenta más tarde."),
                    parse_mode='MarkdownV2'
                )
        
        return command_handler
    
    def setup_handlers(self):
        """Configurar manejadores de comandos (método de compatibilidad)"""
        logger.info("🔧 Configurando manejadores de comandos...")
        # Este método es llamado por el sistema de pruebas
        # La configuración real se hace en setup_commands()
        return True
    
    async def setup_commands(self):
        """Configurar todos los comandos dinámicamente"""
        commands = self.config.get('commands', {})
        
        for cmd_name, cmd_data in commands.items():
            if cmd_data.get('active', True):
                handler = await self.create_command_handler(cmd_name, cmd_data)
                self.application.add_handler(CommandHandler(cmd_name, handler))
                logger.info(f"✅ Comando /{cmd_name} registrado")
            else:
                logger.info(f"⏸️ Comando /{cmd_name} desactivado")
    
    async def start_bot(self):
        """Iniciar el bot"""
        try:
            # Verificar token
            token = self.config.get('telegram_token')
            if not token:
                raise Exception("Token de Telegram no configurado")
            
            # Crear aplicación
            self.application = Application.builder().token(token).build()
            
            # Configurar comandos dinámicamente
            await self.setup_commands()
            
            # Comando de ayuda
            async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                commands = self.config.get('commands', {})
                active_commands = [f"/{cmd}" for cmd, data in commands.items() if data.get('active', True)]
                
                help_text = "🤖 *Analicer Bot v2\\.0*\n\n📋 *Comandos disponibles:*\n\n"
                help_text += "\n".join([f"• {cmd}" for cmd in active_commands])
                help_text += f"\n\n💡 Total: {len(active_commands)} comandos activos"
                
                await update.message.reply_text(help_text, parse_mode='MarkdownV2')
            
            self.application.add_handler(CommandHandler("help", help_command))
            self.application.add_handler(CommandHandler("start", help_command))
            
            logger.info("🚀 Iniciando Analicer Bot v2.0...")
            logger.info(f"📊 {len([c for c in self.config.get('commands', {}).values() if c.get('active', True)])} comandos activos")
            
            # Iniciar polling
            await self.application.run_polling()
            
        except Exception as e:
            logger.error(f"❌ Error crítico al iniciar el bot: {e}")
            raise

def main():
    """Función principal"""
    try:
        bot_engine = DynamicBotEngine()
        
        # Verificar si estamos en un entorno con loop existente
        try:
            # Intentar obtener el loop actual
            current_loop = asyncio.get_running_loop()
            logger.warning("⚠️ Detectado loop de eventos existente, creando tarea...")
            
            # Crear una tarea en el loop existente
            task = current_loop.create_task(bot_engine.start_bot())
            return task
            
        except RuntimeError:
            # No hay loop corriendo, crear uno nuevo
            logger.info("🔄 Creando nuevo loop de eventos...")
            asyncio.run(bot_engine.start_bot())
            
    except KeyboardInterrupt:
        logger.info("⏹️ Bot detenido por el usuario")
    except Exception as e:
        logger.error(f"💥 Error fatal: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
