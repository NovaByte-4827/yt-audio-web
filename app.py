import io
import os
import re
import tempfile
from urllib.parse import urlparse

from flask import Flask, jsonify, render_template, request, send_file
import yt_dlp

app = Flask(__name__)

ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}


def is_valid_youtube_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and parsed.netloc.lower() in ALLOWED_HOSTS
    except ValueError:
        return False


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/*?:"<>|]', "", name).strip()
    return cleaned or "audio"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def download():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    fmt = (data.get("format") or "mp3").lower()

    if not url or not is_valid_youtube_url(url):
        return jsonify({"error": "Please enter a valid YouTube URL."}), 400

    if fmt not in ("mp3", "wav"):
        return jsonify({"error": "Format must be 'mp3' or 'wav'."}), 400

    postprocessor = {
        "key": "FFmpegExtractAudio",
        "preferredcodec": fmt,
    }
    if fmt == "mp3":
        postprocessor["preferredquality"] = "320"

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            ydl_opts = {
                "format": "bestaudio/best",
                "noplaylist": True,
                "outtmpl": os.path.join(tmpdir, "%(id)s.%(ext)s"),
                "postprocessors": [postprocessor],
                "quiet": True,
                "no_warnings": True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = sanitize_filename(info.get("title", "audio"))
                video_id = info.get("id", "audio")

            output_path = os.path.join(tmpdir, f"{video_id}.{fmt}")
            if not os.path.exists(output_path):
                matches = [f for f in os.listdir(tmpdir) if f.endswith(f".{fmt}")]
                if not matches:
                    return jsonify({"error": "Audio conversion failed."}), 500
                output_path = os.path.join(tmpdir, matches[0])

            with open(output_path, "rb") as f:
                audio_bytes = io.BytesIO(f.read())

        audio_bytes.seek(0)
        mimetype = "audio/mpeg" if fmt == "mp3" else "audio/wav"
        return send_file(
            audio_bytes,
            mimetype=mimetype,
            as_attachment=True,
            download_name=f"{title}.{fmt}",
        )

    except yt_dlp.utils.DownloadError as e:
        return jsonify({"error": f"Download error: {e}"}), 400
    except Exception as e:
        return jsonify({"error": f"Server error: {e}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
