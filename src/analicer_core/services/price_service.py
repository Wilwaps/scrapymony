"""Services for obtaining and formatting price information."""

from __future__ import annotations

import logging
import re
from typing import Dict, Optional

from analicer_core.config_loader import load_bot_config
from analicer_core.models.price_snapshot import PriceSnapshot
from analicer_core.scraping import scrape_bcv, scrape_binance
from analicer_core.utils import escape_markdown_v2

logger = logging.getLogger(__name__)


class PriceService:
    """Access point for BCV and Binance pricing data."""

    def __init__(self, config: Optional[Dict] = None):
        self._config = config or load_bot_config()

    # ------------------------------------------------------------------
    # Raw data collectors
    # ------------------------------------------------------------------
    def fetch_bcv(self) -> Dict:
        settings = self._config.get("scraping_settings", {})
        return scrape_bcv(settings)

    def fetch_binance(self, trade_type: str) -> Dict:
        settings = self._config.get("scraping_settings", {})
        return scrape_binance(trade_type, settings)

    # ------------------------------------------------------------------
    # Aggregated representations
    # ------------------------------------------------------------------
    def get_snapshot(self) -> PriceSnapshot:
        bcv_raw = self.fetch_bcv()
        bcv_rate = None
        bcv_text = None

        if bcv_raw.get("success") and bcv_raw.get("text"):
            bcv_text = bcv_raw["text"]
            match = re.search(r"(\d+,\d+)", bcv_text)
            if match:
                try:
                    bcv_rate = float(match.group(1).replace(",", "."))
                except ValueError:
                    logger.warning("No se pudo convertir tasa BCV: %s", match.group(1))

        binance_raw = self.fetch_binance("sell")
        binance_ads = []
        binance_rate = None

        if binance_raw.get("success"):
            ads = binance_raw.get("data", [])
            binance_ads = [ad for ad in ads if int(ad['advertiser']['monthOrderCount']) >= 100]
            if len(binance_ads) >= 2:
                binance_rate = float(binance_ads[1]['adv']['price'])
            elif binance_ads:
                binance_rate = float(binance_ads[0]['adv']['price'])

        average = None
        if bcv_rate is not None and binance_rate is not None:
            average = (bcv_rate + binance_rate) / 2

        return PriceSnapshot(
            bcv_rate=bcv_rate,
            bcv_text=bcv_text,
            binance_rate=binance_rate,
            binance_ads=binance_ads,
            average_rate=average,
        )

    # ------------------------------------------------------------------
    # Telegram formatting helpers
    # ------------------------------------------------------------------
    def format_bcv_message(self) -> str:
        snapshot = self.get_snapshot()

        if snapshot.has_bcv and snapshot.has_binance:
            bcv_formatted = f"{snapshot.bcv_rate:.2f}".replace('.', ',')
            binance_formatted = f"{snapshot.binance_rate:.2f}".replace('.', ',')
            average_formatted = f"{snapshot.average_rate:.2f}".replace('.', ',')

            return (
                "💰 *Análisis de Tasas USD/VES*\n\n"
                f"🏦 *BCV:* Bs. {escape_markdown_v2(bcv_formatted)}\n"
                f"📊 *Binance:* Bs. {escape_markdown_v2(binance_formatted)}\n"
                f"📈 *Promedio:* Bs. {escape_markdown_v2(average_formatted)}\n\n"
                "_Binance: 2do anuncio (evita promocionados)_\n"
                "_Promedio: Media entre BCV y Binance_"
            )

        if snapshot.has_bcv:
            bcv_formatted = f"{snapshot.bcv_rate:.2f}".replace('.', ',')
            return (
                "💵 *USD Oficial BCV:* Bs. "
                f"{escape_markdown_v2(bcv_formatted)}\n\n"
                "⚠️ _Datos de Binance no disponibles_"
            )

        return "❌ No se pudo obtener la tasa del BCV."

    def format_binance_message(self, trade_type: str) -> str:
        raw = self.fetch_binance(trade_type)
        if not raw.get('success'):
            return f"❌ Error: {raw.get('error', 'Sin detalles')}"

        ads = raw.get('data', [])
        relevant = [ad for ad in ads if int(ad['advertiser']['monthOrderCount']) >= 100]
        if not relevant:
            target = 'vendedores' if trade_type == 'buy' else 'compradores'
            return f"❌ No se encontraron {target} con volumen suficiente (≥100 transacciones)."

        lowest = min(relevant, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))
        highest = max(relevant, key=lambda x: (float(x['adv']['price']), -int(x['advertiser']['monthOrderCount'])))

        def format_ad(ad_data, title):
            adv = ad_data['adv']
            advertiser = ad_data['advertiser']

            safe_name = escape_markdown_v2(advertiser['nickName'])
            safe_price = escape_markdown_v2(f"{float(adv['price']):.2f}")
            methods = ', '.join([m.get('payType', 'N/A') for m in adv.get('tradeMethods', [])])
            safe_methods = escape_markdown_v2(methods)
            transactions = advertiser['monthOrderCount']
            link = f"https://c2c.binance.com/es/advertiserDetail?advertiserNo={advertiser['userNo']}"

            role = "Anunciante" if trade_type == 'buy' else "Comprador"
            label = "Precio" if trade_type == 'buy' else "Tasa"

            return (
                f"*{title}*\n"
                f"👤 *{role}:* {safe_name}\n"
                f"📈 *{label}:* {safe_price} VES\n"
                f"📊 *Transacciones:* {transactions} órdenes\n"
                f"💳 *Métodos:* {safe_methods}\n"
                f"🔗 [Ver Anuncio]({link})"
            )

        title_high = (
            escape_markdown_v2("📈 Vendedor con el PRECIO MÁS ALTO (para COMPRAR)")
            if trade_type == 'buy'
            else "📈 Comprador que PAGA MÁS"
        )
        title_low = (
            escape_markdown_v2("📉 Vendedor con el PRECIO MÁS BAJO (para COMPRAR)")
            if trade_type == 'buy'
            else "📉 Comprador que PAGA MENOS"
        )

        highest_msg = format_ad(highest, title_high)
        lowest_msg = format_ad(lowest, title_low)
        diff = float(highest['adv']['price']) - float(lowest['adv']['price'])
        diff_label = "Precio" if trade_type == 'buy' else "Tasa"
        diff_msg = f"💰 *Diferencia de {diff_label}:* {escape_markdown_v2(f'{diff:.2f}')} VES"

        return f"{highest_msg}\n\n{lowest_msg}\n\n{diff_msg}"
