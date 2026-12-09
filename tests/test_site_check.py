"""tools/site_check.py: the weekly check of the live site, run against a
fake web (site_check.fetch is replaced), so nothing goes to the network."""

import contextlib
import io
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

import support
import site_check


def setUpModule():
    support.ignore_resource_warnings()

SITE = 'https://example.com/'

SITEMAP = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<url><loc>https://example.com/</loc>
<xhtml:link rel="alternate" hreflang="en" href="https://example.com/en/"/></url>
</urlset>'''

HOME = '''<html><head><link rel="preconnect" href="https://fonts.example.net"></head><body>
<a href="en/#contact">en</a> <a href="#about">about</a> <a href="#0">menu</a>
<a href="mailto:info@example.com">mail</a> <a href="tel:+385">tel</a>
<img src="images/a.png" srcset="images/a.png 1x, images/a2.png 2x">
<a href="https://www.linkedin.com/company/x">li</a>
<section id="about"></section></body></html>'''

EN = '<html><body><section id="contact"></section><a href="../">hr</a></body></html>'

CONTACT_JS = "const ENDPOINT = 'https://formsubmit.co/ajax/0123abcd';"
BOOKING_JS = "const CAL_LINKS = { hr: 'rdd-software/konzultacije', en: 'rdd-software/consultation' };"


class FakeWeb:
    def __init__(self, overrides=None):
        self.pages = {
            SITE + 'sitemap.xml': (200, SITEMAP),
            SITE: (200, HOME),
            SITE + 'en/': (200, EN),
            SITE + 'js/contact.js': (200, CONTACT_JS),
            SITE + 'js/booking.js': (200, BOOKING_JS),
            SITE + 'images/a.png': (200, ''),
            SITE + 'images/a2.png': (200, ''),
            'https://www.linkedin.com/company/x': (999, None),
            'https://formsubmit.co/': (200, ''),
            'https://cal.com/rdd-software/konzultacije': (200, ''),
            'https://cal.com/rdd-software/consultation': (200, ''),
            'https://app.cal.com/embed/embed.js': (200, ''),
        }
        self.pages.update(overrides or {})
        self.calls = []

    def fetch(self, url, method='GET'):
        self.calls.append((method, url))
        status, body = self.pages.get(url, (404, None))
        if status in (0,):
            return 0, body, url
        if not 200 <= status < 300:
            return status, None, url
        return status, (body.encode() if method == 'GET' else None), url


class LinksParserTest(unittest.TestCase):

    def test_collects_links_sources_srcset_and_ids(self):
        p = site_check.Links()
        p.feed(HOME)
        self.assertIn('en/#contact', p.urls)
        self.assertIn('images/a.png', p.urls)
        self.assertIn('images/a2.png', p.urls)
        self.assertIn('about', p.ids)

    def test_preconnect_hints_are_not_links(self):
        p = site_check.Links()
        p.feed(HOME)
        self.assertNotIn('https://fonts.example.net', p.urls)

    def test_named_anchors_count_as_ids(self):
        p = site_check.Links()
        p.feed('<a name="old-anchor"></a>')
        self.assertIn('old-anchor', p.ids)


class CheckUrlTest(unittest.TestCase):

    def test_head_is_enough_when_it_works(self):
        web = FakeWeb({'https://example.com/x': (200, '')})
        with mock.patch.object(site_check, 'fetch', web.fetch):
            self.assertEqual(site_check.check_url('https://example.com/x'), (200, None))
        self.assertEqual(web.calls, [('HEAD', 'https://example.com/x')])

    def test_falls_back_to_get_when_head_is_refused(self):
        calls = []

        def fetch(url, method='GET'):
            calls.append(method)
            return (405, None, url) if method == 'HEAD' else (200, b'ok', url)

        with mock.patch.object(site_check, 'fetch', fetch):
            self.assertEqual(site_check.check_url('https://example.com/y'), (200, None))
        self.assertEqual(calls, ['HEAD', 'GET'])

    def test_no_answer_reports_the_error_text(self):
        with mock.patch.object(site_check, 'fetch', lambda url, method='GET': (0, 'timed out', url)):
            self.assertEqual(site_check.check_url('https://example.com/z'), (0, 'timed out'))


class MainTest(unittest.TestCase):

    def run_check(self, web):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            report = os.path.join(tmp, 'report.md')
            with mock.patch.object(site_check, 'fetch', web.fetch), \
                    mock.patch.object(sys, 'argv', ['site_check.py', '--site', SITE.rstrip('/'), '--report', report]), \
                    contextlib.redirect_stdout(out):
                code = site_check.main()
            with open(report, encoding='utf-8') as f:
                written = f.read()
        self.assertEqual(written, out.getvalue())
        return code, out.getvalue()

    def test_healthy_site_passes(self):
        code, report = self.run_check(FakeWeb())
        self.assertEqual(code, 0, report)
        self.assertIn('Sve radi.', report)
        self.assertIn('Provjereno: 2 stranica', report)
        self.assertIn('2 kalendara', report)

    def test_linkedin_bot_wall_is_not_a_problem(self):
        code, report = self.run_check(FakeWeb())
        self.assertNotIn('linkedin', report)

    def test_broken_image_fails_the_check(self):
        code, report = self.run_check(FakeWeb({SITE + 'images/a2.png': (404, None)}))
        self.assertEqual(code, 1)
        self.assertIn('### Ne radi', report)
        self.assertIn('https://example.com/images/a2.png → 404', report)

    def test_missing_anchor_on_own_page_fails_the_check(self):
        code, report = self.run_check(FakeWeb({SITE + 'en/': (200, '<html><body></body></html>')}))
        self.assertEqual(code, 1)
        self.assertIn('nema #contact', report)

    def test_external_site_blocking_robots_is_only_a_warning(self):
        home = HOME.replace('</body>', '<a href="https://shop.example.org/">shop</a></body>')
        code, report = self.run_check(FakeWeb({SITE: (200, home), 'https://shop.example.org/': (403, None)}))
        self.assertEqual(code, 0, report)
        self.assertIn('### Provjeriti ručno', report)
        self.assertIn('vanjska poveznica', report)

    def test_known_problem_host_is_only_a_warning(self):
        host = next(iter(site_check.KNOWN))
        home = HOME.replace('</body>', '<a href="https://%s/">known</a></body>' % host)
        code, report = self.run_check(FakeWeb({SITE: (200, home)}))
        self.assertEqual(code, 0, report)
        self.assertIn('poznato', report)

    def test_contact_form_without_formsubmit_endpoint_fails(self):
        code, report = self.run_check(FakeWeb({SITE + 'js/contact.js': (200, '// nothing here')}))
        self.assertEqual(code, 1)
        self.assertIn('nema adrese FormSubmit', report)

    def test_missing_cal_com_event_fails(self):
        code, report = self.run_check(FakeWeb({'https://cal.com/rdd-software/consultation': (404, None)}))
        self.assertEqual(code, 1)
        self.assertIn('https://cal.com/rdd-software/consultation → 404', report)

    def test_unreachable_sitemap_is_reported(self):
        code, report = self.run_check(FakeWeb({SITE + 'sitemap.xml': (500, None)}))
        self.assertEqual(code, 1)
        self.assertIn('sitemap.xml', report)

    def test_real_scripts_contain_what_the_check_looks_for(self):
        # the patterns site_check.py searches the live js files with must match the real ones
        contact = support.read('js', 'contact.js')
        booking = support.read('js', 'booking.js')
        self.assertRegex(contact, r'https://formsubmit\.co/ajax/[0-9a-f]+')
        events = re.findall(r"'(rdd-software/[a-z0-9-]+)'", booking)
        self.assertEqual(len(events), 4)


if __name__ == '__main__':
    unittest.main()
