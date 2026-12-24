#!/usr/bin/env python3
"""InsideCut Studio — open-source basic maker. Stdlib only (no Flask).

Script -> voice (AI or your own recording) -> word-synced captions ->
2D/3D animation -> BGM/SFX -> 1080x1920 MP4 + title/description/hashtags.
Rendered videos carry a small "Made with InsideCut" watermark.

Run: python app.py  ->  http://127.0.0.1:8765
"""
import base64, json, os, re, threading, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pipeline import generate, VOICES, STYLES, OUT, ROOT

JOBS = {}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            data = open(os.path.join(ROOT, "static", "index.html"), "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif path == "/api/options":
            self.send_json({"voices": VOICES, "styles": STYLES})
        elif path.startswith("/api/status/"):
            job = JOBS.get(path.rsplit("/", 1)[1])
            self.send_json(job or {"error": "unknown job"}, 200 if job else 404)
        elif path.startswith("/output/"):
            name = os.path.basename(path)
            fp = os.path.join(OUT, name)
            if not os.path.exists(fp):
                self.send_json({"error": "not found"}, 404)
                return
            data = open(fp, "rb").read()
            ctype = "video/mp4" if name.endswith(".mp4") else "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Disposition", f'attachment; filename="{name}"')
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except Exception:
            self.send_json({"error": "invalid JSON"}, 400)
            return
        if self.path == "/api/upload-voice":
            # Your own voice: record in the browser or upload an audio file.
            # Whisper times every word so captions stay in sync.
            try:
                data = base64.b64decode(body.get("data", ""))
                if not data or len(data) > 30 * 1024 * 1024:
                    raise ValueError("That file is empty or larger than 30 MB.")
                name = re.sub(r"[^A-Za-z0-9._-]", "_", body.get("name", "voice.webm"))[-60:]
                updir = os.path.join(ROOT, "output", "uploads")
                os.makedirs(updir, exist_ok=True)
                fp = os.path.join(updir, f"{uuid.uuid4().hex[:8]}-{name}")
                open(fp, "wb").write(data)
                self.send_json({"voice_file": fp, "name": name, "kb": len(data) // 1024})
            except Exception as e:
                self.send_json({"error": str(e)}, 400)
            return
        if self.path != "/api/generate":
            self.send_json({"error": "not found"}, 404)
            return
        jid = uuid.uuid4().hex[:8]
        JOBS[jid] = {"status": "running", "log": []}

        def work():
            try:
                res = generate(body, log=lambda m: JOBS[jid]["log"].append(str(m)))
                JOBS[jid].update(status="done", result=res)
            except Exception as e:
                JOBS[jid].update(status="error", error=str(e)[-1200:])

        threading.Thread(target=work, daemon=True).start()
        self.send_json({"job": jid})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"InsideCut Studio (open source): http://127.0.0.1:{port}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
