"""
KnowledgeStore — Zero-Cloud Desktop RAG Database.

Uses local FastEmbed models to generate embeddings and LanceDB
to store and query the vector space, ensuring user documents
never leave the machine.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import lancedb
from fastembed import TextEmbedding

logger = logging.getLogger(__name__)

_PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
_LANCEDB_PATH = _PROJECT_ROOT / "data" / "lancedb"


class KnowledgeStore:
    """Manages the local vector database and embeddings for RAG."""

    def __init__(self, db_path: str | Path = _LANCEDB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info("Initializing KnowledgeStore at %s", self.db_path)
        self.db = lancedb.connect(str(self.db_path))
        
        # Initialize FastEmbed (downloads model on first run if missing)
        # Using a small, fast model suitable for local CPU inference
        self.embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        self.table_name = "knowledge"

    def _get_or_create_table(self) -> lancedb.table.Table:
        """Get the LanceDB table, creating it if it doesn't exist."""
        if self.table_name in self.db.table_names():
            return self.db.open_table(self.table_name)
            
        # Create empty table schema by adding a dummy record then deleting it
        # This is simpler than defining the full PyArrow schema manually
        dummy_embedding = next(self.embedding_model.embed(["dummy"]))
        table = self.db.create_table(
            self.table_name,
            data=[{"vector": dummy_embedding, "text": "dummy", "source": "none"}]
        )
        table.delete("source = 'none'")
        return table

    def add_chunks(self, chunks: list[str], source_file: str) -> int:
        """Embed and store a list of text chunks.
        
        Returns the number of chunks successfully added.
        """
        if not chunks:
            return 0
            
        logger.info("Embedding %d chunks from %s...", len(chunks), source_file)
        table = self._get_or_create_table()
        
        # FastEmbed yields generators, we need a list
        embeddings_gen = self.embedding_model.embed(chunks)
        embeddings = list(embeddings_gen)
        
        data = []
        for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            data.append({
                "vector": emb,
                "text": chunk,
                "source": source_file,
                "chunk_id": i
            })
            
        table.add(data)
        logger.info("Stored %d embedded chunks in KnowledgeStore.", len(data))
        return len(data)

    def search(self, query: str, limit: int = 3) -> list[dict]:
        """Search the knowledge base for the most relevant chunks."""
        try:
            if self.table_name not in self.db.table_names():
                logger.warning("KnowledgeStore table is empty.")
                return []
                
            table = self.db.open_table(self.table_name)
            
            # Embed the search query
            query_embedding = next(self.embedding_model.embed([query]))
            
            # Perform vector search
            results = table.search(query_embedding).limit(limit).to_list()
            
            # Return cleaned up results
            return [
                {
                    "text": res["text"],
                    "source": res["source"],
                    "distance": res["_distance"]
                }
                for res in results
            ]
            
        except Exception as exc:
            logger.error("KnowledgeStore search failed: %s", exc)
            return []
