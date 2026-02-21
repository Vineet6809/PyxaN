# PyXA v1.0 — Production Release

Welcome to your standalone, zero-cloud PyXA deployment!

## Folder Structure
- **`PyXA_Dashboard.exe`**: Your primary Tauri desktop UI.
- **`Start_PyXA.bat`**: Runs the core Orchestrator (backend, API, avatar, memory). Always double-click this first!
- **`core/`**: The standalone Python engine (compiled via PyInstaller) — requires no local python install.
- **`godot/`**: The floating Avatar sidecar assets.

## Quick Start
1. Double-click `Start_PyXA.bat`. A terminal window will open to host the core Nervous System. Wait ~5 seconds for it to fully spin up.
2. The Godot Avatar will materialize on your desktop!
3. Double-click `PyXA_Dashboard.exe` to open your master UI and converse/monitor the agent.

## Troubleshooting
- **No Avatar?** Ensure Godot 4.4 is in your PATH (`godot` command).
- **Backend fails to start?** Check `core/data/logs/` (or the console output) for missing paths.
