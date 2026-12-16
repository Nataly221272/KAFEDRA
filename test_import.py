from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from docx import Document
from openpyxl import load_workbook

from make_demo import generate
from preview import read_demo


class ImportTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        generate(self.folder)
        self.plan = self.folder / "plan.xlsx"
        self.schedule = self.folder / "schedule.docx"

    def test_hours_and_group(self):
        data = read_demo(self.folder)
        self.assertEqual([r["hours"] for r in data["plan"]], [6, 4, 2])
        self.assertEqual([r["group"] for r in data["plan"]], ["21", "22", "21"])

    def test_invalid_plan(self):
        for cell, value, message in [("D2", -1, "План"), ("C2", None, "Группа"),
                                     ("C2", "22", "повтор"), ("D1", "Часы", "План")]:
            with self.subTest(cell=cell, value=value):
                generate(self.folder)
                book = load_workbook(self.plan)
                book.active[cell].value = value
                book.save(self.plan)
                with self.assertRaisesRegex(ValueError, message):
                    read_demo(self.folder)

    def test_invalid_lesson(self):
        for col, value, message in [(0, "31.08.2026", "семестра"), (0, "01.01.2027", "семестра"),
                                    (1, "25:00", "Начало"), (4, "", "Группа")]:
            with self.subTest(value=value):
                generate(self.folder)
                doc = Document(self.schedule)
                doc.tables[0].cell(1, col).text = value
                doc.save(self.schedule)
                with self.assertRaisesRegex(ValueError, message):
                    read_demo(self.folder)

    def test_semester_boundaries(self):
        doc = Document(self.schedule)
        for row, day in [(1, "01.09.2026"), (2, "31.12.2026")]:
            doc.tables[0].cell(row, 0).text = day
        doc.save(self.schedule)
        dates = [x["date"] for x in read_demo(self.folder)["lessons"]]
        self.assertEqual((dates[0], dates[-1]), ("2026-09-01", "2026-12-31"))

    def test_wrong_document(self):
        self.schedule.write_bytes(b"not a document")
        with self.assertRaisesRegex(ValueError, "schedule.docx"):
            read_demo(self.folder)
