"""Local S1 preview. Uploaded data lives only until the server stops."""
from email.parser import BytesParser
from email.policy import default
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json

from importer import parse_pair

ROOT = Path(__file__).resolve().parent


def read_demo(folder):
    return parse_pair((folder / "plan.xlsx").read_bytes(), (folder / "schedule.docx").read_bytes())


class Preview(SimpleHTTPRequestHandler):
    def reply(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/schedule.json":
            return self.reply(self.server.data)
        super().do_GET()

    def do_POST(self):
        if self.path != "/import":
            return self.send_error(404)
        if self.headers.get("X-Kafedra") != "S1":
            return self.send_error(400)
        size = self.headers.get("Content-Length", "")
        if not size.isdecimal() or len(size) > 8 or int(size) > 4 * 1024 * 1024:
            return self.reply({"error": "Размер комплекта превышает 4 МБ."}, 413)
        header = "Content-Type: " + self.headers.get("Content-Type", "") + "\r\n\r\n"
        msg = BytesParser(policy=default).parsebytes(header.encode() + self.rfile.read(int(size)))
        files = {part.get_param("name", header="content-disposition"): part.get_payload(decode=True)
                 for part in msg.iter_parts()}
        if set(files) != {"plan", "schedule"}:
            return self.reply({"error": "Выберите план и расписание."}, 400)
        try:
            snapshot = parse_pair(files["plan"], files["schedule"])
        except ValueError as exc:
            return self.reply({"error": str(exc)}, 400)
        self.server.data = snapshot
        self.reply(snapshot)


if __name__ == "__main__":
    try:
        data = read_demo(ROOT / "demo")
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    except FileNotFoundError:
        raise SystemExit("Сначала создайте примеры командой python make_demo.py")
    with ThreadingHTTPServer(("127.0.0.1", 8766), partial(Preview, directory=str(ROOT / "web"))) as server:
        server.data = data
        print("http://127.0.0.1:8766", flush=True)
        server.serve_forever()
