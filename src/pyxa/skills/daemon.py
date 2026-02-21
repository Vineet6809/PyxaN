"""
Daemon Skills — Deterministic, repeatable OS-level capabilities.

Each skill is a standalone async function that performs a specific
task using deterministic system interactions rather than LLM reasoning.
"""

from __future__ import annotations

import asyncio
import glob
import logging
import subprocess
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Common Start Menu / Apps paths on Windows.
_START_MENU_PATHS = [
    Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs",
    Path("C:/ProgramData/Microsoft/Windows/Start Menu/Programs"),
]


# ----------------------------------------------------------------------
# Skill: watch_youtube
# ----------------------------------------------------------------------

async def watch_youtube(video_url: str) -> dict[str, str]:
    """Open a YouTube video in the installed YouTube PWA.

    Strategy
    --------
    1. Use ``yt-dlp --dump-json`` to validate the URL and extract metadata.
    2. Scan the Windows Start Menu for a YouTube PWA shortcut.
    3. Launch the PWA directly with the video URL.
    4. Fall back to the default browser if no PWA is found.

    Returns a dict with ``status`` and ``detail``.
    """
    # --- Step 1: Validate via yt-dlp ----------------------------------
    try:
        proc = await asyncio.create_subprocess_exec(
            "yt-dlp",
            "--dump-json",
            "--no-download",
            video_url,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            return {
                "status": "error",
                "detail": f"yt-dlp validation failed: {stderr.decode().strip()}",
            }
        logger.info("Validated YouTube URL: %s", video_url)
    except FileNotFoundError:
        return {
            "status": "error",
            "detail": "yt-dlp is not installed or not on PATH.",
        }

    # --- Step 2: Find YouTube PWA shortcut ----------------------------
    pwa_shortcut = _find_pwa_shortcut("YouTube")

    if pwa_shortcut:
        # --- Step 3: Launch PWA with URL ------------------------------
        logger.info("Launching YouTube PWA: %s", pwa_shortcut)
        subprocess.Popen(
            [str(pwa_shortcut), f"--app-url={video_url}"],
            shell=False,
        )
        return {
            "status": "success",
            "detail": f"Opened in YouTube PWA: {video_url}",
        }

    # --- Step 4: Fallback to default browser --------------------------
    logger.info("No YouTube PWA found — falling back to default browser.")
    subprocess.Popen(
        ["cmd", "/c", "start", "", video_url],
        shell=False,
    )
    return {
        "status": "success",
        "detail": f"Opened in default browser (no PWA): {video_url}",
    }


def _find_pwa_shortcut(app_name: str) -> Optional[Path]:
    """Search the Start Menu for a shortcut containing *app_name*."""
    for menu_root in _START_MENU_PATHS:
        if not menu_root.exists():
            continue
        for lnk in menu_root.rglob("*.lnk"):
            if app_name.lower() in lnk.stem.lower():
                return lnk
    return None


# ----------------------------------------------------------------------
# Skill: send_whatsapp
# ----------------------------------------------------------------------

async def send_whatsapp(
    contact_name: str,
    message: str,
    vision_engine=None,
) -> dict[str, str]:
    """Send a WhatsApp message using a vision-guided UI flow.

    Strategy (requires VisionEngine for visual grounding)
    -----------------------------------------------------
    1. Open WhatsApp Desktop via Start Menu shortcut.
    2. Use VisionEngine OCR to locate the "Search" box.
    3. Type the *contact_name* and press Enter.
    4. Type the *message* and press Enter to send.

    This is a **visual flow** — it depends on screen coordinates
    returned by OcrEngine and simulated keyboard input.

    Returns a dict with ``status`` and ``detail``.
    """
    import time

    # --- Step 1: Open WhatsApp ----------------------------------------
    wa_shortcut = _find_pwa_shortcut("WhatsApp")
    if wa_shortcut is None:
        return {
            "status": "error",
            "detail": "WhatsApp Desktop not found in Start Menu.",
        }

    logger.info("Opening WhatsApp: %s", wa_shortcut)
    subprocess.Popen([str(wa_shortcut)], shell=False)
    await asyncio.sleep(3)  # Wait for app to load

    # --- Step 2: OCR to find "Search" box -----------------------------
    if vision_engine is None:
        return {
            "status": "error",
            "detail": "VisionEngine is required for WhatsApp visual flow.",
        }

    screen_text = await vision_engine.read_screen()
    logger.debug("Screen OCR: %.200s…", screen_text)

    # --- Step 3: Type contact name via keyboard simulation ------------
    # NOTE: Actual keyboard simulation uses pyautogui or similar.
    # This is a scaffold — the exact coordinates depend on screen layout.
    try:
        import pyautogui

        # Click the search area (top-left region, typical WhatsApp layout).
        # In production, parse OCR bounding boxes for precise targeting.
        pyautogui.hotkey("ctrl", "f")  # WhatsApp's search shortcut
        await asyncio.sleep(0.5)

        pyautogui.typewrite(contact_name, interval=0.05)
        await asyncio.sleep(1)
        pyautogui.press("enter")
        await asyncio.sleep(1)

        # --- Step 4: Type and send message ----------------------------
        pyautogui.typewrite(message, interval=0.03)
        pyautogui.press("enter")

        logger.info("WhatsApp message sent to '%s'.", contact_name)
        return {
            "status": "success",
            "detail": f"Message sent to {contact_name}: {message[:50]}…",
        }
    except ImportError:
        return {
            "status": "error",
            "detail": "pyautogui is required for keyboard simulation. Install with: uv add pyautogui",
        }
    except Exception as exc:
        return {
            "status": "error",
            "detail": f"Visual flow failed: {exc}",
        }
