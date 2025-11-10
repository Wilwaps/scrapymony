"""Binance P2P scraping helpers."""

from __future__ import annotations

import gzip
import json
import logging
from typing import Any, Dict, Literal

from .browser import create_driver

logger = logging.getLogger(__name__)
TradeType = Literal["buy", "sell"]


def scrape_binance(trade_type: TradeType, scraping_settings: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Intercept Binance P2P API responses and return listing data."""
    scraping_settings = scraping_settings or {}
    driver = None

    try:
        driver = create_driver(scraping_settings, use_wire=True)
        url = f"https://p2p.binance.com/es/trade/{trade_type}/USDT?fiat=VES"
        driver.get(url)

        timeout = scraping_settings.get("timeout", 30)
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
            logger.info("✅ Binance P2P (%s) scrapeado exitosamente", trade_type)
            return {"success": True, "data": data["data"], "source": f"Binance P2P {trade_type}"}

        return {"success": False, "error": "La respuesta de la API no fue exitosa."}

    except Exception as exc:  # pragma: no cover - Selenium environments vary
        logger.error("❌ Error interceptando Binance P2P (%s): %s", trade_type, exc)
        return {"success": False, "error": f"Error interceptando la API de Binance: {exc}"}
    finally:
        if driver:
            driver.quit()
