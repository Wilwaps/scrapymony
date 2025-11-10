"""Dynamic Telegram bot driven by Analicer configuration."""

from __future__ import annotations

import asyncio
import logging
from typing import Dict, Optional

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from analicer_core.config_loader import load_bot_config
from analicer_core.logging_setup import configure_logging
from analicer_core.scraping import scrape_generic
from analicer_core.services.price_service import PriceService
from analicer_core.utils import escape_markdown_v2

LOGGER = configure_logging(__name__)


class DynamicBotEngine:
    """Motor dinámico que crea comandos a partir de la configuración JSON."""

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or load_bot_config()
        self.price_service = PriceService(self.config)
        self.application: Application | None = None

    # ------------------------------------------------------------------
    # Config helpers
    # ------------------------------------------------------------------
    @property
    def commands(self) -> Dict[str, Dict]:
        return self.config.get("commands", {})

    @property
    def scraping_settings(self) -> Dict:
        return self.config.get("scraping_settings", {})

    def reload_config(self):
        LOGGER.info("🔄 Recargando configuración del bot dinámico")
        self.config = load_bot_config()
        self.price_service = PriceService(self.config)

    # ------------------------------------------------------------------
    # Command processing
    # ------------------------------------------------------------------
    def process_generic_command(self, cmd_name: str, cmd_data: Dict[str, str]) -> str:
        url = cmd_data.get("url")
        selector = cmd_data.get("selector")
        description = cmd_data.get("description", "Información")

        if not url or not selector:
            return f"❌ Configuración incompleta para el comando /{cmd_name}"

        result = scrape_generic(url, selector, self.scraping_settings)
        if not result.get("success"):
            return f"❌ Error al obtener {description.lower()}: {result.get('error', 'Sin detalles')}"

        content = escape_markdown_v2(result.get("text", "")[:500])
        fallback = "\n\n⚠️ *Nota:* Selector específico no encontrado, mostrando contenido general" if result.get("fallback") else ""
        return (
            f"📊 *{escape_markdown_v2(description)}*\n\n"
            f"{content}{fallback}\n\n"
            f"🔗 [Fuente]({url})"
        )

    def build_command_handler(self, cmd_name: str, cmd_data: Dict[str, str]):
        async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
            LOGGER.info("➡️ Ejecutando /%s", cmd_name)
            await update.message.reply_text(
                f"🔍 Consultando {cmd_data.get('description', 'información')}..."
            )

            try:
                if cmd_name == "bcv":
                    response = await asyncio.to_thread(self.price_service.format_bcv_message)
                elif cmd_name == "comprar":
                    response = await asyncio.to_thread(self.price_service.format_binance_message, "buy")
                elif cmd_name == "vender":
                    response = await asyncio.to_thread(self.price_service.format_binance_message, "sell")
                else:
                    response = await asyncio.to_thread(self.process_generic_command, cmd_name, cmd_data)

                await update.message.reply_text(response, parse_mode="MarkdownV2")
                LOGGER.info("✅ Comando /%s completado", cmd_name)
            except Exception as exc:  # pragma: no cover - runtime safety
                LOGGER.exception("❌ Error en comando /%s", cmd_name)
                await update.message.reply_text(f"❌ Error ejecutando /{cmd_name}: {exc}")

        return handler

    async def reload_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            self.reload_config()
            await update.message.reply_text("🔄 Configuración recargada correctamente.")
        except Exception as exc:
            LOGGER.error("❌ Error recargando config: %s", exc)
            await update.message.reply_text("❌ Error recargando configuración.")

    # ------------------------------------------------------------------
    # Runtime setup
    # ------------------------------------------------------------------
    def register_commands(self):
        assert self.application is not None

        self.application.add_handler(CommandHandler("reload", self.reload_command))

        for cmd_name, cmd_data in self.commands.items():
            if not cmd_data.get("active", True):
                continue

            handler = self.build_command_handler(cmd_name, cmd_data)
            self.application.add_handler(CommandHandler(cmd_name, handler))
            LOGGER.info("✅ Comando /%s registrado", cmd_name)

    def run(self) -> bool:
        token = self.config.get("telegram_token")
        if not token:
            LOGGER.error("❌ Token de Telegram no configurado")
            return False

        self.application = Application.builder().token(token).build()
        self.register_commands()
        LOGGER.info("🚀 Iniciando Analicer Bot dinámico")
        self.application.run_polling()
        return True


def main():
    try:
        engine = DynamicBotEngine()
        engine.run()
    except KeyboardInterrupt:
        LOGGER.info("⏹️ Bot detenido por el usuario")
    except Exception as exc:  # pragma: no cover
        LOGGER.error("💥 Error fatal en bot dinámico: %s", exc)


__all__ = ["DynamicBotEngine", "main"]
