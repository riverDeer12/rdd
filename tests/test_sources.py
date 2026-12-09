"""Consistency checks over the real source pages (src/*.html) and the
scripts that depend on their markup. Read-only."""

import os
import re
import unittest
from html.parser import HTMLParser

import support
from support import LANGS

PER_LANGUAGE_ATTRS = ('title', 'description', 'ph', 'alt', 'aria-label', 'label', 'content')


class Tags(HTMLParser):
    """Start tags with their attributes, in document order."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    handle_startendtag = handle_starttag


class SourcePagesTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.pages = {page: support.read('src', page) for page in support.src_pages()}
        cls.tags = {page: Tags(text).tags for page, text in cls.pages.items()}

    def test_there_are_source_pages(self):
        self.assertIn('index.html', self.pages)
        self.assertGreater(len(self.pages), 10)

    def test_every_page_has_a_title_and_description_in_every_language(self):
        for page, text in self.pages.items():
            html_tag = support.html_start_tag(text)
            for lang in LANGS:
                for kind in ('title', 'description'):
                    m = re.search(r'\sdata-%s-%s="([^"]*)"' % (kind, lang), html_tag)
                    self.assertTrue(m and m.group(1).strip(), '%s: <html> has no data-%s-%s' % (page, kind, lang))

    def test_titles_fit_in_search_results(self):
        for page, text in self.pages.items():
            html_tag = support.html_start_tag(text)
            for lang in LANGS:
                title = re.search(r'\sdata-title-%s="([^"]*)"' % lang, html_tag).group(1)
                self.assertLessEqual(len(title), 110, '%s (%s): title is %d characters' % (page, lang, len(title)))

    def test_every_page_has_title_element_and_h1_for_the_breadcrumb(self):
        for page, text in self.pages.items():
            self.assertRegex(text, r'<title>[^<]*</title>', page)
            self.assertRegex(text, r'<h1[^>]*>', page)

    def test_language_markers_only_use_the_four_languages(self):
        for page, tags in self.tags.items():
            for tag, attrs in tags:
                if 'data-lang' in attrs:
                    self.assertIn(attrs['data-lang'], LANGS, '%s: <%s data-lang="%s">' % (page, tag, attrs['data-lang']))

    def test_every_language_has_as_many_blocks_as_the_others(self):
        # a missing translation shows up as one language having fewer data-lang blocks
        for page, tags in self.tags.items():
            counts = {lang: sum(1 for _, a in tags if a.get('data-lang') == lang) for lang in LANGS}
            self.assertEqual(len(set(counts.values())), 1, '%s: data-lang blocks per language %s' % (page, counts))

    def test_translated_attributes_exist_in_all_four_languages(self):
        for page, tags in self.tags.items():
            for tag, attrs in tags:
                if tag == 'html':
                    continue
                for name in PER_LANGUAGE_ATTRS:
                    present = [l for l in LANGS if 'data-%s-%s' % (name, l) in attrs]
                    if present:
                        self.assertEqual(present, LANGS, '%s: <%s> has data-%s only for %s' % (page, tag, name, present))
                        for l in LANGS:
                            self.assertTrue(attrs['data-%s-%s' % (name, l)].strip(),
                                            '%s: <%s> empty data-%s-%s' % (page, tag, name, l))

    def test_language_switcher_offers_every_language(self):
        for page, tags in self.tags.items():
            targets = [a['data-set-lang'] for t, a in tags if t == 'button' and 'data-set-lang' in a]
            self.assertTrue(targets, '%s: no language switcher' % page)
            for lang in LANGS:
                self.assertIn(lang, targets, '%s: switcher has no %s' % (page, lang))

    def test_internal_links_point_to_existing_pages_and_anchors(self):
        pages = set(self.pages)
        ids = {page: {a['id'] for _, a in tags if a.get('id')} for page, tags in self.tags.items()}
        for page, tags in self.tags.items():
            for tag, attrs in tags:
                href = attrs.get('href')
                if tag != 'a' or not href or re.match(r'^([a-z][a-z0-9+.-]*:|//|/)', href, re.I):
                    continue
                target, _, anchor = href.partition('#')
                target = target.split('?')[0]
                if target and not target.endswith('.html'):
                    self.assertTrue(os.path.exists(os.path.join(support.REPO, target)), '%s: %s' % (page, href))
                    continue
                target = target or page
                self.assertIn(target, pages, '%s links to missing %s' % (page, href))
                if anchor and anchor != '0':
                    self.assertIn(anchor, ids[target], '%s: no id "%s" in %s' % (page, anchor, target))

    def test_local_scripts_and_styles_exist(self):
        for page, tags in self.tags.items():
            for tag, attrs in tags:
                url = attrs.get('src') if tag in ('script', 'img', 'source') else (
                    attrs.get('href') if tag == 'link' else None)
                if not url or re.match(r'^([a-z][a-z0-9+.-]*:|//)', url, re.I):
                    continue
                path = os.path.join(support.REPO, url.split('?')[0].split('#')[0])
                self.assertTrue(os.path.exists(path), '%s: missing %s' % (page, url))


class BlogSourcesTest(unittest.TestCase):

    def setUp(self):
        self.blog = support.read('src', 'blog.html')
        self.articles = [p[:-5] for p in support.src_pages() if p.startswith('blog-')]

    def block(self, lang):
        start = self.blog.index('<div class="page-body" data-lang="%s">' % lang)
        return self.blog[start:self.blog.index('</ul>', start)]

    def test_every_article_is_listed_on_the_blog_in_every_language(self):
        for lang in LANGS:
            block = self.block(lang)
            for slug in self.articles:
                self.assertIn('<h2 class="blog-list__title"><a href="%s.html">' % slug, block,
                              '%s is not on the %s blog list' % (slug, lang))

    def test_blog_list_only_links_to_existing_articles(self):
        for lang in LANGS:
            for slug in re.findall(r'<h2 class="blog-list__title"><a href="([^"]+)\.html">', self.block(lang)):
                self.assertIn(slug, self.articles, lang)

    def test_every_article_has_its_share_images(self):
        for slug in self.articles:
            for lang in LANGS:
                for ext in ('jpg', 'webp'):
                    path = os.path.join(support.REPO, 'images', 'og', '%s-%s.%s' % (slug, lang, ext))
                    self.assertTrue(os.path.exists(path), path)

    def test_every_article_has_a_title_per_language_for_linkedin_and_share_images(self):
        for slug in self.articles:
            text = support.read('src', slug + '.html')
            for lang in LANGS:
                self.assertRegex(text, r'<h1 class="article-title" data-lang="%s">' % lang, slug)


class ScriptMarkupTest(unittest.TestCase):
    """The ids and form fields a script looks up exist on the pages that load it."""

    SCRIPT_IDS = {
        'estimate.js': ['estimate-form', 'estimate-price', 'estimate-meta', 'estimate-send'],
        'calc-demo.js': ['calc-form', 'calc-area', 'calc-area-range', 'calc-price', 'calc-meta', 'calc-send'],
        'contact.js': ['contact-form', 'cf-status'],
        'booking.js': ['cal-open', 'cal-inline', 'contact-form'],
    }

    def pages_loading(self, script):
        return [p for p in support.src_pages()
                if re.search(r'<script src="js/%s[?"]' % re.escape(script), support.read('src', p))]

    def test_every_id_a_script_uses_is_listed_here(self):
        # keeps SCRIPT_IDS honest when a script starts using another element
        for script, expected in self.SCRIPT_IDS.items():
            used = re.findall(r"getElementById\('([^']+)'\)", support.read('js', script))
            self.assertEqual(sorted(set(used)), sorted(expected), script)

    def test_pages_loading_a_script_have_its_elements(self):
        for script, ids in self.SCRIPT_IDS.items():
            pages = self.pages_loading(script)
            self.assertTrue(pages, '%s is not loaded anywhere' % script)
            for page in pages:
                present = support.ids_in(support.read('src', page))
                for id_ in ids:
                    self.assertIn(id_, present, '%s loads %s but has no #%s' % (page, script, id_))

    def test_contact_form_has_every_field_contact_js_reads(self):
        index = support.read('src', 'index.html')
        form = index[index.index('id="contact-form"'):index.index('</form>', index.index('id="contact-form"'))]
        names = set(re.findall(r'\sname="([^"]+)"', form))
        used = set(re.findall(r"namedItem\('([^']+)'\)", support.read('js', 'contact.js')))
        self.assertTrue(used)
        self.assertLessEqual(used, names)

    def test_estimate_inputs_on_the_price_list_have_a_price_in_estimate_js(self):
        page = support.read('src', 'pricing.html')
        js = support.read('js', 'estimate.js')
        tables = {'type': 'PROJECTS', 'scope': 'SCOPE', 'identity': 'IDENTITY', 'extra': 'EXTRAS'}
        for name, table in tables.items():
            values = re.findall(r'<input type="(?:radio|checkbox)" name="%s" value="([^"]+)"' % name, page)
            self.assertTrue(values, name)
            body = js[js.index('const %s = {' % table):]
            body = body[:body.index('};')]
            keys = re.findall(r'^\s*(\w+):', body, re.M)
            self.assertEqual(sorted(values), sorted(keys), '%s inputs vs %s in estimate.js' % (name, table))

    def test_calculator_inputs_have_rates_in_calc_demo_js(self):
        page = support.read('src', 'price-calculator.html')
        js = support.read('js', 'calc-demo.js')
        kinds = re.findall(r'<input type="radio" name="kind" value="([^"]+)"', page)
        body = js[js.index('const RATES = {'):]
        rates = re.findall(r'^\s*(\w+):', body[:body.index('};')], re.M)
        self.assertEqual(sorted(kinds), sorted(rates))
        self.assertIn('name="windows"', page)

    def test_every_script_reference_points_to_an_existing_file(self):
        for page in support.src_pages():
            for script in re.findall(r'<script src="(js/[^"?]+)', support.read('src', page)):
                self.assertTrue(os.path.exists(os.path.join(support.REPO, script)), '%s: %s' % (page, script))


if __name__ == '__main__':
    unittest.main()
