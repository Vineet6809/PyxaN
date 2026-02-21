"""
VisionEngine — Zero-Copy WinRT OCR Pipeline.

Captures the screen via mss (BGRA), maps raw bytes into a WinRT IBuffer
through DataWriter, constructs a SoftwareBitmap, and runs Windows.Media.Ocr
without ever writing an image to disk.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Optional

import mss
import mss.tools

logger = logging.getLogger(__name__)


class VisionEngine:
    """Zero-Copy screen-capture → OCR pipeline using WinRT APIs."""

    def __init__(self, monitor_index: int = 1) -> None:
        """
        Args:
            monitor_index: Which monitor to capture (1 = primary).
        """
        self._monitor_index = monitor_index
        self._ocr_engine: Optional[object] = None
        self._ready = False

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def initialize(self) -> None:
        """Lazily import WinRT bindings and create the OcrEngine."""
        try:
            from winsdk.windows.globalization import Language
            from winsdk.windows.media.ocr import OcrEngine as WinOcrEngine

            language = Language("en-US")
            self._ocr_engine = WinOcrEngine.try_create_from_language(language)

            if self._ocr_engine is None:
                raise RuntimeError(
                    "WinRT OcrEngine could not be created. "
                    "Ensure the en-US language pack is installed."
                )

            self._ready = True
            logger.info("VisionEngine initialised (monitor=%d)", self._monitor_index)
        except ImportError as exc:
            raise RuntimeError(
                "winsdk is required for VisionEngine. "
                "Install it with: uv add winsdk"
            ) from exc

    # ------------------------------------------------------------------
    # Core: Zero-Copy capture → OCR
    # ------------------------------------------------------------------

    async def capture_and_ocr(self) -> str:
        """
        Capture the screen and run OCR.  Returns the recognised text.

        Pipeline (zero-copy):
          1. mss grabs the screen as raw BGRA bytes.
          2. DataWriter.write_bytes() maps the buffer into an IBuffer.
          3. SoftwareBitmap.create_copy_from_buffer() builds the bitmap
             directly from the IBuffer — no file I/O.
          4. OcrEngine.recognize_async() extracts text.
        """
        if not self._ready:
            await self.initialize()

        # --- Step 1: Screen capture (raw BGRA) via mss ----------------
        with mss.mss() as sct:
            monitor = sct.monitors[self._monitor_index]
            screenshot = sct.grab(monitor)
            width = screenshot.width
            height = screenshot.height
            raw_bytes = bytes(screenshot.rgb)  # mss returns RGB; we'll handle below

        # mss.grab() gives us BGRA in screenshot.raw, use that for true zero-copy
        with mss.mss() as sct:
            monitor = sct.monitors[self._monitor_index]
            screenshot = sct.grab(monitor)
            width = screenshot.width
            height = screenshot.height
            bgra_bytes = bytearray(screenshot.raw)

        # --- Step 2: Map raw bytes into WinRT IBuffer via DataWriter ---
        from winsdk.windows.storage.streams import (
            DataWriter,
            InMemoryRandomAccessStream,
        )

        stream = InMemoryRandomAccessStream()
        writer = DataWriter(stream)
        writer.write_bytes(bgra_bytes)
        await asyncio.wrap_future(writer.store_async())
        await asyncio.wrap_future(writer.flush_async())
        writer.detach_stream()

        # Read back as IBuffer
        stream.seek(0)
        from winsdk.windows.storage.streams import DataReader

        reader = DataReader(stream)
        await asyncio.wrap_future(reader.load_async(len(bgra_bytes)))
        ibuffer = reader.read_buffer(len(bgra_bytes))

        # --- Step 3: SoftwareBitmap from IBuffer (no disk I/O) ---------
        from winsdk.windows.graphics.imaging import (
            BitmapPixelFormat,
            SoftwareBitmap,
        )

        bitmap = SoftwareBitmap.create_copy_from_buffer(
            ibuffer,
            BitmapPixelFormat.BGRA8,
            width,
            height,
        )

        # --- Step 4: Run OCR ------------------------------------------
        result = await asyncio.wrap_future(
            self._ocr_engine.recognize_async(bitmap)
        )

        text = result.text.strip()
        logger.debug("OCR captured %d characters", len(text))
        return text

    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------

    async def read_screen(self) -> str:
        """Public alias for capture_and_ocr."""
        return await self.capture_and_ocr()
