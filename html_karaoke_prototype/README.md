# Karaoke Studio HTML Prototype

A separate, Flask-hosted HTML UI prototype for Karaoke Studio Pro. This folder does not modify or import the existing desktop application.

## Run

```powershell
cd html_karaoke_prototype
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>.

The prototype includes Media Loader, Playback, Audio Studio, Video Studio, and Convert & Export views.
The HTML frontend can run standalone for layout work. When launched with the desktop application,
it calls the localhost desktop API on port 5001 for media selection/loading, playback, seek,
volume/mute, status, and live audio meter values.
