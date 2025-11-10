# telegram_bot.py - Versión Final y Robusta

import logging
import asyncio
import re
import time
import json
import gzip

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from selenium import webdriver
from seleniumwire import webdriver as wire_webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

# --- Configuración ---
TELEGRAM_TOKEN = "7588733187:AAF_EvGDa4K9LGbMrtYnjiYMY7ZETx9XV6o"
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- Módulo 1: Scrapers de Élite ---

def scrape_bcv():
    """Scraper simple y fiable para la página del BCV."""
    print("Iniciando scraper para BCV...")
    url = "https://www.bcv.org.ve/"
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--log-level=3')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    driver = None
    try:
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.get(url)
        time.sleep(5)
        usd_div = driver.find_element(By.ID, 'dolar')
        content = usd_div.text
        return {"success": True, "text": content}
    except Exception as e:
        return {"success": False, "error": f"Error durante el scraping del BCV: {e}"}
    finally:
        if driver:
            driver.quit()

def scrape_binance_api(trade_type: str):
    """Motor de alta velocidad reutilizable para 'buy' y 'sell'."""
    url = f"https://p2p.binance.com/es/trade/{trade_type}/USDT?fiat=VES"
    print(f"Iniciando interceptor para Binance P2P ({trade_type.upper()})...")
    options = wire_webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--log-level=3')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    driver = None
    try:
        service = ChromeService(ChromeDriverManager().install())
        driver = wire_webdriver.Chrome(service=service, options=options)
        driver.get(url)
        request = driver.wait_for_request('/bapi/c2c/v2/friendly/c2c/adv/search', timeout=30)
        if not (request and request.response):
            return {"success": False, "error": "No se interceptó respuesta de la API."}
        if 'gzip' in request.response.headers.get('Content-Encoding', ''):
            decompressed_body = gzip.decompress(request.response.body)
            response_text = decompressed_body.decode('utf-8')
        else:
            response_text = request.response.body.decode('utf-8')
        data = json.loads(response_text)
        if data.get("success") and data.get("data") is not None:
            return {"success": True, "data": data["data"]}
        return {"success": False, "error": "La respuesta de la API no fue exitosa."}
    except Exception as e:
        return {"success": False, "error": f"Error interceptando la API de Binance: {e}"}
    finally:
        if driver:
            driver.quit()

# --- Módulo 2: Lógica de Comandos y Análisis ---

def escape_markdown_v2(text: str) -> str:
    """El 'Formateador a Prueba de Balas'."""
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f'([\\{re.escape(escape_chars)}])', r'\\\1', text)

def process_bcv_request():
    """Procesa la solicitud de tasa del BCV."""
    result = scrape_bcv()
    if not result['success']:
        return result['error']
    match = re.search(r'(\d+,\d+)', result['text'])
    if match:
        price = escape_markdown_v2(match.group(1))
        return f"💵 *USD Oficial BCV:* Bs\. {price}"
    return "No se pudo encontrar la tasa del USD en la página del BCV."

def process_binance_buy_request():
    """Procesa la solicitud de compra en Binance P2P."""
    result = scrape_binance_api(trade_type='buy')
    if not result['success']: return result['error']
    all_ads = result.get("data", [])
    if not all_ads: return "No se encontraron anuncios de venta."
    relevant_ads = [ad for ad in all_ads if int(ad['advertiser']['monthOrderCount']) >= 100]
    if not relevant_ads: return "No se encontraron vendedores con volumen suficiente."

    lowest = min(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))
    highest = max(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))

    def format_ad(ad_data, title):
        """Formatea un anuncio para su visualización."""
        adv = ad_data['adv']
        advertiser = ad_data['advertiser']
        safe_name = escape_markdown_v2(advertiser['nickName'])
        safe_price = escape_markdown_v2(f"{float(adv['price']):.2f}")
        safe_methods = escape_markdown_v2(', '.join([m['payType'] for m in adv['tradeMethods']]))
        transactions = advertiser['monthOrderCount']
        link = f"https://c2c.binance.com/es/advertiserDetail?advertiserNo={advertiser['userNo']}"
        return (f"*{title}*\n" + 
                f"👤 *Anunciante:* {safe_name}\n" + 
                f"📈 *Precio:* {safe_price} VES\n" + 
                f"📊 *Transacciones:* {transactions} órdenes\n" + 
                f"💳 *Métodos de Pago:* {safe_methods}\n" + 
                f"🔗 [Ver Anuncio]({link})")

    title_h = escape_markdown_v2("📈 Vendedor con el PRECIO MÁS ALTO (para COMPRAR)")
    title_l = escape_markdown_v2("📉 Vendedor con el PRECIO MÁS BAJO (para COMPRAR)")
    highest_f = format_ad(highest, title_h)
    lowest_f = format_ad(lowest, title_l)
    price_diff = float(highest['adv']['price']) - float(lowest['adv']['price'])
    safe_price_diff = escape_markdown_v2(f"{price_diff:.2f}")
    diff_f = f"💰 *Diferencia de Precio:* {safe_price_diff} VES"
    return f"{highest_f}\n\n{lowest_f}\n\n{diff_f}"

def process_binance_sell_request():
    """Procesa la solicitud de venta en Binance P2P."""
    result = scrape_binance_api(trade_type='sell')
    if not result['success']: return result['error']
    all_ads = result.get("data", [])
    if not all_ads: return "No se encontraron anuncios de compra."
    relevant_ads = [ad for ad in all_ads if int(ad['advertiser']['monthOrderCount']) >= 100]
    if not relevant_ads: return "No se encontraron compradores con volumen suficiente."

    lowest = min(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))
    highest = max(relevant_ads, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))

    def format_ad(ad_data, title):
        """Formatea un anuncio para su visualización."""
        adv = ad_data['adv']
        advertiser = ad_data['advertiser']
        safe_name = escape_markdown_v2(advertiser['nickName'])
        safe_price = escape_markdown_v2(f"{float(adv['price']):.2f}")
        safe_methods = escape_markdown_v2(', '.join([m['payType'] for m in adv['tradeMethods']]))
        transactions = advertiser['monthOrderCount']
        link = f"https://c2c.binance.com/es/advertiserDetail?advertiserNo={advertiser['userNo']}"
        return (f"*{title}*\n" + 
                f"👤 *Comprador:* {safe_name}\n" + 
                f"📈 *Tasa:* {safe_price} VES\n" + 
                f"📊 *Transacciones:* {transactions} órdenes\n" + 
                f"💳 *Recibe por:* {safe_methods}\n" + 
                f"🔗 [Ver Anuncio]({link})")

    highest_f = format_ad(highest, "📈 Comprador que PAGA MÁS")
    lowest_f = format_ad(lowest, "📉 Comprador que PAGA MENOS")
    price_diff = float(highest['adv']['price']) - float(lowest['adv']['price'])
    safe_price_diff = escape_markdown_v2(f"{price_diff:.2f}")
    diff_f = f"💰 *Diferencia de Tasa:* {safe_price_diff} VES"
    return f"{highest_f}\n\n{lowest_f}\n\n{diff_f}"

# --- Módulo 3: Manejadores y Ejecución ---

async def bcv_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador del comando /bcv."""
    await update.message.reply_text('Consultando tasa del BCV...')
    result = await asyncio.to_thread(process_bcv_request)
    await update.message.reply_text(result, parse_mode='MarkdownV2')

async def comprar_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador del comando /comprar."""
    await update.message.reply_text('Analizando VENDEDORES en Binance P2P... 🚀')
    result = await asyncio.to_thread(process_binance_buy_request)
    await update.message.reply_text(result, parse_mode='MarkdownV2')

async def vender_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador del comando /vender."""
    await update.message.reply_text('Analizando COMPRADORES en Binance P2P... 🚀')
    result = await asyncio.to_thread(process_binance_sell_request)
    await update.message.reply_text(result, parse_mode='MarkdownV2')

def main():
    """Función principal del bot."""
    print("Iniciando el Bot de Inteligencia de Mercado...")
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("bcv", bcv_command))
    application.add_handler(CommandHandler("comprar", comprar_command))
    application.add_handler(CommandHandler("vender", vender_command))
    print("Bot en línea. Esperando comandos...")
    application.run_polling()
    print("El Bot se ha detenido.")

if __name__ == '__main__':
    main()
