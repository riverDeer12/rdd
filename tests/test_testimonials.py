"""tools/build.py: the client testimonials section on the home page."""

import json
import os
import tempfile
import unittest
from unittest import mock

import support
from support import LANGS

import build

MARKER = 'a\n        <!-- testimonials: filled in by tools/build.py from src/testimonials.json -->\nb\n'


def entry(**changes):
    data = {'quote': {l: 'Quote <%s>' % l for l in LANGS}, 'name': 'Ana Example',
            'role': {l: 'Role ' + l for l in LANGS}, 'company': 'Example & Co',
            'project': 'index.html', 'confirmed': '2026-01-02'}
    data.update(changes)
    return data


class Load(unittest.TestCase):
    def load(self, entries):
        with tempfile.TemporaryDirectory() as src:
            open(os.path.join(src, 'index.html'), 'w').close()
            with open(os.path.join(src, 'testimonials.json'), 'w', encoding='utf-8') as f:
                json.dump(entries, f)
            with mock.patch.object(build, 'SRC', src):
                return build.load_testimonials()

    def test_complete_entry_is_accepted(self):
        self.assertEqual(len(self.load([entry()])), 1)

    def test_incomplete_or_unconfirmed_entries_stop_the_build(self):
        for changes in ({'confirmed': None}, {'confirmed': ''}, {'confirmed': 'da'}, {'confirmed': '2999-01-01'},
                        {'name': ''}, {'company': None}, {'role': None}, {'quote': {'hr': 'x'}},
                        {'project': 'missing.html'}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.load([entry(**changes)])


class Render(unittest.TestCase):
    def test_empty_list_leaves_no_trace(self):
        self.assertEqual(build.testimonials(MARKER, 'index.html', 'hr', []), 'a\nb\n')

    def test_each_language_gets_its_own_escaped_text(self):
        for lang in LANGS:
            out = build.testimonials(MARKER, 'index.html', lang, [entry()])
            self.assertIn(build.TESTIMONIALS_TITLE[lang], out)
            self.assertIn('Quote &lt;%s&gt;' % lang, out)
            self.assertIn('Role %s, <a href="index.html">Example &amp; Co</a>' % lang, out)

    def test_home_page_has_the_marker(self):
        self.assertEqual(len(build.TESTIMONIALS.findall(support.read('src', 'index.html'))), 1)


if __name__ == '__main__':
    unittest.main()
