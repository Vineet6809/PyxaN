"""
DocumentParser — Ingests .txt and .pdf files, extracting text and chunking it.

Provides pure semantic chunking for the local knowledge base.
"""

from __future__ import annotations

import logging
from pathlib import Path

from pypdf import PdfReader

logger = logging.getLogger(__name__)

class DocumentParser:
    """Reads TXT/PDF files and splits them into overlapping chunks."""

    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def parse_file(self, filepath: str | Path) -> list[str]:
        """Read a file and return a list of text chunks."""
        filepath = Path(filepath)
        if not filepath.exists():
            logger.error("File not found: %s", filepath)
            return []

        text = ""
        try:
            if filepath.suffix.lower() == ".txt":
                text = filepath.read_text(encoding="utf-8", errors="replace")
            elif filepath.suffix.lower() == ".pdf":
                reader = PdfReader(str(filepath))
                pages = [page.extract_text() for page in reader.pages if page.extract_text()]
                text = "\n".join(pages)
            else:
                logger.warning("Unsupported file type: %s", filepath.suffix)
                return []
        except Exception as exc:
            logger.error("Failed to parse %s: %s", filepath, exc)
            return []

        if not text.strip():
            return []

        return self._chunk_text(text)

    def _chunk_text(self, text: str) -> list[str]:
        """Split text into chunks of `chunk_size` words with `overlap` words."""
        # Simple word-based chunking for now (approximating tokens)
        words = text.split()
        chunks = []
        
        if not words:
            return chunks

        start = 0
        while start < len(words):
            end = start + self.chunk_size
            chunk = " ".join(words[start:end])
            chunks.append(chunk)
            start += (self.chunk_size - self.overlap)

        return chunks
