"""
ApprovalGate — Human-in-the-Loop approval for high-risk actions.

Before executing any destructive or high-risk skill, the AgentLoop calls
`ApprovalGate.request()`. This pauses the loop's threading.Event and sets
the global state to "awaiting_approval", allowing the user to review and
approve or deny the action from the Tauri dashboard.
"""

from __future__ import annotations

import logging
import threading
from typing import Optional

from pyxa.core.agent_loop import global_state

logger = logging.getLogger(__name__)


class ApprovalGate:
    """Blocks agent execution until the user explicitly approves."""

    def __init__(self) -> None:
        self._approval_event = threading.Event()
        self._approved: Optional[bool] = None

    def request(self, action_description: str, loop_active_event: threading.Event) -> bool:
        """Request human approval for a high-risk action.

        This method:
        1. Pauses the AgentLoop by clearing its active event.
        2. Sets global state to "awaiting_approval".
        3. Blocks until the user approves or denies.

        Args:
            action_description: What the agent wants to do (shown in UI).
            loop_active_event: The AgentLoop's `_active` threading.Event.

        Returns:
            True if approved, False if denied or timed out.
        """
        self._approval_event.clear()
        self._approved = None

        # Pause the agent loop
        loop_active_event.clear()

        # Update dashboard state
        global_state.update(
            status="awaiting_approval",
            current_thought=f"⚠ APPROVAL REQUIRED: {action_description}",
        )
        global_state.add_moltbook_entry(f"[GATE] Awaiting approval: {action_description}")

        logger.warning("ApprovalGate: Awaiting user approval for: %s", action_description)

        # Block until approve() or deny() is called (or timeout after 5 min)
        granted = self._approval_event.wait(timeout=300)

        if not granted or not self._approved:
            global_state.update(
                status="listening",
                current_thought="Action denied or timed out.",
            )
            global_state.add_moltbook_entry(f"[GATE] Denied/Timed out: {action_description}")
            loop_active_event.set()  # Resume loop
            logger.info("ApprovalGate: Action denied or timed out.")
            return False

        # Approved
        global_state.update(
            status="executing",
            current_thought=f"Executing approved action: {action_description}",
        )
        global_state.add_moltbook_entry(f"[GATE] Approved: {action_description}")
        loop_active_event.set()  # Resume loop
        logger.info("ApprovalGate: Action approved.")
        return True

    def approve(self) -> None:
        """Grant approval for the pending action."""
        self._approved = True
        self._approval_event.set()

    def deny(self) -> None:
        """Deny the pending action."""
        self._approved = False
        self._approval_event.set()
