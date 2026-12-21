import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix

BASE_DIR = Path(__file__).resolve().parents[1]
CONVERTER = BASE_DIR / "ascii_gif_studio.py"
ALLOWED_EXTENSIONS = {".gif", ".mp4", ".mov", ".webm", ".mkv", ".avi"}
MAX_DURATION_SECONDS = 10
MAX_UPLOAD_BYTES = 30 * 1024 * 1024
GRADIENTS = {"fire", "cyberpunk", "sunset", "ocean", "vapor", "matrix", "coffee", "gruvbox"}

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
limiter = Limiter(get_remote_address, app=app, default_limits=[])


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="Файл завеликий. Максимальний розмір — 30 МБ."), 413


def probe_media(path: Path):
    command = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height:format=duration",
        "-of", "json", str(path)
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=15)
    if result.returncode:
        raise ValueError("Не вдалося прочитати відео. Перевір формат файлу.")
    data = json.loads(result.stdout or "{}")
    streams = data.get("streams") or []
    if not streams:
        raise ValueError("У файлі не знайдено відео або анімацію.")
    duration = float((data.get("format") or {}).get("duration") or 0)
    width = int(streams[0].get("width") or 0)
    height = int(streams[0].get("height") or 0)
    if duration <= 0:
        raise ValueError("Не вдалося визначити тривалість файлу.")
    if duration > MAX_DURATION_SECONDS:
        raise ValueError(f"Поки що підтримуються ролики до {MAX_DURATION_SECONDS} секунд. Твій файл: {duration:.1f} с.")
    if width > 1280 or height > 1280:
        raise ValueError("Завелика роздільна здатність. Максимум — 1280×1280.")
    return duration, width, height


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/convert")
@limiter.limit("5 per hour")
def convert():
    uploaded = request.files.get("media")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Спочатку вибери відео або GIF."), 400

    suffix = Path(secure_filename(uploaded.filename)).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return jsonify(error="Формат не підтримується. Використай GIF, MP4, MOV, WEBM, MKV або AVI."), 400

    try:
        cols = int(request.form.get("cols", "64"))
        if not 32 <= cols <= 100:
            raise ValueError("Ширина ASCII має бути від 32 до 100 символів.")
        gradient = request.form.get("gradient", "fire")
        if gradient not in GRADIENTS:
            raise ValueError("Невідома палітра.")
        direction = request.form.get("direction", "diagonal")
        if direction not in {"horizontal", "vertical", "diagonal", "radial"}:
            raise ValueError("Невідомий напрямок градієнта.")
        strength = float(request.form.get("strength", "0.9"))
        if not 0 <= strength <= 1:
            raise ValueError("Інтенсивність має бути від 0 до 1.")
    except (TypeError, ValueError) as exc:
        return jsonify(error=str(exc)), 400

    with tempfile.TemporaryDirectory(prefix="ascii_motion_") as temp_dir:
        work = Path(temp_dir)
        source = work / ("source" + suffix)
        output = work / "ascii_result.gif"
        uploaded.save(source)

        try:
            duration, width, height = probe_media(source)
            normalized = work / "normalized.mp4"
            normalize_command = [
                "ffmpeg", "-y", "-i", str(source), "-t", str(MAX_DURATION_SECONDS),
                "-vf", "fps=12,scale=w='min(960,iw)':h='min(960,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
                "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
                str(normalized)
            ]
            subprocess.run(normalize_command, capture_output=True, text=True, timeout=35, check=True)
            command = [
                sys.executable, str(CONVERTER), "convert", str(normalized),
                "-o", str(output), "--cols", str(cols),
                "--gradient", gradient, "--direction", direction,
                "--strength", str(strength), "--mode", "truecolor"
            ]
            if request.form.get("animate") == "on":
                command.append("--animate")
            subprocess.run(command, capture_output=True, text=True, timeout=100, check=True)
            if not output.exists() or output.stat().st_size == 0:
                raise RuntimeError("Конвертер не створив GIF.")
            response = send_file(
                output, mimetype="image/gif", as_attachment=True,
                download_name="ascii-motion.gif", max_age=0
            )
            response.headers["X-Source-Duration"] = str(round(duration, 2))
            response.headers["X-Source-Size"] = f"{width}x{height}"
            return response
        except subprocess.TimeoutExpired:
            return jsonify(error="Обробка зайняла забагато часу. Спробуй коротший ролик або меншу ширину ASCII."), 504
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or exc.stdout or "").strip()
            app.logger.error("ASCII converter failed: %s", detail[-3000:])
            return jsonify(error="Не вдалося перетворити файл. Спробуй інше відео або GIF."), 500
        except (ValueError, RuntimeError) as exc:
            return jsonify(error=str(exc)), 400
        except Exception:
            app.logger.exception("Unexpected conversion error")
            return jsonify(error="Сталася помилка під час обробки файлу."), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
