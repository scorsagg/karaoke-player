# Development Guide - Karaoke Studio Pro v3

## HTML Prototype

The web-only presentation prototype is separate from the desktop application.

```powershell
cd html_karaoke_prototype
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000/`. The Media Loader view follows the desktop reference for progress,
transport, and audio/volume controls while presenting local-file and URL loading in two concise cards.
The web prototype speaker control supports mute/unmute. Live playback RMS/dBFS metering uses the
Web Audio analyser. Direct media URLs load in the browser; YouTube URLs are resolved through the
bundled yt-dlp executable by the prototype Flask host.
Desktop launch uses the traditional PySide6 window by default:
`python source_code\main.py` starts the desktop app and also exposes the localhost UI/API at
`http://127.0.0.1:5001/`. Use `python source_code\main.py --web-ui` only for explicit web-only
presentation mode. `--desktop-ui` remains accepted and forces desktop window mode.
For a desktop host, expose `window.KaraokeDesktop.resolveMediaPath(fileMetadata)` or
`window.pywebview.api.resolve_media_path(name, size, lastModified)` to return the real absolute path.
Standard browsers may only reveal the filename.
When the HTML prototype runs as the desktop-hosted Flask UI, clicking Choose or the drop zone opens
a native Windows file dialog. The prototype resolves and displays the selected absolute path and
streams the file back from a localhost endpoint.

When running from the desktop app, `source_code/services/web_api_service.py` serves the same HTML
frontend and API at `http://127.0.0.1:5001/`. The UI calls `/api/desktop/*`; it does not directly
create VLC playback or yt-dlp download implementations.
The browser startup overlay is enabled only for explicit `--web-ui` or `--web-only` launches;
normal desktop launches keep it hidden.

Complete development and contribution guide for Karaoke Studio Pro.

**For Copilot:** See `.copilot-instructions.md` (auto-loaded)

---

## ⚠️ CRITICAL: Read Before Making Changes

**ALWAYS read before modifying code or documentation:**
- [`documentation/FILE_DEPENDENCIES.md`](documentation/FILE_DEPENDENCIES.md) - Complete dependency checklist
- [`documentation/FEATURE_SERVICE_MIGRATION_PLAN.md`](documentation/FEATURE_SERVICE_MIGRATION_PLAN.md) - Required when changing feature ownership or performing the UI/controller/service migration
- [`documentation/TESTING.md`](documentation/TESTING.md) - Test setup, Qt UI automation, and media integration guidance
- [`.copilot-instructions.md`](.copilot-instructions.md) - Copilot context

---

## Project Overview

**Karaoke Studio Pro v3** is a Python-based karaoke application with:
- Real-time audio monitoring (SPL & dBFS modes)
- YouTube video downloading and playback
- Live FFmpeg/sounddevice preview for Convert & Export amplification
- Page guards keep realtime pitch and live amplification preview from running across each other's workflows
- Amplify & Export initializes to neutral state on each new audio/video load
- Configurable room-specific audio calibration
- Modularized UI architecture
- Standalone executable (zero external dependencies for end users)

---

## Development Environment Setup

### Prerequisites
```powershell
# Python 3.10+ recommended; the project is verified on Python 3.13 for builds
python --version

# Install development dependencies
pip install -r documentation/requirements.txt

# For building
pip install -r build_system/requirements-build.txt
```

### Running Development Version
```powershell
cd d:\Srikanth\Academics\Python\karaoke-player
python source_code\main.py
```

Note (Windows): VLC runtime path setup is handled automatically in `source_code/services/player_service.py`
when `resources/libvlc.dll` and `resources/plugins/` are present. Manual PATH or
`VLC_PLUGIN_PATH` export is not required for normal source runs.

### Building Standalone Executable
```powershell
cd d:\Srikanth\Academics\Python\karaoke-player
# Use the runtime that already has the package toolchain installed
C:/Users/Srikanth/AppData/Local/Programs/Python/Python313/python.exe build_system\build.py
# Or set KARAOKE_BUILD_PYTHON to the same interpreter before running the build script
# Output: build_system/dist/KaraokeStudioPro/KaraokeStudioProV3.exe
```

---

## Project Structure

```
source_code/
├── main.py                    # App orchestrator & event handler with thin compatibility façade
├── models/
│   └── app_state.py          # Shared runtime state and window-field compatibility map
├── controllers/
│   ├── playback_controller.py # Playback lifecycle extraction
│   ├── media_controller.py    # Media load/history extraction
│   ├── processing_controller.py # FFmpeg command builders + async task orchestration
│   └── navigation_controller.py # Page-switch and tab-guard navigation orchestration
├── ui/                        # Modularized UI components
│   ├── main_layout.py        # Orchestrator assembling all UI
│   ├── sidebar.py            # Navigation & settings
│   ├── playback_bar.py       # Play/pause/stop/volume/audio meter
│   ├── media_loader_page.py  # Media Loader page (file & URL loading)
│   ├── pitch_page.py         # Playback page
│   ├── audio_studio_page.py  # Audio Studio (audio-only tools)
│   ├── video_tools_page.py   # Video Studio (trim/playback/extract/widen/rotate)
│   ├── range_row_section.py  # Shared studio tab style, Start/End range rows, playback-window controls
│   ├── convert_export_page.py # Convert & Export (conversion/normalization/vocal separation)
│   └── extra_page.py         # Secondary / legacy page placeholder
├── services/
│   ├── audio_service.py      # Audio analyzer coordination
│   ├── download_service.py   # yt-dlp downloads, with configured FFmpeg path for merging
│   ├── file_loading_service.py # Safe file load lifecycle and cleanup
│   ├── logging_service.py    # Rotating app/debug/error logger
│   ├── player_service.py     # VLC player abstraction
│   └── realtime_pitch_service.py # FFmpeg rubberband -> sounddevice realtime pitch playback
├── utils/                     # Shared helpers (no duplicated blocks in callers)
│   ├── subprocess_utils.py   # Hidden-console subprocess run/Popen wrappers
│   ├── ffprobe_utils.py      # FFprobe duration/sample-rate/stream-type/resolution probes
│   ├── audio_activity.py     # FFmpeg source-RMS scan and seek-bar ranges
│   ├── media_paths.py        # FFmpeg path normalization + export output naming
│   ├── splash_utils.py       # Loading/task/download splash creation & teardown
│   └── range_rows.py         # Range-row traversal, clamping, merging, reset helpers
├── widgets/
│   ├── audio_meter.py        # Real-time audio visualization
│   └── video_frame.py        # Video display
├── workers/
│   ├── audio_analyzer.py     # Real-time audio capture (sounddevice)
│   ├── audio_separator_thread.py # Demucs / separator orchestration
│   └── process_thread.py     # Background processing
└── dialogs/
    └── settings_dialog.py    # Settings UI & configuration

build_system/
├── build.py                  # Build orchestrator script
├── KaraokeStudioPro.spec     # PyInstaller configuration
└── requirements-build.txt    # Build dependencies

documentation/
├── FILE_DEPENDENCIES.md      # ⭐ READ THIS BEFORE CHANGES
├── ARCHITECTURE.md           # Technical design
├── INSTALLATION.txt          # User guide
├── FOLDER_ORGANIZATION_SUMMARY.txt  # Project structure
└── requirements.txt          # Runtime dependencies

config/
├── settings.json             # User preferences
└── history.json              # Local data (NOT tracked in git)

logs/
├── app_debug.log              # Rotating application diagnostics (NOT tracked in git)
└── app_errors.log             # Error-only log (NOT tracked in git)
```

For both source and packaged runs, settings, logs, downloads, history, model cache, and generated
files are rooted in the process current working directory. Bundled tools and read-only resources
remain in the distribution's `_internal` directory.

---

## File Dependencies Reference

### When You Update... Update These Too:

| Change Type | Related Files |
|---|---|
| **Version bump** | build.py, spec, README, all docs |
| **New Python module** | spec (hiddenimports), main.py, docs |
| **Audio features** | audio_service.py, audio_meter.py, main.py, settings_dialog.py, settings.json, docs |
| **UI component** | ui/ files, spec, main.py, docs |
| **Settings field** | settings.json, settings_dialog.py, main.py |
| **New service/worker** | spec (hiddenimports), main.py, docs |
| **Subprocess / FFprobe / paths / splash / range rows** | reuse `source_code/utils/*` and `ui/range_row_section.py` instead of duplicating; new utils modules go in spec hiddenimports |
| **Fullscreen logic** | main.py `toggle_video_fullscreen()` only — must clear height cap on enter, restore on exit |

**See [`documentation/FILE_DEPENDENCIES.md`](documentation/FILE_DEPENDENCIES.md) for complete details.**

### Feature ownership and migration

Feature workflows should follow **UI → feature controller → feature service → shared services**. Keep shared capabilities such as playback, media loading, subprocess execution, FFprobe, paths, and logging behind reusable services; do not pass the whole app object into feature logic. Migrate one behavior slice at a time, preserve existing UX, add regression tests, and run the full suite after each slice.

The staged ownership map, migration phases, all-feature Qt UI regression gates, and instructions for future implementation agents are in [`documentation/FEATURE_SERVICE_MIGRATION_PLAN.md`](documentation/FEATURE_SERVICE_MIGRATION_PLAN.md). Native PySide6 widget automation uses QtTest rather than Playwright; run the shell-level UI baseline with `python -m pytest tests\test_ui_regression.py`. The suite uses fake operation boundaries; existing controller/service tests cover operation logic. See [`documentation/TESTING.md`](documentation/TESTING.md) for generated media and integration-test guidance. Treat proposed module names as guidance, not as proof that a phase has been implemented.

---

## Core Features (v3) - All Complete ✅

### Logging & Diagnostics ✅
- Centralized runtime logger is managed by `source_code/services/logging_service.py`
- Source-run and packaged logs are stored in `logs/` under the process current working directory
- The logger uses rotating files with error-only capture and developer-friendly debug output
- See [`documentation/LOGGING.md`](documentation/LOGGING.md) for user troubleshooting steps

### Feature 1: Pitch Adjustment ✅
- Adjust vocal pitch by semitones without changing tempo
- FFmpeg audio filter: asetrate + atempo

### Feature 2: Speed Control ✅
- Adjust playback speed (0.5x to 2.0x)
- VLC native speed control

### Feature 3: Audio Calibration System ✅
- **Modes:** SPL (Sound Pressure Level) ~60-90 dB or dBFS (raw -80 to 0 dB)
- **Auto-Reduce:** Configurable threshold (0-100%, default 80%)
- Real-time audio visualization with dual measurement modes

### Feature 4: Video Aspect Ratio Control ✅
- Scale videos to 16:9 aspect ratio
- Uses the user-verified FFmpeg crop/zoom widen command; current crop-height multiplier is `0.3`

### Feature 5: Video Rotation ✅
- Rotate a loaded video by clicking 0°, 90°, 180°, or 270° arrow buttons in Video Studio
- Uses explicit FFmpeg filters with `-noautorotate` so the selected angle is not combined with hidden input rotation
- Exports a separate H.264 MP4 with AAC audio and loads the corrected copy without modifying the original
- The supplied portrait 384×848 sample produces a landscape 848×384 result at 90°

### Feature 5: Audio Extraction ✅
- Extract audio from video files to WAV format
- Auto-loads extracted audio into player
- Works correctly with non-ASCII file and folder names on Windows because ffmpeg subprocess output is decoded as UTF-8 with fallback replacement handling
- All asynchronous FFmpeg task monitors use explicit UTF-8 decoding with replacement handling, preventing Windows `charmap` failures when output contains non-ASCII bytes

### Feature 6: Audio Trimming ✅ NEW
- **Trim First X seconds** - Remove opening
- **Trim Last X seconds** - Remove ending
- **Keep Range (A to B)** - Extract middle section
- **UI:** Separate H/M/S spinners for each control (TimePickerWidget)
- **Time Format:** HH:MM:SS with independent increment buttons
- Supports all audio formats (MP3, WAV, AAC, M4A)
- Fast processing using FFmpeg copy codec

### Feature 7: Format Conversion ✅ NEW
- Convert between audio/video formats (MP3, WAV, M4A, AAC, MP4, MKV, AVI, WebM)
- Quality selector for lossy formats (High 320k, Medium 192k, Low 128k)
- Intelligent FFmpeg command builder for all format combinations
- Auto-loads converted result

### Audio Visualization Enhancements ✅
- Green glowing overlay shows "🎵 Audio File Loaded" for audio files
- Appears when loading from browser, history, extraction, or conversion
- Visual confirmation that audio is active in player

### Feature: Playback Window (Audio Studio + Video Studio) ✅
- **Audio Studio**: Playback Window tab for audio-only workflows
- **Video Studio**: Playback Window tab for video workflows
- Three modes (can be combined):
  - **Skip to position**: seeks to specified H:M:S when Play is pressed
  - **Stop N seconds before end**: auto-stops N seconds before track ends
  - **Play range A→B**: plays only between two time points
- **"▶ Apply & Play"** button — applies window settings and starts playback
- **"Clear"** button — resets all controls to zero (signal-blocked to prevent auto-check)
- Settings are cleared automatically on every new file load (`clear_playback_window()`)
- Playback-window range ends and media duration are both compared in milliseconds when detecting a full-track range.
- Timer loop in `update_ui()` enforces the end-cutoff via `_pw_end_ms`

### Playback Timeline Reliability ✅ (updated 2026-07-09)
- New media load now resets all timer/range controls across Audio Studio and Video Studio tabs.
- Timer defaults are synchronized to loaded media length (`00:00 -> duration`) to avoid stale values from prior tracks.
- Seekbar progress now derives from elapsed-time ratio (`get_time()/get_length()`), improving visual sync near media end.
- End-of-track UI completion threshold now uses elapsed time close to full duration to reduce early visual ending.
- `load_video()` now auto-detects audio-only inputs so direct Media Loader audio files consistently show audio overlay state.
- Natural end-of-track no longer forces hard stop media-clear from the UI loop; replay, seek-then-play, and pause/stop/play after completion now recover correctly.
- Final half-second label clamping now shows full duration at track end (prevents visible `mm:ss` underflow such as `4:40` for a `4:41` track).
- Inactive-state slider seeks are now deferred and applied immediately after Play starts; full-track playback-window rows are treated as inactive so they do not force rewind to `00:00` on Play.
- Ended VLC state now triggers explicit media rebind before playback actions, so seek/play and +/-10 operations work immediately after natural completion without requiring manual Stop first.

### Seek-Bar Audio Activity Highlights ✅ (updated 2026-10-23)
- Media loading starts a background FFmpeg RMS scan of the first audio stream in **100 ms windows**; it does not block the UI or playback.
- The displayed threshold is **≥−10 dBFS** for the decoded source file. Each 100 ms source-RMS window at or above that threshold is highlighted; this is separate from the live playback meter's dBFS/SPL reading.
- The seek-bar track and handle have explicit high-contrast styles so the timeline remains visible on the dark playback bar.
- This is a loudness estimate, not music recognition: continuous tracks may be highlighted almost end-to-end, and quiet passages may be treated as silence.
- The scan is canceled when another track is loaded or the app closes. Failures are logged and leave the seek bar usable without highlights.

### Stop Lock-Release Behavior ✅ (updated 2026-07-09)
- Stop now clears VLC media binding in `player_service.py` after detaching output, so files can be deleted/replaced after Stop.
- This is distinct from file-loading cleanup logic, which still avoids risky stop paths during load transitions.

### Full Page Reset On New Load ✅ (updated 2026-07-09)
- New file loads now reset page-specific controls across Audio Studio, Video Studio, and Convert & Export.
- Join & Merge input picks and visual selected states are cleared on each new file.
- Studio tabs return to default first tab and conversion/separator/amplify controls reset to baseline values.

### Pitch/Speed Decoupled Export ✅ (updated 2026-10-14)
- Export path now preserves tempo when pitch changes by applying explicit pitch compensation (`atempo=1/pf`) and then user speed (`atempo=s`).
- This prevents pitch-down operations from unintentionally reducing song speed.
- Export now reads source audio sample rate via ffprobe and avoids hardcoded 44.1 kHz pitch base, fixing slowdown on 48 kHz sources.
- Audio-only sources export to a supported audio container with audio-only FFmpeg mapping; video timestamp filters are used only for video media.
- MP4 video is stream-copied for pitch-only, speed-only, and combined exports; speed changes use inverse timestamp scaling to preserve synchronization without re-encoding. Non-MP4 sources retain the video re-encode fallback.

### Real-Time Pitch Shift Playback ✅ (updated 2026-07-09)
- Added low-latency real-time pitch-shift playback pipeline:
   - FFmpeg decode + filter pipeline (`rubberband=pitch=<factor>:tempo=<speed>`)
   - Audio output via `sounddevice`

### Windows Unicode Path Safety ✅ (updated 2026-09-02)
- Vocal Separator and related ffmpeg subprocesses now force UTF-8 decoding with `errors="replace"` while reading stdout/stderr.
- This prevents Windows default code-page failures on paths containing Kannada or other non-ASCII characters.
- The fix is especially important for video files whose names or parent folder names include Unicode text.
- New app-level methods in `source_code/main.py`:
   - `load_file(path)`
   - `set_pitch(semitones)`
   - `play_shifted()`
- Pitch page now includes a `Real-time Pitch Mode` toggle; shifted playback is used only when this toggle is ON.
- With toggle ON and active playback, changing pitch applies quickly by restarting shifted audio from current timeline position (target within ~1 second).
- Live retune keeps VLC timeline continuous (no active-media rebind), so seekbar/time labels do not jump back to `00:00`.
- In realtime mode, slider seeks and +/-10s skip controls now resync shifted audio to the new timeline position.
- In realtime mode, Pause then Play resumes from paused position (not from start).
- For video inputs, VLC keeps video playback while app mutes VLC audio and outputs shifted audio stream.
- Added service module: `source_code/services/realtime_pitch_service.py`
- Runtime requirements remain installable without `pysoundtouch`/`ffmpeg-python` dependencies.

### Media Loader Download Concurrency Guard ✅ (updated 2026-07-17)
- Media Loader `Download and Load` is now disabled while a download/load pipeline is active.
- `DownloadService` now rejects concurrent `download_video()` starts when a thread is already running.
- This prevents `QThread: Destroyed while thread is still running` when users click download repeatedly.
- yt-dlp parser regex strings now use escaped bracket syntax (for example `\[download\]`) to avoid Python `FutureWarning` messages.

### Playback Realtime Tempo/Speed Sync ✅ (updated 2026-07-17)
- Real-time toggle now has a neutral passthrough guard: when pitch is `0.0`, checkbox ON keeps original VLC audio path (no shifted stream), preventing unintended pitch/tempo change.
- Speed control is now centralized through `set_playback_speed()` and synchronizes both VLC rate and realtime engine speed.
- In active realtime mode (non-neutral), speed changes trigger a short debounced stream restart from current timeline position so tempo updates immediately.
- `RealtimePitchService` now supports explicit playback speed and uses bundled FFmpeg's verified `rubberband` filter for independent pitch + tempo targets.
- Hidden live amplification follow-up: effective output now uses multiplicative `_live_amplify_factor`, and reset status reflects actual current neutral output value.
- Playback page wording update: button label changed from `Export Unified Master Render File` to `Export and load with changes`.

### Feature: Playback Stop / Detach ✅
- The playback bar includes a dedicated Stop button next to Play and Pause
- Stop rewinds playback to time zero, detaches VLC from the widget, and marks playback inactive
- Pressing Play re-attaches the saved video widget before playback resumes

### Feature: Real-Time Pitch Display ✅
- The Pitch page now hosts the live musical note readout for playback audio
- The analyzer emits frequency + note updates from the existing audio capture thread
- Main window converts the detected frequency into note labels like `A4` or `C#3`
- The same UI path can later be switched to microphone input without changing the display surface

### Feature: Amplify & Export ✅
- **Convert & Export**: Amplify now uses export-time FFmpeg volume gain instead of live studio playback gain
- **Mode selection**: `Amplification + ▲` exports with the entered positive amount; `Reduce amplification - ▼` exports with the reciprocal factor
- **Amount input**: positive-only spinner with 0.25 steps, supporting values from 0.25x to 10.00x
- **Anti-clipping**: boost exports above `1.0x` apply a peak limiter (`alimiter`) after gain with auto-level disabled, so the limiter controls peaks without canceling the requested gain
- **Meter readout**: dB Output mode shows true `dBFS` plus approximate SPL context for better gain validation
- **Workflow**: export file is auto-loaded after processing, then the amplify control resets to `1.00x`
- **Naming**: output files use readable suffixes like `amp_up_5_times` and `amp_down_5_times`
- **Studio pages**: Audio Studio and Video Studio no longer expose live amplify tabs

### Feature: Vocal Separator (Demucs Default) ✅
- **Convert & Export** includes a dedicated `Vocal Separator` tab
- Default backend is `Demucs: htdemucs_ft` for higher quality separation on Python 3.13 and offline team distribution
- Faster fallback remains available via `audio-separator` UVR models
- Default export target is instrumental-only for the common karaoke workflow
- `Fast mode` applies backend-specific speed tuning. For Demucs, it reduces shifts and overlap but does not force an 8-second segment, because `htdemucs_ft` requires its native training length for tensor shape compatibility
- Demucs backend now runs through the Python API with `soundfile` input loading, avoiding the failing `torchaudio`/`torchcodec` CLI load path
- Demucs tqdm console output is parsed in `audio_separator_thread.py` and bridged into Qt progress signals so the splash progress bar moves during separation
- `Demucs Music Recovery` now offers finer presets (`0, 3, 5, 7, 10, 15, 20, 30%`) so accompaniment can be restored more gradually
- New `Recovery Mode` options (`Standard`, `Side-heavy`, `Center-aware`) give better karaoke tradeoffs when center vocals and accompaniment overlap
- Recovery blending is applied during stem export using numpy arrays to avoid additional large torch tensor allocations and reduce crash risk on long tracks
- Demucs now executes inside an isolated subprocess worker script; if torch/demucs crashes natively, the main app process remains alive and shows a controlled task error
- Splash status text is phase-aware for Demucs (`Downloading model files`, `Running separation pass n/m`, `Applying music recovery`) and now announces expected passes up-front while allowing the denominator to expand if additional pass loops are detected
- Packaged/team runtime is now Demucs-offline-first: `htdemucs_ft` runs from bundled local model cache with no internet requirement
- The PyInstaller spec must bundle `demucs/remote/files.txt` and `demucs/remote/htdemucs_ft.yaml`; without the index and bag definition, the packaged Demucs resolver cannot select the cached checkpoints
- The spec must explicitly include `numpy.core.multiarray` and `numpy._core.multiarray`; Demucs checkpoint pickles dynamically import the legacy NumPy path during model loading
- In packaged/team runtime, non-offline models (UVR/audio-separator and non-bundled variants) are marked as internet/manual-setup-required via in-page status text (no modal popup)
- Build pipeline now validates bundled Demucs offline model cache (`resources/offline_models/demucs`) before packaging
- Thread lifetime is finalized on `QThread.finished` so output auto-load does not destroy the worker before it fully exits

### Feature: Join & Merge Tab ✅
- **Convert & Export** includes a new `Join & Merge` tab for combining two selected files.
- Supports three workflows:
   - video + audio: karaoke mux (replace/attach selected audio track to selected video)
   - audio + audio: join two audio files end-to-end
   - video + video: join two videos end-to-end
- Join Behaviour selector supports `Auto`, `Append`, and `Overlay`.
- Auto defaults:
   - same-type pairs (`audio+audio`, `video+video`) -> `Append`
   - mixed `video+audio` -> `Overlay`
- Mixed `video+audio` can still be set manually to `Append` for continuity workflows (video is extended by freeze-frame while selected audio is appended at end).
- `audio+audio` supports both `Append` (concat) and `Overlay` (mix).
- Video+audio overlay replacement now enforces explicit stream mapping (`0:v:0` + `1:a:0`) and excludes source audio tracks to prevent accidental dual-audio outputs.
- Video+audio overlay now uses strict ffmpeg replacement mapping equivalent to:
   - `-map 0:v:0 -map 1:a:0 -c:v copy -shortest`
- Join & Merge now includes `Overlay Audio Start Offset (sec)` for mixed `video+audio` Overlay mode only (default `0.0s`).
- Positive offset delays replacement audio start (lyric lead-in cue) while video still starts at `00:00`.
- Join & Merge media typing now uses extension-first classification for merge mode to avoid treating audio files with embedded artwork streams as video.
- Join & Merge input selectors now show selected filename directly on each button with clear selected styling, plus readable full path text/tooltip.
- Join & Merge now displays the exact final ffmpeg command before execution and logs it (`[merge_task] final_cmd`) for command-line parity debugging.
- The final merge command is now auto-copied to clipboard (and copied again on merge failure) so users can paste it directly without relying on message-box text selection.
- Fixed a video+audio routing regression in `main.py` where Input B audio could be replaced by Input A video in command construction; merge builder now enforces one-video/one-audio mapping explicitly.
- Uses ffmpeg processing with async splash progress and cancellation via `merge_task`.

### Feature: Video Tools - Trimming (Playback-Style Rows) ✅
- Video Trimming now uses row-based Start/End controls (like Playback Window)
- Add multiple keep-ranges and export them in one output
- Single range: direct trim path
- Multiple ranges: FFmpeg `filter_complex` trim/atrim + concat
- Overlapping/touching ranges are auto-merged before export
- Clear action resets ranges to one default full-duration row

Implementation references:
- UI: `source_code/ui/video_tools_page.py`
- Runtime parsing/export: `source_code/main.py` (`trim_video`, `_collect_video_trim_ranges`, `build_video_multi_trim_cmd`)

### UI Architecture Notes (updated 2026-06-29)
- **Scroll areas**: Audio Studio (idx 2), Video Studio (idx 3), and Convert & Export (idx 4) pages are wrapped in
  `QScrollArea` in `main_layout.py` — content scrolls when window is small
- **Navigation signal**: `nav_list.itemClicked` (not `currentRowChanged`) prevents
  spurious page changes when Qt internally updates selection
- **Video frame heights**: set per-page in `handle_navigation_change()`
   — Media Loader/Playback keep large default frame; tool pages use compact heights

### Navigation Improvements ✅
- Audio Studio remains audio-only by policy
- Extraction workflow is owned by Video Studio
- Convert & Export owns format conversion, normalization, and external vocal-separator workflow entry

### Feature: Video Studio Fullscreen Access ✅
- Full video/fullscreen button is available on all Video Studio tabs.
- Users can enter fullscreen while trimming, playback-window setup, extraction, or widening.

### Feature: Optional UI Visibility (Pitch/Amplify) ✅
- Pitch page live analyzer panel is hidden in UI while retaining its internal widgets for runtime safety.
- Convert & Export Amplify tab is hidden from the tab bar while keeping existing control objects available.

### Modularized UI
- All UI components in separate files (`source_code/ui/`)
- `main_layout.py` orchestrates assembly
- `main.py` handles event connections only
- Clean separation of concerns

### Settings System
- Schema-driven UI builder (supports file, directory, number, select types)
- Persistent JSON storage
- Audio-specific fields: measurement_mode, auto_reduce_threshold

---

## Making Changes: Step-by-Step

### Adding a New Audio Feature

1. **Implement in audio module**
   - Update `services/audio_service.py` or `widgets/audio_meter.py`

2. **Wire into settings**
   - Add field to `config/settings.json` schema
   - Add to `dialogs/settings_dialog.py` (schema + build_pages + accept_changes)

3. **Integrate in main app**
   - Update `main.py` to use new setting/feature
   - Call `audio_service.pause_analyzer()` before settings dialog if needed
   - If audio analyzer threads are recreated, keep the main reference synchronized via
     `analyzer_replaced_handler` to avoid stale signal wiring

4. **Update build**
   - Update `build_system/KaraokeStudioPro.spec` if new modules

5. **Document**
   - Update `documentation/INSTALLATION.txt` (features/config sections)
   - Update `documentation/ARCHITECTURE.md` (audio system)
   - Update `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` (recent improvements)

Audio analyzer note:
- On Windows, `soundcard` speaker loopback is preferred for playback monitoring.
- `sounddevice.InputStream` fallback configs must use actual input-capable devices;
   output-only WASAPI devices are not loopback inputs.
- Treat default input indices of `None` or `-1` as unavailable, enumerate other input
   devices, and disable only the meter if no capture device exists. Playback remains usable.
- Keep these startup cases covered by `tests/test_audio_analyzer.py`.
- Manual volume slider changes are honored briefly before auto-reduce can run again,
   which prevents the reducer from immediately undoing the user's adjustment.
- Keep `status_label` updated during file load lifecycle (loading/playing/failed)
   so previous transient messages (for example auto-reduce notices) do not linger.
- For visible splash progress, create/show splash before heavy preparation steps
   (`prepare_for_loading`) and update progress in staged increments.

### Adding a New UI Component

1. **Create in `source_code/ui/new_component.py`**
   - Function should return dict with all component references

2. **Add to `ui/main_layout.py`**
   - Import and call `create_new_component()`
   - Add to main layout assembly

3. **Update build spec**
   - Add `source_code.ui.new_component` to hiddenimports

4. **Update main.py**
   - Extract component references from returned dict

5. **Update documentation**
   - `documentation/FOLDER_ORGANIZATION_SUMMARY.txt`
   - `documentation/ARCHITECTURE.md` (UI section)

### Adding a New Setting

1. **Add to `config/settings.json`**
   ```json
   "new_setting": "default_value"
   ```

2. **Add to `dialogs/settings_dialog.py` schema**
   ```python
   "new_setting": {
       "label": "Display Label",
       "type": "file|directory|number|select",
       "default": "default_value"
   }
   ```

3. **Handle in `settings_dialog.py`**
   - `build_pages()` - Create UI widget
   - `accept_changes()` - Validate and save

4. **Use in `main.py`**
   - Access via `self.settings.get("new_setting")`

### Implementing Thread-Safe File Loading

**Important:** All file loading operations must go through the `FileLoadingService` to prevent audio analyzer conflicts and UI hangs.

#### Problem This Solves
Without proper coordination, switching pages and opening files causes:
- Audio analyzer signals conflicting with file dialogs
- UI event loop blocked during file operations
- App hangs when widen/export operations complete

#### Solution: FileLoadingService Pattern

The `FileLoadingService` coordinates state between file loading and audio monitoring:
```python
# In main.py __init__()
self.file_loading_service = FileLoadingService(self.audio_service, self.player)

# In load_video() method
def load_video(self, file_path=None):
    # Prepare: pause audio, process events, stop player
    was_playing = self.file_loading_service.prepare_for_loading()
    
    try:
        # Your file loading logic here
        self.player.set_media(file_path)
        self.player.play()
        # ... rest of load logic ...
    finally:
        # Cleanup: resume audio if it was playing
        self.file_loading_service.finish_loading(resume_audio=was_playing)
```

#### Adding a New File Loading Entry Point

**If adding another way to load files:**

1. Ensure all paths call `load_video()` (don't duplicate loading logic)
2. Example: "Open from Folder" button
   ```python
   open_folder_btn.clicked.connect(lambda: self.load_video())
   ```

3. Test by:
   - Opening file in download page ✓
   - Switching to pitch page immediately ✓
   - Opening another file - should not hang ✓
   - Switching to widen page and downloading ✓
   - Switching back and opening file - should not hang ✓

#### Files Affected by File Loading Changes
- `services/file_loading_service.py` - Core loading logic
- `services/audio_service.py` - Audio state coordination
- `main.py` - Usage and initialization
- Build spec (add to hiddenimports if creating new module)
- Documentation (ARCHITECTURE.md, FOLDER_ORGANIZATION_SUMMARY.txt, FILE_DEPENDENCIES.md)

---

## Audio Processing Pattern (Features 6 & 7)

**Audio Trimming & Format Conversion Pattern**

This pattern applies to any FFmpeg-based audio/video processing (trimming, conversion, effects, etc.).

### How It Works

1. **UI Layer** - Collect options from user (Audio Studio / Video Studio / Convert & Export)
2. **Validation Layer** - Ensure at least one option selected + valid ranges
3. **Command Builder** - Construct FFmpeg command based on options
4. **Execution Layer** - Run via ProcessThread with progress updates
5. **Completion Layer** - Auto-load result via handle_task_completion()

### Implementation Pattern

```python
# In audio_studio_page.py or convert_export_page.py - UI component
def create_audio_studio_page():
   # Create range rows, dropdowns, action buttons
    return {
      "audio_trim_ranges_layout": audio_trim_ranges_layout,
      "add_audio_trim_range_btn": add_audio_trim_range_btn,
        # ... more controls ...
    }

# In main.py - Handler method
def trim_audio(self):
    # 1. VALIcontainerE
    if not self.video_path:
        QMessageBox.warning(...)
        return
    
    if not (trim_first_cb.isChecked() or trim_last_cb.isChecked() or trim_range_cb.isChecked()):
        QMessageBox.warning(...)
        return
    
    # 2. SHOW PROGRESS SPLASH
    self.export_splash = ModernSplashScreen(...)
    self.export_splash.cancel_btn.clicked.connect(...)
    self.export_splash.show()
    
    # 3. GATHER PARAMETERS
    trim_first = self.trim_first_spin.value() if self.trim_first_cb.isChecked() else None
    trim_last = self.trim_last_spin.value() if self.trim_last_cb.isChecked() else None
    trim_range = (...) if self.trim_range_cb.isChecked() else None
    
    # 4. CALCULATE OUTPUT PATH
    base_name = os.path.splitext(os.path.basename(self.video_path))[0]
    out = os.path.join(self.settings["download_directory"], f"{base_name}_trimmed.mp3")
    
    # 5. BUILD FFMPEG COMMAND
    # Calculate trim times from parameters
    start_time, end_time = calculate_trim_times(duration, trim_first, trim_last, trim_range)
    cmd = [ffmpeg_path, "-ss", start_time, "-to", end_time, ...]
    
    # 6. EXECUTE VIA PROCESS THREAD
    self.launch_async_task(cmd, out, "trim_task", override_duration=...)

# Helper: Build format-specific commands
def build_format_conversion_cmd(input_file, output_file, target_fmt, bitrate):
    """Adapt FFmpeg command based on target format"""
    if target_fmt == "mp3":
        return [ffmpeg, ..., "-acodec", "libmp3lame", "-b:a", bitrate, output]
    elif target_fmt == "wav":
        return [ffmpeg, ..., "-acodec", "pcm_s16le", output]
    # ... more formats ...
```

### Key Principles

1. **Validation First** - Ensure valid inputs before processing
2. **Smart UI** - Show splash with cancel button during long operations
3. **Intelligent Command Building** - Adapt FFmpeg to source/target formats
4. **Fast Paths** - Use `-c copy` when possible (no re-encoding)
5. **Auto-Load** - Result automatically loads into player
6. **Progress Updates** - ProcessThread streams progress to splash

### Adding New Audio Processing Features

To add another processing feature (e.g., normalization, effects):

1. **Add UI** to `convert_export_page.py` (or the appropriate studio page):
   ```python
   norm_checkbox = QCheckBox("Normalize Loudness")
   norm_spinner = QDoubleSpinBox()  # Target LUFS
   ```

2. **Add Handler** in main.py:
   ```python
   def normalize_audio(self):
       # Validate, build command, execute
       cmd = [ffmpeg, "-af", f"loudnorm=I={target_lufs}", ...]
       self.launch_async_task(cmd, output, "norm_task")
   ```

3. **Wire Button** in main.py setup_ui():
   ```python
   norm_button.clicked.connect(self.normalize_audio)
   ```

4. **Update Docs** - FILE_DEPENDENCIES.md, ARCHITECTURE.md, IMPLEMENTATION_LOG.md

### Common FFmpeg Filters for Audio Processing

```python
# Trimming (fast, no re-encode)
"-ss {start} -to {end} -acodec copy"

# Pitch shifting (with tempo compensation)
"-filter:a asetrate=44100*{pitch_factor},atempo={tempo_factor}"

# Normalization
"-af loudnorm=I=-14:LRA=11:tp=-1.5"

# Volume adjustment
"-af volume=5dB"

# Speed adjustment (audio only)
"-filter:a atempo={factor}"

# Format conversion
"-acodec libmp3lame -b:a {bitrate}"  # To MP3
"-acodec pcm_s16le"                   # To WAV
"-acodec aac -b:a {bitrate}"         # To AAC
```

---

## Testing Checklist

Before committing or building:

- [ ] `pytest --cov=source_code --cov-report=term-missing` passes (see `documentation/TESTING.md`)
- [ ] `python source_code/main.py` runs without errors
- [ ] All UI components load and display correctly
- [ ] Audio meter shows values (SPL or dBFS)
- [ ] Settings dialog opens/closes without freezing
- [ ] Settings persist in `config/settings.json`
- [ ] Audio features work as expected
- [ ] **File loading:** Open file in download page ✓
- [ ] **File loading:** Switch pages quickly ✓
- [ ] **File loading:** Open multiple files in same page ✓
- [ ] **File loading:** Download and convert to 16:9 without hang ✓
- [ ] **Audio Processing:** Trimming works with all option combinations ✓
- [ ] **Audio Processing:** Format conversions succeed ✓
- [ ] **Audio Processing:** Results auto-load into player ✓
- [ ] **Audio Processing:** Can cancel ongoing task ✓
- [ ] `python build_system/build.py` completes successfully
- [ ] `build_system/dist/KaraokeStudioPro/KaraokeStudioProV3.exe` runs
- [ ] Documentation is consistent and up-to-date

---

## Code Quality Standards

### Imports
- Use absolute imports: `from source_code.services.audio_service import AudioService`
- Not relative: `from .audio_service import AudioService`

### Naming Conventions
- Classes: `PascalCase` (e.g., `AudioService`, `AudioLevelMeter`)
- Functions: `snake_case` (e.g., `create_main_layout()`, `pause_analyzer()`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_THRESHOLD`)

### Threading
- Audio analyzer runs on QThread for non-blocking UI
- Always call `analyzer.stop()` and `analyzer.wait()` on exit
- Use `audio_service.cleanup()` for graceful shutdown

### Settings & Configuration
- Schema-driven (type validation built-in)
- Persist to JSON on changes
- Pause analyzer during settings dialogs to prevent conflicts

---

## Common Mistakes to Avoid

❌ **Don't create new Python module without updating build_system/KaraokeStudioPro.spec**
✅ Do check `documentation/FILE_DEPENDENCIES.md` first

❌ **Don't update only one doc when version changes**
✅ Do update all docs (README, ARCHITECTURE, INSTALLATION, FOLDER_ORGANIZATION)

❌ **Don't add settings only to settings.json**
✅ Do wire them in settings_dialog.py AND main.py

❌ **Don't open settings dialog without pausing audio analyzer**
✅ Do call `audio_service.pause_analyzer()` before dialog

❌ **Don't close app while audio analyzer is running**
✅ Do call `audio_service.cleanup()` in closeEvent()

---

## Resources

- **Dependencies Reference:** [`documentation/FILE_DEPENDENCIES.md`](documentation/FILE_DEPENDENCIES.md)
- **Architecture Details:** [`documentation/ARCHITECTURE.md`](documentation/ARCHITECTURE.md)
- **User Guide:** [`documentation/INSTALLATION.txt`](documentation/INSTALLATION.txt)
- **Project Structure:** [`documentation/FOLDER_ORGANIZATION_SUMMARY.txt`](documentation/FOLDER_ORGANIZATION_SUMMARY.txt)

---

## Questions or Issues?

1. Check the relevant documentation file
2. Search `documentation/FILE_DEPENDENCIES.md` for related files
3. Run tests to verify nothing broke
4. Document your changes in commit message

Happy coding! 🎤🚀
