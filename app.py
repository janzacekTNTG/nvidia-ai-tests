"""
Minimální webová appka nad NVIDIA NIM (model google/gemma-4-31b-it).

Backend drží API klíč u sebe (z proměnné prostředí NVIDIA_API_KEY),
takže se nikdy nedostane do prohlížeče. Frontend pošle dotaz a odpověď
se streamuje průběžně zpět, token po tokenu.

Spuštění:
    export NVIDIA_API_KEY="nvapi-..."     # POZOR: nikdy neukládat do kódu
    pip install -r requirements.txt
    python app.py
    # -> http://127.0.0.1:5000
"""

import json
import os

import requests
from flask import Flask, Response, render_template, request, stream_with_context

try:
    # Volitelné: když existuje .env, načte se automaticky.
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

INVOKE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL = os.environ.get("NVIDIA_MODEL", "google/gemma-4-31b-it")
API_KEY = os.environ.get("NVIDIA_API_KEY")

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html", model=MODEL)


@app.route("/api/chat", methods=["POST"])
def chat():
    if not API_KEY:
        return {"error": "Chybí NVIDIA_API_KEY v proměnných prostředí."}, 500

    data = request.get_json(silent=True) or {}
    prompt = (data.get("message") or "").strip()
    if not prompt:
        return {"error": "Prázdný dotaz."}, 400

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Accept": "text/event-stream",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 16384,
        "temperature": 1.0,
        "top_p": 0.95,
        "stream": True,
    }

    def generate():
        try:
            with requests.post(
                INVOKE_URL, headers=headers, json=payload, stream=True, timeout=120
            ) as upstream:
                if upstream.status_code != 200:
                    yield f"[Chyba {upstream.status_code}] {upstream.text[:500]}"
                    return

                for raw in upstream.iter_lines():
                    if not raw:
                        continue
                    line = raw.decode("utf-8")
                    if not line.startswith("data:"):
                        continue
                    chunk = line[len("data:"):].strip()
                    if chunk == "[DONE]":
                        break
                    try:
                        obj = json.loads(chunk)
                    except json.JSONDecodeError:
                        continue
                    delta = (
                        obj.get("choices", [{}])[0]
                        .get("delta", {})
                        .get("content")
                    )
                    if delta:
                        yield delta
        except requests.RequestException as exc:
            yield f"[Chyba spojení] {exc}"

    return Response(
        stream_with_context(generate()),
        mimetype="text/plain; charset=utf-8",
        headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"},
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
