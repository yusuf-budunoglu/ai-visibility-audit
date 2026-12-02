"""Tiny local collector: browser pages POST JSON lines here; appended to results/raw_google_ai_mode.jsonl."""
import http.server, json, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "results/raw_google_ai_mode.jsonl"
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_GET(self):
        page = b"<!doctype html><meta charset=utf-8><body>saving...<script>fetch('/save',{method:'POST',body:window.name}).then(r=>r.text()).then(t=>{document.body.textContent='saved '+window.name.length+' '+t;window.name=''})</script>"
        self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers(); self.wfile.write(page)
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8")
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(body.strip() + "\n")
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
