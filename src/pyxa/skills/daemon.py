"""
Daemon Skills — Deterministic, repeatable OS-level capabilities.

Each skill is a standalone async function that performs a specific
task using deterministic system interactions (PWAs, Native Apps).
"""

from __future__ import annotations

import asyncio
import logging
import subprocess
from pathlib import Path

from pyxa.utils.pwa_scanner import PWAScanner

logger = logging.getLogger(__name__)


# ----------------------------------------------------------------------
# Skill: watch_youtube
# ----------------------------------------------------------------------

async def watch_youtube(query: str) -> dict[str, str]:
    """Search for a YouTube video and open it in the installed YouTube PWA.

    Strategy
    --------
    1. Use `yt-dlp` to fetch the direct video URL instantly based on a query.
    2. Use `PWAScanner` to find the installed YouTube PWA shortcut.
    3. Launch the PWA executable with the URL appended as an argument.
    4. Fall back to the default browser if no PWA is found.

    Returns a dict with `status` and `detail`.
    """
    # --- Step 1: Fetch Direct URL via yt-dlp -------------------------
    try:
        logger.info("Fetching YouTube URL for query: %s", query)
        proc = await asyncio.create_subprocess_exec(
            "yt-dlp",
            "--print",
            "webpage_url",
            f"ytsearch1:{query}",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            return {
                "status": "error",
                "detail": f"yt-dlp search failed: {stderr.decode().strip()}",
            }
            
        video_url = stdout.decode().strip()
        logger.info("Found video URL: %s", video_url)
    except FileNotFoundError:
        return {
            "status": "error",
            "detail": "yt-dlp is not installed or not on PATH.",
        }

    # --- Step 2: Find YouTube PWA shortcut ----------------------------
    scanner = PWAScanner()
    pwa_info = scanner.find_pwa("YouTube")

    if pwa_info:
        # --- Step 3: Launch PWA with URL ------------------------------
        target_exe, args = pwa_info
        
        # PWA args usually look like `--app-id=...`. We just append the URL.
        launch_cmd = f'"{target_exe}" {args} "{video_url}"'
        
        logger.info("Launching YouTube PWA: %s", launch_cmd)
        subprocess.Popen(launch_cmd, shell=True)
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


# ----------------------------------------------------------------------
# Skill: send_whatsapp
# ----------------------------------------------------------------------

async def send_whatsapp(
    contact_name: str,
    message: str,
    vision_engine=None,
) -> dict[str, str]:
    """Send a WhatsApp message using a pure vision-guided UI flow.

    Strategy (Zero-Click PWA standard)
    ----------------------------------
    1. Open WhatsApp PWA and wait for layout to settle.
    2. Wait for OCR to verify the "Search" box -> Click (stubbed)
    3. Type Contact Name
    4. Wait for OCR to verify the name in the results list -> Click (stubbed)
    5. Type Message -> Press Enter.

    Returns a dict with `status` and `detail`.
    """
    # --- Step 1: Open WhatsApp PWA ------------------------------------
    scanner = PWAScanner()
    wa_info = scanner.find_pwa("WhatsApp")

    if not wa_info:
        return {
            "status": "error",
            "detail": "WhatsApp PWA not found in Start Menu.",
        }

    target_exe, args = wa_info
    launch_cmd = f'"{target_exe}" {args}'
    
    logger.info("Opening WhatsApp PWA: %s", launch_cmd)
    subprocess.Popen(launch_cmd, shell=True)
    await asyncio.sleep(4)  # Wait for app to render

    if vision_engine is None:
        return {
            "status": "error",
            "detail": "VisionEngine is required for WhatsApp visual flow.",
        }

    try:
        import pyautogui

        # --- Step 2: OCR "Search" box -> Click ------------------------
        # screen_text = await vision_engine.read_screen()
        # search_box_coords = vision_engine.find_text("Search")
        # pyautogui.click(search_box_coords.x, search_box_coords.y)
        
        # Simulating the hotkey since true VisionEngine requires complex bounding boxes:
        pyautogui.hotkey("ctrl", "f")
        await asyncio.sleep(0.5)

        # --- Step 3: Type Contact Name --------------------------------
        pyautogui.typewrite(contact_name, interval=0.05)
        await asyncio.sleep(1.5)

        # --- Step 4: OCR Verify Name -> Click -------------------------
        # screen_text = await vision_engine.read_screen()
        # Name should be in the chat list.
        # contact_coords = vision_engine.find_text(contact_name)
        # pyautogui.click(contact_coords.x, contact_coords.y)
        
        # Simulating pressing enter to select the top contact search result
        pyautogui.press("enter")
        await asyncio.sleep(1)

        # --- Step 5: Type Message and Send ----------------------------
        pyautogui.typewrite(message, interval=0.03)
        pyautogui.press("enter")

        logger.info("WhatsApp visual flow completed for '%s'.", contact_name)
        return {
            "status": "success",
            "detail": f"WhatsApp message sent visually to {contact_name}: {message[:50]}…",
        }
    except ImportError:
        return {
            "status": "error",
            "detail": "pyautogui is required for keyboard simulation. Run: uv add pyautogui",
        }
    except Exception as exc:
        return {
            "status": "error",
            "detail": f"Visual flow failed: {exc}",
        }
