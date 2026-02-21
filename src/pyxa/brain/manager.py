"""
ContextManager — Aggressive context pruning for LLM conversations.

Keeps the conversation history lean by stripping stale OCR / vision
payloads and enforcing a sliding window on interaction count.
"""

from __future__ import annotations

import logging
import re
from copy import deepcopy
from typing import Any

logger = logging.getLogger(__name__)

# Tags that identify bulky vision/OCR content eligible for pruning.
_OCR_MARKERS = re.compile(
    r"\[OCR\]|\[VISION\]|\[SCREEN_CAPTURE\]|\[SCREENSHOT\]",
    re.IGNORECASE,
)

# Maximum number of user/assistant turn-pairs kept in the sliding window.
MAX_HISTORY_WINDOW = 15


class ContextManager:
    """Prunes conversation history to prevent context bloat.

    Rules
    -----
    1. The *system prompt* (role == "system") is **always** preserved.
    2. Any message whose ``content`` contains an OCR / vision marker
       and is **not** in the most recent 3 turns is removed entirely.
    3. After OCR pruning the history is trimmed to the last
       ``MAX_HISTORY_WINDOW`` interactions (system prompt excluded).
    """

    def __init__(
        self,
        max_window: int = MAX_HISTORY_WINDOW,
        recent_ocr_keep: int = 3,
    ) -> None:
        """
        Args:
            max_window: Sliding-window size (turn-pairs, excludes system).
            recent_ocr_keep: Number of most-recent turns whose OCR data
                             is allowed to survive pruning.
        """
        self._max_window = max_window
        self._recent_ocr_keep = recent_ocr_keep

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def prune(self, history: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Return a pruned **copy** of *history*.

        The original list is never mutated.
        """
        if not history:
            return []

        pruned = deepcopy(history)

        # --- 1. Separate system prompt from conversation ---------------
        system_msgs: list[dict[str, Any]] = []
        conversation: list[dict[str, Any]] = []

        for msg in pruned:
            if msg.get("role") == "system":
                system_msgs.append(msg)
            else:
                conversation.append(msg)

        # --- 2. Aggressively remove stale OCR / vision strings ---------
        if len(conversation) > self._recent_ocr_keep:
            safe_zone = conversation[-self._recent_ocr_keep :]
            prune_zone = conversation[: -self._recent_ocr_keep]

            prune_zone = [
                msg
                for msg in prune_zone
                if not self._is_ocr_content(msg)
            ]
            conversation = prune_zone + safe_zone

        # --- 3. Enforce sliding window ---------------------------------
        if len(conversation) > self._max_window:
            conversation = conversation[-self._max_window :]
            logger.debug(
                "Context pruned to %d messages (window=%d)",
                len(conversation),
                self._max_window,
            )

        return system_msgs + conversation

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    @staticmethod
    def _is_ocr_content(msg: dict[str, Any]) -> bool:
        """Return True if the message contains OCR / vision data."""
        content = msg.get("content", "")
        if isinstance(content, str):
            return bool(_OCR_MARKERS.search(content))
        # Handle multi-part content (list of dicts)
        if isinstance(content, list):
            return any(
                _OCR_MARKERS.search(part.get("text", ""))
                for part in content
                if isinstance(part, dict)
            )
        return False
