"""
DirectoryWatcher — Background monitor for automatic RAG ingestion.

Uses the `watchdog` library to observe `data/monitored_docs`. When a
new .txt or .pdf file is added or modified, it triggers the DocumentParser
and KnowledgeStore to update the local vector database seamlessly.
"""

from __future__ import annotations

import logging
import threading
import time
from pathlib import Path
from typing import Optional

from watchdog.events import FileSystemEventHandler, FileSystemEvent, FileCreatedEvent, FileModifiedEvent
from watchdog.observers import Observer

from pyxa.knowledge.ingest import DocumentParser
from pyxa.memory.vector_store import KnowledgeStore
from pyxa.core.agent_loop import global_state

logger = logging.getLogger(__name__)

_PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
_MONITORED_DIR = _PROJECT_ROOT / "data" / "monitored_docs"


class IngestionHandler(FileSystemEventHandler):
    """Handles file creation and modification events for RAG ingestion."""

    def __init__(self, parser: DocumentParser, store: KnowledgeStore) -> None:
        super().__init__()
        self.parser = parser
        self.store = store
        
        # Debounce dictionary to prevent multiple parsing runs for the same file in quick succession
        self._last_processed: dict[str, float] = {}

    def on_created(self, event: FileSystemEvent) -> None:
        self._process_event(event)

    def on_modified(self, event: FileSystemEvent) -> None:
        self._process_event(event)

    def _process_event(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return

        filepath = Path(event.src_path)
        if filepath.suffix.lower() not in (".txt", ".pdf"):
            return

        # Debounce (5 seconds)
        now = time.time()
        last_time = self._last_processed.get(str(filepath), 0)
        if now - last_time < 5.0:
            return
            
        self._last_processed[str(filepath)] = now

        logger.info("DirectoryWatcher detected change in: %s", filepath.name)
        
        # Parse and Embed
        try:
            # Short sleep to ensure the file has finished writing before reading
            time.sleep(1.0)
            
            chunks = self.parser.parse_file(filepath)
            if not chunks:
                logger.warning("No text extracted from %s", filepath.name)
                return
                
            num_embedded = self.store.add_chunks(chunks, source_file=filepath.name)
            
            # Announce via Local Feed
            msg = f"📚 Ingested {num_embedded} chunks from {filepath.name}"
            global_state.add_moltbook_entry(msg)
            logger.info(msg)
            
        except Exception as exc:
            logger.error("Failed to ingest %s: %s", filepath.name, exc)


class DirectoryWatcher:
    """Background service that monitors a directory for documents."""

    def __init__(self, watch_dir: str | Path = _MONITORED_DIR) -> None:
        self.watch_dir = Path(watch_dir)
        self.watch_dir.mkdir(parents=True, exist_ok=True)
        
        self.parser = DocumentParser()
        self.store = KnowledgeStore()
        self.observer = Observer()
        self.handler = IngestionHandler(self.parser, self.store)
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        """Start monitoring on a low-priority background thread."""
        logger.info("DirectoryWatcher starting on %s", self.watch_dir)
        self.observer.schedule(self.handler, str(self.watch_dir), recursive=False)
        self.observer.start()
        
        # Optionally perform an initial ingestion sweep here if needed
        # self._initial_sweep()

    def stop(self) -> None:
        """Stop monitoring."""
        logger.info("DirectoryWatcher stopping…")
        self.observer.stop()
        self.observer.join()
