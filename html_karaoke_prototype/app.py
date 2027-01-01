"""Standalone Flask host for the Karaoke Studio HTML prototype."""

import subprocess
import uuid
from pathlib import Path
import tkinter as tk
from tkinter import filedialog
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import URLError

from flask import Flask, jsonify, request, send_file, send_from_directory, render_template

app = Flask(__name__)
ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parent
DOWNLOADS = ROOT / "downloads"
DOWNLOADS.mkdir(exist_ok=True)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "app": "Karaoke Studio HTML Prototype"})


@app.route("/api/desktop/<path:api_path>", methods=["GET", "POST", "OPTIONS"])
def proxy_desktop_api(api_path):
    target = f"http://127.0.0.1:5001/api/desktop/{api_path}"
    method = request.method
    body = None
    headers = {}
    if method == "POST":
        body = request.get_data()
        content_type = request.headers.get("Content-Type")
        if content_type:
            headers["Content-Type"] = content_type
    try:
        upstream = Request(target, data=body, headers=headers, method=method)
        with urlopen(upstream, timeout=60) as response:
            payload = response.read()
            return payload, response.status, {"Content-Type": response.headers.get("Content-Type", "application/json")}
    except URLError as error:
        return jsonify({"error": "Desktop API is unavailable"}), 503


@app.post("/api/choose-local-media")
def choose_local_media():
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        selected = filedialog.askopenfilename(
            title="Choose media",
            filetypes=[
                ("Media files", "*.mp4 *.mkv *.webm *.avi *.mov *.mp3 *.wav *.m4a *.flac *.ogg"),
                ("All files", "*.*"),
            ],
        )
    finally:
        root.destroy()

    if not selected:
        return jsonify({"cancelled": True}), 200

    media_path = Path(selected)
    if not media_path.is_file():
        return jsonify({"error": "The selected file no longer exists"}), 404

    return jsonify({
        "path": str(media_path.resolve()),
        "url": f"/api/local-media?path={quote(str(media_path.resolve()))}",
    })


@app.get("/api/local-media")
def local_media():
    selected_path = request.args.get("path", "").strip()
    if not selected_path:
        return jsonify({"error": "A local media path is required"}), 400

    media_path = Path(selected_path)
    if not media_path.is_file():
        return jsonify({"error": "The selected file no longer exists"}), 404

    return send_file(media_path, conditional=True)


@app.post("/api/load-url")
def load_url():
    payload = request.get_json(silent=True) or {}
    source_url = str(payload.get("url", "")).strip()
    if not source_url.startswith(("http://", "https://")):
        return jsonify({"error": "Enter a valid http or https URL"}), 400

    yt_dlp = REPOSITORY_ROOT / "resources" / "yt-dlp.exe"
    ffmpeg = REPOSITORY_ROOT / "resources" / "ffmpeg.exe"
    if not yt_dlp.exists():
        return jsonify({"error": "yt-dlp is unavailable in this prototype"}), 503

    job_id = uuid.uuid4().hex
    job_dir = DOWNLOADS / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(job_dir / "media.%(ext)s")
    command = [
        str(yt_dlp),
        "--no-playlist",
        "--no-warnings",
        "--socket-timeout",
        "30",
        "--merge-output-format",
        "mp4",
        "-f",
        "bv*+ba/b",
        "-o",
        output_template,
    ]
    if ffmpeg.exists():
        command.extend(["--ffmpeg-location", str(ffmpeg)])
    command.append(source_url)

    try:
        result = subprocess.run(
            command,
            cwd=str(job_dir),
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return jsonify({"error": "The media download timed out"}), 504
    except OSError as error:
        return jsonify({"error": f"Could not start yt-dlp: {error}"}), 500

    media_files = [
        path
        for path in job_dir.iterdir()
        if path.is_file() and path.suffix.lower() in {".mp4", ".webm", ".mkv", ".m4a", ".mp3", ".wav"}
    ]
    if result.returncode != 0 or not media_files:
        detail = (result.stderr or result.stdout or "The URL could not be downloaded").strip()
        return jsonify({"error": detail[-500:]}), 422

    media_file = max(media_files, key=lambda path: path.stat().st_mtime)
    return jsonify({"url": f"/api/media/{job_id}/{media_file.name}", "title": media_file.name})


@app.get("/api/media/<job_id>/<path:filename>")
def downloaded_media(job_id, filename):
    job_dir = DOWNLOADS / job_id
    return send_from_directory(job_dir, filename)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
