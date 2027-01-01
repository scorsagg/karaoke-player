# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller Spec File for Karaoke Studio Pro v3

This spec file defines how to bundle the Karaoke application into a standalone executable.
Build with: python build_system/build.py (from project root)
OR: cd build_system && python build.py

All required tools are bundled:
- ffmpeg.exe, ffprobe.exe, yt-dlp.exe 
- VLC libraries (libvlc.dll, libvlccore.dll, plugins/)
Team members need ZERO external dependencies!
"""

from PyInstaller.utils.hooks import collect_data_files

block_cipher = None

a = Analysis(
    ['../source_code/main.py'],  # Point to source_code folder
    pathex=[],
    
    # Binaries to include (FFmpeg, FFprobe, and yt-dlp from resources folder)
    binaries=[
        ('../resources/ffmpeg.exe', '.'),
        ('../resources/ffprobe.exe', '.'),
        ('../resources/yt-dlp.exe', '.'),
    ],
    
    # Data files and directories (from resources folder)
    datas=[
        ('../html_karaoke_prototype/templates', 'html_karaoke_prototype/templates'),
        ('../html_karaoke_prototype/static', 'html_karaoke_prototype/static'),
        *collect_data_files('demucs', includes=['remote/files.txt', 'remote/htdemucs_ft.yaml']),
        ('../resources/libvlc.dll', '.'),
        ('../resources/libvlccore.dll', '.'),
        ('../resources/plugins', 'plugins'),
        ('../resources/splash.png', '.'),
        ('../resources/Loading.png', '.'),
        ('../resources/offline_models/demucs', 'config/audio_separator_models'),
    ],
    
    # Hidden imports (packages not automatically detected)
    hiddenimports=[
        'vlc',
        'PySide6',
        'numpy',
        'numpy.core.multiarray',
        'numpy._core.multiarray',
        'torch',
        'demucs',
        'demucs.apply',
        'demucs.pretrained',
        'soundfile',
        'source_code.models.app_state',
        'source_code.controllers.playback_controller',
        'source_code.controllers.media_controller',
        'source_code.controllers.processing_controller',
        'source_code.controllers.navigation_controller',
        'source_code.workers.audio_separator_thread',
        'source_code.services.file_loading_service',
        'source_code.services.logging_service',
        'source_code.services.realtime_pitch_service',
        'source_code.services.web_api_service',
        'tkinter',
        '_tkinter',
        'source_code.ui.video_tools_page',
        'source_code.ui.range_row_section',
        'source_code.utils.subprocess_utils',
        'source_code.utils.ffprobe_utils',
        'source_code.utils.audio_activity',
        'source_code.utils.media_paths',
        'source_code.utils.splash_utils',
        'source_code.utils.range_rows',
    ],
    
    # Modules to exclude (reduces bundle size)
    excludes=[
        'matplotlib',
        'scipy',
        'pandas',
        'test',
        'tests',
        'pytest',
    ],
    noarchive=False,
    optimize=1,  # Optimization level: 1 = keep docstrings (numpy needs them)
)

# Create Python archive
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Create executable
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='KaraokeStudioProV3',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,           # Use UPX compression if available
    upx_exclude=[],
    console=False,      # No console window (GUI only)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,          # Add 'icon.ico' here if you create one
)

# Collect all files into distribution folder
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='KaraokeStudioPro',
)
