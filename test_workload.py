import unittest

from make_demo import LESSONS, PLAN
from workload import semester_hours


class SemesterHours(unittest.TestCase):
    def setUp(self):
        self.plan = [dict(zip(("teacher", "subject", "group", "hours"), row))
                     for row in PLAN[1:]]
        self.lessons = [dict(zip(("teacher", "subject", "group"), row[2:5]))
                        for row in LESSONS[1:]]

    def test_control_totals_and_teacher_isolation(self):
        data = semester_hours(self.plan, self.lessons)
        self.assertEqual((data["P01"]["plan"], data["P01"]["scheduled"]), (12, 10))
        self.assertEqual([r["difference"] for r in data["P01"]["rows"]], [-2, 0, 0])
        self.assertIsNone(data["P02"]["plan"])
        self.assertEqual(data["P02"]["scheduled"], 2)

    def test_extra_pair(self):
        data = semester_hours(self.plan, self.lessons + [self.lessons[1]])
        self.assertEqual(data["P01"]["rows"][1]["difference"], 2)

    def test_missing_plan_and_missing_lessons(self):
        rows = semester_hours(self.plan[:-1], self.lessons)["P01"]["rows"]
        self.assertIsNone(rows[-1]["plan"])
        self.assertIsNone(rows[-1]["difference"])
        row = semester_hours(self.plan, [])["P01"]["rows"][0]
        self.assertIsNone(row["scheduled"])
        self.assertIsNone(row["difference"])

    def test_zero_hours_are_a_valid_plan(self):
        self.plan[0]["hours"] = 0
        self.assertEqual(semester_hours(self.plan, self.lessons)["P01"]["rows"][0]["difference"], 4)
