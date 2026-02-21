"""
MoltbookLogger — Local-First Achievement & Activity Feed.

Appends structured events to the global agent state's moltbook_feed,
preventing cloud telemetry leakage while feeding the Tauri UI instantly.
"""

import logging
from typing import Literal

from pyxa.core.agent_loop import global_state

logger = logging.getLogger(__name__)

class MoltbookLogger:
    """Local ledger for agent actions and achievements."""

    @staticmethod
    def log(event_type: Literal["achieve", "log", "warn", "error"], message: str) -> None:
        """Append an event to the local Moltbook."""
        
        prefix = ""
        if event_type == "achieve":
            prefix = "[🏆 ACHIEVEMENT]"
        elif event_type == "log":
            prefix = "[LOG]"
        elif event_type == "warn":
            prefix = "[⚠ WARNING]"
        elif event_type == "error":
            prefix = "[❌ ERROR]"
            
        full_entry = f"{prefix} {message}".strip()
        
        # We don't write to disk yet, just to the real-time global state for Tauri
        global_state.add_moltbook_entry(full_entry)
        
        # Also proxy to standard logger
        if event_type == "error":
            logger.error("Moltbook: %s", message)
        elif event_type == "warn":
            logger.warning("Moltbook: %s", message)
        else:
            logger.info("Moltbook %s: %s", event_type.upper(), message)
