"""
TelegramBridge — Secure remote proxy for the user.

Runs a background polling loop using python-telegram-bot to read incoming
messages from the owner and push them into the AgentLoop task queue.
Relies on a TELEGRAM_TOKEN managed by SecretsManager.
"""

from __future__ import annotations

import asyncio
import logging
import threading
from typing import Optional

from pyxa.core.secrets import SecretsManager
from pyxa.core.agent_loop import AgentLoop, global_state

import telegram
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logger = logging.getLogger(__name__)

class TelegramBridge:
    """Remote access point securely bridging Telegram to the AgentLoop."""

    def __init__(self, agent_loop: AgentLoop) -> None:
        self.agent_loop = agent_loop
        self.secrets = SecretsManager()
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    def start(self) -> None:
        """Start the background polling thread for Telegram."""
        token = self.secrets.get("TELEGRAM_TOKEN")
        if not token:
            logger.warning("No TELEGRAM_TOKEN found in SecretsManager. Telegram proxy disabled.")
            return

        self._thread = threading.Thread(
            target=self._run_bot, args=(token,), daemon=True, name="telegram-bridge"
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the Telegram bot gracefully."""
        self._stop_event.set()
        if self._loop:
            # Wake up the loop so it can exit
            self._loop.call_soon_threadsafe(self._loop.stop)
        logger.info("TelegramBridge stopped.")

    def _run_bot(self, token: str) -> None:
        """The pure background asyncio event loop for python-telegram-bot v20+."""
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)

        # Build application
        application = Application.builder().token(token).build()

        # Add handlers
        application.add_handler(CommandHandler("start", self.handle_start))
        application.add_handler(CommandHandler("status", self.handle_status))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

        logger.info("Starting Telegram polling loop on background thread...")
        
        # We run polling manually using the loop so we can interrupt it from a different thread
        try:
            self._loop.run_until_complete(application.initialize())
            self._loop.run_until_complete(application.updater.start_polling(drop_pending_updates=True))
            self._loop.run_until_complete(application.start())

            while not self._stop_event.is_set():
                self._loop.run_until_complete(asyncio.sleep(1))
                
            self._loop.run_until_complete(application.updater.stop())
            self._loop.run_until_complete(application.stop())
            self._loop.run_until_complete(application.shutdown())

        except Exception as exc:
            logger.error("Telegram polling crashed: %s", exc)
        finally:
            self._loop.close()

    # --- Telegram Handlers ---

    async def handle_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Respond to /start."""
        if update.message:
             await update.message.reply_text("PyXA Remote Access established. Ready for orders.")

    async def handle_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Respond to /status with current Agent state."""
        state = global_state.get()
        msg = f"🟢 PyXA Status: {state['status']}\n\n"
        msg += f"🧠 Current Thought: {state['current_thought'][-50:]}...\n"
        msg += f"💻 CPU: {state['cpu_ram_usage']['cpu']}%\n"
        msg += f"📊 RAM: {state['cpu_ram_usage']['ram']}%"
        if update.message:
            await update.message.reply_text(msg)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Push arbitrary text messages into the AgentLoop's task queue."""
        if not update.message or not update.message.text:
            return

        command = update.message.text
        logger.info("Received remote Telegram command: %s", command)
        
        # Inject into agent loop
        global_state.add_moltbook_entry(f"[REMOTE] {command}")
        self.agent_loop.task_queue.append(command)
        
        await update.message.reply_text("Command queued.")
