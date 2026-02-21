"""
SecretsManager — Secure credential handling.

Reads and writes API keys to a local `data/secrets.json` file.
This file is heavily parsed and tracked by the gitignore.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict

logger = logging.getLogger(__name__)

SECRETS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
    "data", "secrets.json"
)

class SecretsManager:
    """Manages sensitive API credentials and tokens persistently."""

    def __init__(self, secrets_path: str = SECRETS_FILE) -> None:
        self.secrets_path = secrets_path
        self._secrets: Dict[str, str] = {}
        self._ensure_directory()
        self.load()

    def _ensure_directory(self) -> None:
        """Create the data directory if it doesn't exist."""
        os.makedirs(os.path.dirname(self.secrets_path), exist_ok=True)
        # Ensure file exists
        if not os.path.isfile(self.secrets_path):
            with open(self.secrets_path, "w", encoding="utf-8") as f:
                json.dump({}, f)
            logger.info("Created new empty secrets file at %s", self.secrets_path)

    def load(self) -> None:
        """Load secrets from disk."""
        try:
            with open(self.secrets_path, "r", encoding="utf-8") as f:
                self._secrets = json.load(f)
            logger.debug("Loaded %d secrets from %s", len(self._secrets), self.secrets_path)
        except Exception as exc:
            logger.error("Failed to load secrets from %s: %s", self.secrets_path, exc)
            self._secrets = {}

    def save(self) -> None:
        """Save secrets to disk."""
        try:
            with open(self.secrets_path, "w", encoding="utf-8") as f:
                json.dump(self._secrets, f, indent=4)
            logger.debug("Saved secrets to %s", self.secrets_path)
        except Exception as exc:
            logger.error("Failed to save secrets to %s: %s", self.secrets_path, exc)

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a secret by key. First checks environment variables."""
        # Environment variables take precedence
        env_val = os.getenv(key)
        if env_val is not None:
            return env_val
        return self._secrets.get(key, default)

    def set(self, key: str, value: str) -> None:
        """Set a secret and save to disk."""
        self._secrets[key] = value
        self.save()

    def delete(self, key: str) -> bool:
        """Delete a secret. Returns True if deleted."""
        if key in self._secrets:
            del self._secrets[key]
            self.save()
            return True
        return False
