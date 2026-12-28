import unittest
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from brief import Estimate, periods, summarise


class BriefTests(unittest.TestCase):
    zone = ZoneInfo("Europe/London")
    day = date(2025, 10, 26)

    def setUp(self):
        self.rows = [Estimate(t, 0.5) for t in periods(self.day, self.zone)]

    def report(self, rows):
        return summarise(self.day, self.zone, rows)

    def test_clock_changes(self):
        self.assertEqual(len(list(periods(date(2025, 3, 30), self.zone))), 46)
        self.assertEqual(len(list(periods(date(2025, 3, 31), self.zone))), 48)
        self.assertEqual(len(self.rows), 50)
        local = [Estimate(r.start.astimezone(self.zone), r.kwh) for r in self.rows]
        self.assertIn("25.0 kWh", self.report(local))

    def test_duplicate_does_not_fill_a_gap(self):
        result = self.report(self.rows[:-1] + self.rows[:1])
        self.assertIn("49 of 50", result)
        self.assertNotIn("kWh", result)

    def test_repeated_hour(self):
        self.rows[4] = Estimate(self.rows[4].start, 2)
        self.assertIn("01:00 GMT", self.report(reversed(self.rows)))

    def test_conflicts_and_invalid_inputs(self):
        start = self.rows[0].start
        for bad in [Estimate(start, 2), Estimate(start, -1), Estimate(start, float("nan")),
                    Estimate(start, float("inf")), Estimate(start.replace(tzinfo=None), 0),
                    Estimate(start - timedelta(days=1), 0), Estimate(start + timedelta(minutes=1), 0)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.report(self.rows + [bad])

    def test_dark_day_has_no_peak(self):
        self.assertNotIn("Strongest", self.report([Estimate(r.start, 0) for r in self.rows]))

    def test_flags_and_non_numbers_are_not_readings(self):
        for value in (True, False, None, "0", [], {}):
            rows = [Estimate(self.rows[0].start, value), *self.rows[1:]]
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "Invalid energy"):
                self.report(rows)

    def test_duplicate_flag_is_not_an_identical_reading(self):
        for value in (True, False):
            rows = [Estimate(self.rows[0].start, int(value)), *self.rows[1:]]
            self.assertIn("kWh", self.report(rows))
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.report(rows + [Estimate(self.rows[0].start, value)])
