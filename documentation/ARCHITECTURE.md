# 🎤 Karaoke Studio Pro v3 - Architecture

## HTML Prototype

`html_karaoke_prototype/` is a Flask-hosted presentation prototype separate from the active
PySide6 desktop application. It mirrors the five-page navigation and Media Loader workflow
for web layout exploration. The Media Loader reference layout uses a wide media stage,
progress rail, left transport controls, centered audio meter, right volume/full-video controls,
and two concise cards for local-file and URL loading.
The desktop app starts `source_code/services/web_api_service.py` on localhost port 5001.
This service is the HTTP boundary to existing desktop services and controllers; the HTML frontend
does not create a second VLC or download implementation.
Normal desktop launches show the PySide6 window and run the API simultaneously. `--web-ui` and
`--web-only` are opt-in flags that hide the desktop window for presentation mode.
The WebApiService derives the startup-overlay state from that launch mode, preventing the HTML UI
from showing a stuck startup splash during normal desktop launches.
The prototype transport exposes play, stop, 10-second seek, fullscreen, and mute controls;
the audio meter is omitted until live playback metering is implemented.
Playing media details are shown in a dedicated strip below the media stage.
The prototype loads direct media URLs in the browser and resolves YouTube URLs through the bundled
yt-dlp executable. Playback output is measured with the Web Audio analyser for live dBFS display.
Absolute local media paths require a desktop host bridge. The prototype uses `file.path` or
`file.nativePath` when provided (for example by Electron), then
`window.KaraokeDesktop.resolveMediaPath()` or `window.pywebview.api.resolve_media_path()`.
A standalone browser cannot expose OS absolute paths for privacy and security reasons.
The Flask desktop prototype avoids that limitation by opening a native Windows file dialog through
`/api/choose-local-media`, returning the resolved absolute path, and streaming the file through
`/api/local-media`. Browser drag-and-drop and file-input selection remain supported as fallbacks.

## Overview

Karaoke Studio Pro v3 is a feature-rich cross-platform karaoke application built with Python, PySide6 (Qt6), and VLC. It provides video playback, YouTube downloads, real-time audio level monitoring with configurable room calibration, and playback controls for karaoke enthusiasts.

**Technology Stack:**
- **GUI Framework**: PySide6 (Qt6 bindings for Python)
- **Media Engine**: python-vlc (VLC bindings for playback)
- **Audio Capture**: sounddevice (real-time audio stream analysis)
- **Audio Processing**: numpy (RMS calculation, SPL conversion, buffer management)
- **Real-time DSP**: FFmpeg filter streaming + sounddevice (live pitch-shift stream)
- **YouTube Downloads**: yt-dlp (media downloader)
- **Video Encoding**: FFmpeg (transcoding and processing)
- **Build System**: PyInstaller (creates standalone executables)
- **Threading**: QThread (background task execution)

---

## High-Level Architecture

```
┌─────────────────────────────────────────────┐
│      KaraokeApp (Main Window)               │
│      ├─ Controllers                         │
│      │  ├─ PlaybackController              │
│      │  ├─ MediaController                 │
│      │  └─ ProcessingController            │
│      ├─ MenuBar                             │
│      ├─ VideoFrame (Video Display)          │
│      ├─ AudioLevelMeter (Audio Visualization)
│      ├─ Playback Controls (Play/Pause/Stop/Seek) │
│      ├─ Speed Control                       │
│      └─ Settings Button                     │
└─────────────────────────────────────────────┘
        │              │               │
        ▼              ▼               ▼
    ┌────────┐  ┌──────────┐  ┌─────────────────┐
    │Services│  │ Workers  │  │    Dialogs      │
    ├────────┤  ├──────────┤  ├─────────────────┤
    │Player  │  │Audio     │  │SettingsDialog   │
    │Service │  │Analyzer  │  │                 │
    │        │  │Thread    │  │ • FFmpeg path   │
    │Download│  │          │  │ • yt-dlp path   │
    │Service │  │Process   │  │ • Download dir  │
    │        │  │Thread    │  │ • Video output  │
    └────────┘  └──────────┘  └─────────────────┘
        │              │
        ▼              ▼
    ┌──────────────────────────┐
    │  External Tools/Engines  │
    ├──────────────────────────┤
    │ • VLC (Playback)         │
    │ • FFmpeg (Encoding)      │
    │ • yt-dlp (Downloads)     │
    │ • sounddevice (Audio)    │
    └──────────────────────────┘
```

---

## Module Structure

```
source_code/
├── __init__.py                    # Package marker
├── main.py                        # Entry point, main application window
│
├── dialogs/
│   ├── __init__.py
│   └── settings_dialog.py         # Application settings UI
│
├── models/
│   ├── __init__.py                # Data models (placeholder)
│   └── app_state.py               # Central runtime state container for window-level attributes
│
├── controllers/
│   ├── __init__.py                # Controller package exports
│   ├── playback_controller.py      # Playback lifecycle extraction
│   ├── media_controller.py         # Media load/history extraction
│   ├── processing_controller.py    # FFmpeg command builders + task lifecycle orchestration
│   └── navigation_controller.py    # page-switch and tab-guard navigation orchestration
│
├── services/
│   ├── __init__.py
│   ├── player_service.py          # VLC playback abstraction
│   ├── download_service.py        # yt-dlp URL download service; supplies configured FFmpeg location for merging
│   ├── file_loading_service.py    # Safe load lifecycle + cleanup coordination
│   ├── audio_service.py           # Audio analysis integration + helper commands
│   ├── logging_service.py         # Rotating debug/error logger and troubleshooting capture
│   └── realtime_pitch_service.py  # FFmpeg rubberband->sounddevice live pitch pipeline
│
├── ui/
│   ├── __init__.py
│   ├── media_loader_page.py       # Media loader controls
│   ├── pitch_page.py              # Playback controls page
│   ├── audio_studio_page.py       # Audio-only tools (trim ranges + playback window)
│   ├── video_tools_page.py        # Video tools + extraction + widen + rotate + playback window
│   ├── convert_export_page.py     # Format conversion + normalization + vocal separator + amplify/export
│   ├── range_row_section.py       # Shared studio tab stylesheet + Start/End range rows + playback-window controls
│   ├── sidebar.py                 # Navigation list
│   ├── playback_bar.py            # Playback action bar (play/pause/stop/seek/volume/audio meter)
│   └── main_layout.py             # Stack construction/wiring
│
├── widgets/
│   ├── __init__.py
│   ├── audio_meter.py             # Real-time audio level visualizer
│   └── video_frame.py             # Video display frame with D&D support
│
├── utils/
│   ├── __init__.py
│   ├── subprocess_utils.py        # Hidden-console subprocess run/Popen wrappers
│   ├── ffprobe_utils.py           # FFprobe duration/sample-rate/stream-type/resolution probes
│   ├── audio_activity.py          # FFmpeg RMS scan and source-level active timeline ranges
│   ├── media_paths.py             # FFmpeg path normalization + export output naming
│   ├── splash_utils.py            # Loading/task/download splash creation & teardown
│   └── range_rows.py              # Range-row traversal, clamping, merging, reset helpers
│
└── workers/
    ├── __init__.py
    ├── audio_analyzer.py          # Audio level capture thread
    ├── process_thread.py          # Generic subprocess executor
    └── audio_separator_thread.py  # External audio-separator CLI worker
```

### Planned feature ownership migration

The current structure is being documented for a planned, incremental separation of feature workflows into UI, feature controller, and feature service boundaries. This is a target plan only; it does not mean those boundaries have already been implemented. Shared capabilities such as playback, media loading, background job execution, FFprobe, and logging remain shared services.

See [`FEATURE_SERVICE_MIGRATION_PLAN.md`](FEATURE_SERVICE_MIGRATION_PLAN.md) for the workflow ownership map, migration sequence, constraints, and validation gates. Update this architecture description as each phase is actually implemented.

The regression baseline uses `PySide6.QtTest.QTest` to drive native PySide6 widgets and fake shared dependencies; media-processing integration tests use generated temporary fixtures. Playwright is not used because the application does not render its UI in a browser. See [`TESTING.md`](TESTING.md) and the Phase 0 coverage matrix in [`FEATURE_SERVICE_MIGRATION_PLAN.md`](FEATURE_SERVICE_MIGRATION_PLAN.md) for current coverage boundaries and conventions.

### Shared Utilities Layer (updated 2026-08-18)

`source_code/utils/` holds page-agnostic helpers that previously existed as copy-pasted blocks in
`main.py`, controllers, services, workers and pages (`range_rows` is the one helper that touches Qt,
because it reads `TimePickerWidget` rows out of a container). Rules for this layer:

- `subprocess_utils` owns the only Windows `STARTUPINFO`/`CREATE_NO_WINDOW` configuration in the app;
  every subprocess launch goes through `run_hidden()` or `popen_hidden()`.
- `ffprobe_utils` owns FFprobe invocation and output parsing (duration, sample rate, stream codec
  types, resolution) and returns safe defaults when probing fails.
- `media_paths` owns FFmpeg path normalization (`to_ffmpeg_path`) and export target naming
  (`source_base_name`, `build_output_path`).
- `splash_utils` owns `Loading.png` splash creation and teardown for load/export/download flows and
  imports `ModernSplashScreen`/`get_resource_path` lazily to avoid an import cycle with `main.py`.
- `range_rows` owns traversal of `TimePickerWidget` range rows: seconds→ms conversion, duration
  clamping, dropping inverted ranges, sorting and optional overlap merging.
- `source_code/ui/range_row_section.py` is the UI counterpart: it builds the removable Start/End row
  container (`create_range_row_section`), the shared Playback Window control block
  (`add_playback_window_controls`) and exposes `STUDIO_TAB_STYLESHEET` used by both studio pages.

Utilities must stay free of window/app state: they take explicit arguments (tool paths, containers,
layouts, getters) so Audio Studio and Video Studio can share them without cross-page coupling.

### Logging & Diagnostics Layer (updated 2026-09-20)

`source_code/services/logging_service.py` provides the app-wide diagnostic boundary. This service owns:

- rotating `app_debug.log` and `app_errors.log` files under `logs/` in the current working directory for source and packaged runs
- event classification by DEBUG, INFO, WARNING, ERROR, and EXCEPTION levels
- a single access point for app startup, process lifecycle, download, and media-load troubleshooting
- user-facing guidance via `documentation/LOGGING.md` for collecting the right logs when reporting issues

`main.py` initializes the logger at startup and uses it across playback, processing, and file-load flows so errors are captured consistently without ad hoc print statements. Runtime-writable data—including settings, logs, downloads, history, model cache, and generated files—is rooted in the process current working directory. Bundled tools and read-only resources continue to resolve from PyInstaller's `_MEIPASS`. Legacy packaged settings are migrated into the current working directory on first startup.

### Page Layout & Scroll Architecture (updated 2026-06-29)

Pages 2, 3, and 4 in the QStackedWidget are wrapped in QScrollArea:

```
QStackedWidget
├── [0] media_loader_page (QWidget)
├── [1] pitch_page (QWidget)                         # Playback page
├── [2] QScrollArea → audio_studio_page (QWidget)
├── [3] QScrollArea → video_tools_page (QWidget)
└── [4] QScrollArea → convert_export_page (QWidget)

Module mapping:
- `source_code/ui/media_loader_page.py` provides stack index 0.
```

Video frame height is controlled per-page in `handle_navigation_change()`:
- Pages 0/1: min=420px, no max — large video area
- Page 2 (Audio Studio): min=80px, max=100px (audio-only) / 220px (video)
- Page 3 (Video Studio): min=80px, max=220px, and min=420px/max=460px on Audio Extraction, Widen, and Rotate tabs with the vertical scrollbar hidden
- Page 4 (Convert & Export): min=80px, max=220px
- Video Studio tab sizing is handled by `_on_video_tools_tab_changed()`; Widen Video is tab index 3 and Rotate Video is tab index 4.

**Fullscreen:** `toggle_video_fullscreen()` removes the height cap on enter (sets max=unlimited),
then calls `handle_navigation_change(current_idx)` on exit to restore page-correct constraints.

### Video Tools: Playback-Style Trimming (updated 2026-06-29)

The Video Tools trimming tab now uses the same interaction style as Playback Window:
- Dynamic Start/End range rows
- Add/remove range controls
- Clear resets to one default row (0 to full duration)

Runtime handling in `main.py`:
- `trim_video()` collects and validates rows via `_collect_video_trim_ranges()`
- One valid range: uses direct trim command
- Multiple valid ranges: uses `build_video_multi_trim_cmd()` with FFmpeg
    `filter_complex` trim/atrim + concat pipeline

Validation rules:
- `end > start` required
- Values are clamped to media duration
- Overlapping/touching ranges are merged before command construction
- Empty valid set blocks export

### Video Tools: Explicit Rotation (updated 2026-12-13)

The Rotate Video tab exports a corrected copy without changing the loaded source. Each arrow button starts its angle immediately:
- 0° uses a pass-through `null` filter.
- 90° uses `transpose=1` (clockwise).
- 180° uses `hflip,vflip`.
- 270° uses `transpose=2` (counter-clockwise).
- FFmpeg runs with `-noautorotate`, so existing input metadata does not introduce an additional implicit turn.
- Video is re-encoded to H.264/YUV420p and optional audio is encoded to AAC.
- Successful exports are loaded into the player and return to Rotate Video tab index 4.

### Playback Pitch Display (updated 2026-06-30)

The Pitch page now includes a live note readout for playback audio:
- AudioAnalyzerThread emits a pitch signal alongside the existing level signal
- The main window converts frequency to MIDI and note names for the UI
- The Pitch page shows a large note label plus frequency/confidence details
- Playback loopback is the first supported source; microphone input can reuse the same display path later

### Convert & Export: Amplify & Export (updated 2026-07-19)

Convert & Export owns amplification instead of the studio pages:
- Signed mode buttons select the export direction:
    - `Amplification + ▲` applies the entered positive amount directly
    - `Reduce amplification - ▼` applies the reciprocal factor
- The amount spinner stays positive-only and uses 0.25-step increments
- `main.py` builds FFmpeg commands with `volume=<factor>` and auto-loads the exported result
- For boost factors above `1.0x`, the export pipeline appends `alimiter` after gain to reduce peak clipping distortion; `level=false` prevents automatic leveling from canceling the requested gain
- Live Preview uses `RealtimePitchService` with an explicit gain factor to audition the same setting without creating a file; default service gain is `1.0`, preserving existing realtime pitch behavior until preview is started
- Navigation guards keep Real-time Pitch Mode and Live Amplify Preview from crossing pages: pitch mode must be OFF before opening Amplify & Export, and live preview must be stopped before switching to Playback / Real-time Pitch
- Each new media load resets Amplify & Export to neutral `Amplification + 1.00x`, clears Live Preview state, resets realtime gain, and unmutes VLC playback
- Amplify supports both audio and video inputs; video exports preserve video stream and encode amplified audio to AAC
- The audio meter dB Output mode displays true `dBFS` with approximate SPL context for clearer verification of gain changes
- After load, the control resets to the neutral `1.00x` baseline so the new file becomes the reference point

### Convert & Export: Vocal Separator Tab (updated 2026-09-02)

Convert & Export includes a dual-backend vocal separation workflow:
- Default backend/model: `Demucs: htdemucs_ft`
- Faster alternative backend: `audio-separator` with UVR MDX models
- Default target: instrumental-only export for karaoke workflows
- Windows-safe subprocess decoding: ffmpeg and Demucs output are now opened with `encoding="utf-8", errors="replace"` so non-ASCII media paths (including Kannada filenames) do not crash the separator worker with Windows code-page errors
- Optional `Fast mode` applies backend-specific tuning for speed; Demucs reduces shifts and overlap but keeps the model-native chunk length so `htdemucs_ft` tensors remain shape-compatible
- Optional `Demucs Music Recovery` now includes finer low-end presets (`0, 3, 5, 7, 10, 15, 20, 30%`) for subtler accompaniment recovery
- Recovery mode now offers `Standard blend`, `Side-heavy recovery`, and `Center-aware recovery` to restore more accompaniment while limiting center-vocal bleed
- Recovery blend is applied in export-time numpy space (not extra torch graph tensors) to keep memory usage stable on longer inputs
- Video inputs are converted to WAV first via ffmpeg, then passed into the chosen separator backend
- Demucs runs via the Python API using `soundfile`-loaded audio tensors, avoiding the failing `torchaudio.load()` + `torchcodec` CLI path
- Demucs inference is executed in an isolated subprocess script to contain native crashes and keep the Qt app process alive
- Demucs tqdm output is captured and translated into worker `progress` signals so the splash bar reflects active separation progress
- Demucs status labels now expose phase context (model-file download vs separation pass counters) with an up-front expected pass total and adaptive denominator expansion if extra loops appear, so repeated percentage cycles are understandable
- The worker stays referenced until `QThread.finished` fires, preventing thread-destroyed crashes during auto-load of the output stem
- Packaged/team runtime enforces Demucs offline mode (`htdemucs_ft`) using bundled local model cache under `config/audio_separator_models`
- Packaged/team runtime marks UVR/audio-separator paths as internet/manual-setup required using in-page status messaging (no modal warning for this case)
- Build-time validation ensures offline Demucs cache assets are present before team distribution packaging; the PyInstaller spec bundles the Demucs model metadata and explicitly includes NumPy's legacy multiarray shims required to resolve and unpickle the cached model bag

### Convert & Export: Join & Merge Tab (updated 2026-07-08)

- Two independent input selectors (`Input A`, `Input B`) allow arbitrary pairing.
- A unified `Join Behaviour` selector controls append/overlay behavior.
- Mode is auto-detected from media types:
    - video+audio -> mux karaoke output video
    - audio+audio -> append (concat) or overlay (amix)
    - video+video -> append (concat) or overlay (blend+amix)
- Auto behavior defaults:
    - same-type pairs -> append
    - mixed video+audio -> overlay
- Manual override is available for mixed video+audio append mode: video timeline is extended with freeze-frame and selected audio is appended.
- Mixed video+audio overlay replacement uses explicit ffmpeg stream mapping to keep only selected video and selected replacement audio in output.
- Overlay path follows strict replacement mapping (`0:v:0` + `1:a:0`) with copied video and replaced audio.
- Mixed video+audio Overlay now supports a user-defined audio start offset (`0.0s` default) that delays replacement audio cue while video timeline remains unchanged.
- Join mode classification is extension-first for media pairing to avoid MP3/embedded-artwork false video classification.
- Merge input controls now provide high-visibility selected states (button text + label + tooltip path) so users can verify A/B file picks before processing.
- Join & Merge presents the exact final ffmpeg command before execution and records it in logs for reproducible troubleshooting.
- Join & Merge also auto-copies the final command to clipboard for easy paste/replay outside the app.
- video+audio input routing now explicitly maps by detected pair direction (`video,audio` or `audio,video`) with a defensive same-file guard.
- Runtime path is implemented in `main.py` (`execute_join_merge`, `_resolve_join_merge_output`, `_build_join_merge_cmd`) and uses existing `launch_async_task` pipeline.

### Video Studio: Fullscreen Access (updated 2026-07-06)

- The fullscreen/full-video button is available across all Video Studio tabs.
- This keeps video inspection consistent while trimming, setting playback windows, extracting audio, or widening.

### Video Studio: Widen Video Crop/Zoom (updated 2026-07-18)

- Widen Video exports a 1920x1080 canvas using the user-verified crop/zoom command style.
- The FFmpeg filter is `crop=in_w:in_h*0.3:0:in_h*<top_offset>,scale=1920*1.1:1080*1.1:force_original_aspect_ratio=increase,crop=1920:1080`.
- The Widen tab exposes `Top crop offset` because different karaoke videos place lyrics at different vertical positions.
- Only the Widen tab expands the preview area; leaving that tab restores compact Video Studio sizing.
- Widen task completion auto-loads the output and then returns to Video Studio tab index 3.
- Do not replace this with plain padding or blurred background fill.

### UI Visibility Modes (updated 2026-07-19)

- Pitch page live analyzer panel can be hidden without removing underlying widgets.
- Convert & Export shows the Amplify & Export tab for export-time gain workflows.

### Playback Timing Consistency (updated 2026-07-09)

- On every new media load, timer/range controls are reset across both studio pages:
    - Audio Studio: Audio Trimming + Playback Window
    - Video Studio: Video Trimming + Playback Window
- Default first-row values are synchronized to current media duration (`00:00 -> full length`).
- Seekbar rendering in `main.py::update_ui()` uses elapsed-time ratio (`time/duration`) for more stable end-of-track visuals than raw VLC position.
- End-of-track UI reset now uses elapsed-time threshold near media end to avoid early visual completion on some files.
- `main.py::load_video()` now performs centralized media-type detection so direct Media Loader audio files are treated as audio-only for overlay/visual state.
- `main.py::handle_play()` and `main.py::on_slider_released()` now rebind media automatically when prior stop/end paths released VLC media, so replay after completion remains reliable.
- End-of-track display now clamps the final half-second to full duration label to avoid visible one-second under-reporting.
- `main.py::on_slider_released()` stores a pending seek target when inactive/end-state and `main.py::handle_play()` applies it after playback starts once timing info is available.
- `main.py::apply_playback_window()` now treats a single full-track range (`00:00 -> duration`) as no active window, preventing unintended rewind-on-play.
- `PlaybackController.apply_playback_window()` compares collected millisecond ranges against media duration converted to milliseconds, preserving partial ranges that start at zero.
- `main.py::_ensure_media_loaded_for_playback()` now forces a media rebind when VLC reports `Ended` state, because this state can appear loaded but may ignore seek/play until rebound.

### Seek-Bar Audio Activity Highlights (updated 2026-10-23)

- `MediaController` starts an asynchronous FFmpeg scan when a track loads and stops the previous scan when replacing media or closing the app.
- `utils/audio_activity.py` measures first-stream RMS in 100 ms windows and highlights source windows at or above `-10 dBFS`.
- The threshold uses an inclusive comparison (`>=`). Source-file RMS is not comparable to live playback meter values, and no SPL conversion is applied to the scan.
- `AudioActivitySlider` paints those ranges on the seek-bar groove without changing its 0–1000 seek values; the UI displays the source dBFS threshold beside the timeline.
- Activity segments are painted around the native handle so playback-position repaints do not erase the highlight. The track has explicit high-contrast groove, played sub-page, and handle styles.
- The highlights indicate loudness above the threshold, not music classification. Scan failures are logged and do not block media loading or playback.

### Stop/Detach File Handle Release (updated 2026-07-09)

- `services/player_service.py::stop()` now clears VLC media binding after detach (`set_media(None)` + local media ref clear).
- This ensures Stop not only detaches the video surface but also releases source media file locks for delete/replace operations.

### Global Studio Page Reset On Load (updated 2026-07-09)

- `main.py::finish_loading()` now triggers a centralized UI reset path for studio pages.
- Join & Merge selections are fully cleared on every new file load.
- Studio tab selections (Audio Studio / Video Studio / Convert & Export) return to default tab 0.
- Convert/Normalize/Vocal/Amplify controls are reset to baseline defaults before new operations.

### Pitch Export Tempo Preservation (updated 2026-10-14)

- Export pitch shifting in `main.py::export_video()` now uses explicit two-stage tempo handling (`atempo=1/pitch_factor` then `atempo=speed`) so pitch and speed remain independent.
- Lowering pitch no longer implies slower tempo unless speed control is intentionally changed.
- The export path now probes source audio sample rate and uses it for `asetrate/aresample` to avoid duration drift on 48 kHz or other non-44.1 kHz inputs.
- Audio-only sources use an audio filter/output codec and retain a supported audio extension; they do not receive the video timestamp filter or video stream mapping.
- MP4 video exports copy the video stream for pitch-only, speed-only, and combined changes. Speed changes scale video packet timestamps with `-itsscale:v:0`; non-MP4 sources retain the video re-encode fallback.

### Real-Time Pitch Shift Playback (updated 2026-07-17)

- Added `RealtimePitchService` (`source_code/services/realtime_pitch_service.py`) for low-latency live pitch-shift playback.
- Pipeline:
    - input decode through FFmpeg to float32 PCM frames,
    - real-time pitch/tempo transform via FFmpeg `rubberband=pitch=<factor>:tempo=<speed>`,
    - stream output via `sounddevice`.
- `main.py` exposes integration methods:
    - `load_file(path)`
    - `set_pitch(semitones)`
    - `play_shifted()`
- Pitch page now includes an explicit `Real-time Pitch Mode` toggle that gates this pathway.
- For video sources, VLC continues video rendering while app mutes VLC audio and plays shifted audio through the real-time stream.
- Playback lifecycle hooks (`load_video`, pause, stop, close) stop the real-time stream to prevent duplicate audio pipelines.
- During active playback with toggle ON, pitch changes are applied through a short debounce and stream restart at current timeline position for near-immediate audible updates.
- Retune path preserves VLC timeline state (no media rebind when already active), so seekbar/time display remains continuous during pitch changes.
- Slider seeks and +/-10s jump controls also trigger shifted-audio resync so realtime audio remains aligned with VLC timeline after seeking.
- Pause/Play in realtime mode now resumes from current timeline position instead of restarting from beginning.
- Neutral passthrough guard: when realtime toggle is ON but pitch is effectively `0.0`, audio stays on original VLC path (no shifted stream), preventing unintended tempo/pitch drift on toggle.
- Realtime speed synchronization now updates both VLC and realtime engine state; speed changes in active realtime mode trigger a short debounced stream restart at current timeline position for consistent tempo response.
- Realtime engine uses the bundled FFmpeg `rubberband` filter so pitch and tempo are controlled independently.
- Bundled `resources/ffmpeg.exe` was verified to expose and execute the `rubberband` filter on 2026-07-18.
- Pitch spinner changes with realtime OFF are playback-neutral and keep VLC rate pinned to the Speed control value.
- Turning realtime OFF during active non-neutral shifted playback preserves the current shifted stream; normal VLC playback resumes on the next Play path with realtime OFF.

---

## Core Components

### main.py (Entry Point)

**Responsibilities:**
- Initialize PySide6 application
- Create main window and UI components
- Manage VLC player lifecycle
- Coordinate service interactions
- Handle user input (buttons, sliders, keyboard)
- Manage audio analyzer thread
- Refresh sidebar status text on load start/success/failure events
- Drive splash progress updates through full load lifecycle, including preparation phase
- Persist task lifecycle logs and uncaught exceptions to `logs/app_debug.log`
- Clean shutdown and resource cleanup

**Key Methods:**
- `__init__()` - Initialize UI and player
- `closeEvent()` - Cleanup audio thread and player on exit
- `on_play_clicked()` - Start playback
- `on_pause_clicked()` - Pause playback
- `on_seek_slider_changed()` - Handle timeline seeking
- `on_speed_up()` / `on_speed_down()` - Adjust playback speed (0.5x - 2.0x)
- `open_file()` - Load local video files
- `download_and_play()` - Download from YouTube and play

**Dependencies:**
- All services (PlayerService, DownloadService)
- All widgets (VideoFrame, AudioLevelMeter)
- All dialogs (SettingsDialog)
- All workers (AudioAnalyzerThread, ProcessThread)

---

### Services

#### PlayerService (player_service.py)

**Purpose:** VLC media playback abstraction

**Responsibilities:**
- Create and manage VLC instance
- Bootstrap Windows VLC runtime discovery before importing `python-vlc`
    (prepends VLC root to PATH, sets `VLC_PLUGIN_PATH`, and uses `os.add_dll_directory` when available)
- Load media files
- Play, pause, stop operations
- Detach and re-attach the video widget so Stop can freeze the last visible frame without clearing media
- Seek to timeline positions
- Adjust volume and playback speed
- Monitor playback state changes
- Emit state change signals to UI

**Public Interface:**
```python
player = PlayerService()
player.open(file_path)          # Load media
player.play()                   # Start playback
player.pause()                  # Pause playback
player.stop()                   # Stop playback
player.set_time(milliseconds)   # Seek to position
player.set_speed(factor)        # Set playback speed (0.5 to 2.0)
player.set_volume(0-100)        # Set volume level
```

When Stop is invoked, the player pauses, rewinds to the beginning, detaches from the video frame, and marks playback inactive so the UI stops treating it as live playback until Play is pressed again.

---

#### DownloadService (download_service.py)

**Purpose:** Download media from YouTube and stream sources

**Responsibilities:**
- Download video/audio from YouTube URLs
- Save to configured directory
- Show download progress
- Handle download errors
- Integrate with ProcessThread for background execution
- Enforce a single active download thread to avoid QThread lifecycle crashes on repeated clicks
- Parse yt-dlp output with escaped bracket regex patterns (no Python FutureWarning noise)

**Public Interface:**
```python
download = DownloadService(yt_dlp_path, output_dir)
download.download_video(url, callback)  # Download with progress
```

---

#### AudioService (services/audio_service.py)

**Purpose:** Coordinate audio analyzer thread state management and meter display modes

**Responsibilities:**
- Manage audio analyzer pause/resume state
- Reconnect level-update callbacks when analyzer thread is recreated
- Set audio meter display modes (dB vs SPL)
- Provide clean shutdown for audio subsystem
- Prevent signal conflicts during settings operations

**Public Interface:**
```python
audio_service = AudioService(analyzer, meter, level_update_handler=on_audio_level_updated)
audio_service.pause_analyzer()           # Pause audio capture
audio_service.resume_analyzer()          # Resume audio capture
audio_service.set_display_mode(mode)     # Change meter display
audio_service.cleanup()                  # Cleanup on shutdown
```

**Key Methods:**
- `pause_analyzer()` - Pauses analysis, returns previous state
- `resume_analyzer()` - Resumes analysis if previously playing and reconnects callbacks on new thread
- `set_display_mode(mode)` - Sets meter display to 'dB Output (dBFS)' or 'SPL Estimate (Room)'
- `cleanup()` - Safely stops analyzer thread on app exit

---

#### FileLoadingService (services/file_loading_service.py) - FINAL FIX ✅

**Purpose:** Thread-safe file loading with intelligent resource cleanup (no VLC deadlock)

**Problem Solved:** App hung when loading second file - VLC's `stop()` hangs with active decoder threads. Solution: pause + release media reference, let VLC auto-cleanup

**Responsibilities:**
- Check if file is currently active (playing or paused)
- If YES: Pause player, wait 1.0s, stop audio analyzer, release media reference (NO stop() call)
- If NO: Just pause audio analyzer
- Prevent overlapping file load operations
- Safely coordinate audio analyzer with file transitions
- Resume audio analyzer after successful loads

**5 File Loading Entry Points (all use this service internally via `load_video()`):**
1. Download page "Open File..." button → `load_video()`
2. Widen page "Open Widen File..." button → `browse_widen_video()` → `load_video()`
3. History list double-click → `load_video(file_path)`
4. Download & Queue button → `_on_download_finished()` → `load_video(full_p)`
5. Convert to 16:9 button → `handle_task_completion()` → `load_video(out_path)`

**Public Interface:**
```python
file_loader = FileLoadingService(audio_service, player_service)
was_playing = file_loader.prepare_for_loading()  # Prepare (pause audio, release media)
# ... perform file load operation ...
file_loader.finish_loading(resume_audio=was_playing)  # Cleanup (resume audio)
```

**Key Methods:**
- `prepare_for_loading()` - Smart cleanup: check if active → pause → stop audio → release media. Returns previous play state
- `finish_loading(resume_audio)` - Resumes audio analyzer if specified
- `is_currently_loading()` - Check if load is in progress

**How It Works (Final Solution):**
```
if is_active():
    if is_playing():
        pause() + wait 1.0s        ← Stop decoder threads
    stop_audio_analyzer()          ← Close sounddevice InputStream
    release_media_reference()      ← NO STOP() CALL - causes hang!
    wait 0.5s
else:
    just pause_audio_analyzer()

→ New file loads
→ VLC auto-cleans old media
→ No hang! ✅
```

**Why This Avoids Deadlock:**
- VLC decoder threads stay alive even after pause
- Calling `player.stop()` tries to wait for threads → DEADLOCK
- Solution: Don't wait for stop, just release reference
- VLC auto-cleans when new media is set

---

### Audio/Conversion Processing (Features 6, 7, 8, 15, 19) ✅ ACTIVE

**Audio Trimming (Feature 6), Format Conversion (Feature 7), and Normalization (Feature 8)**

**Purpose:** Advanced audio/video processing via FFmpeg with intelligent command building

**Responsibilities:**
- Trim audio with row-based start/end ranges (single or multiple segments)
- Convert between audio/video formats intelligently
- Normalize loudness for audio or video using LUFS presets
- Handle container as a regular source format (not a standalone converter page)
- Calculate trim points from duration data
- Build format-specific FFmpeg commands
- Execute via ProcessThread with progress updates
- Auto-reload processed files

**UI Location:**
- Audio Studio page: trimming ranges + Playback Window
- Convert & Export page: format conversion + normalization + amplify/export
- Video Studio page: trimming + Playback Window + audio extraction from video

**Amplify & Export UX:**
- Uses `Amplification + ▲` and `Reduce amplification - ▼` mode buttons
- Amount input stays positive-only and uses 0.25-step increments
- Selected mode is highlighted immediately and preview text shows the resulting FFmpeg `volume=<factor>` value
- Exported result auto-loads, then the control resets to the neutral `1.00x` baseline

**Feature 6: Audio Trimming Methods:**
```python
trim_audio() - Orchestrates trimming based on range rows:
├─ _collect_audio_trim_ranges(): validate and collect start/end rows
├─ build_audio_multi_trim_cmd(): single-range copy or multi-range concat
├─ add/remove/clear row helpers drive dynamic UI
└─ Supports keeping one or multiple selected ranges in output order
```

**Feature 7: Format Conversion Methods:**
```python
convert_audio_format() - Converts based on dropdown selections:
├─ Source format: Auto-detect or specific (MP3, WAV, M4A, AAC, container, MP4, MKV, AVI, WebM)
├─ Target format: stream-aware (audio-only targets for audio sources; mixed targets for video)
└─ Quality selector: High (320k), Medium (192k), Low (128k)

build_format_conversion_cmd() - Builds FFmpeg command:
├─ Audio→Audio: Extract audio only, apply encoder
├─ Video→Audio: Strip video, extract audio
├─ Audio→Video: Wrap audio in container
└─ Video→Video: Re-encode as needed
```

**Key Methods:**
- `trim_audio()` - Check trim options, calculate times, execute
- `convert_audio_format()` - Get format selections, build command, execute
- `build_format_conversion_cmd()` - Intelligent command builder for any format pair
- `refresh_conversion_targets()` - updates target list using current media type
- `normalize_audio()` - applies `loudnorm` using selected preset level

**FFmpeg Command Examples:**
```bash
# Single-range trimming (fast, stream copy where possible)
ffmpeg -ss {start} -to {end} -i input -c copy output

# Multi-range audio trim (concat workflow)
ffmpeg -i input -ss {s1} -to {e1} -c copy part1
ffmpeg -i input -ss {s2} -to {e2} -c copy part2
ffmpeg -f concat -safe 0 -i list.txt -c copy output

# Format conversions
ffmpeg -i input.mp3 -acodec pcm_s16le -ar 44100 output.wav
ffmpeg -i input.wav -acodec libmp3lame -b:a 192k output.mp3
ffmpeg -i input.media -vn -acodec libmp3lame -b:a 192k output.mp3
ffmpeg -i input.mp4 -vn -acodec aac -b:a 192k output.m4a

# Loudness normalization
ffmpeg -i input -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 44100 output.wav
```

**Data Flow:**
```
User selects trim/convert options
    ↓
Validates at least one option selected
    ↓
Shows loading splash screen
    ↓
Calculates trim times / builds format command
    ↓
Executes via ProcessThread
    ↓
Progress updates stream to splash
    ↓
On completion: handle_task_completion()
    ↓
Auto-loads result into player
```

---

### Widgets

#### VideoFrame (widgets/video_frame.py)

**Purpose:** Custom Qt widget for video display

**Responsibilities:**
- Serve as VLC rendering target
- Support drag-and-drop file loading
- Pass dropped files to parent application

**Features:**
- Implements QFrame subclass
- Handles QDragEnterEvent for drag detection
- Handles QDropEvent to process dropped files

---

#### AudioLevelMeter (widgets/audio_meter.py)

**Purpose:** Real-time audio level visualization

**Responsibilities:**
- Receive audio level updates (dB values)
- Display gradient bar with color coding
- Smooth level transitions (exponential moving average)
- Show threshold markers (50%, 85%)

**Features:**
- Green gradient for levels <50%
- Orange gradient for 50-85%
- Red gradient for >85%
- Smooth animation using EMA: `new_level = 0.8 * old_level + 0.2 * input`

**Signal Connection:**
```python
audio_analyzer.level_updated.connect(audio_meter.set_level)
```

---

### Dialogs

#### SettingsDialog (dialogs/settings_dialog.py)

**Purpose:** Application configuration editor

**Responsibilities:**
- Display current settings
- Allow user to configure:
  - FFmpeg executable path
    - FFprobe executable path
  - yt-dlp executable path
  - Download directory
  - Video output options
- Save settings to config/settings.json
- Load saved settings on startup

**Settings Storage:**
```json
{
  "ffmpeg_path": "path/to/ffmpeg.exe",
    "ffprobe_path": "path/to/ffprobe.exe",
  "yt_dlp_path": "path/to/yt-dlp.exe",
  "download_dir": "path/to/downloads",
  "video_output": "auto"
}
```

---

### Workers

#### AudioAnalyzerThread (workers/audio_analyzer.py)

**Purpose:** Background thread for real-time playback-level and pitch monitoring

**Responsibilities:**
- Capture playback through the Windows `soundcard` loopback backend when available
- Fall back to `sounddevice` devices that report one or more input channels
- Calculate RMS (root mean square) levels
- Convert to decibel (dB) scale
- Emit level updates to UI at 10Hz frequency
- Manage thread lifecycle safely

**Key Features:**
- Does not pass output-only devices or invalid default indices to `sounddevice.InputStream`
- Disables monitoring with a single analyzer error when no capture device is available;
  playback continues
- Uses `sounddevice` only for valid input-device fallback capture
- Runs in separate QThread (non-blocking)
- Emits `level_updated(level)` signal
- Proper cleanup with timeout and forced termination
- Stop method waits up to 2000ms for graceful shutdown

**Signal:**
```python
level_updated = pyqtSignal(float)  # Emits dB values (-80 to 0)
```

---

#### ProcessThread (workers/process_thread.py)

**Purpose:** Generic background subprocess executor

**Responsibilities:**
- Execute external commands (FFmpeg, FFprobe, yt-dlp)
- Capture and parse process output
- Decode streamed tool output as UTF-8 with replacement handling across Windows code pages
- Stream progress updates
- Handle process errors
- Prevent UI blocking during long operations

**Typical Usage:**
```python
# Download with progress
process = ProcessThread(
    command="yt-dlp.exe https://youtube.com/watch?v=...",
    working_dir="."
)
process.progress.connect(ui_update_callback)
process.start()
```

---

## Data Flow

### Playback Flow
```
User clicks "Open File"
    ↓
File dialog opens
    ↓
User selects video file
    ↓
PlayerService.open(file_path) called
    ↓
VideoFrame displays video
    ↓
User clicks Play
    ↓
PlayerService.play() executes
    ↓
AudioAnalyzerThread starts (if enabled)
    ↓
level_updated signals sent to AudioLevelMeter at 10Hz
    ↓
UI updates in real-time
```

### Download Flow
```
User enters YouTube URL
    ↓
DownloadService.download_video() called
    ↓
ProcessThread executes yt-dlp.exe
    ↓
progress signals sent to UI
    ↓
File saved to download directory
    ↓
PlayerService.open(downloaded_file)
    ↓
Playback starts
```

### Speed Control Flow
```
User clicks Speed Up (+)
    ↓
Speed increments by 0.05x (0.01x for keyboard arrow)
    ↓
PlayerService.set_speed(new_speed)
    ↓
VLC updates playback speed
    ↓
Audio pitch remains constant (VLC handles this)
```

---

## Threading Model

**Main Thread (GUI):**
- Runs PySide6 event loop
- Handles all user interactions
- Updates UI widgets

**Audio Analyzer Thread:**
- Independent QThread instance
- Captures audio continuously
- Emits level_updated signals
- On Windows, prefers `soundcard` speaker loopback for playback capture
- Uses `sounddevice.InputStream` only with enumerated devices that support input channels
- Skips missing/invalid default input indices and falls back to other valid input devices
- Emits one analyzer error and keeps the app usable if no capture device exists
- Gracefully stops on closeEvent()

**Process Thread:**
- Independent QThread for subprocess execution
- Used for long-running operations (downloads, encoding)
- Prevents UI freezing

**Thread Safety:**
- Qt signals/slots ensure thread-safe communication
- Audio analyzer stops before app exits
- All threads join during cleanup

---

## Build System

**PyInstaller Configuration:**
- `build_system/KaraokeStudioPro.spec` defines the build
- All external tools bundled:
  - FFmpeg (ffmpeg.exe)
  - yt-dlp (yt-dlp.exe)
  - VLC libraries (libvlc.dll, libvlccore.dll)
  - VLC plugins directory
- Demucs model metadata, NumPy pickle-compatibility shims, and the offline checkpoint cache are bundled for offline vocal separation
- Standalone executable requires zero external dependencies
- Output: `build_system/dist/KaraokeStudioPro/KaraokeStudioProV3.exe`

**Build Command:**
```bash
python build_system/build.py
```

---

## State Management

**Global Application State:**
- Current media file path
- Playback state (playing/paused/stopped)
- Current playback time
- Playback speed (0.5x - 2.0x)
- Volume level (0-100)
- Audio analyzer state (enabled/disabled)
- User settings (persistent in config/settings.json)

**Best Practice:**
- State owned by main.py
- Services expose read-only access
- UI updates via signals when state changes
- Settings persist to disk automatically

---

## Error Handling

**File Not Found:**
- Check if file exists before opening
- Show error dialog to user

**VLC Errors:**
- Check if VLC libraries present in resources/
- Ensure libvlc.dll and plugins/ are bundled

**Audio Capture Errors:**
- Gracefully disable audio analyzer if sounddevice fails
- Log error but continue playback

**Download Errors:**
- Catch yt-dlp failures
- Show error message with retry option
- Log to debug console

---

## Recent Fixes (2026-06-17)

✅ **Fixed Import Issues**
- Converted relative to absolute imports
- Added sys.path manipulation for module discovery
- Added missing PySide6 imports (QPen, QEvent, etc.)

✅ **Fixed VLC State References**
- Changed `.State.Playing` to `vlc.State.Playing` (3 locations)

✅ **Fixed Thread Cleanup**
- Enhanced audio_analyzer.stop() with timeout + forced termination
- Properly cleanup resources on closeEvent()
- Prevent app hang on close after multiple songs

✅ **Fixed Speed Control**
- Buttons now correctly increment by 0.05x
- Arrow keys now correctly increment by 0.01x
- All controls properly bounded (0.5x - 2.0x)

✅ **Improved Build System**
- All external tools now bundled
- Updated requirements-build.txt
- Created BUILD_GUIDE.md for team distribution

---

## Future Enhancements

- [ ] Pitch shifting without speed change
- [ ] Equalizer UI
- [ ] Recording/export functionality
- [ ] Playlist support
- [ ] Advanced audio filtering
- [ ] Custom key bindings
- [ ] Theme support (light/dark)

---

## Playback Pipeline

```text
Media File
    |
    v
VLC Player
    |
    +-- VideoFrame
    |
    +-- Playback Controls
```
    
Responsibilities include:

- Play
- Pause
- Seek
- Volume
- Mute
- Fullscreen

---

## Download Pipeline

```text
URL
 |
 v
Validation
 |
 v
Download Command
 |
 v
ProcessThread
 |
 v
Local Media
```

---

## Export Pipeline

```text
Input Media
    |
    v
Processing Options
    |
    v
FFmpeg Command Builder
    |
    v
ProcessThread
    |
    v
Exported Output
```

---

## Audio Monitoring Pipeline

```text
Microphone/Input
      |
      v
AudioAnalyzerThread
      |
      v
Level Signal
      |
      v
AudioLevelMeter
```

---

## Recommended Region Layout

Keep the file organized using:

1. Imports / Constants
2. Custom Widgets
3. Worker Threads
4. Dialogs
5. KaraokeApp
   - Initialization
   - Settings
   - UI Construction
   - Navigation
   - Download Features
   - Processing Features
   - Playback Controls
   - Audio Monitoring
   - Background Tasks
   - Drag & Drop
   - Fullscreen
   - Shutdown
6. Splash Screen
7. Main Entry Point

---

## Rules for Future AI Refactoring

When modifying the application:

- Preserve VLC ownership and lifecycle.
- Preserve all signals/slots.
- Preserve settings compatibility.
- Preserve FFmpeg command behavior.
- Preserve download behavior.
- Avoid moving business logic into widgets.
- Keep worker threads UI-independent.
- Do not introduce circular imports.
- Maintain backward-compatible settings keys.

---

## Future Extraction Plan

If the application is eventually split:

```text
main.py

ui/
    main_window.py

widgets/
    video_frame.py
    audio_meter.py

workers/
    process_thread.py
    audio_analyzer.py

dialogs/
    settings_dialog.py

services/
    player_service.py
    download_service.py
    export_service.py

models/
    app_state.py
```

The goal is to keep KaraokeApp as an orchestrator rather than a feature implementation class.
