"""
Telegram Bridge — Routes incoming Telegram messages to PyXA's ModelRouter.

Uses ``python-telegram-bot`` in polling mode.  The bot token is loaded
from the ``PYXA_TELEGRAM_TOKEN`` environment variable.
"""

from __future__ import annotations

import logging
import os
from typing import Optional

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logger = logging.getLogger(__name__)

# Environment variable holding the Telegram bot token.
_TOKEN_ENV = "PYXA_TELEGRAM_TOKEN"


class TelegramBridge:
    """Polling-based Telegram bridge that forwards text to ModelRouter."""

    def __init__(
        self,
        model_router=None,
        token: Optional[str] = None,
    ) -> None:
        """
        Args:
            model_router: An instance of ``pyxa.brain.router.ModelRouter``.
            token: Bot token.  Falls back to ``$PYXA_TELEGRAM_TOKEN``.
        """
        self._token = token or os.environ.get(_TOKEN_ENV, "")
        self._router = model_router
        self._app: Optional[Application] = None

        if not self._token:
            logger.warning(
                "No Telegram token found. Set %s to enable the bridge.",
                _TOKEN_ENV,
            )

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Build the application and begin polling."""
        if not self._token:
            raise RuntimeError(
                f"Cannot start TelegramBridge: set {_TOKEN_ENV} first."
            )

        self._app = (
            Application.builder()
            .token(self._token)
            .build()
        )

        # Register handlers.
        self._app.add_handler(CommandHandler("start", self._cmd_start))
        self._app.add_handler(CommandHandler("status", self._cmd_status))
        self._app.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self._on_message)
        )

        logger.info("TelegramBridge starting polling…")
        self._app.run_polling(allowed_updates=Update.ALL_TYPES)

    # ------------------------------------------------------------------
    # Handlers
    # ------------------------------------------------------------------

    async def _cmd_start(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Handle /start — greet the user."""
        await update.message.reply_text(
            "🟢 PyXA is online. Send me a message and I'll route it "
            "to the best available AI model."
        )

    async def _cmd_status(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Handle /status — report system health."""
        providers = (
            self._router.available_providers
            if self._router
            else ["none"]
        )
        await update.message.reply_text(
            f"📊 Status: ONLINE\n"
            f"🧠 Providers: {', '.join(providers)}\n"
        )

    async def _on_message(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Route plain text through the ModelRouter."""
        user_text = update.message.text
        chat_id = update.message.chat_id
        logger.info("Telegram [%s]: %s", chat_id, user_text[:80])

        if self._router is None:
            await update.message.reply_text(
                "⚠️ ModelRouter not connected. Cannot process."
            )
            return

        try:
            # Default intent for Telegram messages.
            response = await self._router.route(
                prompt=user_text,
                intent="general",
                system="You are PyXA, a helpful AI assistant responding via Telegram.",
            )
            await update.message.reply_text(response)
        except Exception as exc:
            logger.exception("Telegram routing error")
            await update.message.reply_text(f"❌ Error: {exc}")
