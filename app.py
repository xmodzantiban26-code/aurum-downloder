import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "ok", "service": "AURUM DL Backend"})

@app.route("/api/extract", methods=["POST"])
def extract_video():
    data = request.get_json(silent=True) or {}
    video_url = (data.get("url") or "").strip()
    if not video_url:
        return jsonify({"error": "Video URL zaroori hai."}), 400

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)

        formats = []
        for f in info.get("formats", []):
            url = f.get("url")
            if not url:
                continue
            formats.append({
                "format_id": f.get("format_id"),
                "ext": f.get("ext"),
                "height": f.get("height"),
                "fps": f.get("fps"),
                "has_video": f.get("vcodec") != "none",
                "has_audio": f.get("acodec") != "none",
                "filesize": f.get("filesize") or f.get("filesize_approx"),
                "url": url,
            })

        return jsonify({
            "title": info.get("title"),
            "uploader": info.get("uploader") or info.get("channel"),
            "duration": info.get("duration"),
            "thumbnail": info.get("thumbnail"),
            "platform": info.get("extractor_key"),
            "formats": formats,
        })
    except Exception as exc:
        return jsonify({"error": f"Extraction fail ho gayi: {str(exc)}"}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=False)
