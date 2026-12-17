"""Read the two S1 tables into a new snapshot before replacing the current one."""
from datetime import datetime
from io import BytesIO
from zipfile import ZipFile

from workload import semester_hours
from docx import Document
from openpyxl import load_workbook


def source(data, name):
    try:
        stream = BytesIO(data)
        with ZipFile(stream) as package:
            if sum(item.file_size for item in package.infolist()) > 16 * 1024 * 1024:
                raise ValueError
        stream.seek(0)
        if name == "plan.xlsx":
            book = load_workbook(stream, read_only=True, data_only=True)
            try:
                return list(book.worksheets[0].values)
            finally:
                book.close()
        table = Document(stream).tables[0]
        return [[c.text for c in row.cells] for row in table.rows]
    except Exception as exc:
        raise ValueError(f"{name}: проверьте формат и наличие таблицы.") from exc


def records(data, name, fields):
    table = source(data, name)
    if len(table) < 2:
        raise ValueError(f"{name}: нет строк данных.")
    headers = [str(x).strip() for x in table[0]]
    for field in fields:
        if headers.count(field) != 1:
            raise ValueError(f"{name}: нужен один столбец «{field}».")
    for n, row in enumerate(table[1:], 2):
        values = []
        for field in fields:
            index = headers.index(field)
            cell = row[index] if index < len(row) else None
            text = "" if cell is None else str(cell).strip()
            if not text:
                raise ValueError(f"{name}, строка {n}: заполните поле «{field}».")
            values.append(text)
        yield n, values


def parse_pair(plan_file, schedule_file):
    key = ["Преподаватель", "Дисциплина", "Группа"]
    plan, lessons = [], []
    seen = set()
    for n, row in records(plan_file, "plan.xlsx", key + ["План"]):
        teacher, subject, group, hours = row
        if not hours.isdecimal() or len(hours) > 9:
            raise ValueError(f"plan.xlsx, строка {n}: «План» должен быть целым числом от 0 до 999999999.")
        if tuple(row[:3]) in seen:
            raise ValueError(f"plan.xlsx, строка {n}: повтор преподавателя, дисциплины и группы.")
        seen.add(tuple(row[:3]))
        plan.append(dict(teacher=teacher, subject=subject, group=group, hours=int(hours)))

    seen.clear()
    fields = ["Дата", "Начало"] + key + ["Аудитория"]
    for n, row in records(schedule_file, "schedule.docx", fields):
        day, time, teacher, subject, group, room = row
        for value, fmt, field in [(day, "%d.%m.%Y", "Дата"), (time, "%H:%M", "Начало")]:
            try:
                parsed = datetime.strptime(value, fmt)
                if parsed.strftime(fmt) != value:
                    raise ValueError
            except ValueError:
                raise ValueError(f"schedule.docx, строка {n}: неверное поле «{field}».") from None
        date = datetime.strptime(day, "%d.%m.%Y").date().isoformat()
        if not "2026-09-01" <= date <= "2026-12-31":
            raise ValueError(f"schedule.docx, строка {n}: дата за пределами семестра S1.")
        if tuple(row) in seen:
            raise ValueError(f"schedule.docx, строка {n}: повтор занятия.")
        seen.add(tuple(row))
        lessons.append(dict(date=date, time=time, teacher=teacher, subject=subject, group=group, room=room))
    lessons.sort(key=lambda row: (row["date"], row["time"]))
    teachers = sorted({row["teacher"] for row in plan + lessons})
    return dict(teachers=teachers, plan=plan, lessons=lessons, workload=semester_hours(plan, lessons))
