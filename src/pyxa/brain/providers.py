"""
LLM Providers — Unified interface for multi-model orchestration.

Each provider wraps a specific LLM backend behind a common
``generate(prompt, **kwargs)`` async interface so the ModelRouter
can dispatch transparently.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any, Optional

logger = logging.getLogger(__name__)


class BaseProvider(ABC):
    """Abstract base for all LLM providers."""

    name: str = "base"

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> str:
        """Generate a completion and return the text response."""
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name!r}>"


# ----------------------------------------------------------------------
# Gemini Provider (google-generativeai)
# ----------------------------------------------------------------------

class GeminiProvider(BaseProvider):
    """Google Gemini via the ``google.generativeai`` SDK."""

    name = "gemini"

    def __init__(
        self,
        model: str = "gemini-2.5-flash",
        api_key: Optional[str] = None,
    ) -> None:
        import google.generativeai as genai

        if api_key:
            genai.configure(api_key=api_key)

        self._genai = genai
        self._model_name = model
        logger.info("GeminiProvider ready (model=%s)", model)

    async def generate(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> str:
        model = self._genai.GenerativeModel(
            model_name=self._model_name,
            system_instruction=system,
            generation_config=self._genai.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
        )
        response = model.generate_content(prompt)
        return response.text


# ----------------------------------------------------------------------
# Claude Provider (anthropic)
# ----------------------------------------------------------------------

class ClaudeProvider(BaseProvider):
    """Anthropic Claude via the ``anthropic`` SDK."""

    name = "claude"

    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        api_key: Optional[str] = None,
    ) -> None:
        import anthropic

        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model
        logger.info("ClaudeProvider ready (model=%s)", model)

    async def generate(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> str:
        messages = [{"role": "user", "content": prompt}]
        response = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            system=system or "",
            messages=messages,
        )
        return response.content[0].text


# ----------------------------------------------------------------------
# BitNet Provider (stub for local 1.58-bit execution)
# ----------------------------------------------------------------------

class BitNetProvider(BaseProvider):
    """Stub for local 1.58-bit model execution.

    This provider will be wired to a local BitNet inference server
    once the quantised model weights are available.  For now it
    returns a placeholder response indicating the offline engine
    would handle this request.
    """

    name = "bitnet"

    def __init__(self, model_path: Optional[str] = None) -> None:
        self._model_path = model_path
        self._loaded = False
        logger.info(
            "BitNetProvider initialised (stub) — model_path=%s",
            model_path or "<not set>",
        )

    async def generate(
        self,
        prompt: str,
        *,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> str:
        # TODO: Replace with actual local inference call.
        logger.warning("BitNetProvider is a stub — returning placeholder.")
        return (
            "[BitNet Stub] Local 1.58-bit model not yet loaded. "
            "Prompt received (%d chars). "
            "Wire this to the local inference server." % len(prompt)
        )
