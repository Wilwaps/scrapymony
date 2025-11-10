"""Standalone Telegram bot wired to Analicer core services."""

from __future__ import annotations

import asyncio
import logging
import os
from typing import Dict

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from analicer_core.config_loader import load_bot_config
from analicer_core.logging_setup import configure_logging
from analicer_core.services.knowledge_service import CryptoKnowledge
from analicer_core.services.price_service import PriceService
from analicer_core.utils import escape_markdown_v2

LOGGER = configure_logging(__name__)


class StandaloneBot:
    """Telegram bot exposing Analicer pricing and knowledge features."""

    def __init__(self, config: Dict | None = None):
        self.config = config or load_bot_config()
        self.application: Application | None = None
        self.price_service = PriceService(self.config)
        self.crypto_knowledge = CryptoKnowledge()

    # ------------------------------------------------------------------
    # Command handlers
    # ------------------------------------------------------------------
    async def bcv_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("🔍 Analizando tasas BCV y Binance...")
        try:
            message = await asyncio.to_thread(self.price_service.format_bcv_message)
            await update.message.reply_text(message, parse_mode="MarkdownV2")
        except Exception as exc:  # pragma: no cover - Telegram runtime
            LOGGER.error("❌ Error en comando /bcv: %s", exc)
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")

    async def comprar_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("🔍 Analizando vendedores en Binance P2P...")
        try:
            result = await asyncio.to_thread(self.price_service.format_binance_message, "buy")
            await update.message.reply_text(result, parse_mode="MarkdownV2")
            referral = self.crypto_knowledge.build_binance_referral_message("comprar")
            if referral:
                await update.message.reply_text(f"💡 {referral}", parse_mode="Markdown")
        except Exception as exc:
            LOGGER.error("❌ Error en comando /comprar: %s", exc)
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")

    async def vender_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("🔍 Analizando compradores en Binance P2P...")
        try:
            result = await asyncio.to_thread(self.price_service.format_binance_message, "sell")
            await update.message.reply_text(result, parse_mode="MarkdownV2")
            referral = self.crypto_knowledge.build_binance_referral_message("vender")
            if referral:
                await update.message.reply_text(f"💡 {referral}", parse_mode="Markdown")
        except Exception as exc:
            LOGGER.error("❌ Error en comando /vender: %s", exc)
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")

    async def crypto_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "🔍 **Búsqueda de Criptomonedas**\n\n"
                "Uso: `/crypto <nombre de criptomoneda>`\n\n"
                "Ejemplos:\n"
                "• `/crypto bitcoin`\n"
                "• `/crypto ethereum`\n"
                "• `/crypto dogecoin`",
                parse_mode="Markdown",
            )
            return

        query = " ".join(context.args)
        await update.message.reply_text("🔍 Buscando información...")
        try:
            result = await asyncio.to_thread(self.crypto_knowledge.search_crypto_general, query)
            if result.get("success"):
                await update.message.reply_text(result["summary"], parse_mode="Markdown")
            else:
                await update.message.reply_text(
                    f"❌ No encontré información sobre '{escape_markdown_v2(query)}'. "
                    "Intenta con otro nombre o símbolo de criptomoneda.",
                    parse_mode="MarkdownV2",
                )
        except Exception as exc:
            LOGGER.error("❌ Error en comando /crypto: %s", exc)
            await update.message.reply_text("❌ Error interno. Intenta más tarde.")

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = (
            "🤖 *Analicer Bot v2.1 - Modo Conversación*\n\n"
            "📋 *Comandos disponibles:*\n"
            "• `/bcv` - Análisis completo (BCV + Binance + Promedio)\n"
            "• `/comprar` - Análisis de vendedores Binance P2P\n"
            "• `/vender` - Análisis de compradores Binance P2P\n"
            "• `/crypto` - Buscar información de criptomonedas\n"
            "• `/fuentes` - Listar fuentes habilitadas de información\n"
            "• `/recargar_fuentes` - Recargar archivo de fuentes\n"
            "• `/help` - Mostrar esta ayuda\n\n"
            "💬 *Modo Conversación:* pregunta libre sobre criptomonedas\n"
            "🔍 Busco automáticamente en Wikipedia para ayudarte."
        )
        await update.message.reply_text(help_text, parse_mode="MarkdownV2")

    async def fuentes_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            text = await asyncio.to_thread(self.crypto_knowledge.list_sources)
            await update.message.reply_text(text, parse_mode="Markdown")
        except Exception as exc:
            LOGGER.error("❌ Error en /fuentes: %s", exc)
            await update.message.reply_text("❌ No se pudo listar las fuentes.")

    async def recargar_fuentes_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            count = await asyncio.to_thread(self.crypto_knowledge.reload_sources)
            await update.message.reply_text(
                f"🔄 Fuentes recargadas: {count} habilitadas\nUsa /fuentes para ver el detalle."
            )
        except Exception as exc:
            LOGGER.error("❌ Error en /recargar_fuentes: %s", exc)
            await update.message.reply_text("❌ No se pudieron recargar las fuentes.")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_message = update.message.text
        user_name = update.effective_user.first_name or "Usuario"
        LOGGER.info("💬 Mensaje de %s: %s", user_name, user_message)
        try:
            response = await asyncio.to_thread(self.crypto_knowledge.get_conversation_response, user_message)
            await update.message.reply_text(response, parse_mode="Markdown")
        except Exception as exc:
            LOGGER.error("❌ Error manejando mensaje: %s", exc)
            await update.message.reply_text(
                "🤖 Disculpa, no pude procesar tu mensaje. "
                "Intenta preguntarme sobre criptomonedas o usa los comandos disponibles."
            )

    # ------------------------------------------------------------------
    # Runtime helpers
    # ------------------------------------------------------------------
    def register_handlers(self):
        assert self.application is not None
        self.application.add_handler(CommandHandler("bcv", self.bcv_command))
        self.application.add_handler(CommandHandler("comprar", self.comprar_command))
        self.application.add_handler(CommandHandler("vender", self.vender_command))
        self.application.add_handler(CommandHandler("crypto", self.crypto_command))
        self.application.add_handler(CommandHandler("fuentes", self.fuentes_command))
        self.application.add_handler(CommandHandler("recargar_fuentes", self.recargar_fuentes_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("start", self.help_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    def run(self) -> bool:
        token = os.environ.get("TELEGRAM_BOT_TOKEN") or self.config.get("telegram_token")
        if not token:
            LOGGER.error("❌ Token de Telegram no configurado")
            return False

        self.application = Application.builder().token(token).build()
        self.register_handlers()

        LOGGER.info("🚀 Iniciando Analicer Bot v2.1 - Modo Conversación...")
        LOGGER.info("📊 Bot listo para recibir comandos y conversaciones")
        LOGGER.info("🔍 Wikipedia integrado para investigación automática")
        self.application.run_polling()
        return True


def main():
    try:
        bot = StandaloneBot()
        bot.run()
    except KeyboardInterrupt:
        LOGGER.info("⏹️ Bot detenido por el usuario")
    except Exception as exc:  # pragma: no cover - runtime safety
        LOGGER.error("💥 Error fatal: %s", exc)


__all__ = ["StandaloneBot", "main"]
