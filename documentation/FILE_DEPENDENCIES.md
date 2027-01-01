# Karaoke Studio Pro - File Dependencies & Update Checklist

### HTML PROTOTYPE MEDIA LOADER CHANGES
**Files to update:**
- `html_karaoke_prototype/templates/index.html` - Media Loader structure and transport controls
- `html_karaoke_prototype/static/css/styles.css` - Desktop-reference layout and responsive behavior
- `html_karaoke_prototype/static/js/app.js` - 10-second seek, play/pause, stop, and transport interactions
- `source_code/services/web_api_service.py` - Desktop localhost API and UI host
- `source_code/main.py` - Starts and stops the desktop web API service
- `build_system/KaraokeStudioPro.spec` - Bundles Flask and HTML UI assets
- `documentation/requirements.txt` - Includes Flask
- `documentation/ARCHITECTURE.md` - Prototype role and Media Loader layout guidance
- `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` - Prototype file inventory
- `DEVELOPMENT.md` - Prototype run instructions
- `documentation/IMPLEMENTATION_LOG.md` - Change summary and validation

**Validation:**
- Run `python source_code\main.py` and verify the PySide6 desktop window opens and `http://127.0.0.1:5001/` remains available
- Verify `--web-ui` is the only opt-in launch mode that hides the desktop window
- Verify normal desktop launch has no visible web startup splash; web-only launch exposes it until initialization completes
- Start `python html_karaoke_prototype/app.py`
- Verify `http://127.0.0.1:5000/`, stylesheet, and JavaScript return HTTP 200
- Check desktop, tablet, and narrow layouts for compact two-card Media Loader wrapping
- Verify one play/pause control, one stop control, 10-second seek controls, Full Screen,
  and speaker mute/unmute behavior
- Verify now-playing title and file details appear below the media stage
- Verify direct media URLs play, YouTube URLs are resolved through yt-dlp, and the live meter responds
- Verify desktop bridge absolute-path resolution and standard-browser filename fallback
- Verify the native desktop chooser returns and displays an absolute Windows path
- Verify desktop Play works after native or URL media loading and does not fall back to browser
  "Load media first" handling

**IMPORTANT:** Before making ANY changes to the codebase, consult this file to identify all related files that need updating together.

## When Making Changes to These Areas, Update These Files:

### 1. VERSION UPDATES (Currently: v3)
**Files to update:**
- `build_system/build.py` → `VERSION = "3"`
- `build_system/KaraokeStudioPro.spec` → Comment at top mentions v3
- `README.md` → Title and version references
- `build_system/BUILD_GUIDE.md` → Title includes v3
- `documentation/INSTALLATION.txt` → Title and file name references
- `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` → Title includes v3
- `documentation/ARCHITECTURE.md` → Title includes v3

### 2. EXE NAME CHANGES
**Current packaged executable:** `build_system/dist/KaraokeStudioPro/KaraokeStudioProV3.exe`
**Files to update:**
- `build_system/KaraokeStudioPro.spec` → `name='KaraokeStudioProV3'` in EXE section
- `build_system/BUILD_GUIDE.md` → build output path and team distribution notes
- `documentation/INSTALLATION.txt` → installation/startup instructions and packaged-path references

### 3. BUILD SPEC HIDDEN IMPORTS (Add new modules here when creating new Python files)
**File:** `build_system/KaraokeStudioPro.spec` → `hiddenimports=[]` list
**Update when:**
- Creating new service: `source_code.services.new_service`
- Creating new UI component: `source_code.ui.new_component`
- Creating new widget: `source_code.widgets.new_widget`
- Creating new dialog: `source_code.dialogs.new_dialog`
- Creating new worker: `source_code.workers.new_worker`

### 3b. BUNDLED TOOL BINARIES
**Files to update when adding/removing bundled executables:**
- `resources/` → must contain required executable
- `build_system/build.py` → prerequisite validation, interpreter resolution, and summary text
- `build_system/KaraokeStudioPro.spec` → `binaries=[]` bundle list
- `source_code/main.py` → default settings and legacy path migration
- `documentation/INSTALLATION.txt` → bundled component list/settings descriptions

**Build interpreter rule for distribution packaging:**
- The verified build runtime is the Python 3.13 environment that already has `PyInstaller` and the app's dependencies installed.
- `build_system/build.py` now supports `KARAOKE_BUILD_PYTHON` override and falls back to the `py -3.13` launcher when the shell is pointing at an unrelated interpreter.

**Required bundled tools:**
- `ffmpeg.exe` → encoding/transcoding/filter execution
- `ffprobe.exe` → media duration, stream type, and sample-rate probing
- `yt-dlp.exe` → URL downloads; pass the configured `ffmpeg_path` using `--ffmpeg-location` so packaged format merging can find bundled FFmpeg

**Demucs runtime package data:**
- `build_system/KaraokeStudioPro.spec` → collect `demucs/remote/files.txt` and `demucs/remote/htdemucs_ft.yaml`; Demucs needs both the model index and the `htdemucs_ft` bag definition to resolve cached checkpoints.
- `build_system/KaraokeStudioPro.spec` → explicitly include `numpy.core.multiarray` and `numpy._core.multiarray`; Demucs checkpoint pickles reference the NumPy legacy module path dynamically, so PyInstaller cannot reliably discover it.
- After building, verify both files exist under `dist/KaraokeStudioPro/_internal/demucs/remote/` alongside the bundled offline model cache.

### 3c. LOGGING SERVICE (Runtime Diagnostics & User Issue Reporting)
**Files to update:**
- `source_code/services/logging_service.py` → Main logging service (RotatingFileHandler, multiple log levels)
- `build_system/KaraokeStudioPro.spec` → Add to hiddenimports: `'source_code.services.logging_service'`
- `source_code/main.py` → Initialize LoggingService and route uncaught exceptions to `logs/` under the process current working directory
- `documentation/LOGGING.md` → User guide for finding logs and reporting issues
- `documentation/IMPLEMENTATION_LOG.md` → Record the change and validation notes
- `.gitignore` → Exclude the root `logs/` directory

**When to update:** When modifying logging behavior, adding new log levels, or changing log file locations.

**How it works:**
- Centralized `LoggingService` class handles all logging with automatic rotation
- Two log files: `app_debug.log` (all events) and `app_errors.log` (errors only)
- Automatic rotation: 5 MB max per file, keeps 5 backups (~50 MB total)
- Log levels: DEBUG, INFO, WARNING, ERROR, EXCEPTION
- Source-run logs are stored in the project-root `logs/` folder, parallel to `config/`.
- Packaged settings, logs, downloads, history, model cache, and generated files are rooted in the process current working directory; bundled binaries and read-only resources continue to resolve from PyInstaller's `_MEIPASS`.
- Easy for users to locate and send logs when reporting issues

**Log methods in app:**
- `log_debug(msg)` → Debug messages (development/troubleshooting)
- `log_info(msg)` → Info messages (user-relevant events)
- `log_warning(msg)` → Warning messages (unexpected but non-critical)
- `log_error(msg)` → Error messages
- `log_exception(context, exc)` → Exceptions with full traceback

**References:**
- User guide: [`documentation/LOGGING.md`](LOGGING.md)
- Logging service: [`source_code/services/logging_service.py`](../source_code/services/logging_service.py)
- Initialization: [`source_code/main.py`](../source_code/main.py) → `init_settings_manager()` method

### 3d. DOCUMENTATION SYNC AUDIT (5-File Rule)
**Files to update when touching architecture/project structure:**
- `documentation/FILE_DEPENDENCIES.md` → dependency checklist and coupling notes
- `documentation/ARCHITECTURE.md` → module responsibilities and cross-cutting design changes
- `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` → actual file tree and package layout
- `DEVELOPMENT.md` → contributor workflow, setup, and runtime expectations
- `documentation/IMPLEMENTATION_LOG.md` → changelog and validation record
- `documentation/FEATURE_SERVICE_MIGRATION_PLAN.md` → staged UI/controller/service extraction plan and migration status

**Why they are coupled:**
- The app architecture, file layout, and developer guidance must remain aligned so future changes do not drift away from the verified runtime structure.
- This is especially important after refactors such as controller extraction, shared utils, and logging additions.

**Validation:**
- [ ] Project tree matches the real folders under `source_code/`, `services/`, `ui/`, `utils/`, and `workers/`
- [ ] All new modules are listed in `build_system/KaraokeStudioPro.spec` hidden imports when required
- [ ] 5-file sync has been refreshed after feature or structure changes

### 3e. FEATURE UI-CONTROLLER-SERVICE MIGRATION
**Plan:** [`documentation/FEATURE_SERVICE_MIGRATION_PLAN.md`](FEATURE_SERVICE_MIGRATION_PLAN.md)

**When extracting or changing a feature workflow, update together as applicable:**
- Feature UI in `source_code/ui/` → Keep widget construction and presentation separate from workflow rules
- Feature controller in `source_code/controllers/` → Own that feature's UI wiring, state transitions, and service calls
- Feature service in `source_code/services/` → Own cohesive workflow behavior and feature-specific command construction
- Shared services/workers/utilities → Reuse player, media lifecycle, processing runner, FFprobe, paths, subprocess, and logging capabilities
- Feature tests → Cover service behavior, controller integration, UI wiring, failure paths, cancellation, and cleanup
- `tests/test_ui_regression.py` and `tests/conftest.py` → Preserve shell-level Qt interaction coverage and generated media fixtures; extend the feature-to-test matrix in the migration plan as ownership migrates
- `source_code/main.py` → Composition-root wiring only; do not reintroduce feature logic
- `build_system/KaraokeStudioPro.spec` → Add hidden imports for new modules when required
- Five synchronized docs → Update architecture/structure only after the code slice is implemented

**Rules:**
- Migrate one workflow at a time, preserving observable behavior.
- Pass explicit inputs and inject narrow dependencies; do not pass the whole application object to feature services.
- Keep shared infrastructure single-instance where appropriate; do not duplicate the player or generic processing runner.
- Finish focused tests and the full test suite before marking a migration phase complete.

**Validation:** Follow the phase gates, baseline feature-to-test matrix, and per-feature procedure in `FEATURE_SERVICE_MIGRATION_PLAN.md`. Each phase requires all-feature service/controller tests, automated Qt UI navigation/workflow tests, applicable generated-media integration tests, and app-availability verification. Playwright is for browser UI; this PySide6 desktop app uses `PySide6.QtTest.QTest` (pytest-qt is not currently a dependency).

### 3f. SEEK-BAR AUDIO ACTIVITY HIGHLIGHTS
**Files to update together:**
- `source_code/utils/audio_activity.py` → FFmpeg per-window RMS scan and source-level active-range parsing
- `source_code/controllers/media_controller.py` → Start/stop background scans on media load and update the slider when complete
- `source_code/ui/playback_bar.py` → Paint activity intervals and show the source dBFS threshold
- `source_code/main.py` → Stop an active scan during application shutdown
- `source_code/workers/process_thread.py` → Reuse the existing streaming subprocess worker
- `build_system/KaraokeStudioPro.spec` → Include the utility module in hidden imports
- `tests/test_audio_activity.py`, `tests/test_ui_components.py`, and `tests/test_media_controller.py` → Cover range parsing, display, and load lifecycle
- All five synchronized documentation files → Keep this feature and its behavior documented

**Behavior:** While media loads, FFmpeg scans the first audio stream using 100 ms RMS windows. A window is highlighted when source-file RMS meets or exceeds `-10 dBFS`. This is the decoded file's level, not the live playback meter's dBFS or approximate SPL reading. The scan runs asynchronously, and a failed scan is logged without interrupting playback.
The seek slider must define its own visible groove and handle colors rather than depending on native platform defaults, so the timeline stays visible with the app's dark background.

**Validation:**
- [ ] Unit-test silence parsing, range clipping, threshold command, and seek-bar label/range handling
- [ ] Syntax-check changed Python modules
- [ ] Run the focused media-controller, audio-activity, and UI component tests
- [ ] Verify the packaged spec includes `source_code.utils.audio_activity`

### 4. UI REFACTORING (Modularized Components)
**Current structure:** `source_code/ui/` folder with:
- main_layout.py, sidebar.py, playback_bar.py, media_loader_page.py, pitch_page.py, audio_studio_page.py, video_tools_page.py, convert_export_page.py, extra_page.py, range_row_section.py

**Files to update when modifying UI:**
- `build_system/KaraokeStudioPro.spec` → hiddenimports for new UI modules
- `source_code/main.py` → imports from ui package, setup_ui() method
- `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` → UI folder structure
- `documentation/ARCHITECTURE.md` → UI architecture section

**Page index map (CRITICAL — keep in sync with `main.py` constants):**
- 0: Media Loader | 1: Playback | 2: Audio Studio | 3: Video Studio | 4: Convert & Export

**Scroll Areas:**
- Pages 2 (Audio Studio), 3 (Video Studio), and 4 (Convert & Export) are wrapped in `QScrollArea` in `main_layout.py`
- This means `stack.widget(2/3/4)` is a `QScrollArea`, not the page widget directly
- The actual page widget is accessed via `scroll_area.widget()`
- `QScrollArea` and `Qt` must be imported in main_layout.py

**Video Frame Height Rules (handle_navigation_change in main.py):**
- idx 0/1 (Media Loader, Playback): min=420, max=unlimited
- idx 2 (Audio Studio): min=80, max=100 (audio-only) or max=220
- idx 3 (Video Studio): min=80, max=220 (Audio Extraction, Widen, and Rotate tabs use min=420, max=460, vertical scrollbar hidden)
- idx 4 (Convert & Export): min=80, max=220
- Video Studio tab indexes: Trimming=0, Playback Window=1, Audio Extraction=2, Widen Video=3, Rotate Video=4

**Navigation Signal (IMPORTANT):**
- Use `nav_list.itemClicked` NOT `nav_list.currentRowChanged`
- `currentRowChanged` fires on programmatic changes and causes spurious navigation
- After `nav_list.setCurrentRow(0)` in `__init__`, call `handle_navigation_change(0)` explicitly

### 5. AUDIO FEATURES (SPL, dBFS, Auto-Reduce, AudioService)
**Related files:**
- `source_code/services/audio_service.py` → AudioService implementation
- `source_code/workers/audio_analyzer.py` → Audio capture backend selection and stream configs
- `tests/test_audio_analyzer.py` → Analyzer device-discovery and startup behavior
- `source_code/widgets/audio_meter.py` → Measurement mode logic, SPL calculation, **HAS BOTH set_level() and update_level() methods (aliases)**
- `source_code/main.py` → Audio level handler, settings integration
- `source_code/dialogs/settings_dialog.py` → Audio settings fields
- `config/settings.json` → measurement_mode, auto_reduce_threshold fields
- `build_system/KaraokeStudioPro.spec` → audio_service hidden import
- `documentation/INSTALLATION.txt` → Audio calibration section, features
- `documentation/ARCHITECTURE.md` → Audio system section
- `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` → AudioService in services/

**CRITICAL SIGNAL CONNECTIONS:**
- When audio analyzer thread is recreated (pause/resume), `AudioService` reconnects
  `new_thread.level_updated` to the main handler (`on_audio_level_updated`) when provided,
  with meter direct-connect as fallback.
- AudioLevelMeter widget MUST have BOTH methods:
  - `set_level(db_value)` - Called directly from main.py's on_audio_level_updated()
  - `update_level(db_value)` - Fallback path used by AudioService if no main handler is provided
- Windows playback capture uses `soundcard` speaker loopback; `sounddevice` fallback
  configs are created only for enumerated devices with input channels.
- Never pass output-only WASAPI devices to `sounddevice.InputStream`; it is an input
  stream and does not become loopback capture by adding `WasapiSettings()`.
- Ignore missing/invalid default input indices (`None`/`-1`) and enumerate other valid
  inputs instead. If none are available, emit one analyzer error and continue app playback.
- Keep these conditions covered by `tests/test_audio_analyzer.py` when changing capture
  discovery or startup behavior.
- Auto-reduce threshold is user-adjustable in dB SPL; `90` is the default, not a hard minimum.
- Manual volume slider changes temporarily suspend auto-reduce for a short override window
  so the user can raise/lower volume without the reducer immediately fighting the change.
- Sidebar status text should be refreshed in `load_video()` on load start/success/failure
  to avoid stale auto-reduce messages persisting across file changes.
- Splash progress visibility depends on initializing/showing the splash before
  `file_loading_service.prepare_for_loading()` in `load_video()`.

### 6. SETTINGS/CONFIG CHANGES
**File:** `config/settings.json`
**When adding new settings:**
- Add field to settings.json default structure
- Add field to `source_code/dialogs/settings_dialog.py` schema
- Add field handling in settings_dialog.py `build_pages()` method
- Add field handling in settings_dialog.py `accept_changes()` method
- Update documentation if user-facing

### 7. NEW SERVICE/WORKER CREATION
**When creating:** `source_code/services/new_service.py` or `source_code/workers/new_worker.py`
**Update:**
- `build_system/KaraokeStudioPro.spec` → Add to hiddenimports
- `source_code/main.py` → Import and instantiate
- `source_code/[services|workers]/__init__.py` → Export if needed
- `documentation/ARCHITECTURE.md` → Document new component
- `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` → Add to folder listing

### 7b. CONTROLLER EXTRACTION / APP STATE BOUNDARY (Refactor Step ✅)
**Current boundary:** `source_code/controllers/`
**Related files:**
- `source_code/controllers/playback_controller.py` → playback lifecycle extraction
- `source_code/controllers/media_controller.py` → media load/history extraction
- `source_code/controllers/processing_controller.py` → FFmpeg command builders + async task orchestration
- `source_code/controllers/navigation_controller.py` → page-switching, tab-guard, and navigation-state orchestration
- `tests/test_playback_controller.py` → playback-window range and playback behavior regression coverage
- `tests/test_file_loading_service.py`, `tests/test_process_thread.py`, `tests/test_audio_separator_thread.py`, `tests/test_realtime_pitch_service.py` → lifecycle and shared subprocess-launcher tests
- `tests/test_processing_controller.py` → regression coverage for FFmpeg command construction, including audio-only speed export
- `source_code/models/app_state.py` → central runtime state container
- `source_code/main.py` → main shell compatibility wrappers + controller wiring
- `build_system/KaraokeStudioPro.spec` → hiddenimports for new controller/model modules
- `documentation/ARCHITECTURE.md` → architecture diagram + controller package section
- `documentation/FOLDER_ORGANIZATION_SUMMARY.txt` → folder structure summary
- `documentation/IMPLEMENTATION_LOG.md` → implementation entry for the extraction boundary

**Completion rule:**
- New controller modules must be added to the build spec hiddenimports list.
- `main.py` should remain the compatibility façade while controllers own the extracted feature families.
- Any new state should be stored in `AppState` rather than expanding window instance attributes ad hoc.
- Audio amplification must disable `alimiter` auto-level (`level=false`) so the requested volume gain is not normalized away; Playback export must avoid video stream maps for audio-only inputs.
- Playback-window ranges and media durations are compared in milliseconds; tests that fake a media duration must match the range values under test.

### 7c. SHARED UTILITIES (source_code/utils/ + ui/range_row_section.py) ✅ COMPLETE
**Purpose:** single home for logic that used to be duplicated across pages, controllers, services and workers.
**Related files:**
- `source_code/utils/subprocess_utils.py` → hidden-console `run_hidden()` / `popen_hidden()` wrappers
- `source_code/utils/ffprobe_utils.py` → duration, sample rate, stream codec types, video resolution probes
- `source_code/utils/media_paths.py` → `to_ffmpeg_path()`, `source_base_name()`, `build_output_path()`
- `source_code/utils/splash_utils.py` → loading/task/download splash creation + `close_splash()`
- `source_code/utils/range_rows.py` → range-row collection, clamping, merging, reset helpers
- `source_code/ui/range_row_section.py` → `STUDIO_TAB_STYLESHEET`, `create_range_row_section()`, `add_playback_window_controls()`
- `source_code/main.py`, `source_code/controllers/*`, `source_code/services/*`, `source_code/workers/*`,
  `source_code/ui/audio_studio_page.py`, `source_code/ui/video_tools_page.py` → call sites
- `build_system/KaraokeStudioPro.spec` → hiddenimports for every utils/ module and `ui.range_row_section`

**Completion rule (apply when touching these areas):**
- New subprocess launches must use `subprocess_utils`; do not re-add `STARTUPINFO`/`creationflags` blocks.
- New FFprobe queries must be added to `ffprobe_utils` rather than inlined.
- New export outputs must be named via `build_output_path()` and paths normalized with `to_ffmpeg_path()`.
- New splash usage must go through `splash_utils`.
- New Start/End range UI must reuse `create_range_row_section()` and read ranges via `range_rows`.
- Any new module added under `source_code/utils/` must be added to the build spec hiddenimports list.

### 7d. PROCESS OUTPUT ENCODING
**Related files:**
- `source_code/workers/process_thread.py` → FFmpeg/FFprobe/yt-dlp streaming output monitor
- `source_code/workers/audio_separator_thread.py` → Existing UTF-8 replacement decoding pattern
- `tests/test_process_thread.py` → Regression coverage for the decoding contract

**Rule:** Streaming subprocess output must use explicit `encoding="utf-8"` and `errors="replace"` so non-ASCII tool output cannot fall back to the Windows `charmap` codec.

### 7e. PLAYBACK PITCH/SPEED VIDEO EXPORT
**Related files:**
- `source_code/main.py` → routes Playback-page exports to the command builder
- `source_code/controllers/processing_controller.py` → builds audio-only and video export commands
- `tests/test_processing_controller.py` → verifies pitch-only, speed-only, combined, and non-MP4 fallback behavior

**Video stream behavior:**
- MP4 exports copy the video stream for pitch-only, speed-only, and combined changes.
- Speed changes use `-itsscale:v:0` to scale video packet timestamps while the audio filter applies speed and pitch independently.
- Non-MP4 sources retain the existing video re-encode path for output-container compatibility.

**Validation:** Run `python -m pytest tests\test_processing_controller.py` and verify the command cases above.

### 8. THREAD-SAFE FILE LOADING (File Loading Operations - FINAL FIX ✅)
**Current Service:** `source_code/services/file_loading_service.py`
**Related files:**
- `source_code/services/file_loading_service.py` → FileLoadingService implementation
- `source_code/services/audio_service.py` → Coordinates with audio analyzer state
- `source_code/services/player_service.py` → Player state checks and pause
- `source_code/main.py` → Initializes FileLoadingService, uses prepare_for_loading()/finish_loading()
- `build_system/KaraokeStudioPro.spec` → file_loading_service in hiddenimports

**Final Solution (After Debugging):**
The key fix: **Never call player.stop() when decoder is active** instead:
1. Call `player.pause()` to stop decoder threads
2. Wait 1.0s for pause to take effect
3. Call `audio_analyzer.stop()` to close sounddevice InputStream
4. Release media reference: `player._media = None` (DON'T call stop()!)
5. Wait 0.5s for cleanup
6. Load new file - VLC auto-cleans old media

**Why This Works:**
- VLC decoder threads stay active even after pause
- Calling `player.stop()` hangs waiting for threads to exit
- Solution: pause + release media reference + let VLC auto-cleanup when new media loads

**Entry Points (all use load_video() internally):**
1. Download page "Open File..." button
2. Widen page "Open Widen File..." button
3. History list double-click
4. Download & Queue button completion
5. Convert to 16:9 button completion

### 9. AUDIO PROCESSING FEATURES (Features 6, 7, 8, 15 + Dual-Backend Vocal Separation) ✅ COMPLETE
**Status:** Fully Implemented & Enhanced in v3

**Related files:**
- `source_code/ui/audio_studio_page.py` → Audio Studio trimming UI with row-based ranges
- `source_code/ui/convert_export_page.py` → Convert & Export (format conversion, normalization, vocal separator)
- `source_code/main.py` → trim_audio(), convert_audio_format(), build_format_conversion_cmd(), start_audio_separator(), handle_audio_separator_completion() methods, audio overlay, history loading
- `source_code/workers/audio_separator_thread.py` → Demucs + audio-separator CLI orchestration, optional video-audio extraction, and UTF-8-safe subprocess decoding for non-ASCII Windows paths
- `build_system/KaraokeStudioPro.spec` → hiddenimports for audio separator worker
- `documentation/ARCHITECTURE.md` → Audio Processing section
- `documentation/IMPLEMENTATION_LOG.md` → Features 6 & 7 + UX improvements entry

**Feature 6: Audio Trimming ✅ COMPLETE**
- Row-based start/end keep ranges in Audio Studio
- Supports one or multiple ranges; multiple segments are concatenated
- Supports all audio formats (MP3, WAV, AAC, M4A)
- FFmpeg path: single-range direct trim, multi-range concat workflow
- **UI Location:** Audio Studio page (Audio Trimming tab)
- **Controls:** Add range, Remove row, Clear, Output format selector
- **Related playback UX:** Audio Studio also includes a Playback Window tab with shared range-based playback behavior

**Feature 7: Format Conversion ✅ COMPLETE**
- Convert between audio/video formats: MP3, WAV, M4A, AAC, container, MP4, MKV, AVI, WebM
- Quality selector for lossy formats (High 320kbps, Medium 192kbps, Low 128kbps)
- Intelligent FFmpeg command builder handles all format combinations
- **UI Location:** Convert & Export page → Format Conversion tab
- **Controls:**
  - Source format dropdown (Auto-detect + specific formats)
  - Target format dropdown
  - Quality selector (for lossy formats)
  - Convert & Export button

**Quality Mappings (for MP3 and other lossy formats):**
- High (320kbps) → bitrate=320k
- Medium (192kbps) → bitrate=192k
- Low (128kbps) → bitrate=128k

**Format Conversion Examples:**
- MP3 → WAV: `ffmpeg -i input.mp3 -acodec pcm_s16le -ar 44100 output.wav`
- WAV → MP3: `ffmpeg -i input.wav -acodec libmp3lame -b:a 192k output.mp3`
- container → MP3: `ffmpeg -i input.media -vn -acodec libmp3lame -b:a 192k output.mp3`
- MP4 → M4A: `ffmpeg -i input.mp4 -vn -acodec aac -b:a 192k output.m4a`

**Amplify & Export (Export-Time + Live Preview ffmpeg Gain) ✅ COMPLETE**
- Uses the Convert & Export page, not the studio pages
- Signed mode selector:
  - `Amplification + ▲` exports with the entered positive amount directly
  - `Reduce amplification - ▼` exports with the reciprocal factor
- Anti-clipping protection: when boost factor is above `1.0x`, export applies a peak limiter after gain (`volume + alimiter`) to reduce clipping while keeping boost audible
- Live Preview applies the same selected factor through `RealtimePitchService` without exporting, with service gain defaulting to `1.0` so normal realtime pitch remains unchanged
- Real-time Pitch Mode blocks opening the Amplify & Export tab; active Live Preview blocks switching to Playback / Real-time Pitch until preview is stopped
- New-file load initializes Amplify & Export to neutral state: `Amplification +`, `1.00x`, Live Preview stopped, realtime gain reset, and VLC unmuted
- Works for both audio and video files; audio exports keep supported audio containers, video exports copy video and rewrite amplified AAC audio
- Amount spinner stays positive-only and uses 0.25 steps
- Exported result auto-loads after processing, then resets the control back to the neutral baseline (`1.00x`)
- After exported output auto-loads, the UI returns to the Amplify & Export tab instead of the first Convert & Export tab
- Output naming uses readable suffixes such as `amp_up_5_times` and `amp_down_5_times`

**Playback Pitch/Speed State (2026-07-18)**
- With Real-time Pitch Mode OFF, pitch spinner changes must not alter live VLC playback speed; VLC rate is kept at the Speed control value.
- Turning Real-time Pitch Mode OFF during active non-neutral shifted playback preserves the current shifted stream instead of immediately reverting audible pitch to original.
- Pressing Play with Real-time Pitch Mode OFF still returns to normal VLC playback.

**Vocal Separator (Demucs Default + UVR Fast Alternative) ✅ COMPLETE**
- Dedicated `Vocal Separator` tab is present in Convert & Export
- Default backend/model is `Demucs: htdemucs_ft`
- Faster alternative remains available via `audio-separator` UVR models
- Fast mode applies backend-specific tuning: lower overlap and fewer Demucs shifts for quicker CPU inference; the model-native chunk length is preserved for compatibility with `htdemucs_ft`
- Demucs Music Recovery now offers finer low-end presets (`0, 3, 5, 7, 10, 15, 20, 30%`) so users can recover accompaniment without jumping straight to 10%
- Recovery mode selector offers `Standard blend`, `Side-heavy recovery`, and `Center-aware recovery`; the latter two reduce center-heavy vocal bleed while restoring accompaniment
- Recovery blend is performed during numpy export to avoid extra large torch tensor copies that can destabilize long-track processing
- Video inputs are pre-extracted to WAV with ffmpeg before separation
- Requires the selected backend (`demucs` or `audio-separator`) to be installed in the active Python interpreter
- Demucs uses the Python API with `soundfile` loading so the backend does not depend on the broken `torchcodec` runtime path
- Demucs inference is launched in a subprocess runner so native torch/demucs failures do not terminate the main UI process
- Demucs tqdm output is parsed and emitted as Qt `progress` updates so splash progress stays active during subprocess separation
- Demucs progress status text now distinguishes download phase vs separation pass (n/m), announces expected total passes up-front, and grows the denominator if additional pass loops are detected
- Worker cleanup is deferred until `QThread.finished` so completion handling can load the output safely
- Offline packaged/team builds now run Demucs `htdemucs_ft` from bundled local cache (no internet required for that path)
- The PyInstaller spec must bundle Demucs `remote/files.txt` and `remote/htdemucs_ft.yaml`; the model resolver requires both files even when the checkpoints are cached offline
- The PyInstaller spec must include both NumPy multiarray shim modules because checkpoint unpickling imports `numpy.core.multiarray` dynamically
- UVR/audio-separator selections in packaged/team builds are treated as internet/manual-setup-required and show in-page status guidance (no modal popup)
- Build prerequisites now require offline Demucs cache assets in `resources/offline_models/demucs` (must include `htdemucs_ft` files)

**Join & Merge (Convert & Export) ✅ COMPLETE**
- New `Join & Merge` tab in Convert & Export with two file selectors and output format chooser
- Supported combinations: video+audio merge, audio+audio join, video+video join
- Behavior selector: `Auto`, `Append`, `Overlay`
- Auto defaults: same-type pairs append, mixed video+audio overlay
- audio+audio supports both append (concat) and overlay (amix)
- mixed video+audio also supports manual append mode (freeze-frame video extension + appended selected audio)
- video+audio overlay replacement now explicitly drops source audio mapping to avoid original track retention
- video+audio overlay replacement uses strict stream mapping (`0:v:0` + `1:a:0`) to mirror standard karaoke remux behavior
- video+audio Overlay adds `Overlay Audio Start Offset (sec)` (default `0.0`) to delay replacement audio cue while video remains at `00:00`
- Offset is applied only for mixed video+audio Overlay mode; other merge modes are unchanged
- merge mode uses extension-first media typing to prevent audio-with-artwork misclassification as video
- merge input UI now highlights selected A/B files on buttons and labels with full path tooltip for selection confidence
- exact final ffmpeg command is shown before merge execution and logged for command parity verification
- final merge command is auto-copied to clipboard (including on merge failure) for quick manual testing
- video+audio command builder now enforces explicit pair-direction mapping so selected audio input cannot be replaced by selected video input
- `main.py` resolves mode from `classify_media_type()` and builds ffmpeg commands accordingly
- Uses existing async task pipeline with task key `merge_task`

**UX Improvements ✅ COMPLETE**
- **Audio Visualization Overlay:** Green glowing widget shows "🎵 Audio File Loaded" for audio-only files
- **Navigation Fix:** After trim/convert/extract, page stays on Audio Tools (auto-navigates back)
- **TimePickerWidget:** Custom QWidget with separate H/M/S spinners for better UX
  - Methods: `get_total_seconds()`, `set_total_seconds(seconds)`, `get_display_text()`
  - Displays time clearly in HH:MM:SS format
- **History Detection:** Audio files loaded from history now show visualization automatically
- **Meter Clarity:** dB Output mode now shows true `dBFS` with approximate SPL context so loudness changes are easier to verify

**Auto-Reload:** After export, file automatically loads into player (via handle_task_completion)

### 10. AUDIO EXTRACTION UI STATE MANAGEMENT ✅ COMPLETE
**Status:** Fixed - Extraction UI now properly updates for all loading scenarios

**Related files:**
- `source_code/main.py` → 
  - `update_extraction_ui(is_video)` helper method (new)
  - `load_audio_tools_file()` updated to call helper
  - `load_history_item()` updated to call helper
  - `handle_navigation_change()` updated to call helper
  - `show_audio_visualization()` enhanced with retry logic
  - `finish_loading()` delay increased to 150ms

**What Changed:**
- **New helper method `update_extraction_ui(is_video)`** centralizes all extraction UI logic
  - Shows extraction controls (checkbox, button, format selector) when is_video=True
  - Shows "Load a video to extract audio" message when is_video=False
  - Called from three locations to ensure consistency

- **Updated `load_audio_tools_file()`**
  - Detects file type (video vs audio) from extension
  - Calls `update_extraction_ui(is_video)` to update controls
  - Updates audio_file_status label with detected type

- **Updated `load_history_item()`**
  - Detects file type using extension sets (audio_exts and video_exts)
  - If on Audio Tools page, updates audio_tools_file_path and calls `update_extraction_ui()`
  - Ensures extraction UI is correct for files loaded from history

- **Updated `handle_navigation_change()`**
  - When navigating to Audio Tools page, detects current file type
  - Updates audio_file_status label if showing "No file loaded"
  - Calls `update_extraction_ui()` to show appropriate controls
  - Ensures UI is consistent when navigating after file is already loaded elsewhere

- **Enhanced `show_audio_visualization()`**
  - Retries with 100ms delay if frame dimensions are 0
  - Prevents early return before frame layout completes
  - Better visibility with 250 alpha (instead of 240)

**File Type Detection Logic:**
```python
video_exts = {'.mp4', '.avi', '.mkv', '.mov', '.webm'}
audio_exts = {'.mp3', '.wav', '.aac', '.m4a', '.flac', '.ogg', '.opus', '.wma'}
is_video = os.path.splitext(file_path)[1].lower() in video_exts
```

**Three File Loading Scenarios Now Handled:**
1. User opens file via "Load File" button → calls `load_audio_tools_file()`
2. User double-clicks file in history → calls `load_history_item()`
3. User loads file on another page, then navigates to Audio Tools → `handle_navigation_change()` detects and updates

### 11. DOWNLOAD PIPELINE THREAD SAFETY (2026-07-17) ✅ COMPLETE
**Status:** Fixed - Media Loader now blocks repeated starts during active download/load

**Related files:**
- `source_code/main.py`
  - Stores Media Loader/Audio Studio download button refs
  - Adds `_set_download_ui_busy(is_busy)` helper to disable/re-enable URL download actions during active task
  - Applies busy lock in `download_video()` and `download_audio()`
  - Releases lock in `_on_download_finished()` and `_on_download_error()` (including cancel/error paths)
- `source_code/services/download_service.py`
  - Adds `is_downloading()` helper
  - Adds hard guard in `download_video()` to reject concurrent starts when prior thread is still running
  - Fixes yt-dlp parser regexes to escaped-bracket patterns (no FutureWarning)

**Why this matters:**
- Prevents `QThread: Destroyed while thread '' is still running` triggered by double-clicking download while a prior thread is active.
- Keeps UI and service-level safety in sync so accidental repeat clicks cannot orphan worker threads.

### 12. WIDEN VIDEO CROP/ZOOM COMMAND (2026-07-18) ✅ COMPLETE
**Files changed:** `source_code/main.py` only

**What changed:**
- `widen_active_video_canvas()` uses the crop/zoom FFmpeg command style verified by the user.
  - Filter: `crop=in_w:in_h*0.3:0:in_h*<top_offset>,scale=1920*1.1:1080*1.1:force_original_aspect_ratio=increase,crop=1920:1080`
- Widen tab exposes `Top crop offset` so users can set the vertical crop start per video (for example `0.10` or `0.20`).
- Widen tab preview uses a larger page-specific video frame cap (min=420, max=520); other Video Studio tabs stay compact.
- After `widen_task` completes and auto-loads the output, the app returns to Video Studio's Widen tab (tab index 3).
- Do not switch this path to plain padding or blurred background fill.

### 23. VIDEO STUDIO ROTATION (2026-12-13) ✅ COMPLETE
**Files to update together:**
- `source_code/ui/video_tools_page.py` → Add the Rotate Video tab and four immediate-action arrow buttons
- `source_code/controllers/processing_controller.py` → Build explicit 0°/90°/180°/270° FFmpeg filters
- `source_code/controllers/navigation_controller.py` → Update Video Studio labels and preview sizing
- `source_code/main.py` → Wire rotation export, reset state, and return to the Rotate tab
- `tests/test_processing_controller.py`, `tests/test_ui_components.py`, `tests/test_navigation_controller.py`, `tests/test_ui_regression.py` → Cover command filters and UI wiring
- All five synchronized documentation files → Document the feature and validation

**Behavior:**
- Rotation uses `-noautorotate` so the selected angle is applied explicitly to the encoded pixels.
- 0° uses `null`; 90° uses `transpose=1`; 180° uses `hflip,vflip`; 270° uses `transpose=2`.
- Clicking an angle button starts the export immediately. The original file is preserved. The app writes a new MP4, re-encodes H.264 video, preserves optional audio as AAC, and loads the result.
- Completion returns to Video Studio's Rotate tab at index 4.

**Validation:**
- [ ] Focused processing, navigation, component, and Qt UI regression tests pass
- [ ] Changed Python modules pass `py_compile`
- [ ] A real FFmpeg export changes the sample dimensions correctly and retains audio

### 15. VIDEO STUDIO FULLSCREEN ACCESS (2026-07-06) ✅ COMPLETE
**Files changed:** `source_code/main.py` only

**What changed:**
- Full video/fullscreen button remains visible across all Video Studio tabs (Trimming, Playback Window, Audio Extraction, Widen Video).
- Previously it was shown only on the Widen tab, which blocked quick full-frame inspection on other video workflows.

### 16. UI VISIBILITY TOGGLES (2026-07-06, updated 2026-07-19) ✅ COMPLETE
**Files changed:** `source_code/ui/pitch_page.py`, `source_code/ui/convert_export_page.py`

**What changed:**
- Pitch page live analyzer panel is hidden from the UI while retaining widget instances for runtime signal safety.
- Convert & Export Amplify tab is visible again for export-time amplification review/correction.

### 17. PLAYBACK TIMER RESET + SEEKBAR VISUAL SYNC (2026-07-09) ✅ COMPLETE
**Files changed:** `source_code/main.py`

**What changed:**
- New-file load now resets timer/range controls across all related pages:
  - Audio Studio: Audio Trimming + Playback Window
  - Video Studio: Video Trimming + Playback Window
- Default row values are reapplied using current media duration (`00:00` to full length).
- Seekbar progress in `update_ui()` now uses elapsed-time ratio (`get_time()/get_length()`) instead of raw VLC position ratio.
- End-of-track UI transition now keys off elapsed time near duration (`duration - 250ms`) to avoid early visual completion.
- `load_video()` now auto-detects audio-only files so Media Loader direct audio loads get the same audio-overlay behavior as extracted/converted audio loads.
- Playback handlers now auto-rebind media before play/seek when needed (`_ensure_media_loaded_for_playback`) so replay works after natural completion and after stop paths that clear VLC media binding.
- End-of-track label rendering now clamps final half-second to full duration to avoid 1-second display underflow.
- Inactive seek targets from slider release are deferred (`_pending_seek_ratio`) and applied after Play begins (`_apply_pending_seek_after_play`) so seek-then-play works after completion.
- Playback Window full-range rows are treated as no active window in `apply_playback_window()` to avoid auto-rewind to start on every Play.
- Playback Window Clear removes all extra range rows and recreates one initial row (`00:00` to current media duration).
- Playback media preflight now treats VLC `Ended` state as requiring rebind in `_ensure_media_loaded_for_playback()`, preventing post-completion dead-end controls where only Stop recovered behavior.

**If modifying this area, also review:**
- Playback update loop in `source_code/main.py::update_ui()`
- File-load completion path in `source_code/main.py::finish_loading()`
- Range-row reset helpers in `source_code/main.py` (`_reset_all_page_timers_on_load`, `_sync_all_page_timer_defaults_from_media`)

### 18. STOP FILE-LOCK RELEASE (2026-07-09) ✅ COMPLETE
**Files changed:** `source_code/services/player_service.py`

**What changed:**
- `PlayerService.stop()` now clears VLC media binding (`set_media(None)` + `_media = None`) after detaching output.
- This releases source file handles more reliably after pressing Stop.
- `PlayerService.clear_media()` now keeps player inactive state (`_stopped = True`).

**If modifying this area, also review:**
- `source_code/main.py::handle_stop()`
- `source_code/services/file_loading_service.py` cleanup behavior (avoid regressions in load-cycle stability)

### 19. FULL PAGE RESET ON NEW FILE LOAD (2026-07-09) ✅ COMPLETE
**Files changed:** `source_code/main.py`

**What changed:**
- `finish_loading()` now resets page-specific controls for all studio pages on each new load.
- Join & Merge now fully resets (input paths, selected styles/labels/tooltips, mode/output selectors, status text).
- Audio/Video/Convert tab indexes reset to default first tab.
- Convert/Normalize/Vocal/Amplify controls reset to baseline defaults.
- Conversion target options are refreshed for the newly loaded media type.

**If modifying this area, also review:**
- `source_code/main.py::_reset_all_page_controls_on_load()`
- `source_code/main.py::_reset_join_merge_controls()`
- `source_code/main.py::finish_loading()`

### 20. PITCH SHIFT TEMPO PRESERVATION (2026-07-09) ✅ COMPLETE
**Files changed:** `source_code/main.py`

**What changed:**
- `export_video()` now uses explicit decoupled audio tempo correction:
  - `asetrate=<input_sample_rate>*pf`
  - `atempo=1/pf` (pitch compensation)
  - `atempo=s` (user speed)
- Prevents pitch-down exports from unintentionally sounding slower.
- Added `get_audio_sample_rate_via_ffprobe()` helper to avoid sample-rate mismatch drift on non-44.1k inputs.

**If modifying this area, also review:**
- `source_code/main.py::export_video()`
- `source_code/ui/pitch_page.py` speed/pitch controls

### 21. REAL-TIME PITCH SHIFT PLAYBACK (2026-07-09) ✅ COMPLETE
**Files changed:** `source_code/services/realtime_pitch_service.py`, `source_code/main.py`, `build_system/KaraokeStudioPro.spec`, `documentation/requirements.txt`

**What changed:**
- Added real-time pitch pipeline service using FFmpeg audio filters and `sounddevice` output:
  - FFmpeg decode + pitch/tempo filter chain (`rubberband=pitch=<factor>:tempo=<speed>`)
  - low-latency playback (`sounddevice`)
- Compatibility update:
  - Removed `pysoundtouch` and `ffmpeg-python` from runtime requirements due package availability constraints.
- Added app-level APIs in `main.py`:
  - `load_file(path)`
  - `set_pitch(semitones)`
  - `play_shifted()`
- Pitch page integration:
  - `Real-time Pitch Mode` toggle gates shifted playback activation
  - Shifted playback path is used from Pitch page Play only when toggle is ON
  - toggle OFF cleanly returns to normal VLC audio playback path
- Live change behavior:
  - While playing and toggle is ON, pitch changes are applied with a short debounce and restart from current timeline position for near-1s response.
  - During live retune, VLC media is not rebound if already active, preventing seekbar reset to `00:00`.
  - Slider seek and +/-10s skip actions now trigger shifted-audio resync from current timeline position.
  - Pause/Play resume path now restarts shifted stream from current timeline position (not from start).
- Video sync behavior:
  - video remains rendered by VLC,
  - VLC audio is muted,
  - shifted audio plays from the real-time stream.
- Added load/stop/pause/close lifecycle cleanup to avoid parallel audio pipelines.

**If modifying this area, also review:**
- `source_code/main.py::play_shifted()`
- `source_code/main.py::_resync_realtime_audio_after_seek()`
- `source_code/main.py::jump_time()`
- `source_code/main.py::on_slider_released()`
- `source_code/main.py::on_realtime_pitch_toggled()`
- `source_code/main.py::handle_pause()`
- `source_code/main.py::handle_stop()`
- `source_code/ui/pitch_page.py`
- `source_code/services/realtime_pitch_service.py`
- `build_system/KaraokeStudioPro.spec` hiddenimports
- `documentation/requirements.txt` runtime dependencies

### 22. PLAYBACK PAGE REALTIME SYNC + PASSTHROUGH FIX (2026-07-17) ✅ COMPLETE
**Files changed:** `source_code/main.py`, `source_code/services/realtime_pitch_service.py`, `source_code/ui/pitch_page.py`

**What changed:**
- Realtime neutral passthrough behavior:
  - If realtime toggle is ON and pitch is `0.0`, shifted engine is bypassed and original VLC audio path is preserved.
  - Prevents checkbox ON from introducing unintended pitch/tempo drift at neutral settings.
- Realtime speed synchronization:
  - `speed_input` now routes through `set_playback_speed()` in `main.py`.
  - Speed updates are applied to both VLC and realtime engine state (`RealtimePitchService.set_speed()`).
  - Active realtime (non-neutral) speed changes trigger debounced stream restart from current timeline for consistent audible response.
- Realtime engine tempo chain update:
  - `realtime_pitch_service.py` now uses bundled FFmpeg's verified `rubberband` filter so pitch and tempo remain independent.
- Hidden live amplification follow-up:
  - Effective output now uses multiplicative gain factor (`_live_amplify_factor`) for consistent repeated adjustments.
  - Reset status text now reflects current neutral output value dynamically.
- Playback page wording:
  - Export button text on Pitch page updated to `Export and load with changes`.

**If modifying this area, also review:**
- `source_code/main.py::set_playback_speed()`
- `source_code/main.py::set_pitch()`
- `source_code/main.py::play_shifted()`
- `source_code/main.py::on_realtime_pitch_toggled()`
- `source_code/services/realtime_pitch_service.py::set_speed()`
- `source_code/services/realtime_pitch_service.py::_build_atempo_chain()`
- `source_code/ui/pitch_page.py`

### 13. VIDEO TOOLS - RANGE-ROW VIDEO TRIMMING (2026-06-29) ✅ COMPLETE
**Files changed:** `source_code/ui/video_tools_page.py`, `source_code/main.py`

**What changed:**
- Video Trimming tab now follows Playback Window interaction style:
  - Dynamic Start/End range rows with `Add Range` and per-row `Remove`
  - `Clear` resets to one default range (0 -> full duration)
- `trim_video()` now reads row-based ranges instead of old first/last/range checkboxes
- Single range export uses existing trim flow; multiple ranges use FFmpeg `filter_complex`
  concat pipeline to keep selected segments sequentially.

**When modifying this feature, update together:**
- `source_code/ui/video_tools_page.py` (row UI and row controls)
- `source_code/main.py`:
  - row collection/validation (`_collect_video_trim_ranges`)
  - clear/add helpers (`clear_video_trim_ranges`, `_on_video_trim_add_range`)
  - command builder (`build_video_multi_trim_cmd`)
- `documentation/ARCHITECTURE.md` and `DEVELOPMENT.md` (behavior docs)

**Behavior rules:**
- A range is valid only when `end > start`
- Ranges are clamped to video duration
- Overlapping/touching ranges are merged before export
- Empty/invalid range set blocks export with validation message
- Multiple valid ranges are sorted by start time and concatenated in output order
  - Speed flag: `-preset ultrafast` (without `-c:v`, `-threads 0`, or `-pix_fmt` to avoid VLC h264 warnings)
- `toggle_video_fullscreen()` → removes `video_frame` height cap on enter, restores on exit
- `handle_task_completion()` → widen_task post-completion now updates status label, path, and navigates to page 2

**Known issue (resolved):** `-threads 0` caused `[h264] get_buffer() failed` VLC decoder warnings
  because multi-threaded encoding produces complex frame dependencies that VLC's decoder trips over.
  Solution: omit `-threads 0`, keep only `-preset ultrafast`.

### 11. AUDIO LOUDNESS NORMALIZATION (Feature 8) ✅ COMPLETE
**Status:** Fully Implemented - Normalizes audio to consistent LUFS level

**Related files:**
- `source_code/ui/convert_export_page.py` → Normalization tab with controls
- `source_code/main.py` → `normalize_audio()` method with FFmpeg loudnorm filter
- `documentation/IMPLEMENTATION_LOG.md` → Feature 8 implementation entry

**Feature 8: Audio Loudness Normalization ✅ COMPLETE**
- Normalizes audio files to consistent loudness levels using FFmpeg `loudnorm` filter
- Three preset LUFS targets for different use cases
- Supports both audio and video sources (audio normalization workflow)
- **UI Location:** Convert & Export page → Normalization tab
- **Controls:**
  - ☑ Normalize Loudness (checkbox, checked by default)
  - Target LUFS dropdown with three presets:
    - -14 LUFS (Streaming) - Spotify, Apple Music, YouTube
    - -16 LUFS (Broadcast) - TV, Radio standard
    - -18 LUFS (Loud) - Maximum output
  - "Normalize & Export" button (green, 35px height)

**FFmpeg Implementation:**
- Uses `loudnorm` audio filter with configurable LUFS targets
- Filter parameters: `loudnorm=I={LUFS_VALUE}:LRA=11:tp=-1.5`
  - I (Integrated LUFS): Target loudness level (-14, -16, or -18)
  - LRA (Loudness Range): 11 LUFS (standard range)
  - tp (True Peak): -1.5 dB (prevents clipping)
- Output format: WAV with 44100 Hz sample rate (CD quality)
- Output file naming: `{original_name}_normalized.wav`

**LUFS Standards:**
- **-14 LUFS**: Streaming platforms (loudest)
  - Spotify, Apple Music, YouTube Music use loudness normalization around this level
  - Best for: Modern streaming delivery, consistent across platforms
- **-16 LUFS**: Broadcast standard (medium)
  - Industry standard for broadcast TV and radio
  - Best for: Professional audio that needs to match broadcast specifications
- **-18 LUFS**: Loud output (quietest target)
  - Less common, use when maximum perceived loudness is needed
  - Caution: May risk clipping or audio artifacts

**Workflow:**
1. User loads audio or video file (any format)
2. Selects target LUFS from dropdown (default: -14 LUFS)
3. Ensures "Normalize Loudness" checkbox is checked
4. Clicks "Normalize & Export" button
5. FFmpeg analyzes audio and applies normalization filter
6. Output saved as `{filename}_normalized.wav` in download directory
7. File automatically loads into player (via handle_task_completion)

**Technical Details:**
- Two-pass processing: FFmpeg handles analysis and application in single command
- Loudnorm filter automatically detects input loudness and applies correct gain
- Output always PCM WAV format for maximum compatibility
- Sample rate standardized to 44100 Hz (CD quality)
- Processing preserves original duration and audio quality

### 13. HELPER FUNCTIONS FOR FUTURE FEATURES (Features 5, 20, 12, 9) ✅ IMPLEMENTED
**Status:** Helper functions created, ready for integration with full UI

**Related files:**
- `source_code/services/audio_service.py` → Audio processing helpers (Features 5, 20, 12)
- `source_code/services/player_service.py` → Video processing helpers (Feature 9)
- `source_code/main.py` → Can call these helper methods when implementing full features

**Feature 5 - Volume Adjustment (Helper):**
- Method: `AudioService.get_volume_adjustment_command(ffmpeg_path, input_file, output_file, volume_db, apply_limiter)`
- Builds FFmpeg command for amplitude adjustment in dB
- Optional audio limiter to prevent clipping
- Usage: Adjust audio volume before export/streaming
- Export-time amplification is handled in Convert & Export; Audio Studio and Video Studio no longer expose live amplify tabs

**Feature 20 - Duration Analysis (Helper):**
- Method: `AudioService.get_file_duration(ffprobe_path, file_path)`
- Returns file duration in seconds as float
- Uses ffprobe for fast, accurate duration detection
- Returns 0.0 on error
- Usage: Essential for Features 12, 14, and other sync operations

**Feature 12 - Speed Synchronization (Helpers):**
- Methods:
  - `AudioService.calculate_speed_ratio(duration_a, duration_b)` - Calculates ratio needed to match two files
  - `AudioService.get_speed_adjustment_command(ffmpeg_path, input_file, output_file, speed_ratio)` - Builds FFmpeg command
- Adjusts both video and audio speed using setpts and atempo filters
- Usage: Match video/audio speed for perfect synchronization

**Feature 9 - Video Speed Adjustment (Helper):**
- Method: `PlayerService.get_video_speed_adjustment_command(ffmpeg_path, input_file, output_file, speed_factor)`
- Adjusts video speed independently from audio (audio stays at 1x)
- Useful for playback speed control without audio pitch shift
- Usage: Speed up/slow down video while keeping audio normal

### 14. CONTAINER FILE CONVERSION (Feature 19) ✅ COMPLETE
**Status:** Fully Implemented with UI and full FFmpeg support

**Related files:**
- `source_code/ui/convert_export_page.py` → container included in source format selection
- `source_code/main.py` → conversion routing and media-aware target filtering
- `build_system/KaraokeStudioPro.spec` → No new imports needed (uses existing ffmpeg)
- `documentation/IMPLEMENTATION_LOG.md` → Feature 19 entry

**Feature 19: container/legacy media File Conversion ✅ COMPLETE**
- container and messaging app-style sources are handled as regular conversion inputs
- Supports: WAV, MP3, M4A, MP4 and other standard conversion targets
- Stream-aware target filtering based on loaded media type
- Quality control for lossy formats (High 320kbps, Medium 192kbps, Low 128kbps)
- **UI Location:** Convert & Export page → Format Conversion tab

**Supported Input Formats:**
- `.media` - Generic container container (messaging app media, karaoke machines)
- `.opus` - Opus audio codec (messaging app voice messages)
- `.amr` - Narrow-band AMR (older audio format)
- `.aac` - AAC audio codec
- `.m4a` - MPEG-4 audio files

**Supported Output Formats:**
- `wav` - PCM WAV (lossless, CD quality 44100 Hz)
- `mp3` - MP3 (high quality, smaller file size)
- `m4a` - AAC in MP4 container (Apple standard)
- `mp4` - Full MP4 video/audio container

**UI Controls:**
- **Source Format Dropdown:**
  - Auto-detect (Recommended) - Analyzes file automatically
  - .media (Generic)
  - .opus (Audio Codec)
  - .amr (Narrow-band)
  - .aac (Audio Codec)
  - .m4a (Audio MPEG-4)

- **Target Format Dropdown:**
  - WAV (Lossless, CD Quality) - Default
  - MP3 (High Quality, Smaller)
  - MP4 (Video Container)
  - M4A (Audio MPEG-4)

- **Quality Selector (for MP3/M4A):**
  - High (320kbps) - Default
  - Medium (192kbps)
  - Low (128kbps)

- **Auto-detect Codec** checkbox (checked by default)
  - Optional: Analyzes file before conversion
  - Helps ffprobe detect correct codec format

**FFmpeg Commands Generated:**
```bash
# Container to WAV (lossless)
ffmpeg -y -i input.media -vn -acodec pcm_s16le -ar 44100 output.wav

# Container to MP3 (high quality)
ffmpeg -y -i input.media -vn -acodec libmp3lame -b:a 320k output.mp3

# Container to M4A (AAC)
ffmpeg -y -i input.media -vn -acodec aac -b:a 192k output.m4a

# Container to MP4 (with video if present)
ffmpeg -y -i input.media -c:v libx264 -preset fast -acodec aac -b:a 192k output.mp4
```

**Workflow:**
1. No file loaded: Click "Convert Media File" → File dialog opens
2. File loaded: Select source format (or use Auto-detect)
3. Select target format (WAV, MP3, M4A, or MP4)
4. For lossy formats, choose quality (High/Medium/Low)
5. Click "🚀 Convert Media File"
6. FFmpeg analyzes and converts file
7. Output auto-loads into player
8. Status shows: "✅ Conversion complete: {filename}"

**Common Use Cases:**
- Convert messaging app `.media` voice messages to MP3 playable format
- Convert karaoke machine `.media` files to standard audio
- Extract audio from `.opus` files for use in other apps
- Batch convert old audio formats to modern MP3/WAV

**File Output Naming:**
- Input: `recording.media`
- Output: `recording_converted.wav` (or .mp3/.m4a/.mp4)
- Location: Download directory (configurable in settings)

**Processing Speed:**
- WAV/MP3 conversion: ~1-2 seconds per minute of audio
- MP4 conversion: ~5-10 seconds per minute (may re-encode video)
- Depends on file size and target format

### 15. VIDEO TOOLS - VIDEO TRIMMING ✅ COMPLETE
**Status:** Fully Implemented with Video Tools page and trim functionality

**Related files:**
- `source_code/ui/video_tools_page.py` → New UI page for video tools
- `source_code/ui/sidebar.py` → Video Studio navigation button
- `source_code/ui/main_layout.py` → Added video_tools_page to stacked widget (Index 3)
- `source_code/main.py` → `trim_video()` and `build_video_trim_cmd()` methods
- `build_system/KaraokeStudioPro.spec` → Added source_code.ui.video_tools_page to hiddenimports
- `documentation/IMPLEMENTATION_LOG.md` → Video Tools entry

**Feature: Video Trimming ✅ COMPLETE**
- Row-based start/end keep-ranges with add/remove/clear
- Supports multiple output formats: MP4, MKV, WebM, AVI
- Format-specific codec optimization (H.264 for MP4, VP9 for WebM, etc.)
- **UI Location:** Video Studio page → Video Trimming tab
- **Controls:**
  - Start/end range rows
  - Add Range, Remove row, Clear
  - Output format selector (MP4, MKV, WebM, AVI)
  - "✂️ Trim Video" button (orange)

**Output Format Details:**
- **MP4**: H.264 video codec (fast preset), AAC audio (192kbps) - Best for web/streaming
- **MKV**: Copy video codec (fastest), AAC audio (192kbps) - Preserves original quality
- **WebM**: VP9 video codec (crf 30), Opus audio (192kbps) - Modern web format
- **AVI**: MPEG-4 video (q 5), MP3 audio (192kbps) - Legacy format compatibility

**FFmpeg Commands Generated:**
```bash
# Trim to MP4 (H.264 re-encode)
ffmpeg -y -ss 30 -to 120 -i input.mp4 -c:v libx264 -preset fast -c:a aac -b:a 192k output.mp4

# Trim to MKV (fast, preserves codec)
ffmpeg -y -ss 30 -to 120 -i input.mp4 -c:v copy -c:a aac -b:a 192k output.mkv

# Trim to WebM (VP9 encoding)
ffmpeg -y -ss 30 -to 120 -i input.mp4 -c:v libvpx-vp9 -crf 30 -b:v 0 -c:a libopus -b:a 192k output.webm

# Trim to AVI (MPEG-4)
ffmpeg -y -ss 30 -to 120 -i input.mp4 -c:v mpeg4 -q:v 5 -c:a libmp3lame -b:a 192k output.avi
```

**Workflow:**
1. Navigate to Video Tools (via sidebar "Video Tools" button)
2. Load a video file (any format supported by FFmpeg)
3. Select trim options:
   - Check "Trim First" and set hours/minutes/seconds to skip from beginning
   - Check "Trim Last" and set hours/minutes/seconds to remove from end
   - OR Check "Keep Range" and set exact start and end times
4. Select output format (MP4, MKV, WebM, AVI)
5. Click "✂️ Trim Video" button
6. FFmpeg trims and encodes video
7. Output saved as `{filename}_trimmed.{format}` in download directory
8. Status shows trimming progress
9. File automatically loads into player after completion

**Processing Speed:**
- MP4 output: ~1-2 seconds per 10 seconds of video (H.264 encoding)
- MKV output: ~0.5-1 second per 10 seconds (codec copy, fastest)
- WebM output: ~2-3 seconds per 10 seconds (VP9 encoding, slower)
- AVI output: ~1-2 seconds per 10 seconds (MPEG-4 encoding)

**Output File Naming:**
- Input: `video.mp4`
- Output: `video_trimmed.mp4` (or .mkv/.webm/.avi)
- Location: Download directory (configurable in settings)

**Key Features:**
- ✅ TimePickerWidget for precise H:M:S time selection
- ✅ Multiple trim options: trim first, trim last, keep range
- ✅ Auto-validates time ranges before processing
- ✅ Format-optimized FFmpeg commands
- ✅ Progress splash screen with cancel button
- ✅ Auto-loads trimmed video into player after completion
- ✅ Status feedback during trimming

### 16. PLAYBACK STOP / DETACH CONTROL ✅ COMPLETE
**Status:** Implemented as a stop action that freezes the current frame and detaches VLC output

**Related files:**
- `source_code/ui/playback_bar.py` → Stop button added next to Play/Pause
- `source_code/main.py` → `handle_stop()` updates status and stops audio monitoring
- `source_code/services/player_service.py` → stop/detach logic and re-attach-on-play handling
- `documentation/ARCHITECTURE.md` → Playback control architecture note
- `documentation/IMPLEMENTATION_LOG.md` → Stop/detach implementation entry

**Behavior:**
- Stop pauses playback, rewinds to the beginning, detaches the video widget from VLC, and leaves the player ready to restart from time zero
- The player is marked inactive so the UI loop stops treating it as a live playback session
- Pressing Play again re-attaches the saved video widget before playback resumes

**When modifying this feature, update together:**
- `source_code/ui/playback_bar.py`
- `source_code/main.py`
- `source_code/services/player_service.py`
- `documentation/ARCHITECTURE.md`
- `documentation/IMPLEMENTATION_LOG.md`

### 16. DEPRECATED/DELETED FILES
**Current deprecated / removed files:**
- karaoke_app.py (REMOVED - consolidated into `source_code/main.py`)
- v2-karaoke_app - Copy.py
- v2-VLC_version.py

**When removing files:**
- Delete actual file
- Remove from version control (git)
- Update documentation (mark as deprecated or remove mention)
- Check build_system/KaraokeStudioPro.spec doesn't reference it
- Check .gitignore if needed

### 17. GITIGNORE & LOCAL FILES
**Current:**
- config/history.json (local user data, not tracked)
- __pycache__/, *.pyc
- build_system/build/, build_system/dist/

**When adding local-only files:**
- Add to .gitignore
- Document in FOLDER_ORGANIZATION_SUMMARY.txt

### 18. DOCUMENTATION SYNC CHECKLIST
**When updating docs, ensure consistency across:**
- README.md (project overview, features)
- ARCHITECTURE.md (technical design, components)
- INSTALLATION.txt (user guide, features, settings)
- FOLDER_ORGANIZATION_SUMMARY.txt (structure, recent improvements)
- BUILD_GUIDE.md (build version, prerequisites)

---

## Quick Reference: Common Tasks

### Adding a new Python module to source_code/
1. Create file: `source_code/[package]/new_file.py`
2. Add import to `build_system/KaraokeStudioPro.spec` hiddenimports
3. Import in parent file (main.py or relevant module)
4. Update documentation if structural change

### Version bump (e.g., v3 → v4)
1. Update VERSION in build.py
2. Update spec file comment
3. Update all doc titles and references
4. Update exe name in spec and docs

### Adding new audio feature
1. Implement in audio_service.py or audio_meter.py
2. Add settings fields to settings.json and settings_dialog.py
3. Integrate in main.py
4. Document in INSTALLATION.txt (Audio Calibration section)
5. Document in ARCHITECTURE.md (Audio System section)
6. Update FOLDER_ORGANIZATION_SUMMARY.txt (recent improvements)

### UI refactoring
1. Create/modify files in source_code/ui/
2. Update hiddenimports in spec file
3. Update imports in main.py
4. Update FOLDER_ORGANIZATION_SUMMARY.txt with folder structure
5. Update ARCHITECTURE.md with UI section

### Windows VLC runtime loading (python-vlc bootstrap)
1. Update `source_code/services/player_service.py` (runtime path/bootstrap logic)
2. Verify runtime files exist: `resources/libvlc.dll`, `resources/libvlccore.dll`, `resources/plugins/`
3. Update `documentation/ARCHITECTURE.md` (PlayerService responsibilities)
4. Update `DEVELOPMENT.md` (dev run guidance)
5. Update `documentation/IMPLEMENTATION_LOG.md` (record behavior change)

---

## 📋 FEATURE IMPLEMENTATION STATUS

### ✅ FULLY IMPLEMENTED & ACTIVE
- **Feature 6**: Audio Trimming with H/M/S controls
- **Feature 7**: Format Conversion (MP3, WAV, M4A, AAC, MP4, MKV, AVI, WebM)
- **Feature 8**: Audio Loudness Normalization (LUFS presets)
- **Feature 15**: Audio Stream Extraction from videos
- **Feature 19**: container/legacy media handling in Convert & Export source detection (no standalone container tab)
- **Feature 21**: YouTube video downloads (already in app)
- **Feature 32**: Playback with start/end time controls
- **Feature 33**: Stop/unload video functionality

### ⚙️ HELPER FUNCTIONS ONLY (Not requiring full UI)
These are available as service methods for future feature use:
- **Feature 5**: Volume Adjustment (`AudioService.get_volume_adjustment_command()`)
- **Feature 9**: Video Speed Adjustment (`PlayerService.get_video_speed_adjustment_command()`)
- **Feature 12**: Speed Synchronization (`AudioService.calculate_speed_ratio()`, `get_speed_adjustment_command()`)
- **Feature 20**: Duration Analysis (`AudioService.get_file_duration()`)

### ❌ NOT REQUIRED - FUTURE CONSIDERATION ONLY
These features have been marked as not required for the current roadmap. They can be added in future versions if needed.

| Feature # | Name | Status | Reason |
|-----------|------|--------|--------|
| 1 | Pitch/Key Adjustment | Not Required | Use case unclear, complex audio filter chain |
| 2 | Tempo/Speed Adjustment (Audio Only) | Not Required | Speed sync (Feature 12) available for video+audio |
| 3 | Combined Pitch-Tempo | Not Required | Would require rubberband filter, not prioritized |
| 4 | Basic Audio Format Conversion | Not Required | Feature 7 already covers all format conversion |
| 10 | Sample Rate Management | Not Required | All features auto-standardize to 44100 Hz |
| 11 | Video Speed Adjustment (Independent) | Not Required | Feature 12 handles video-audio sync |
| 13 | Subtitle Burning/Embedding | Not Required | SRT integration not in scope |
| 14 | Video Codec Handling (Optimization) | Not Required | Current setup uses -c:v copy where appropriate |
| 16 | Karaoke Video Creation | Not Required | Combines video+audio, less priority |
| 17 | Duration Matching (Feature) | Not Required | Helper functions exist via Feature 20+12 |
| 18 | Multi-Audio Track Mixing | Not Required | Complex amix filter, not prioritized |
| 19 | Frame-by-Frame Sync (PTS) | Not Required | Video-audio sync via atempo/setpts sufficient |
| 24 | BPM Detection Prep | Not Required | Would require music analysis library |
| 26 | Vocal Separation | Not Required | Requires external tool, out of scope |
| 27 | File Merging/Concatenation | Not Required | Concat demuxer complex, low priority |
| 28 | Background Image Overlay | Not Required | Video editing features lower priority |
| 29 | Platform Codec Compatibility | Not Required | Can add presets if needed later |
| 30 | Batch Processing | Not Required | Single-file operations sufficient for MVP |
| 9 | Mono Conversion | Not Required | Stereo conversion not required |
| 25 | Advanced Loudness (LUFS) | ✅ IMPLEMENTED | This is Feature 8 |

### 🎯 IMPLEMENTATION COMPLETE

**Current Version:** v3  
**Total Features in Scope:** 8 fully implemented  
**Helper Functions:** 4 available for future UI wrapping  

**What This Means:**
- ✅ All required features are COMPLETE
- ✅ Helper functions are available if needed for future expansion
- ✅ No additional features are required for current roadmap
- ✅ If you add new features in the future, update this section
