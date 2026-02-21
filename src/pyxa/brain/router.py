"""
ModelRouter — Intent-based routing across LLM providers.

Routes each request to the most appropriate provider based on the
detected intent category:

    Planning / Security / Code Review  →  Claude (strong reasoning)
    General / Vision / Creative        →  Gemini (multimodal, fast)
    Simple OS Tasks / Offline          →  BitNet (local, low-latency)
"""

from __future__ import annotations

import logging
from typing import Optional

from pyxa.brain.providers import BaseProvider, BitNetProvider, ClaudeProvider, GeminiProvider
from pyxa.network.clawhub import ClawHubClient
from pyxa.core.agent_loop import global_state

logger = logging.getLogger(__name__)

# Intent → provider mapping.  Keys are lowercase intent categories.
_INTENT_MAP: dict[str, str] = {
    # Claude-class tasks
    "planning": "claude",
    "security": "claude",
    "code_review": "claude",
    "analysis": "claude",
    "debugging": "claude",
    # Gemini-class tasks
    "general": "gemini",
    "vision": "gemini",
    "creative": "gemini",
    "search": "gemini",
    "summarize": "gemini",
    # BitNet-class tasks (local / offline)
    "os_command": "bitnet",
    "file_operation": "bitnet",
    "system_info": "bitnet",
    "simple_query": "bitnet",
}


class ModelRouter:
    """Routes tasks to providers based on intent classification."""

    def __init__(
        self,
        gemini: Optional[GeminiProvider] = None,
        claude: Optional[ClaudeProvider] = None,
        bitnet: Optional[BitNetProvider] = None,
        default_provider: str = "gemini",
    ) -> None:
        self._providers: dict[str, BaseProvider] = {}
        if gemini:
            self._providers["gemini"] = gemini
        if claude:
            self._providers["claude"] = claude
        if bitnet:
            self._providers["bitnet"] = bitnet

        self._default = default_provider
        logger.info(
            "ModelRouter ready (providers=%s, default=%s)",
            list(self._providers.keys()),
            self._default,
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def route(
        self,
        prompt: str,
        intent: str,
        *,
        system: Optional[str] = None,
        **kwargs,
    ) -> str:
        """Route *prompt* to the best provider for *intent*.

        Falls back to the default provider when the intent is unknown
        or the mapped provider is not registered.
        """
        provider_name = _INTENT_MAP.get(intent.lower(), self._default)

        provider = self._providers.get(provider_name)
        if provider is None:
            # Fallback chain: default → first available.
            provider = self._providers.get(self._default)
            if provider is None and self._providers:
                provider = next(iter(self._providers.values()))
            if provider is None:
                raise RuntimeError("No LLM providers registered in ModelRouter.")
            provider_name = provider.name

        logger.info(
            "Routing intent=%r → provider=%r",
            intent,
            provider_name,
        )
        
        # Phase 14: Gap Analysis
        # If the intent is completely unknown or the provider fails because of a missing tool,
        # we intercept and query ClawHub for a new skill proposal.
        if intent.lower() not in _INTENT_MAP:
            logger.warning("Gap Analysis triggered: Unknown intent '%s'.", intent)
            try:
                # Lazy import locally if needed, or use a persistent client
                from pyxa.network.clawhub import ClawHubClient
                client = ClawHubClient()
                skills = client.search(intent)
                
                if skills:
                    # Update global state to trigger the UI proposal toast
                    logger.info("Proposing skills to user: %s", skills)
                    global_state.update(
                        pending_proposal={
                            "type": "skill_proposal",
                            "intent": intent,
                            "skills": skills
                        }
                    )
                    return f"I don't have a tool for '{intent}'. I've proposed a new community skill for you to approve."
            except Exception as exc:
                logger.error("Failed to search ClawHub for gap analysis: %s", exc)

        return await provider.generate(prompt, system=system, **kwargs)

    def get_provider(self, name: str) -> Optional[BaseProvider]:
        """Directly retrieve a registered provider by name."""
        return self._providers.get(name)

    @property
    def available_providers(self) -> list[str]:
        return list(self._providers.keys())
