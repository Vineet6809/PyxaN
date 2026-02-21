"""
PWAScanner — Utility to parse Windows Shortcuts (.lnk) and extract PWA targets.

Uses win32com to read the TargetPath and Arguments of installed PWAs
in the Windows Start Menu, enabling "Zero-Click" native app routing.
"""

import os
from pathlib import Path
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)

# Common Start Menu Paths
_START_MENU_PATHS = [
    Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs",
    Path("C:/ProgramData/Microsoft/Windows/Start Menu/Programs"),
]

class PWAScanner:
    """Scans the Start Menu for PWA shortcuts and extracts their executables and arguments."""

    def __init__(self):
        try:
            import win32com.client
            self.shell = win32com.client.Dispatch("WScript.Shell")
        except ImportError:
            logger.error("win32com is not installed. Run: uv add pywin32")
            self.shell = None

    def find_pwa(self, app_name: str) -> Optional[Tuple[str, str]]:
        """
        Find a PWA shortcut by name and return its executable and arguments.

        Args:
            app_name: The name of the PWA to find (e.g., "YouTube", "WhatsApp").

        Returns:
            A tuple of (target_executable, arguments) if found, else None.
        """
        if not self.shell:
            return None

        # Fix capitalization logic for finding files
        app_name_lower = app_name.lower()
        
        for menu_root in _START_MENU_PATHS:
            if not menu_root.exists():
                continue
                
            for lnk_path in menu_root.rglob("*.lnk"):
                if app_name_lower in lnk_path.stem.lower():
                    try:
                        shortcut = self.shell.CreateShortCut(str(lnk_path))
                        target_path = shortcut.Targetpath
                        arguments = shortcut.Arguments
                        
                        logger.info("Found %s PWA: %s (Args: %s)", app_name, target_path, arguments)
                        return (target_path, arguments)
                        
                    except Exception as e:
                        logger.warning("Failed to parse shortcut %s: %s", lnk_path, e)
                        
        logger.warning("PWA '%s' not found in Start Menu.", app_name)
        return None
