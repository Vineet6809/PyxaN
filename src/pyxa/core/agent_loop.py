"""
AgentLoop — The core OODA-V decision cycle for PyXA.

Runs securely on a background thread.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Optional

import psutil
from pyxa.ipc.godot_bridge import NervousSystem
from pyxa.brain.manager import ContextManager
from pyxa.brain.router import ModelRouter

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# Thread-safe global state for the dashboard
# ----------------------------------------------------------------------

class AgentState:
    def __init__(self):
        self.lock = threading.Lock()
        self.state = {
            "status": "idle",
            "current_thought": "Waiting for input...",
            "moltbook_feed": [],
            "cpu_ram_usage": {"cpu": 0, "ram": 0}
        }
    
    def update(self, **kwargs):
        with self.lock:
            for k, v in kwargs.items():
                self.state[k] = v
                
    def add_moltbook_entry(self, entry: str):
        with self.lock:
            # Keep the last 50 entries
            self.state["moltbook_feed"].insert(0, entry)
            if len(self.state["moltbook_feed"]) > 50:
                self.state["moltbook_feed"].pop()
                
    def get(self):
        with self.lock:
            return self.state.copy()

global_state = AgentState()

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

        # Lazy import to avoid circular dependency
        from pyxa.security.permissions import ApprovalGate
        self.approval_gate = ApprovalGate()

        self.task_queue: list[str] = []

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
        global_state.update(status="paused", current_thought="Agent paused.")
        logger.info("AgentLoop paused.")

    def resume(self) -> None:
        """Resume agent processing."""
        self._active.set()
        self.ns.send_state("listening", {})
        global_state.update(status="listening", current_thought="Listening...")
        logger.info("AgentLoop resumed.")
        
    def _update_metrics(self):
        """Update CPU and RAM usage metrics."""
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        global_state.update(cpu_ram_usage={"cpu": cpu, "ram": ram})

    def _loop(self) -> None:
        """The core OODA-V routine."""
        self.ns.send_state("listening", {})
        global_state.update(status="listening", current_thought="Awaiting stimuli...")

        while self._running.is_set():
            self._update_metrics()
            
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
                # global_state.update(status="thinking", current_thought=f"Analyzing: {trigger_text}")
                # response = self.model_router.route(trigger_text, context)

                # 4. ACT / VERIFY
                # self.ns.send_state("auditing", {})
                # global_state.update(status="auditing", current_thought="Executing action...")
                # result = execute_action(response)
                # global_state.add_moltbook_entry(f"Action executed: {result}")

                # Back to listening
                # self.ns.send_state("listening", {})
                # global_state.update(status="listening", current_thought="Awaiting stimuli...")
                pass

            except Exception as exc:
                logger.error("Error in AgentLoop: %s", exc, exc_info=True)
                self.ns.send_state("error", {"message": str(exc)})
                global_state.update(status="error", current_thought=f"Error: {exc}")
                global_state.add_moltbook_entry(f"[ERROR] {exc}")
                time.sleep(2.0) # Backoff on error
                self.ns.send_state("listening", {}) # Recover
                global_state.update(status="listening", current_thought="Recovered. Awaiting stimuli...")
