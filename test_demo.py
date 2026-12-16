from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from docx import Document
from openpyxl import load_workbook

from make_demo import generate


class DemoTest(unittest.TestCase):
    def test_files_match_reference(self):
        reference = Path(__file__).with_name("docs").joinpath("requirements.md")
        lines = reference.read_text(encoding="utf-8").split("## Контрольный пример")[1]
        data = [[v.strip() for v in line.strip("|").split("|")]
                for line in lines.splitlines() if line.startswith("| ")]
        with TemporaryDirectory() as path:
            folder = Path(path)
            generate(folder)
            book = load_workbook(folder / "plan.xlsx")
            plan = list(book.active.values)
            self.assertEqual([list(map(str, row)) for row in plan[1:]],
                             [row[:4] for row in data[1:4]])
            self.assertEqual(sum(row[3] for row in plan[1:]), 12)
            table = Document(folder / "schedule.docx").tables[0]
            rows = [[cell.text for cell in row.cells] for row in table.rows]
            self.assertEqual(rows, data[4:])
