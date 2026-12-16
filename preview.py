"""Serve a local, read-only preview from the generated S1 files."""
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from pathlib import Path
import json

from docx import Document
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent


def teacher_code(value, filename, row):
    code = "" if value is None else str(value).strip()
    if not code:
        raise ValueError(f"{filename}, строка {row}: заполните поле «Преподаватель»")
    return code


def read_demo(folder):
    book = load_workbook(folder / "plan.xlsx", read_only=True)
    try:
        rows = book.worksheets[0].iter_rows(min_row=2, values_only=True)
        teachers = {teacher_code(row[0], "plan.xlsx", n) for n, row in enumerate(rows, 2)}
    finally:
        book.close()
    lessons = []
    table = Document(folder / "schedule.docx").tables[0]
    for n, row in enumerate(table.rows[1:], 2):
        day, time, teacher, subject, group, room = (c.text.strip() for c in row.cells)
        teacher = teacher_code(teacher, "schedule.docx", n)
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
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    except FileNotFoundError:
        raise SystemExit("Сначала создайте примеры командой python make_demo.py")
    with ThreadingHTTPServer(("127.0.0.1", 8765), partial(Preview, directory=str(ROOT / "web"))) as server:
        print("http://127.0.0.1:8765", flush=True)
        server.serve_forever()
