import os
import threading
import uuid
import traceback
from concurrent.futures import Future
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QObject, Signal, Slot
from PySide6.QtWidgets import QFileDialog
from werkzeug.serving import make_server

from flask import Flask, jsonify, request, send_file


class _ApiBridge(QObject):
    request_sync = Signal(object)

    def __init__(self):
        super().__init__()
        self.request_sync.connect(self._dispatch)

    @Slot(object)
    def _dispatch(self, payload):
        callback, future = payload
        try:
            future.set_result(callback())
        except BaseException as exc:
            future.set_exception(exc)


class WebApiService:
    """Localhost HTTP bridge between the HTML frontend and the desktop app."""

    def __init__(self, app, host="127.0.0.1", port=5001):
        self.app = app
        self.host = host
        self.port = port
        self.bridge = _ApiBridge()
        self._server = None
        self._thread = None
        self._authorized_media = {}
        self._authorized_media_by_path = {}
        self._loaded_length_ms = 0
        self._web_splash = {
            "visible": bool(getattr(app, "_web_ui_mode", False)),
            "progress": 10,
            "message": "Starting Karaoke Studio...",
            "cancellable": False,
        }
        self._create_app()

    def set_app(self, app):
        self.app = app

    def update_splash(self, progress=None, message=None, visible=None, cancellable=None):
        if progress is not None:
            self._web_splash["progress"] = max(0, min(100, int(progress)))
        if message is not None:
            self._web_splash["message"] = str(message)
        if visible is not None:
            self._web_splash["visible"] = bool(visible)
        if cancellable is not None:
            self._web_splash["cancellable"] = bool(cancellable)
        return dict(self._web_splash)

    def _create_app(self):
        repository_root = Path(__file__).resolve().parents[2]
        html_root = repository_root / "html_karaoke_prototype"
        flask_app = Flask(
            "karaoke_desktop_api",
            template_folder=str(html_root / "templates"),
            static_folder=str(html_root / "static"),
            static_url_path="/static",
        )
        self.flask_app = flask_app

        @flask_app.after_request
        def add_cors_headers(response):
            response.headers.setdefault("Access-Control-Allow-Origin", "*")
            response.headers.setdefault("Access-Control-Allow-Headers", "Content-Type")
            response.headers.setdefault("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
            return response

        @flask_app.get("/")
        def index():
            from flask import render_template
            return render_template("index.html")

        @flask_app.get("/api/desktop/status")
        def desktop_status():
            return jsonify(self._run_on_ui(self._get_status))

        @flask_app.post("/api/desktop/splash/cancel")
        def cancel_splash():
            self.update_splash(visible=False)
            if self.app is not None:
                download_service = getattr(self.app, "download_service", None)
                if download_service is not None and hasattr(download_service, "stop_download"):
                    download_service.stop_download()
                task_key = getattr(self.app, "_web_splash_task_key", "")
                if task_key and hasattr(self.app, "kill_allocated_task"):
                    self.app.kill_allocated_task(task_key)
            return jsonify(dict(self._web_splash))

        @flask_app.post("/api/desktop/media/choose")
        def choose_media():
            try:
                selection = self._choose_media()
                if selection.get("cancelled") or selection.get("error"):
                    return jsonify(selection)
                if not selection.get("path"):
                    return jsonify({"cancelled": True})
                selected_path = selection["path"]
                result = self._run_on_ui(lambda: self._load_media(selected_path))
                return jsonify(result)
            except Exception as error:
                return jsonify({"error": str(error) or error.__class__.__name__}), 500

        @flask_app.post("/api/desktop/media/load")
        def load_media():
            payload = request.get_json(silent=True) or {}
            path = str(payload.get("path", "")).strip()
            print(f"[WebAPI] load_media entered path={path}")
            if not path:
                return jsonify({"error": "A media path is required"}), 400
            try:
                result = self._run_on_ui(lambda: self._load_media(path))
                print(f"[WebAPI] load_media result={result}")
                return jsonify(result)
            except Exception as error:
                return jsonify({
                    "error": str(error) or error.__class__.__name__,
                    "detail": traceback.format_exc()[-2000:],
                }), 500

        @flask_app.post("/api/desktop/media/url")
        def load_media_url():
            payload = request.get_json(silent=True) or {}
            url = str(payload.get("url", "")).strip()
            if not url.lower().startswith(("http://", "https://")):
                return jsonify({"error": "Enter a valid http or https URL"}), 400
            return jsonify(self._run_on_ui(lambda: self._load_media_url(url)))

        @flask_app.post("/api/desktop/playback/play")
        def playback_play():
            result = self._run_on_ui(self._play)
            if result.get("error"):
                return jsonify(result), 400
            return jsonify(result)

        @flask_app.post("/api/desktop/playback/pause")
        def playback_pause():
            return jsonify(self._run_on_ui(self._pause))

        @flask_app.post("/api/desktop/playback/stop")
        def playback_stop():
            return jsonify(self._run_on_ui(self._stop))

        @flask_app.post("/api/desktop/playback/seek")
        def playback_seek():
            payload = request.get_json(silent=True) or {}
            if "ms" in payload:
                value = float(payload["ms"])
                ratio = value
                mode = "ms"
            else:
                ratio = float(payload.get("ratio", 0))
                mode = "ratio"
            return jsonify(self._run_on_ui(lambda: self._seek(ratio, mode)))

        @flask_app.post("/api/desktop/playback/jump")
        def playback_jump():
            payload = request.get_json(silent=True) or {}
            ms = int(payload.get("ms", 0))
            return jsonify(self._run_on_ui(lambda: self._jump(ms)))

        @flask_app.post("/api/desktop/playback/volume")
        def playback_volume():
            payload = request.get_json(silent=True) or {}
            volume = max(0, min(100, int(payload.get("volume", 0))))
            return jsonify(self._run_on_ui(lambda: self._set_volume(volume)))

        @flask_app.post("/api/desktop/playback/mute")
        def playback_mute():
            payload = request.get_json(silent=True) or {}
            muted = payload.get("muted")
            return jsonify(self._run_on_ui(lambda: self._set_mute(muted)))

        @flask_app.get("/api/desktop/media/<token>")
        def serve_authorized_media(token):
            path = self._authorized_media.get(token)
            if not path or not os.path.isfile(path):
                return jsonify({"error": "Media is unavailable"}), 404
            return send_file(path, conditional=True)

    def _run_on_ui(self, callback, timeout=60):
        future = Future()
        if QCoreApplication.instance() is None:
            try:
                future.set_result(callback())
            except BaseException as exc:
                future.set_exception(exc)
            return future.result(timeout=timeout)
        self.bridge.request_sync.emit((callback, future))
        return future.result(timeout=timeout)

    def _authorize_media(self, path):
        absolute_path = os.path.abspath(path)
        token = self._authorized_media_by_path.get(absolute_path)
        if token is None:
            token = uuid.uuid4().hex
            self._authorized_media_by_path[absolute_path] = token
            self._authorized_media[token] = absolute_path
        return f"http://127.0.0.1:{self.port}/api/desktop/media/{token}"

    def _choose_media(self):
        if os.name == "nt":
            return self._choose_media_windows()
        path, _ = QFileDialog.getOpenFileName(
            self.app,
            "Choose a track",
            self.app.settings["base_directory"],
            "Media Feeds (*.mp4 *.avi *.mkv *.mov *.mp3 *.wav *.aac *.m4a *.webm);;All System Inputs (*.*)",
        )
        if not path:
            return {"cancelled": True}
        return {"path": os.path.normpath(path)}

    def _choose_media_windows(self):
        try:
            import tkinter as tk
            from tkinter import filedialog

            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            try:
                path = filedialog.askopenfilename(
                    parent=root,
                    title="Choose a track",
                    initialdir=self.app.settings["base_directory"],
                    filetypes=[
                        ("Media files", "*.mp4 *.avi *.mkv *.mov *.mp3 *.wav *.aac *.m4a *.webm"),
                        ("All files", "*.*"),
                    ],
                )
            finally:
                root.destroy()
            if not path:
                return {"cancelled": True}
            return {"path": os.path.normpath(path)}
        except Exception as error:
            return {"error": str(error) or error.__class__.__name__}

    def _load_media(self, path):
        path = os.path.normpath(path)
        if not os.path.isfile(path):
            return {"error": "The selected file no longer exists"}
        try:
            self.app.load_video(path)
            length_ms = int(self.app.player.get_length()) if getattr(self.app, "player", None) else 0
            self._loaded_length_ms = max(0, length_ms)
            length_ms = int(self.app.player.get_length()) if getattr(self.app, "player", None) else 0
            self._loaded_length_ms = max(0, length_ms)
            return {
                "path": path,
                "url": self._authorize_media(path),
                **self._get_status(),
            }
        except Exception as error:
            return {
                "error": str(error) or error.__class__.__name__,
                "detail": traceback.format_exc()[-2000:],
            }

    def _load_media_url(self, url):
        if hasattr(self.app, "url_input"):
            self.app.url_input.setText(url)
        if hasattr(self.app, "download_video"):
            self.app.download_video()
            return {"accepted": True, "url": url, **self._get_status()}
        return {"error": "Desktop download service is unavailable"}

    def _play(self):
        path = getattr(self.app, "video_path", "") or ""
        if not path or not os.path.isfile(path):
            return {"error": "No media loaded", **self._get_status()}
        if hasattr(self.app, "handle_play"):
            self.app.handle_play()
        return self._get_status()

    def _pause(self):
        if hasattr(self.app, "handle_pause"):
            self.app.handle_pause()
        return self._get_status()

    def _stop(self):
        if hasattr(self.app, "handle_stop"):
            self.app.handle_stop()
        status = self._get_status()
        status["length_ms"] = max(status["length_ms"], self._loaded_length_ms)
        status["time_ms"] = 0
        status["position"] = 0.0
        return status

    def _seek(self, value, mode):
        if mode == "ms":
            duration = int(self.app.player.get_length())
            ratio = value / duration if duration > 0 else 0
        else:
            ratio = max(0.0, min(1.0, value))
        duration = int(self.app.player.get_length()) or self._loaded_length_ms
        if hasattr(self.app, "seek_slider") and hasattr(self.app, "on_slider_released"):
            self.app.seek_slider.setValue(round(ratio * 1000))
            self.app.on_slider_released()
            status = self._get_status()
        else:
            if duration > 0:
                self.app.player.set_position(ratio)
                try:
                    self.app.player.set_time(int(duration * ratio))
                except Exception:
                    pass
            status = self._get_status()
        status["length_ms"] = max(status["length_ms"], duration)
        if ratio == 0.0:
            status["position"] = 0.0
        else:
            status["position"] = ratio
        status["time_ms"] = int(duration * ratio) if duration > 0 else 0
        return status

    def _jump(self, ms):
        if hasattr(self.app, "playback_controller"):
            self.app.playback_controller.jump_time(self.app, ms)
        return self._get_status()

    def _set_volume(self, volume):
        if hasattr(self.app, "set_volume"):
            self.app.set_volume(volume)
        else:
            self.app.player.set_volume(volume)
        return self._get_status()

    def _set_mute(self, muted):
        if muted is None:
            muted = not bool(self.app.player.get_mute())
        self.app.player.set_mute(bool(muted))
        return self._get_status()

    def _get_status(self):
        player = getattr(self.app, "player", None)
        path = getattr(self.app, "video_path", "") or ""
        time_ms = int(player.get_time()) if player else 0
        length_ms = int(player.get_length()) if player else 0
        if length_ms <= 0:
            length_ms = self._loaded_length_ms
        position = float(player.get_position()) if player else 0.0
        volume = int(self.app.vol_slider.value()) if hasattr(self.app, "vol_slider") else int(player.get_volume()) if player else 0
        muted = bool(player.get_mute()) if player else False

        db_level = -80.0
        meter = getattr(self.app, "audio_level_meter", None)
        if meter is not None:
            db_level = float(getattr(meter, "db_level", db_level))

        return {
            "path": os.path.abspath(path) if path else "",
            "name": os.path.basename(path) if path else "",
            "url": self._authorize_media(path) if path and os.path.isfile(path) else "",
            "playing": bool(player.is_playing()) if player else False,
            "muted": muted,
            "volume": volume,
            "time_ms": max(0, time_ms),
            "length_ms": max(0, length_ms),
            "position": max(0.0, min(1.0, position)),
            "db_level": db_level,
            "splash": dict(self._web_splash),
        }

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._server = make_server(self.host, self.port, self.flask_app, threaded=True)
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            name="KaraokeDesktopWebApi",
            daemon=True,
        )
        self._thread.start()

    def stop(self):
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
