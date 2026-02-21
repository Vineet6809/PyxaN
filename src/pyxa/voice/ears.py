"""
HearingSystem — RealtimeSTT with Wake Word support.

Wraps RealtimeSTT.AudioToTextRecorder with openwakeword-based
activation so PyXA only processes speech after hearing its name.
"""

from __future__ import annotations

import logging
from typing import Callable, Optional

logger = logging.getLogger(__name__)

# TODO: Integrate Sarvam AI models here for optimal Hindi/Hinglish speech recognition later.

# Default wake words that activate the listening pipeline.
DEFAULT_WAKE_WORDS = ["pyxa", "jarvis"]


class HearingSystem:
    """Real-time speech-to-text with wake word gating."""

    def __init__(
        self,
        wake_words: Optional[list[str]] = None,
        on_transcription: Optional[Callable[[str], None]] = None,
    ) -> None:
        """
        Args:
            wake_words: Words that activate transcription (default: pyxa, jarvis).
            on_transcription: Callback invoked with the final transcribed text
                              after wake word detection.
        """
        self._wake_words = wake_words or DEFAULT_WAKE_WORDS
        self._on_transcription = on_transcription or self._default_callback
        self._recorder: Optional[object] = None
        self._is_listening = False

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def initialize(self) -> None:
        """Create and configure the AudioToTextRecorder."""
        try:
            from RealtimeSTT import AudioToTextRecorder
        except ImportError as exc:
            raise RuntimeError(
                "RealtimeSTT is required. Install it with: uv add RealtimeSTT"
            ) from exc

        self._recorder = AudioToTextRecorder(
            model="tiny.en",
            language="en",
            # Wake word configuration via openwakeword
            wake_words=" ".join(self._wake_words),
            wake_word_backend="oww",  # openwakeword backend
            wake_word_activation_delay=0.5,
            on_wakeword_detected=self._handle_wake_word,
        )
        logger.info(
            "HearingSystem initialised (wake_words=%s)",
            self._wake_words,
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Begin listening for wake words and transcribing speech."""
        if self._recorder is None:
            self.initialize()

        self._is_listening = True
        logger.info("HearingSystem listening…")
        self._recorder.text(self._on_transcription)

    def stop(self) -> None:
        """Stop the recorder gracefully."""
        self._is_listening = False
        if self._recorder is not None:
            self._recorder.stop()
            logger.info("HearingSystem stopped.")

    @property
    def is_listening(self) -> bool:
        return self._is_listening

    # ------------------------------------------------------------------
    # Internal handlers
    # ------------------------------------------------------------------

    def _handle_wake_word(self) -> None:
        """Called when a wake word is detected."""
        logger.info("Wake word detected — activating transcription.")

    @staticmethod
    def _default_callback(text: str) -> None:
        """Fallback callback that logs the transcribed text."""
        logger.info("Transcription: %s", text)
