PyXA 1.0 Rebuild: Agent Constitution
1. Project Context
* Name: PyXA (Python Executable Agent) - v1.0 Rebuild.
* Mission: A persistent, Zero-Trust "Digital Operator" running locally on Windows.
* Hardware: Intel Core i5-1235U (16GB RAM). Extreme optimization is required.
* UI Paradigm: Tauri + React. Minimalist, high-contrast utilitarian dark mode (No Glassmorphism).
* Package Manager: uv (Fast, reproducible).
2. Model Split Strategy
* The BUILDER (Gemini 3.1 Pro): Handles 80% of tasks. Scaffolding, Tauri UI, standard Python logic, API endpoints.
* The ARCHITECT (Claude Opus 4.6): Handles 20% of tasks. Systems programming (WinRT, Ctypes), deep memory graphs (Supermemory), and Sandbox security.
3. Strict Development Protocols
1. Docs First: Always update docs/architecture_decisions.md before writing complex logic.
2. Git Hygiene: After a feature passes testing, immediately commit it with a standard prefix (feat:, fix:, chore:).
3. Changelog: Keep CHANGELOG.md updated at the end of every Phase.
4. Security: Community skills must go to skills/quarantine/ and pass AST scanning before loading.
4. Technology Stack
* Backend: FastAPI (Python), ZeroMQ (IPC), LanceDB + SQLite (Supermemory).
* Frontend: Tauri + React + Tailwind (Vite).
* Senses: winsdk (Zero-copy OCR), RealtimeSTT (Silero VAD + Faster-Whisper).
* Execution: Windows Sandbox (.wsb).