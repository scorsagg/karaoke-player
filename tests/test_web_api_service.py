import os
from pathlib import Path

from source_code.main import is_web_ui_mode
from source_code.services.web_api_service import WebApiService


class FakeSlider:
    def __init__(self, value=80):
        self._value = value

    def value(self):
        return self._value

    def setValue(self, value):
        self._value = value


class FakePlayer:
    def __init__(self):
        self.playing = False
        self.muted = False
        self.volume = 80
        self.time = 5000
        self.length = 60000
        self.position = 0.083

    def is_playing(self):
        return self.playing

    def get_mute(self):
        return self.muted

    def set_mute(self, muted):
        self.muted = bool(muted)

    def get_volume(self):
        return self.volume

    def set_volume(self, volume):
        self.volume = volume

    def get_time(self):
        return self.time

    def get_length(self):
        return self.length

    def get_position(self):
        return self.position

    def set_position(self, position):
        self.position = max(0.0, min(1.0, position))


class FakeApp:
    def __init__(self):
        self.player = FakePlayer()
        self.video_path = ""
        self.settings = {"base_directory": os.getcwd()}
        self.vol_slider = FakeSlider()
        self.audio_level_meter = type("Meter", (), {"db_level": -18.5})()
        self.play_calls = 0
        self.pause_calls = 0
        self.stop_calls = 0

    def handle_play(self):
        self.player.playing = True
        self.play_calls += 1

    def handle_pause(self):
        self.player.playing = False
        self.pause_calls += 1

    def handle_stop(self):
        self.player.playing = False
        self.stop_calls += 1

    def set_volume(self, volume):
        self.vol_slider.setValue(volume)
        self.player.set_volume(volume)


def test_desktop_launch_is_the_default():
    assert is_web_ui_mode([]) is False
    assert is_web_ui_mode(["--desktop-ui"]) is False
    assert is_web_ui_mode(["--web-ui"]) is True
    assert is_web_ui_mode(["--web-only"]) is True


def test_desktop_status_does_not_show_web_startup_splash():
    app = FakeApp()
    app._web_ui_mode = False
    service = WebApiService(app)

    status = service.flask_app.test_client().get("/api/desktop/status").get_json()

    assert status["splash"]["visible"] is False


def test_web_only_status_starts_with_visible_startup_splash():
    app = FakeApp()
    app._web_ui_mode = True
    service = WebApiService(app)

    status = service.flask_app.test_client().get("/api/desktop/status").get_json()

    assert status["splash"]["visible"] is True
    assert status["splash"]["progress"] == 10


def test_status_endpoint_reports_player_state():
    service = WebApiService(FakeApp())
    client = service.flask_app.test_client()

    response = client.get("/api/desktop/status")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["time_ms"] == 5000
    assert payload["length_ms"] == 60000
    assert payload["volume"] == 80
    assert payload["db_level"] == -18.5


def test_play_pause_stop_and_seek_endpoints(tmp_path):
    app = FakeApp()
    loaded_media = tmp_path / "track.mp4"
    loaded_media.write_bytes(b"fake")
    app.video_path = str(loaded_media)
    service = WebApiService(app)
    client = service.flask_app.test_client()

    assert client.post("/api/desktop/playback/play", json={}).get_json()["playing"] is True
    assert client.post("/api/desktop/playback/seek", json={"ratio": 0.5}).get_json()["position"] == 0.5
    assert client.post("/api/desktop/playback/pause", json={}).get_json()["playing"] is False
    assert client.post("/api/desktop/playback/stop", json={}).get_json()["playing"] is False


def test_volume_and_mute_endpoints():
    app = FakeApp()
    service = WebApiService(app)
    client = service.flask_app.test_client()

    volume = client.post("/api/desktop/playback/volume", json={"volume": 42})
    mute = client.post("/api/desktop/playback/mute", json={"muted": True})

    assert volume.get_json()["volume"] == 42
    assert mute.get_json()["muted"] is True


def test_load_media_rejects_missing_path():
    service = WebApiService(FakeApp())
    client = service.flask_app.test_client()

    response = client.post(
        "/api/desktop/media/load",
        json={"path": r"C:\definitely\missing\track.mp4"},
    )

    assert response.status_code == 200
    assert "no longer exists" in response.get_json()["error"]


def test_seek_control_supports_fine_desktop_ratios():
    repository_root = Path(__file__).resolve().parents[1]
    template = (repository_root / "html_karaoke_prototype" / "templates" / "index.html").read_text(
        encoding="utf-8"
    )

    assert 'id="seek"' in template
    assert 'max="1"' in template
    assert 'step="0.001"' in template


def test_status_polling_is_not_nested_in_control_loop():
    repository_root = Path(__file__).resolve().parents[1]
    script = (
        repository_root / "html_karaoke_prototype" / "static" / "js" / "app.js"
    ).read_text(encoding="utf-8")

    startup_poll = script.rfind("refreshDesktopStatus();\nsetInterval(refreshDesktopStatus, 250);")
    playback_seek_update = script.find("if (!seekLocked) seek.value = status.position;")

    assert startup_poll > 0
    assert playback_seek_update > 0
    control_loop_end = script.find("const waveform =", startup_poll)
    assert control_loop_end == -1 or startup_poll < control_loop_end


def test_ten_second_jump_updates_seek_immediately():
    repository_root = Path(__file__).resolve().parents[1]
    script = (
        repository_root / "html_karaoke_prototype" / "static" / "js" / "app.js"
    ).read_text(encoding="utf-8")

    assert "seek.value = status.position;" in script
    assert "elapsed.textContent = formatTime(status.time_ms / 1000);" in script


def test_fullscreen_controls_hide_on_control_leave():
    repository_root = Path(__file__).resolve().parents[1]
    script = (
        repository_root / "html_karaoke_prototype" / "static" / "js" / "app.js"
    ).read_text(encoding="utf-8")

    assert "controls-hovered" in script
    assert "playerPanel.addEventListener('pointerleave'" in script
    assert "rect.bottom - 140" in script


def test_stop_keeps_loaded_duration_and_resets_position(tmp_path):
    app = FakeApp()
    loaded_media = tmp_path / "track.mp4"
    loaded_media.write_bytes(b"fake")
    app.video_path = str(loaded_media)
    app.player.length = 262656
    service = WebApiService(app)
    client = service.flask_app.test_client()

    app.player.playing = True
    stopped = client.post("/api/desktop/playback/stop", json={}).get_json()

    assert stopped["length_ms"] == 262656
    assert stopped["time_ms"] == 0
    assert stopped["position"] == 0.0


def test_seek_from_zero_reports_requested_target(tmp_path):
    app = FakeApp()
    loaded_media = tmp_path / "track.mp4"
    loaded_media.write_bytes(b"fake")
    app.video_path = str(loaded_media)
    app.player.length = 262656
    app.player.position = 0.0
    service = WebApiService(app)
    service._loaded_length_ms = 262656
    client = service.flask_app.test_client()

    sought = client.post("/api/desktop/playback/seek", json={"ratio": 0.25}).get_json()

    assert sought["position"] == 0.25
    assert sought["length_ms"] == 262656


def test_loaded_media_status_includes_stable_preview_url(tmp_path):
    app = FakeApp()
    loaded_media = tmp_path / "track.mp4"
    loaded_media.write_bytes(b"fake")
    app.video_path = str(loaded_media)
    service = WebApiService(app)
    client = service.flask_app.test_client()

    first = client.get("/api/desktop/status").get_json()
    second = client.get("/api/desktop/status").get_json()

    assert first["url"].startswith("http://127.0.0.1:")
    assert first["url"] == second["url"]


def test_play_endpoint_rejects_missing_media():
    service = WebApiService(FakeApp())
    client = service.flask_app.test_client()

    response = client.post("/api/desktop/playback/play", json={})

    assert response.status_code == 400
    assert response.get_json()["error"] == "No media loaded"


def test_native_chooser_separates_dialog_and_qt_loading():
    repository_root = Path(__file__).resolve().parents[1]
    source = (
        repository_root / "source_code" / "services" / "web_api_service.py"
    ).read_text(encoding="utf-8")

    assert "def _choose_media_windows" in source
    assert 'selected_path = selection["path"]' in source
    assert "self._run_on_ui(lambda: self._load_media(selected_path))" in source
