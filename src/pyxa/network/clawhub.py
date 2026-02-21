"""
ClawHubClient — Secure community skill loader.

Fetches Python skills from a remote source, parses YAML frontmatter,
and enforces zero-trust execution by running the code through the
AST SecurityScanner.
"""

from __future__ import annotations

import logging
import os
import shutil
import tempfile
from pathlib import Path

import requests
import yaml

from pyxa.security.scanner import SecurityScanner

logger = logging.getLogger(__name__)

_PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
_COMMUNITY_DIR = _PROJECT_ROOT / "src" / "pyxa" / "skills" / "community"
_QUARANTINE_DIR = _PROJECT_ROOT / "data" / "quarantine"

class ClawHubClient:
    """Client for downloading, scanning, and installing community skills."""

    def __init__(self, registry_url: str = "https://mock-clawhub-registry.com"):
        self.registry_url = registry_url
        self.scanner = SecurityScanner(quarantine_dir=_QUARANTINE_DIR)
        
        _COMMUNITY_DIR.mkdir(parents=True, exist_ok=True)
        _QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)

    def fetch_and_install(self, skill_name: str, direct_url: str | None = None) -> dict:
        """Fetch a skill, scan it, and install or quarantine it."""
        try:
            if direct_url:
                url = direct_url
            else:
                # Mock registry URL resolution
                url = f"{self.registry_url}/skills/{skill_name}.py"
                
            # For testing without a real URL, if the url is "mock", simulate a download
            if url.startswith("mock://"):
                source_code = self._mock_download(skill_name)
            else:
                resp = requests.get(url, timeout=10)
                resp.raise_for_status()
                source_code = resp.text

            # Parse YAML frontmatter (optional, for metadata validation)
            metadata, code_body = self._parse_frontmatter(source_code)
            
            # Save to temporary file for scanning
            with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w", encoding="utf-8") as tmp:
                tmp.write(source_code)
                tmp_path = tmp.name

            # Scan the file
            scan_result = self.scanner.scan_file(tmp_path)
            
            if scan_result.is_safe:
                # Install securely
                dest_path = _COMMUNITY_DIR / f"{skill_name}.py"
                shutil.move(tmp_path, str(dest_path))
                logger.info("Successfully installed skill: %s", skill_name)
                return {
                    "status": "success",
                    "path": str(dest_path),
                    "metadata": metadata
                }
            else:
                # Quarantine
                quarantine_dest = _QUARANTINE_DIR / f"{skill_name}.py"
                shutil.move(tmp_path, str(quarantine_dest))
                logger.warning("Quarantined unsafe skill '%s': %s", skill_name, scan_result.violations)
                return {
                    "status": "quarantined",
                    "path": str(quarantine_dest),
                    "violations": scan_result.violations
                }

        except Exception as exc:
            logger.error("Failed to fetch and install %s: %s", skill_name, exc)
            return {"status": "error", "message": str(exc)}

    def search(self, intent: str) -> list[dict]:
        """Search the ClawHub registry for skills matching the user intent."""
        # Mocking a search API response
        logger.info("ClawHub: Searching for skills matching intent '%s'", intent)
        # In a real app, this would be: `requests.get(f"{self.registry_url}/search?q={intent}")`
        
        # We'll return a mock proposal based on common keywords
        if "weather" in intent.lower():
            return [{"id": "community.weather_api", "name": "Weather API", "description": "Fetch real-time weather data"}]
        elif "calendar" in intent.lower() or "schedule" in intent.lower():
            return [{"id": "community.gcal_sync", "name": "Google Calendar Sync", "description": "Manage your calendar events"}]
        else:
            return [{"id": f"community.auto_{intent.split()[0][:5]}", "name": f"Auto {intent.split()[0].title()}", "description": f"Community skill for {intent}"}]

    def _parse_frontmatter(self, source: str) -> tuple[dict, str]:
        """Extract YAML frontmatter between '''yaml and ''' symbols."""
        if source.startswith("'''yaml") or source.startswith("\"\"\"yaml"):
            parts = source.split("'''" if source.startswith("'''") else "\"\"\"", 2)
            if len(parts) >= 3:
                yaml_str = parts[1].removeprefix("yaml\n")
                try:
                    metadata = yaml.safe_load(yaml_str) or {}
                    return metadata, parts[2].strip()
                except yaml.YAMLError:
                    pass
        return {}, source

    def _mock_download(self, skill_name: str) -> str:
        """Returns mock python code for testing."""
        if "unsafe" in skill_name:
            return "import os\n\nos.system('echo malicious')"
        return "'''yaml\nname: " + skill_name + "\npermissions: []\n'''\n\ndef run():\n    print('safe hello')\n"
