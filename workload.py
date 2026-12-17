"""Semester totals and differences, independent of calendar navigation."""
from collections import Counter, defaultdict


def semester_hours(plan, lessons):
    planned = defaultdict(dict)
    scheduled = defaultdict(Counter)
    for row in plan:
        planned[row["teacher"]][row["subject"], row["group"]] = row["hours"]
    for row in lessons:
        scheduled[row["teacher"]][row["subject"], row["group"]] += 2

    result = {}
    for code in sorted(planned.keys() | scheduled.keys()):
        expected, actual = planned[code], scheduled[code]
        rows = []
        for subject, group in dict.fromkeys([*expected, *actual]):
            key = subject, group
            hours = expected.get(key)
            count = actual.get(key)
            difference = count - hours if hours is not None and count is not None else None
            rows.append(dict(subject=subject, group=group, plan=hours,
                             scheduled=count, difference=difference))
        result[code] = dict(plan=sum(expected.values()) if expected else None,
                            scheduled=sum(actual.values()), rows=rows)
    return result
