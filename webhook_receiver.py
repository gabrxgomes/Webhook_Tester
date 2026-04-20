import os
import json
import hmac
import secrets
import subprocess
import threading
import time
import urllib.request
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

PORT = int(os.environ.get("PORT", 5000))
TOKEN_FILE = os.path.join(os.path.dirname(__file__), ".bearer_token")


def load_or_create_token():
    """
    Load the bearer token from .bearer_token file.
    If the file doesn't exist, generate a new secure token and save it.
    The env var WEBHOOK_BEARER_TOKEN always takes priority.
    """
    env_token = os.environ.get("WEBHOOK_BEARER_TOKEN")
    if env_token:
        return env_token

    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as f:
            token = f.read().strip()
            if token:
                return token

    token = secrets.token_urlsafe(32)
    with open(TOKEN_FILE, "w") as f:
        f.write(token)
    return token


BEARER_TOKEN = load_or_create_token()


def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}", flush=True)


def verify_bearer(req):
    auth_header = req.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return False
    token = auth_header[len("Bearer "):]
    return hmac.compare_digest(token, BEARER_TOKEN)


@app.route("/webhook", methods=["POST"])
def webhook():
    if not verify_bearer(request):
        log("UNAUTHORIZED - invalid or missing Bearer token")
        return jsonify({"error": "Unauthorized"}), 401

    content_type = request.content_type or ""

    try:
        payload = request.get_json(force=True, silent=True)
    except Exception:
        payload = None

    print(flush=True)
    print("=" * 60, flush=True)
    log("WEBHOOK RECEIVED")
    print(f"  Method      : {request.method}", flush=True)
    print(f"  Content-Type: {content_type}", flush=True)
    print(flush=True)
    print("  --- Body (JSON) ---", flush=True)
    if payload is not None:
        print(json.dumps(payload, indent=2, ensure_ascii=False), flush=True)
    else:
        raw = request.get_data(as_text=True)
        print(f"  (raw) {raw[:2000]}", flush=True)
    print("=" * 60, flush=True)
    print(flush=True)

    return jsonify({"status": "received"}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


def fetch_ngrok_url(retries=10, delay=1.5):
    for _ in range(retries):
        try:
            with urllib.request.urlopen("http://localhost:4040/api/tunnels", timeout=2) as resp:
                data = json.loads(resp.read())
                for tunnel in data.get("tunnels", []):
                    if tunnel.get("proto") == "https":
                        return tunnel["public_url"]
        except Exception:
            pass
        time.sleep(delay)
    return None


def find_ngrok():
    """Return the ngrok executable path, or None if not found."""
    import shutil

    # 1. ngrok available directly in PATH
    found = shutil.which("ngrok")
    if found:
        return found

    # 2. Installed via npm (npm root varies per user — use %APPDATA%)
    appdata = os.environ.get("APPDATA", "")
    if appdata:
        for name in ("ngrok.cmd", "ngrok"):
            candidate = os.path.join(appdata, "npm", name)
            if os.path.isfile(candidate):
                return candidate

    # 3. Chocolatey default location
    choco = r"C:\ProgramData\chocolatey\bin\ngrok.exe"
    if os.path.isfile(choco):
        return choco

    # 4. Scoop default location
    scoop = os.path.join(os.environ.get("USERPROFILE", ""), "scoop", "shims", "ngrok.exe")
    if os.path.isfile(scoop):
        return scoop

    return None


def start_ngrok():
    time.sleep(1)
    ngrok_bin = find_ngrok()

    if ngrok_bin is None:
        log("WARNING - ngrok not found. Install from https://ngrok.com/download")
        return

    try:
        subprocess.Popen(
            [ngrok_bin, "http", str(PORT)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            shell=False,
        )
    except Exception as e:
        log(f"WARNING - failed to start ngrok: {e}")
        return

    url = fetch_ngrok_url()
    print(flush=True)
    print("=" * 60, flush=True)
    if url:
        print("  ngrok tunnel ready!", flush=True)
        print(flush=True)
        print("  Paste these in Pandape:", flush=True)
        print(f"  URL  : {url}/webhook", flush=True)
        print(f"  TOKEN: {BEARER_TOKEN}", flush=True)
    else:
        print("  ngrok URL not found. Check http://localhost:4040", flush=True)
    print("=" * 60, flush=True)
    print(flush=True)


if __name__ == "__main__":
    token_source = "env var" if os.environ.get("WEBHOOK_BEARER_TOKEN") else TOKEN_FILE

    print(flush=True)
    print("=" * 60, flush=True)
    print("  Pandape Webhook Receiver", flush=True)
    print(f"  Port        : {PORT}", flush=True)
    print(f"  Endpoint    : POST /webhook", flush=True)
    print(f"  Bearer token: {BEARER_TOKEN}", flush=True)
    print(f"  Token source: {token_source}", flush=True)
    print("=" * 60, flush=True)
    print(flush=True)

    threading.Thread(target=start_ngrok, daemon=True).start()

    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)
