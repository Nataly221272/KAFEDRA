"""Build the fictional S1 dataset described in docs/requirements.md."""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.shared import Cm
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

PLAN = [
    ("Преподаватель", "Дисциплина", "Группа", "План"),
    ("P01", "БД", "21", 6),
    ("P01", "БД", "22", 4),
    ("P01", "Программирование", "21", 2),
]
LESSONS = [
    ("Дата", "Начало", "Преподаватель", "Дисциплина", "Группа", "Аудитория"),
    ("07.09.2026", "09:00", "P01", "БД", "21", "101"),
    ("07.09.2026", "11:00", "P01", "БД", "22", "102"),
    ("08.09.2026", "09:00", "P02", "БД", "21", "103"),
    ("09.09.2026", "09:00", "P01", "Программирование", "21", "104"),
    ("14.09.2026", "09:00", "P01", "БД", "21", "101"),
    ("15.09.2026", "11:00", "P01", "БД", "22", "102"),
]


def generate(folder):
    folder.mkdir(exist_ok=True)
    book = Workbook()
    sheet = book.active
    sheet.title = "Нагрузка S1"
    for values in PLAN:
        sheet.append(values)
    for col, width in zip("ABCD", [22, 28, 14, 12]):
        sheet.column_dimensions[col].width = width
    for cell in sheet[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = PatternFill("solid", fgColor="194C60")
    sheet.freeze_panes = "A2"
    book.save(folder / "plan.xlsx")

    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = Cm(29.7), Cm(21)
    doc.add_heading("Расписание занятий · S1", 0)
    doc.add_paragraph("1 сентября — 31 декабря 2026 года. Контрольный пример.")
    table = doc.add_table(rows=0, cols=6)
    table.style = "Light Shading Accent 1"
    for column, width in zip(table.columns, [3.5, 2.5, 4, 6, 2.5, 3.5]):
        column.width = Cm(width)
    for values in LESSONS:
        for cell, value in zip(table.add_row().cells, values):
            cell.text = value
    doc.save(folder / "schedule.docx")


if __name__ == "__main__":
    generate(Path(__file__).parent / "demo")
