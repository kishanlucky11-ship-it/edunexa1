"""Flask application factory for EduNexa EMS."""

import json
import urllib.request
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from app.core.config import Config
from app.db.store import init_db
from app.modules.auth_tenants.routes import tenants_bp


def _fetch_live_geo(client_ip: str = "") -> dict | None:
    """Resolve live location via IP geolocation providers (works behind proxies/CORS)."""
    ip_seg = client_ip if (client_ip and client_ip not in ("127.0.0.1", "::1")) else ""
    providers = [
        f"https://ipwho.is/{ip_seg}",
        "https://get.geojs.io/v1/ip/geo.json",
    ]
    for url in providers:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "EduNexa-EMS/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("success") is False:
                    continue
                lat = float(data["latitude"])
                lon = float(data["longitude"])
                return {
                    "city": data.get("city") or "",
                    "state": data.get("region") or data.get("regionName") or "",
                    "country": data.get("country") or "India",
                    "lat": lat,
                    "lon": lon,
                    "source": "Live IP Geolocation",
                }
        except Exception:
            continue
    return None


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)
    init_db()
    app.register_blueprint(tenants_bp)

    templates_dir = Path(app.root_path) / "templates"

    @app.get("/")
    def index():
        return send_from_directory(templates_dir, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "framework": "flask"}), 200

    @app.get("/api/location")
    def detect_location():
        fwd = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        client_ip = fwd or (request.remote_addr or "")
        geo = _fetch_live_geo(client_ip)
        if not geo:
            return jsonify({"error": "Could not detect live location"}), 502
        return jsonify(geo), 200

    @app.post("/api/ai/chat")
    def ai_chat():
        payload = request.get_json(silent=True) or {}
        prompt = (payload.get("prompt") or "").strip()
        model = payload.get("model") or Config.OLLAMA_MODEL
        if not prompt:
            return jsonify({"error": "Field 'prompt' is required."}), 400
        try:
            import ollama
            res = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
            return jsonify({"model": model, "reply": res["message"]["content"]}), 200
        except Exception as exc:
            return jsonify({"error": str(exc)}), 502

    return app
