"""
SuperMemory — Dual-layer persistent memory system.

Layer 1:  LanceDB vector store (semantic search via fastembed).
Layer 2:  SQLite knowledge graph for explicit entity relationships
          (user preferences, system paths, learned facts).
"""

from __future__ import annotations

import json
import logging
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import lancedb

logger = logging.getLogger(__name__)

# Default paths (relative to project root or a configurable data dir).
_DEFAULT_DATA_DIR = Path("data/memory")
_LANCE_DIR = "lance_vectors"
_SQLITE_FILE = "knowledge.db"


class SuperMemory:
    """Dual-layer memory: vector search + knowledge graph."""

    def __init__(self, data_dir: Optional[Path] = None) -> None:
        self._data_dir = data_dir or _DEFAULT_DATA_DIR
        self._data_dir.mkdir(parents=True, exist_ok=True)

        # --- Layer 1: LanceDB vector store ----------------------------
        self._lance_path = str(self._data_dir / _LANCE_DIR)
        self._lance_db: Optional[lancedb.DBConnection] = None
        self._table: Optional[Any] = None

        # --- Layer 2: SQLite knowledge graph --------------------------
        self._sqlite_path = str(self._data_dir / _SQLITE_FILE)
        self._conn: Optional[sqlite3.Connection] = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def initialize(self) -> None:
        """Open both stores and ensure schemas exist."""
        self._init_lance()
        self._init_sqlite()
        logger.info("SuperMemory initialised at %s", self._data_dir)

    def close(self) -> None:
        """Cleanly release resources."""
        if self._conn:
            self._conn.close()
            self._conn = None
        logger.info("SuperMemory closed.")

    # ------------------------------------------------------------------
    # Layer 1 — Semantic Vector Store (LanceDB + fastembed)
    # ------------------------------------------------------------------

    def _init_lance(self) -> None:
        self._lance_db = lancedb.connect(self._lance_path)

        # Create or open the memories table.
        try:
            self._table = self._lance_db.open_table("memories")
            logger.debug("Opened existing LanceDB table 'memories'.")
        except Exception:
            # Table doesn't exist yet — will be created on first insert.
            self._table = None
            logger.debug("LanceDB table 'memories' will be created on first store.")

    def store_memory(self, text: str, metadata: Optional[dict[str, Any]] = None) -> None:
        """Embed *text* via fastembed and upsert into LanceDB."""
        from fastembed import TextEmbedding

        model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        embeddings = list(model.embed([text]))
        vector = embeddings[0].tolist()

        record = {
            "text": text,
            "vector": vector,
            "metadata": json.dumps(metadata or {}),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        if self._table is None:
            self._table = self._lance_db.create_table("memories", [record])
        else:
            self._table.add([record])

        logger.debug("Stored memory: %.60s…", text)

    def search_memory(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        """Semantic search across stored memories."""
        if self._table is None:
            return []

        from fastembed import TextEmbedding

        model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        query_vec = list(model.embed([query]))[0].tolist()

        results = (
            self._table.search(query_vec)
            .limit(top_k)
            .to_list()
        )
        return results

    # ------------------------------------------------------------------
    # Layer 2 — SQLite Knowledge Graph
    # ------------------------------------------------------------------

    def _init_sqlite(self) -> None:
        self._conn = sqlite3.connect(self._sqlite_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS entities (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT    NOT NULL UNIQUE,
                kind        TEXT    NOT NULL DEFAULT 'generic',
                data        TEXT,
                created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS relationships (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id   INTEGER NOT NULL REFERENCES entities(id),
                target_id   INTEGER NOT NULL REFERENCES entities(id),
                relation    TEXT    NOT NULL,
                weight      REAL    NOT NULL DEFAULT 1.0,
                created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
            );

            CREATE INDEX IF NOT EXISTS idx_entity_name ON entities(name);
            CREATE INDEX IF NOT EXISTS idx_rel_source  ON relationships(source_id);
            CREATE INDEX IF NOT EXISTS idx_rel_target  ON relationships(target_id);
            """
        )
        self._conn.commit()

    def add_entity(self, name: str, kind: str = "generic", data: Optional[dict] = None) -> int:
        """Insert or ignore an entity. Returns its row id."""
        cur = self._conn.execute(
            "INSERT OR IGNORE INTO entities (name, kind, data) VALUES (?, ?, ?)",
            (name, kind, json.dumps(data or {})),
        )
        self._conn.commit()
        # Fetch the id (works for both insert and ignore).
        row = self._conn.execute(
            "SELECT id FROM entities WHERE name = ?", (name,)
        ).fetchone()
        return row["id"]

    def add_relationship(
        self,
        source: str,
        target: str,
        relation: str,
        weight: float = 1.0,
    ) -> None:
        """Create a directed edge between two entities (auto-creating them)."""
        src_id = self.add_entity(source)
        tgt_id = self.add_entity(target)
        self._conn.execute(
            "INSERT INTO relationships (source_id, target_id, relation, weight) VALUES (?, ?, ?, ?)",
            (src_id, tgt_id, relation, weight),
        )
        self._conn.commit()
        logger.debug("Linked '%s' -[%s]-> '%s'", source, relation, target)

    def query_relations(self, entity_name: str) -> list[dict[str, Any]]:
        """Return all relationships originating from *entity_name*."""
        rows = self._conn.execute(
            """
            SELECT e2.name AS target, r.relation, r.weight
            FROM relationships r
            JOIN entities e1 ON r.source_id = e1.id
            JOIN entities e2 ON r.target_id = e2.id
            WHERE e1.name = ?
            ORDER BY r.weight DESC
            """,
            (entity_name,),
        ).fetchall()
        return [dict(row) for row in rows]

    def get_entity(self, name: str) -> Optional[dict[str, Any]]:
        """Retrieve an entity by name."""
        row = self._conn.execute(
            "SELECT * FROM entities WHERE name = ?", (name,)
        ).fetchone()
        return dict(row) if row else None
