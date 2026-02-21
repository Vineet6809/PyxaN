# -*- mode: python ; coding: utf-8 -*-

import os
from pathlib import Path

block_cipher = None

# We need to make sure we include all data folders required at runtime
current_dir = os.path.abspath(SPECPATH)
data_dir = os.path.join(current_dir, 'data')
skills_dir = os.path.join(current_dir, 'src', 'pyxa', 'skills')
assets_dir = os.path.join(current_dir, 'src', 'pyxa', 'assets')

# Ensure directories exist so PyInstaller doesn't fail
for d in [data_dir, skills_dir, assets_dir]:
    if not os.path.exists(d):
        os.makedirs(d)

datas = [
    (data_dir, 'data'),
    (skills_dir, 'src/pyxa/skills'),
    (assets_dir, 'src/pyxa/assets'),
]

hiddenimports = [
    'winrt',
    'winrt.windows',
    'winrt.windows.media',
    'winrt.windows.media.control',
    'winrt.windows.foundation',
    'winrt.windows.foundation.collections',
    'RealtimeSTT',
    'watchdog',
    'watchdog.observers',
    'watchdog.events',
    'pypdf',
    'fastembed',
    'lancedb',
    'sentence_transformers',
    'telegram',
    'telegram.ext',
    'uvicorn',
    'fastapi',
    'pydantic',
    'pygetwindow',
    'pyautogui',
    'duckduckgo_search',
    'beautifulsoup4',
    'yaml',
    'requests',
    'numpy',
    'colorama',
]

a = Analysis(
    ['run_all.py'],
    pathex=[current_dir],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['webrtcvad'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='pyxa_core',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True, # Set to False for windowless mode in true production
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='pyxa_core',
)
