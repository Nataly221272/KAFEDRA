"""Regression tests for teacher selection."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from docx import Document
from openpyxl import load_workbook

from make_demo import generate
from preview import read_demo


class TeacherCodes(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        generate(self.folder)

    def change_code(self, value):
        path = self.folder / "plan.xlsx"
        book = load_workbook(path)
        book.active["A2"] = value
        book.save(path)

    def test_spaces_do_not_split_teacher(self):
        self.change_code(" P01 ")
        self.assertEqual(read_demo(self.folder)["teachers"], ["P01", "P02"])

    def test_number_and_text_can_be_sorted(self):
        self.change_code(101)
        self.assertEqual(read_demo(self.folder)["teachers"], ["101", "P01", "P02"])

    def test_leading_zero_is_preserved(self):
        self.change_code("001")
        self.assertIn("001", read_demo(self.folder)["teachers"])

    def test_missing_code_in_plan(self):
        self.change_code(None)
        with self.assertRaisesRegex(ValueError, "plan.xlsx.*2.*Преподаватель"):
            read_demo(self.folder)

    def test_empty_code_in_schedule(self):
        path = self.folder / "schedule.docx"
        doc = Document(path)
        doc.tables[0].cell(1, 2).text = "  "
        doc.save(path)
        with self.assertRaisesRegex(ValueError, "schedule.docx.*2.*Преподаватель"):
            read_demo(self.folder)
