# Karaoke Studio HTML Prototype

A separate, Flask-hosted HTML UI prototype for Karaoke Studio Pro. This folder does not modify or import the existing desktop application.

## Run

```powershell
cd html_karaoke_prototype
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>.

The prototype includes Media Loader, Playback, Audio Studio, Video Studio, and Convert & Export views. UI controls are interactive demo states only and are ready for later backend integration.
