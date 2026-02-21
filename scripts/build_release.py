"""
build_release.py — Orchestrates the full PyXA production build.

Steps:
1. Builds the Tauri React Dashboard (npm run tauri build).
2. Builds the Python Backend using PyInstaller.
3. Packages both alongside the Godot 4 Avatar into a neat dist/PyXA_v1.0 folder.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).parent.parent.resolve()
_DIST_DIR = _PROJECT_ROOT / "dist" / "PyXA_v1.0"

def _run_cmd(cmd: list[str], cwd: Path) -> None:
    print(f"\n🚀 Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, shell=sys.platform == "win32")
    if result.returncode != 0:
        print(f"\n❌ Build failed during: {' '.join(cmd)}")
        sys.exit(1)

def build_tauri():
    print("\n--- 1. Building Tauri Dashboard ---")
    ui_dir = _PROJECT_ROOT / "ui" / "dashboard"
    _run_cmd(["npm", "run", "tauri", "build"], cwd=ui_dir)

def build_python():
    print("\n--- 2. Building Python Core with PyInstaller ---")
    _run_cmd([sys.executable, "-m", "PyInstaller", "pyxa.spec", "--noconfirm", "--clean"], cwd=_PROJECT_ROOT)

def assemble_release():
    print("\n--- 3. Assembling Release Folder ---")
    if _DIST_DIR.exists():
        shutil.rmtree(_DIST_DIR)
    _DIST_DIR.mkdir(parents=True)
    
    # Copy Python Core
    print("  -> Copying Python Core...")
    src_core = _PROJECT_ROOT / "dist" / "pyxa_core"
    dest_core = _DIST_DIR / "core"
    shutil.copytree(src_core, dest_core)
    
    # Copy Tauri Frontend
    # Tauri output path depends on OS and config. For Windows: src-tauri/target/release/app.exe
    print("  -> Copying Tauri Dashboard...")
    tauri_exe = _PROJECT_ROOT / "ui" / "dashboard" / "src-tauri" / "target" / "release" / "app.exe"
    if tauri_exe.exists():
        shutil.copy2(tauri_exe, _DIST_DIR / "PyXA_Dashboard.exe")
    else:
        print(f"  [!] Tauri EXE not found at {tauri_exe}")
        
    # Copy Godot Avatar Project
    print("  -> Copying Godot Avatar...")
    src_godot = _PROJECT_ROOT / "godot"
    dest_godot = _DIST_DIR / "godot"
    shutil.copytree(src_godot, dest_godot, dirs_exist_ok=True)
    
    # Create Launch Script
    print("  -> Generating root launch scripts...")
    launch_bat = _DIST_DIR / "Start_PyXA.bat"
    launch_bat.write_text("@echo off\nstart \"\" core\\pyxa_core.exe\necho PyXA Orchestrator Started.\n")
    
    print("\n✅ Build Complete! Release available at: dist/PyXA_v1.0")

if __name__ == "__main__":
    print(f"=== PyXA v1.0 Production Build Pipeline ===")
    
    # Optional flags for skipping steps during testing
    skip_tauri = "--skip-tauri" in sys.argv
    skip_python = "--skip-python" in sys.argv
    
    if not skip_tauri:
        build_tauri()
    if not skip_python:
        build_python()
        
    assemble_release()
