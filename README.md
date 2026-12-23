# YouTube to WAV / MP3 (320 kbps)

A simple Flask + `yt-dlp` + FFmpeg web app to convert YouTube links to MP3 (320 kbps) or WAV.

> Only use with audio you own, have permission to download, or that is Creative Commons / public domain.

## Run in GitHub Codespaces
1. Open this repository in a Codespace.
2. Run:
   ```bash
   sudo apt update && sudo apt install -y ffmpeg
   pip install -r requirements.txt
   python app.py
   ```
3. Open the forwarded port **5000** link shown in the Ports tab.

## Run Locally
Requires Python 3.9+ and FFmpeg installed on your system.
```bash
pip install -r requirements.txt
python app.py
```
Then visit `http://127.0.0.1:5000`.
