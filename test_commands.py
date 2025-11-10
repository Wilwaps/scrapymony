#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pruebas manuales para comandos y scrapers Analicer v2."""

import logging
import sys
from pathlib import Path
from typing import Dict

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from analicer_core.config_loader import load_bot_config
from analicer_core.services.price_service import PriceService
from analicer_core.scraping import scrape_generic
from analicer_telegram.dynamic_bot import DynamicBotEngine


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
LOGGER = logging.getLogger(__name__)


class CommandTester:
    """Suite de pruebas de línea de comandos para los servicios centrales."""

    def __init__(self, config: Dict | None = None):
        self.config = config or load_bot_config()
        self.price_service = PriceService(self.config)
        self.bot_engine = DynamicBotEngine(self.config)

    # ------------------------------------------------------------------
    # Scraper & price service tests
    # ------------------------------------------------------------------
    def test_bcv_snapshot(self) -> bool:
        LOGGER.info("🏦 Probando captura de tasas BCV/Promedio...")
        snapshot = self.price_service.get_snapshot()
        if snapshot.has_bcv:
            LOGGER.info("✅ BCV obtenido: %s", snapshot.bcv_rate)
            if snapshot.has_binance:
                LOGGER.info("✅ Binance obtenido: %s", snapshot.binance_rate)
            return True
        LOGGER.error("❌ No se pudo obtener la tasa del BCV")
        return False

    def test_binance_price(self, trade_type: str) -> bool:
        LOGGER.info("💰 Probando captura Binance (%s)...", trade_type)
        message = self.price_service.format_binance_message(trade_type)
        success = "❌" not in message
        if success:
            LOGGER.info("✅ Mensaje Binance listo para Telegram")
        else:
            LOGGER.error("❌ Falló la generación del mensaje Binance: %s", message)
        return success

    # ------------------------------------------------------------------
    # Dynamic commands tests
    # ------------------------------------------------------------------
    def test_generic_commands(self) -> Dict[str, bool]:
        LOGGER.info("🧩 Probando comandos genéricos configurados...")
        results: Dict[str, bool] = {}
        for name, data in self.bot_engine.commands.items():
            if name in {"bcv", "comprar", "vender"}:
                # Estos comandos se validan con PriceService
                continue
            response = self.bot_engine.process_generic_command(name, data)
            success = "❌" not in response
            results[name] = success
            if success:
                LOGGER.info("✅ /%s respondió correctamente", name)
            else:
                LOGGER.error("❌ /%s devolvió error: %s", name, response)
        return results

    def test_price_commands(self) -> Dict[str, bool]:
        LOGGER.info("📊 Probando comandos de precios predefinidos...")
        return {
            "bcv": "❌" not in self.price_service.format_bcv_message(),
            "comprar": self.test_binance_price("buy"),
            "vender": self.test_binance_price("sell"),
        }

    # ------------------------------------------------------------------
    # Runner & reporting
    # ------------------------------------------------------------------
    def run_all(self) -> Dict[str, Dict]:
        LOGGER.info("🚀 Iniciando pruebas de comandos Analicer v2")
        LOGGER.info("=" * 70)

        results = {
            "bcv_snapshot": self.test_bcv_snapshot(),
            "price_commands": self.test_price_commands(),
            "generic_commands": self.test_generic_commands(),
        }

        self._report(results)
        return results

    def _report(self, results: Dict[str, Dict]):
        LOGGER.info("=" * 70)
        LOGGER.info("📊 REPORTE FINAL DE COMANDOS")
        LOGGER.info("=" * 70)

        total_checks = 0
        passed_checks = 0

        for section, outcome in results.items():
            if isinstance(outcome, bool):
                total_checks += 1
                passed_checks += int(outcome)
                status = "✅" if outcome else "❌"
                LOGGER.info("%s %s", status, section)
            else:
                section_total = len(outcome)
                section_passed = sum(1 for ok in outcome.values() if ok)
                total_checks += section_total
                passed_checks += section_passed
                LOGGER.info(
                    "%s %s (%s/%s)",
                    "✅" if section_passed == section_total else "❌",
                    section,
                    section_passed,
                    section_total,
                )
                for name, ok in outcome.items():
                    LOGGER.info("   %s /%s", "✅" if ok else "❌", name)

        success_rate = (passed_checks / total_checks) * 100 if total_checks else 0.0
        LOGGER.info("-" * 70)
        LOGGER.info("Pruebas exitosas: %s/%s (%.1f%%)", passed_checks, total_checks, success_rate)


def main():
    tester = CommandTester()
    tester.run_all()


if __name__ == "__main__":
    main()
