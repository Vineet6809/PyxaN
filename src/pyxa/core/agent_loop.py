"""
AgentLoop — The core OODA-V decision cycle for PyXA.

Runs securely on a background thread.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Optional

from pyxa.ipc.godot_bridge import NervousSystem
from pyxa.brain.manager import ContextManager
from pyxa.brain.router import ModelRouter

logger = logging.getLogger(__name__)

class AgentLoop:
    """The central OODA-V execution loop running on a background thread."""

    def __init__(
        self,
        nervous_system: NervousSystem,
        context_manager: ContextManager,
        model_router: ModelRouter
    ) -> None:
        self.ns = nervous_system
        self.context_manager = context_manager
        self.model_router = model_router

        self._thread: Optional[threading.Thread] = None
        self._running = threading.Event()
        self._active = threading.Event()  # Can be paused/resumed
        self._active.set() # Default to active

    def start(self) -> None:
        """Start the agent loop."""
        if self._thread is not None and self._thread.is_alive():
            logger.warning("AgentLoop already running.")
            return

        self._running.set()
        self._thread = threading.Thread(
            target=self._loop, daemon=True, name="agent-loop"
        )
        self._thread.start()
        logger.info("AgentLoop thread started.")

    def stop(self) -> None:
        """Stop the agent loop."""
        self._running.clear()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
        logger.info("AgentLoop thread stopped.")

    def pause(self) -> None:
        """Pause the agent from processing new observations."""
        self._active.clear()
        self.ns.send_state("idle", {})
        logger.info("AgentLoop paused.")

    def resume(self) -> None:
        """Resume agent processing."""
        self._active.set()
        self.ns.send_state("listening", {})
        logger.info("AgentLoop resumed.")

    def _loop(self) -> None:
        """The core OODA-V routine."""
        self.ns.send_state("listening", {})

        while self._running.is_set():
            if not self._active.is_set():
                time.sleep(0.5)
                continue

            try:
                # 1. OBSERVE
                # (Mocking observation for now - would integrate with Voice/Vision)
                time.sleep(1.0) # Prevent tight loop

                # Example of an incoming trigger:
                # trigger_text = self.hearing_system.get_latest()
                # if not trigger_text: continue

                # 2. ORIENT
                # self.context_manager.prune()
                # context = self.context_manager.get_context()

                # 3. DECIDE
                # self.ns.send_state("thinking", {})
                # response = self.model_router.route(trigger_text, context)

                # 4. ACT / VERIFY
                # self.ns.send_state("auditing", {})
                # result = execute_action(response)

                # Back to listening
                # self.ns.send_state("listening", {})
                pass

            except Exception as exc:
                logger.error("Error in AgentLoop: %s", exc, exc_info=True)
                self.ns.send_state("error", {"message": str(exc)})
                time.sleep(2.0) # Backoff on error
                self.ns.send_state("listening", {}) # Recover
