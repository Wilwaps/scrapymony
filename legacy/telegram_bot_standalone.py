#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram Bot Standalone - Versión Independiente
Bot de Telegram que funciona sin conflictos de event loop
"""

import logging
import asyncio
import re
import json
import os
import gzip
from datetime import datetime
from typing import Dict, Any

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from selenium import webdriver
from seleniumwire import webdriver as wire_webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Importar sistema de conocimiento
from crypto_knowledge import CryptoKnowledge, escape_markdown_v2 as escape_md

# Configuración de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot_standalone.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class StandaloneBot:
    """Bot independiente sin conflictos de event loop"""
    
    def __init__(self):
        self.config = self.load_config()
        self.application = None
        self.crypto_knowledge = CryptoKnowledge()
        
    def load_config(self) -> Dict[str, Any]:
        """Cargar configuración desde archivo JSON"""
        try:
            with open('bot_config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
            logger.info("✅ Configuración cargada correctamente")
            return config
        except FileNotFoundError:
            logger.error("❌ Archivo bot_config.json no encontrado")
            raise Exception("Archivo de configuración no encontrado")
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
        
        scraping_settings = self.config.get('scraping_settings', {})
        
        if scraping_settings.get('headless', True):
            options.add_argument('--headless')
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--log-level=3')
        
        user_agent = scraping_settings.get('user_agent', 
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        options.add_argument(f'user-agent={user_agent}')
        
        return options
    
    def scrape_bcv(self) -> Dict[str, Any]:
        """Scraper para BCV"""
        logger.info("🏦 Iniciando scraper para BCV...")
        
        options = self.get_chrome_options()
        driver = None
        
        try:
            service = ChromeService(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            driver.get("https://www.bcv.org.ve/")
            
            timeout = self.config.get('scraping_settings', {}).get('timeout', 30)
            wait = WebDriverWait(driver, timeout)
            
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
    
    def scrape_binance_api(self, trade_type: str) -> Dict[str, Any]:
        """Scraper para Binance P2P"""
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
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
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
    
    def process_bcv_enhanced(self) -> str:
        """Procesar comando BCV mejorado con Binance y Promedio"""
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
        
        # Obtener datos de Binance P2P
        binance_result = self.scrape_binance_api('sell')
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
        
        # Formatear respuesta
        if binance_rate:
            average_rate = (bcv_rate + binance_rate) / 2
            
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
            bcv_formatted = f"{bcv_rate:.2f}".replace('.', ',')
            return f"💵 *USD Oficial BCV:* Bs\\. {self.escape_markdown_v2(bcv_formatted)}\n\n⚠️ _Datos de Binance no disponibles_"
    
    def process_binance_request(self, trade_type: str) -> str:
        """Procesar solicitud Binance"""
        result = self.scrape_binance_api(trade_type)
        if not result['success']:
            return f"❌ Error: {result['error']}"

        all_ads = result.get("data", [])
        if not all_ads:
            return f"❌ No se encontraron anuncios de {'venta' if trade_type == 'buy' else 'compra'}."

        relevant_ads = [ad for ad in all_ads if int(ad['advertiser']['monthOrderCount']) >= 100]
        if not relevant_ads:
            return f"❌ No se encontraron anunciantes con más de 100 transacciones mensuales."

        lowest = min(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))
        highest = max(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))

        def format_ad(ad_data, title):
            adv = ad_data['adv']
            advertiser = ad_data['advertiser']
            
            price = self.escape_markdown_v2(f"{float(adv['price']):.2f}".replace('.', ','))
            nickname = self.escape_markdown_v2(advertiser['nickName'])
            orders = self.escape_markdown_v2(f"{advertiser['monthOrderCount']:,}")
            
            trade_methods = adv.get('tradeMethods', [])
            methods = ', '.join([method.get('tradeMethodName', 'N/A') for method in trade_methods[:3]])
            methods_escaped = self.escape_markdown_v2(methods) if methods else 'N/A'
            
            return f"""📈 {title}
👤 *Anunciante:* {nickname}
💰 *Precio:* {price} VES
📊 *Transacciones:* {orders} órdenes
💳 *Métodos:* {methods_escaped}"""

        highest_f = format_ad(highest, f"{'Vendedor' if trade_type == 'buy' else 'Comprador'} con el PRECIO MÁS ALTO")
        lowest_f = format_ad(lowest, f"{'Vendedor' if trade_type == 'buy' else 'Comprador'} con el PRECIO MÁS BAJO")
        
        diff = abs(float(highest['adv']['price']) - float(lowest['adv']['price']))
        diff_f = f"💰 *Diferencia de Precio:* {self.escape_markdown_v2(f'{diff:.2f}'.replace('.', ','))} VES"

        return f"{highest_f}\n\n{lowest_f}\n\n{diff_f}"
    
    async def bcv_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /bcv mejorado"""
        try:
            await update.message.reply_text('🔍 Analizando tasas BCV y Binance...')
            result = await asyncio.to_thread(self.process_bcv_enhanced)
            await update.message.reply_text(result, parse_mode='MarkdownV2')
        except Exception as e:
            logger.error(f"❌ Error en comando /bcv: {e}")
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")
    
    async def comprar_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /comprar"""
        try:
            await update.message.reply_text('🔍 Analizando vendedores en Binance P2P...')
            result = await asyncio.to_thread(self.process_binance_request, 'buy')
            await update.message.reply_text(result, parse_mode='MarkdownV2')
            # Mensaje de referido (enlace enmascarado)
            ref = self.crypto_knowledge.build_binance_referral_message('comprar')
            if ref:
                await update.message.reply_text(f"💡 {ref}", parse_mode='Markdown')
        except Exception as e:
            logger.error(f"❌ Error en comando /comprar: {e}")
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")
    
    async def vender_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /vender"""
        try:
            await update.message.reply_text('🔍 Analizando compradores en Binance P2P...')
            result = await asyncio.to_thread(self.process_binance_request, 'sell')
            await update.message.reply_text(result, parse_mode='MarkdownV2')
            # Mensaje de referido (enlace enmascarado)
            ref = self.crypto_knowledge.build_binance_referral_message('vender')
            if ref:
                await update.message.reply_text(f"💡 {ref}", parse_mode='Markdown')
        except Exception as e:
            logger.error(f"❌ Error en comando /vender: {e}")
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando de ayuda"""
        help_text = """🤖 *Analicer Bot v2\\.1 \\- Modo Conversación*

📋 *Comandos disponibles:*
• `/bcv` \\- Análisis completo \\(BCV \\+ Binance \\+ Promedio\\)
• `/comprar` \\- Análisis de vendedores Binance P2P
• `/vender` \\- Análisis de compradores Binance P2P
• `/crypto` \\- Buscar información de criptomonedas
• `/fuentes` \\- Listar fuentes habilitadas de información
• `/recargar_fuentes` \\- Recargar archivo de fuentes
• `/help` \\- Mostrar esta ayuda

💬 *Nuevo: Modo Conversación*
Ahora puedes preguntarme directamente sobre criptomonedas:
• "¿Qué es Bitcoin?"
• "Explícame Ethereum"
• "¿Cuánto vale el USDT?"

🔍 *Busco automáticamente en Wikipedia para darte la mejor información\\.*"""
        
        await update.message.reply_text(help_text, parse_mode='MarkdownV2')

    async def fuentes_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Listar fuentes habilitadas"""
        try:
            text = self.crypto_knowledge.list_sources()
            await update.message.reply_text(text, parse_mode='Markdown')
        except Exception as e:
            logger.error(f"❌ Error en /fuentes: {e}")
            await update.message.reply_text("❌ No se pudo listar las fuentes.")

    async def recargar_fuentes_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Recargar fuentes desde archivo"""
        try:
            n = self.crypto_knowledge.reload_sources()
            await update.message.reply_text(f"🔄 Fuentes recargadas: {n} habilitadas\nUsa /fuentes para ver el detalle.")
        except Exception as e:
            logger.error(f"❌ Error en /recargar_fuentes: {e}")
            await update.message.reply_text("❌ No se pudieron recargar las fuentes.")
    
    async def crypto_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando para buscar información de criptomonedas"""
        try:
            if not context.args:
                await update.message.reply_text(
                    "🔍 **Búsqueda de Criptomonedas**\n\n"
                    "Uso: `/crypto <nombre de criptomoneda>`\n\n"
                    "Ejemplos:\n"
                    "• `/crypto bitcoin`\n"
                    "• `/crypto ethereum`\n"
                    "• `/crypto dogecoin`",
                    parse_mode='Markdown'
                )
                return
            
            query = " ".join(context.args)
            await update.message.reply_text('🔍 Buscando información...')
            
            result = await asyncio.to_thread(self.crypto_knowledge.search_crypto_general, query)
            
            if result["success"]:
                response = result["summary"]
                await update.message.reply_text(response, parse_mode='Markdown')
            else:
                await update.message.reply_text(
                    f"❌ No encontré información sobre '{query}'. "
                    "Intenta con otro nombre o símbolo de criptomoneda."
                )
                
        except Exception as e:
            logger.error(f"❌ Error en comando /crypto: {e}")
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Manejar mensajes de conversación"""
        try:
            user_message = update.message.text
            user_name = update.effective_user.first_name or "Usuario"
            
            logger.info(f"💬 Mensaje de {user_name}: {user_message}")
            
            # Generar respuesta conversacional
            response = await asyncio.to_thread(self.crypto_knowledge.get_conversation_response, user_message)
            
            await update.message.reply_text(response, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"❌ Error manejando mensaje: {e}")
            await update.message.reply_text(
                "🤖 Disculpa, no pude procesar tu mensaje. "
                "Intenta preguntarme sobre criptomonedas o usa los comandos disponibles."
            )
    
    def run(self):
        """Ejecutar el bot"""
        try:
            token = os.environ.get('TELEGRAM_BOT_TOKEN') or self.config.get('telegram_token')
            if not token:
                logger.error("❌ Token de Telegram no configurado (ni en env TELEGRAM_BOT_TOKEN ni en bot_config.json)")
                return False
            
            # Crear aplicación
            self.application = Application.builder().token(token).build()
            
            # Registrar comandos
            self.application.add_handler(CommandHandler("bcv", self.bcv_command))
            self.application.add_handler(CommandHandler("comprar", self.comprar_command))
            self.application.add_handler(CommandHandler("vender", self.vender_command))
            self.application.add_handler(CommandHandler("crypto", self.crypto_command))
            self.application.add_handler(CommandHandler("fuentes", self.fuentes_command))
            self.application.add_handler(CommandHandler("recargar_fuentes", self.recargar_fuentes_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            self.application.add_handler(CommandHandler("start", self.help_command))
            
            # Registrar manejador de mensajes para modo conversación
            self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
            
            logger.info("✅ Comandos registrados:")
            logger.info("   • /bcv - Análisis completo (BCV + Binance + Promedio)")
            logger.info("   • /comprar - Vendedores Binance P2P")
            logger.info("   • /vender - Compradores Binance P2P")
            logger.info("   • /crypto - Búsqueda de criptomonedas")
            logger.info("   • /help - Ayuda")
            logger.info("   • 💬 Modo conversación activado")
            
            logger.info("🚀 Iniciando Analicer Bot v2.1 - Modo Conversación...")
            logger.info("📊 Bot listo para recibir comandos y conversaciones")
            logger.info("🔍 Wikipedia integrado para investigación automática")
            
            # Ejecutar bot
            self.application.run_polling()
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error crítico: {e}")
            return False

def main():
    """Función principal"""
    try:
        bot = StandaloneBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("⏹️ Bot detenido por el usuario")
    except Exception as e:
        logger.error(f"💥 Error fatal: {e}")

if __name__ == "__main__":
    main()
