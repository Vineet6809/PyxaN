"""
ServiceWatchdog — Process resilience monitor.

Monitors the PIDs of the Tauri dashboard and Godot sidecar. If they exit
unexpectedly, the watchdog respawns them gracefully without tearing down
the entire application.
"""

from __future__ import annotations

import logging
import subprocess
import threading
import time
from typing import Dict, List

logger = logging.getLogger(__name__)

class ServiceWatchdog:
    """Monitors external processes and restarts them if they die."""

    def __init__(self) -> None:
        self._monitored_processes: Dict[str, dict] = {}
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._running = threading.Event()

    def register(self, name: str, cmd: List[str], cwd: str) -> None:
        """Register a process command to be monitored."""
        with self._lock:
            self._monitored_processes[name] = {
                "cmd": cmd,
                "cwd": cwd,
                "proc": None,
                "restarts": 0
            }
            logger.info("Registered %s with Watchdog.", name)

    def attach(self, name: str, proc: subprocess.Popen) -> None:
        """Attach an already running process to the watchdog."""
        with self._lock:
            if name in self._monitored_processes:
                self._monitored_processes[name]["proc"] = proc
                logger.info("Attached running %s to Watchdog (pid=%s).", name, proc.pid)

    def start(self) -> None:
        """Start the watchdog background thread."""
        if self._thread is not None and self._thread.is_alive():
            return
        
        self._running.set()
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True, name="watchdog")
        self._thread.start()
        logger.info("ServiceWatchdog started.")

    def stop(self) -> None:
        """Stop the watchdog thread."""
        self._running.clear()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
        logger.info("ServiceWatchdog stopped.")

    def _monitor_loop(self) -> None:
        """Continuously poll monitored processes."""
        while self._running.is_set():
            with self._lock:
                for name, info in self._monitored_processes.items():
                    proc: subprocess.Popen | None = info["proc"]
                    
                    if proc is None:
                        continue # Not started yet
                        
                    ret = proc.poll()
                    if ret is not None:
                        # Process died!
                        logger.warning("Watchdog detected %s died (exit code %s). Restarting...", name, ret)
                        info["restarts"] += 1
                        
                        try:
                            # Respawn
                            # (In a real scenario, passing sys.executable might be needed depending on the process)
                            new_proc = subprocess.Popen(
                                info["cmd"],
                                cwd=info["cwd"],
                                stdout=subprocess.DEVNULL, # Suppress output on respawn to avoid console mess
                                stderr=subprocess.DEVNULL
                            )
                            info["proc"] = new_proc
                            logger.info("Successfully restarted %s (pid=%s).", name, new_proc.pid)
                        except Exception as exc:
                            logger.error("Watchdog failed to restart %s: %s", name, exc)
                            info["proc"] = None # Will be skipped on next pass until manually started
                            
            time.sleep(3.0) # Check every 3 seconds
