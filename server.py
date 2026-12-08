"""One shared New Year list for everyone who opens this site."""
import json
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "list.json"
EMPTY = {
    "items": [],
    "discounts": [],
    "removedItems": [],
    "removedDiscounts": [],
    "updatedAt": 0,
}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/list":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            if DATA.exists():
                self.wfile.write(DATA.read_bytes())
            else:
                self.wfile.write(json.dumps(EMPTY).encode("utf-8"))
            return
        super().do_GET()

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/list":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_error(400)
            return
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            self.send_error(400)
            return
        DATA.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8753), Handler)
    print("Shared list: http://127.0.0.1:8753")
    server.serve_forever()
