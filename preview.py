"""Serve a local, read-only preview from the generated S1 files."""
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from pathlib import Path
import json

from docx import Document
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent


def read_demo(folder):
    book = load_workbook(folder / "plan.xlsx", read_only=True)
    try:
        teachers = {row[0] for row in book.active.iter_rows(min_row=2, values_only=True)}
    finally:
        book.close()
    lessons = []
    table = Document(folder / "schedule.docx").tables[0]
    for row in table.rows[1:]:
        day, time, teacher, subject, group, room = (c.text.strip() for c in row.cells)
        teachers.add(teacher)
        lessons.append(dict(date=datetime.strptime(day, "%d.%m.%Y").date().isoformat(),
                            time=time, teacher=teacher, subject=subject, group=group, room=room))
    lessons.sort(key=lambda row: (row["date"], row["time"]))
    return dict(teachers=sorted(teachers), lessons=lessons)


class Preview(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/schedule.json":
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(self.data)))
        self.end_headers()
        self.wfile.write(self.data)


if __name__ == "__main__":
    try:
        Preview.data = json.dumps(read_demo(ROOT / "demo")).encode()
    except FileNotFoundError:
        raise SystemExit("Сначала создайте примеры командой python make_demo.py")
    with ThreadingHTTPServer(("127.0.0.1", 8765), partial(Preview, directory=str(ROOT / "web"))) as server:
        print("http://127.0.0.1:8765", flush=True)
        server.serve_forever()
