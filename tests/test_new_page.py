"""tools/new_page.py: a new page made from src/pricing.html, the cover
images and the blog list entry. Everything is written into a temporary
copy of src/, never into the repository."""

import contextlib
import datetime
import io
import json
import os
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

import support
from support import LANGS
import build
import new_page


def setUpModule():
    support.ignore_resource_warnings()


META = {
    'title': {'hr': 'Test stranica', 'en': 'Test page', 'it': 'Pagina di prova', 'de': 'Testseite'},
    'description': {'hr': 'Opis "s" navodnicima & znakom', 'en': 'Description', 'it': 'Descrizione', 'de': 'Beschreibung'},
    'nav': 'blog',
    'og_type': 'article',
    'jsonld': {l: {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': 'H-' + l} for l in LANGS},
    'date': '2027-01-04',
    'headline': {'hr': 'Naslov u popisu', 'en': 'List headline', 'it': 'Titolo in elenco', 'de': 'Listentitel'},
    'excerpt': {'hr': 'Sažetak.', 'en': 'Summary.', 'it': 'Sommario.', 'de': 'Zusammenfassung.'},
}

BODY = '''        <section class="s-intro">
            <div class="row">
                <div class="column">
                    <h1 class="article-title" data-lang="hr">Naslov</h1>
                    <h1 class="article-title" data-lang="en">Title</h1>
                    <h1 class="article-title" data-lang="it">Titolo</h1>
                    <h1 class="article-title" data-lang="de">Titel</h1>
                    <p class="article-meta" data-lang="hr"><time datetime="2027-01-04">4. siječnja 2027.</time><span>Milan Trbojević</span></p>
                    <p class="article-meta" data-lang="en"><time datetime="2027-01-04">4 January 2027</time><span>Milan Trbojević</span></p>
                    <p class="article-meta" data-lang="it"><time datetime="2027-01-04">4 gennaio 2027</time><span>Milan Trbojević</span></p>
                    <p class="article-meta" data-lang="de"><time datetime="2027-01-04">4. Januar 2027</time><span>Milan Trbojević</span></p>
                </div>
            </div>
        </section>
        <section>
            <div class="row">
                <div class="column">
                    <p data-lang="hr">Tekst</p>
                    <p data-lang="en">Text</p>
                    <p data-lang="it">Testo</p>
                    <p data-lang="de">Text</p>
                </div>
            </div>
'''


class TempSiteTest(unittest.TestCase):
    """new_page.ROOT points at a temporary folder with copies of the templates."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='rdd-new-page-')
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, 'src'))
        for page in ('pricing.html', 'blog.html'):
            shutil.copy(os.path.join(support.SRC, page), os.path.join(self.root, 'src', page))
        patcher = mock.patch.object(new_page, 'ROOT', self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        self.out = io.StringIO()
        redirect = contextlib.redirect_stdout(self.out)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def read(self, page):
        with open(os.path.join(self.root, 'src', page), encoding='utf-8') as f:
            return f.read()


class LongDateTest(unittest.TestCase):

    def test_dates_are_written_the_way_each_language_writes_them(self):
        day = datetime.date(2027, 3, 5)
        self.assertEqual(new_page.long_date(day, 'hr'), '5. ožujka 2027.')
        self.assertEqual(new_page.long_date(day, 'en'), '5 March 2027')
        self.assertEqual(new_page.long_date(day, 'it'), '5 marzo 2027')
        self.assertEqual(new_page.long_date(day, 'de'), '5. März 2027')

    def test_every_language_has_twelve_months(self):
        for lang in LANGS:
            self.assertEqual(len(new_page.MONTHS[lang]), 12, lang)


class CreatePageTest(TempSiteTest):

    def setUp(self):
        super().setUp()
        new_page.create_page('blog-test', META, BODY)
        self.page = self.read('blog-test.html')

    def test_titles_and_descriptions_are_escaped_into_the_html_tag(self):
        tag = support.html_start_tag(self.page)
        self.assertIn('data-title-de="Testseite"', tag)
        self.assertIn('data-description-hr="Opis &quot;s&quot; navodnicima &amp; znakom"', tag)
        self.assertIn('<title>Test stranica</title>', self.page)

    def test_price_list_specifics_are_removed(self):
        self.assertNotIn('js/estimate.js', self.page)
        self.assertNotIn('quick price estimate', self.page)
        self.assertNotIn('<li class="current"><a href="pricing.html">', self.page)

    def test_blog_navigation_options_and_structured_data_are_applied(self):
        self.assertIn('<li class="current"><a href="blog.html">Blog</a></li>', self.page)
        self.assertIn('<meta property="og:type" content="article"/>', self.page)
        for lang in LANGS:
            self.assertIn('<script type="application/ld+json" data-lang="%s">' % lang, self.page)
        self.assertIn('css/pages.css', self.page)

    def test_content_and_call_to_action_end_up_in_main(self):
        main = self.page[self.page.index('<main'):self.page.index('</main>')]
        self.assertIn('<p data-lang="en">Text</p>', main)
        self.assertLess(main.index('<p data-lang="de">Text</p>'), main.index('class="project-cta"'))
        self.assertEqual(self.page.count('<main'), 1)

    def test_new_page_builds_in_every_language(self):
        pages = ['index.html', 'pricing.html', 'blog.html', 'blog-test.html']
        for lang in LANGS:
            out = build.render(self.page, 'blog-test.html', lang, pages)
            out = build.breadcrumbs(out, 'blog-test.html', lang)
            self.assertIn('<title>%s</title>' % META['title'][lang], out)
            self.assertNotIn('data-lang="%s"' % ('de' if lang != 'de' else 'hr'), out)

    def test_body_without_the_closing_column_lines_is_refused(self):
        with self.assertRaises(SystemExit):
            new_page.create_page('blog-bad', META, '<p>no columns</p>')


class CoverAndBlogListTest(TempSiteTest):

    def setUp(self):
        super().setUp()
        new_page.create_page('blog-test', META, BODY)

    def test_cover_images_go_after_the_last_article_meta_line(self):
        new_page.add_cover('blog-test')
        page = self.read('blog-test.html')
        for lang in LANGS:
            self.assertIn('<img class="article-cover" data-lang="%s" src="images/og/blog-test-%s.webp"' % (lang, lang), page)
        self.assertLess(page.index('<p class="article-meta" data-lang="de">'), page.index('class="article-cover"'))

    def test_cover_images_are_added_only_once(self):
        new_page.add_cover('blog-test')
        new_page.add_cover('blog-test')
        self.assertEqual(self.read('blog-test.html').count('class="article-cover"'), 4)

    def test_article_is_listed_first_on_the_blog_in_every_language(self):
        new_page.list_on_blog('blog-test', META)
        blog = self.read('blog.html')
        with mock.patch.object(build, 'SRC', os.path.join(self.root, 'src')):
            for lang in LANGS:
                slug, title = build.blog_articles(lang)[0]
                self.assertEqual((slug, title), ('blog-test', META['headline'][lang]))
        self.assertIn('<time datetime="2027-01-04">4. siječnja 2027.</time>', blog)
        self.assertIn('Artikel lesen &rarr;', blog)

    def test_listing_twice_does_not_duplicate_the_entry(self):
        new_page.list_on_blog('blog-test', META)
        once = self.read('blog.html')
        new_page.list_on_blog('blog-test', META)
        self.assertEqual(self.read('blog.html'), once)


class MainTest(TempSiteTest):

    def write_parts(self, slug, meta):
        parts = os.path.join(self.root, 'parts')
        os.makedirs(parts, exist_ok=True)
        with open(os.path.join(parts, slug + '.meta.json'), 'w', encoding='utf-8') as f:
            json.dump(meta, f)
        with open(os.path.join(parts, slug + '.main.html'), 'w', encoding='utf-8') as f:
            f.write(BODY)
        return parts

    def run_main(self, *args):
        with mock.patch.object(sys, 'argv', ['new_page.py'] + list(args)):
            new_page.main()

    def test_slug_must_be_lowercase_words_with_single_hyphens(self):
        parts = self.write_parts('blog-ok', META)
        for slug in ('Blog-Test', 'blog--test', 'blog-', 'blog_test', 'blog test'):
            with self.assertRaises(SystemExit, msg=slug):
                self.run_main(slug, '--parts', parts)

    def test_blog_article_needs_date_headline_and_excerpt(self):
        meta = {k: v for k, v in META.items() if k != 'excerpt'}
        parts = self.write_parts('blog-test', meta)
        with self.assertRaises(SystemExit) as cm:
            self.run_main('blog-test', '--parts', parts, '--blog')
        self.assertIn('excerpt', str(cm.exception))
        self.assertFalse(os.path.exists(os.path.join(self.root, 'src', 'blog-test.html')))

    def test_plain_page_needs_no_blog_fields(self):
        meta = {'title': META['title'], 'description': META['description']}
        parts = self.write_parts('test-page', meta)
        self.run_main('test-page', '--parts', parts)
        self.assertTrue(os.path.exists(os.path.join(self.root, 'src', 'test-page.html')))
        self.assertNotIn('test-page', self.read('blog.html'))

    def test_blog_article_is_created_listed_and_gets_share_images(self):
        made = []
        fake_og = types.ModuleType('og_image')
        fake_og.main = lambda slugs: made.extend(slugs)
        parts = self.write_parts('blog-test', META)
        with mock.patch.dict(sys.modules, {'og_image': fake_og}):
            self.run_main('blog-test', '--parts', parts, '--blog')
        self.assertEqual(made, ['blog-test'])
        self.assertIn('class="article-cover"', self.read('blog-test.html'))
        self.assertIn('href="blog-test.html"', self.read('blog.html'))


if __name__ == '__main__':
    unittest.main()
