"""tools/blog_day.py: one article a week on a day drawn from the ISO week."""

import contextlib
import datetime
import io
import re
import sys
import types
import unittest
from unittest import mock

import support  # noqa: F401
import blog_day

D = datetime.date


def days(start, count):
    return [start + datetime.timedelta(days=i) for i in range(count)]


class ArticleDayTest(unittest.TestCase):

    def test_article_day_is_in_the_same_iso_week(self):
        for day in days(D(2025, 12, 1), 800):
            chosen = blog_day.article_day(day)
            self.assertEqual(chosen.isocalendar()[:2], day.isocalendar()[:2], day)

    def test_every_day_of_a_week_gives_the_same_article_day(self):
        monday = D(2026, 12, 7)
        self.assertEqual({blog_day.article_day(d) for d in days(monday, 7)}, {blog_day.article_day(monday)})

    def test_the_day_is_stable_between_runs(self):
        # the routine and the --plan output must agree: the draw depends only on year and week
        self.assertEqual(blog_day.article_day(D(2027, 3, 3)), blog_day.article_day(D(2027, 3, 3)))
        expected = datetime.date.fromisocalendar(2027, 9, 1)
        self.assertEqual(blog_day.article_day(expected).isocalendar()[:2], (2027, 9))

    def test_all_weekdays_are_used_over_two_years(self):
        weekdays = {blog_day.article_day(d).weekday() for d in days(D(2026, 1, 5), 2 * 365)}
        self.assertEqual(weekdays, set(range(7)))

    def test_iso_week_53_at_the_turn_of_the_year(self):
        # 2026-12-31 and 2027-01-01 are both in ISO week 53 of 2026
        self.assertEqual(blog_day.article_day(D(2026, 12, 31)), blog_day.article_day(D(2027, 1, 1)))
        self.assertEqual(blog_day.article_day(D(2027, 1, 1)).isocalendar()[:2], (2026, 53))

    def test_croatian_day_names_cover_the_week(self):
        self.assertEqual(len(blog_day.DAYS_HR), 7)
        self.assertEqual(blog_day.DAYS_HR[0], 'ponedjeljak')
        self.assertEqual(blog_day.DAYS_HR[6], 'nedjelja')


class NextArticleDayTest(unittest.TestCase):

    def test_next_article_day_is_always_after_today_and_within_two_weeks(self):
        for today in days(D(2025, 12, 1), 3 * 365):
            nxt = blog_day.next_article_day(today)
            self.assertIsNotNone(nxt, today)
            self.assertGreater(nxt, today)
            self.assertLess((nxt - today).days, 14, today)

    def test_next_article_day_is_an_article_day(self):
        for today in days(D(2026, 6, 1), 120):
            nxt = blog_day.next_article_day(today)
            self.assertEqual(blog_day.article_day(nxt), nxt)

    def test_no_article_day_is_skipped(self):
        today = D(2026, 1, 1)
        for _ in range(60):
            nxt = blog_day.next_article_day(today)
            # nothing between today and nxt is an article day
            for d in days(today + datetime.timedelta(days=1), (nxt - today).days - 1):
                self.assertNotEqual(blog_day.article_day(d), d)
            today = nxt


class FixedNow(datetime.datetime):
    value = None

    @classmethod
    def now(cls, tz=None):
        return cls.value.astimezone(tz)


class MainTest(unittest.TestCase):

    def run_main(self, now, *args):
        FixedNow.value = now
        out = io.StringIO()
        fake = types.SimpleNamespace(datetime=FixedNow, date=datetime.date, time=datetime.time,
                                     timedelta=datetime.timedelta, timezone=datetime.timezone)
        with mock.patch.object(blog_day, 'datetime', fake), \
                mock.patch.object(sys, 'argv', ['blog_day.py'] + list(args)), \
                contextlib.redirect_stdout(out):
            blog_day.main()
        return out.getvalue().strip()

    def find_article_day(self, after):
        day = after
        while blog_day.article_day(day) != day:
            day += datetime.timedelta(days=1)
        return day

    def test_prints_yes_on_the_article_day_and_no_otherwise(self):
        day = self.find_article_day(D(2026, 12, 7))
        noon = datetime.datetime(day.year, day.month, day.day, 12, tzinfo=blog_day.ZAGREB)
        self.assertEqual(self.run_main(noon), 'yes')
        self.assertEqual(self.run_main(noon + datetime.timedelta(days=1)), 'no')

    def test_today_is_the_date_in_croatia_not_utc(self):
        day = self.find_article_day(D(2026, 12, 7))
        # 23:30 UTC the evening before is already the article day in Zagreb (UTC+1)
        evening = datetime.datetime(day.year, day.month, day.day, 0, 30, tzinfo=blog_day.ZAGREB)
        self.assertEqual(self.run_main(evening.astimezone(datetime.timezone.utc)), 'yes')

    def test_next_prints_the_run_time_in_utc_for_winter_and_summer(self):
        winter = datetime.datetime(2026, 12, 9, 12, tzinfo=blog_day.ZAGREB)
        out = self.run_main(winter, '--next')
        self.assertRegex(out, r'^\d{4}-\d{2}-\d{2}T05:58:00Z$')     # 06:58 CET
        self.assertEqual(out[:10], blog_day.next_article_day(D(2026, 12, 9)).isoformat())

        summer = datetime.datetime(2026, 7, 1, 12, tzinfo=blog_day.ZAGREB)
        self.assertRegex(self.run_main(summer, '--next'), r'T04:58:00Z$')   # 06:58 CEST

    def test_plan_lists_52_weeks_with_croatian_day_names(self):
        lines = self.run_main(datetime.datetime(2026, 12, 9, 12, tzinfo=blog_day.ZAGREB), '--plan').splitlines()
        self.assertEqual(len(lines), 52)
        for line in lines:
            m = re.match(r'^(\d{4}-\d{2}-\d{2})  (\S+)$', line)
            self.assertTrue(m, line)
            day = D.fromisoformat(m.group(1))
            self.assertEqual(m.group(2), blog_day.DAYS_HR[day.weekday()])
        weeks = [D.fromisoformat(l[:10]).isocalendar()[:2] for l in lines]
        self.assertEqual(len(set(weeks)), 52)


if __name__ == '__main__':
    unittest.main()
