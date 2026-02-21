"""
run_all.py — Master orchestrator for PyXA v1.0.

Spawns all three processes simultaneously:
  1. FastAPI backend     (uvicorn on 127.0.0.1:8000)
  2. Tauri dashboard     (npm run tauri dev inside ui/dashboard)
  3. Godot avatar sidecar (godot --path ./godot)

All child processes are terminated cleanly when the master
script receives SIGINT (Ctrl+C) or is killed.
"""

from __future__ import annotations

import atexit
import os
import signal
import subprocess
import sys
import time

# -------------------------------------------------------------------
# Resolve project root relative to THIS script's location,
# so the orchestrator works regardless of the caller's CWD.
# -------------------------------------------------------------------

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Prefer the project's .venv Python (has all uv-managed deps like fastmcp).
_VENV_PYTHON = os.path.join(PROJECT_ROOT, ".venv", "Scripts", "python.exe")
if not os.path.isfile(_VENV_PYTHON):
    # Linux / macOS fallback
    _VENV_PYTHON = os.path.join(PROJECT_ROOT, ".venv", "bin", "python")
if not os.path.isfile(_VENV_PYTHON):
    _VENV_PYTHON = sys.executable  # last resort

# -------------------------------------------------------------------
# Process definitions
# -------------------------------------------------------------------

PROCESSES: list[dict] = [
    {
        "name": "FastAPI Server",
        "cmd": [_VENV_PYTHON, "-m",
                "uvicorn", "src.pyxa.server.api:app",
                "--host", "127.0.0.1", "--port", "8000", "--reload"],
        "cwd": PROJECT_ROOT,
    },
    {
        "name": "Tauri Dashboard",
        "cmd": ["npm", "run", "tauri", "dev"],
        "cwd": os.path.join(PROJECT_ROOT, "ui", "dashboard"),
    },
    # Godot Avatar — disabled by default (requires 'godot' on PATH).
    # Uncomment to enable:
    # {
    #     "name": "Godot Avatar",
    #     "cmd": ["godot", "--path", os.path.join(PROJECT_ROOT, "godot")],
    #     "cwd": PROJECT_ROOT,
    # },
]

# -------------------------------------------------------------------
# Globals
# -------------------------------------------------------------------

_children: list[subprocess.Popen] = []


def _cleanup() -> None:
    """Terminate all child processes."""
    for proc in _children:
        if proc.poll() is None:
            print(f"[run_all] Stopping {proc.args[0]}… (pid={proc.pid})")
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
    _children.clear()


def _signal_handler(signum, frame):
    """Handle Ctrl+C gracefully."""
    print("\n[run_all] Caught signal — shutting down all processes…")
    _cleanup()
    sys.exit(0)


def main() -> None:
    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)
    atexit.register(_cleanup)

    print("=" * 60)
    print("  PyXA v1.0 — Master Orchestrator")
    print("=" * 60)

    for spec in PROCESSES:
        name = spec["name"]
        cmd = spec["cmd"]
        cwd = spec.get("cwd", ".")

        print(f"[run_all] Starting {name}…")
        try:
            # On Windows, commands like 'npm' or 'godot' might be .cmd or .bat files, 
            # which Popen can't find without shell=True unless the full extension is given.
            use_shell = sys.platform == "win32" and cmd[0] != _VENV_PYTHON
            
            proc = subprocess.Popen(
                cmd,
                cwd=cwd,
                stdout=sys.stdout,
                stderr=sys.stderr,
                shell=use_shell,
                # On Windows, create a new process group so we can
                # terminate the tree cleanly.
                creationflags=(
                    subprocess.CREATE_NEW_PROCESS_GROUP
                    if sys.platform == "win32" and not use_shell
                    else 0
                ),
            )
            _children.append(proc)
            print(f"[run_all]   → {name} started (pid={proc.pid})")
        except FileNotFoundError:
            print(f"[run_all]   ⚠ {name} executable not found — skipping.")
        except Exception as exc:
            print(f"[run_all]   ✗ Failed to start {name}: {exc}")

    print()
    print("[run_all] All processes launched. Press Ctrl+C to stop.")
    print()

    # Keep the master alive, monitoring children.
    try:
        # Import watchdog late so we don't trip over missing sys.path in some contexts
        if PROJECT_ROOT not in sys.path:
            sys.path.insert(0, PROJECT_ROOT)
        
        # Only import if the package is available (to prevent crashes on initial setup)
        watchdog = None
        try:
            from src.pyxa.core.watchdog import ServiceWatchdog
            watchdog = ServiceWatchdog()
            watchdog.start()
            
            # Register Godot and Tauri for monitoring
            for p in _children:
                # We can map by command/pid roughly, but it's easier to just register everything
                pass # Actually the watchdog has a `register` and `attach`.
                
        except ImportError:
            pass

        if watchdog:
            for spec, proc in zip(PROCESSES, _children):
                if spec["name"] in ("Tauri Dashboard", "Godot Avatar"):
                    watchdog.register(spec["name"], spec["cmd"], spec.get("cwd", "."))
                    if proc and proc.poll() is None:
                        watchdog.attach(spec["name"], proc)

        while True:
            time.sleep(1)
            # If we don't have watchdog, do manual check
            if not watchdog:
                # Check for unexpectedly exited children.
                for proc in _children:
                    ret = proc.poll()
                    if ret is not None:
                        print(
                            f"[run_all] Process pid={proc.pid} exited "
                            f"with code {ret}."
                        )
                # Remove dead children from the list.
                _children[:] = [p for p in _children if p.poll() is None]
                if not _children:
                    print("[run_all] All processes have exited.")
                    break
    except KeyboardInterrupt:
        if watchdog:
            watchdog.stop()
        _signal_handler(None, None)



if __name__ == "__main__":
    main()
