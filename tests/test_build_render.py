"""tools/build.py: turning one multilingual source page into one page per
language (render), the blog's "read next" list and the author links."""

import re
import unittest

import support
import build

def setUpModule():
    support.ignore_resource_warnings()


PAGES = ['index.html', 'pricing.html', 'blog.html']

SOURCE = '''<!DOCTYPE html>
<html class="no-js" lang="hr"
      data-title-hr="Cjenik" data-title-en="Pricing" data-title-it="Prezzi" data-title-de="Preise"
      data-description-hr="Opis" data-description-en="Description" data-description-it="Descrizione" data-description-de="Beschreibung">
<head>
    <title>Cjenik</title>
    <meta property="og:image" content="x" data-content-hr="hr.jpg" data-content-en="en.jpg" data-content-it="it.jpg" data-content-de="de.jpg">
    <link rel="stylesheet" href="css/styles.css?v=5">
</head>
<body>
    <div class="lang-switch"><button class="lang-switch__btn" data-set-lang="hr">HR</button><button class="lang-switch__btn" data-set-lang="en">EN</button><button class="lang-switch__btn" data-set-lang="it">IT</button><button class="lang-switch__btn" data-set-lang="de">DE</button></div>
    <h1><span data-lang="hr">Naslov</span><span data-lang="en">Title</span><span data-lang="it">Titolo</span><span data-lang="de">Titel</span></h1>
    <p data-lang="hr">Hrvatski odlomak</p>
    <p data-lang="en">English paragraph</p>
    <p data-lang="it">Paragrafo italiano</p>
    <p data-lang="de">Deutscher Absatz</p>
    <img src="images/a.png" srcset="images/a.png 1x, images/a@2x.png 2x" data-alt-hr="slika" data-alt-en="picture" data-alt-it="immagine" data-alt-de="Bild">
    <input data-ph-hr="Ime" data-ph-en="Name" data-ph-it="Nome" data-ph-de="Name">
    <select><option value="a" data-label-hr="Da" data-label-en="Yes" data-label-it="Sì" data-label-de="Ja">Da</option></select>
    <a href="pricing.html#web">prices</a> <a href="index.html">home</a> <a href="https://example.com/">ext</a>
    <a href="mailto:info@example.com">mail</a> <a href="#top">top</a> <a href="/robots.txt">robots</a>
    <a href="RDD_cjenik_price_list.csv">csv</a>
    <button type="button" data-aria-label-hr="Zatvori" data-aria-label-en="Close" data-aria-label-it="Chiudi" data-aria-label-de="Schließen">x</button>
</body>
</html>
'''


class RenderTest(unittest.TestCase):

    def render(self, lang):
        return build.render(SOURCE, 'pricing.html', lang, PAGES)

    def test_only_the_pages_language_is_kept(self):
        out = self.render('it')
        self.assertIn('Paragrafo italiano', out)
        self.assertIn('Titolo', out)
        for other in ('Hrvatski odlomak', 'English paragraph', 'Deutscher Absatz', 'Naslov', 'Titel'):
            self.assertNotIn(other, out)

    def test_removed_block_elements_leave_no_empty_lines(self):
        out = self.render('en')
        self.assertIn('<p data-lang="en">English paragraph</p>\n    <img', out)

    def test_title_description_and_html_lang_follow_the_language(self):
        out = self.render('de')
        self.assertIn('<title>Preise</title>', out)
        self.assertIn('<meta name="description" content="Beschreibung">', out)
        self.assertRegex(out, r'<html class="no-js" lang="de"\s*>')
        self.assertNotRegex(out, r'data-(title|description)-(hr|en|it|de)=')

    def test_canonical_hreflang_and_og_tags(self):
        out = self.render('en')
        self.assertIn('<link rel="canonical" href="https://rdd.software/en/pricing.html">', out)
        for lang, url in (('hr', 'https://rdd.software/pricing.html'),
                          ('en', 'https://rdd.software/en/pricing.html'),
                          ('it', 'https://rdd.software/it/pricing.html'),
                          ('de', 'https://rdd.software/de/pricing.html'),
                          ('x-default', 'https://rdd.software/en/pricing.html')):
            self.assertIn('<link rel="alternate" hreflang="%s" href="%s">' % (lang, url), out)
        self.assertIn('<meta property="og:locale" content="en_GB">', out)
        self.assertIn('href="https://rdd.software/en/feed.xml"', out)

    def test_per_language_attributes_become_plain_attributes(self):
        out = self.render('de')
        self.assertIn('alt="Bild"', out)
        self.assertIn('placeholder="Name"', out)
        self.assertIn('aria-label="Schließen"', out)
        self.assertIn('content="de.jpg"', out)
        self.assertIn('<option value="a">Ja</option>', out)
        self.assertNotRegex(out, r'data-(alt|ph|label|aria-label|content)-(hr|en|it|de)=')

    def test_croatian_urls_are_left_alone(self):
        out = self.render('hr')
        self.assertIn('href="css/styles.css?v=5"', out)
        self.assertIn('src="images/a.png"', out)
        self.assertIn('<a href="pricing.html#web">', out)

    def test_assets_point_back_to_the_root_from_language_folders(self):
        out = self.render('it')
        self.assertIn('href="../css/styles.css?v=5"', out)
        self.assertIn('src="../images/a.png"', out)
        self.assertIn('srcset="../images/a.png 1x, ../images/a@2x.png 2x"', out)
        self.assertIn('href="../RDD_cjenik_price_list.csv"', out)

    def test_links_to_pages_stay_inside_the_language_folder(self):
        out = self.render('it')
        self.assertIn('<a href="pricing.html#web">', out)
        self.assertIn('<a href="index.html">', out)

    def test_absolute_anchor_mail_and_root_urls_are_not_rewritten(self):
        out = self.render('en')
        for url in ('https://example.com/', 'mailto:info@example.com', '#top', '/robots.txt'):
            self.assertIn('href="%s"' % url, out)

    def test_language_buttons_become_links_to_the_other_versions(self):
        out = self.render('en')
        self.assertIn('<a class="lang-switch__btn" href="../pricing.html" hreflang="hr" lang="hr" data-set-lang="hr">HR</a>', out)
        self.assertIn('<a class="lang-switch__btn is-active" href="../en/pricing.html" hreflang="en" lang="en" '
                      'data-set-lang="en" aria-current="page">EN</a>', out)
        self.assertNotIn('<button class="lang-switch__btn"', out)

    def test_generated_notice_follows_the_doctype(self):
        self.assertTrue(self.render('hr').startswith(
            '<!DOCTYPE html>\n<!-- Generated by tools/build.py from src/pricing.html'))

    def test_missing_title_for_a_language_is_an_error(self):
        broken = SOURCE.replace(' data-title-it="Prezzi"', '')
        with self.assertRaisesRegex(ValueError, 'data-title-it'):
            build.render(broken, 'pricing.html', 'it', PAGES)
        build.render(broken, 'pricing.html', 'en', PAGES)    # other languages still build

    def test_nested_language_elements_inside_a_removed_one_are_not_edited_twice(self):
        src = SOURCE.replace('<p data-lang="en">English paragraph</p>',
                             '<div data-lang="en"><span data-lang="en">a</span><img data-alt-en="b"></div>')
        out = build.render(src, 'pricing.html', 'hr', PAGES)
        self.assertNotIn('data-lang="en"', out)


class RenderRealSourcesTest(unittest.TestCase):
    """Every page in src/ builds in every language (in memory, nothing written)."""

    @classmethod
    def setUpClass(cls):
        cls.pages = support.src_pages()
        cls.out = {}
        for page in cls.pages:
            text = support.read('src', page).replace('\r\n', '\n')
            for lang in support.LANGS:
                out = build.render(text, page, lang, cls.pages)
                out = build.project_data(build.read_next(build.breadcrumbs(out, page, lang), page, lang), page, lang)
                cls.out[page, lang] = build.author_links(out, page, lang)

    def test_no_other_language_is_left_in_any_page(self):
        for (page, lang), out in self.out.items():
            others = set(re.findall(r'data-lang="(\w+)"', out)) - {lang}
            self.assertFalse(others, '%s (%s) still has data-lang %s' % (page, lang, sorted(others)))

    def test_no_per_language_attribute_is_left_in_any_page(self):
        pattern = r'\sdata-(?:title|description|ph|alt|aria-label|label|content)-(?:hr|en|it|de)="'
        for (page, lang), out in self.out.items():
            self.assertNotRegex(out, pattern, '%s (%s)' % (page, lang))

    def test_every_page_has_exactly_one_title_and_canonical(self):
        for (page, lang), out in self.out.items():
            self.assertEqual(len(re.findall(r'<title>[^<]+</title>', out)), 1, page)
            canonical = re.findall(r'<link rel="canonical" href="([^"]+)">', out)
            self.assertEqual(canonical, [build.page_url(page, lang)], '%s (%s)' % (page, lang))

    def test_every_page_except_home_has_a_breadcrumb(self):
        for (page, lang), out in self.out.items():
            count = out.count('<nav class="breadcrumb"')
            self.assertEqual(count, 0 if page == 'index.html' else 1, '%s (%s)' % (page, lang))

    def test_titles_and_descriptions_differ_between_languages(self):
        for page in self.pages:
            titles = {re.search(r'<title>([^<]+)</title>', self.out[page, l]).group(1) for l in support.LANGS}
            descriptions = {re.search(r'<meta name="description" content="([^"]*)">', self.out[page, l]).group(1)
                            for l in support.LANGS}
            self.assertGreater(len(descriptions), 1, '%s: same description in every language' % page)
            self.assertTrue(all(titles), page)


class BlogListTest(unittest.TestCase):

    def test_blog_articles_are_newest_first_in_every_language(self):
        dates = {}
        blog = support.read('src', 'blog.html')
        for lang in support.LANGS:
            start = blog.index('<div class="page-body" data-lang="%s">' % lang)
            items = build.ITEM.findall(blog[start:blog.index('</ul>', start)])
            self.assertTrue(items, lang)
            dates[lang] = [(d, s) for d, s, _, _ in items]
            self.assertEqual([d for d, _ in dates[lang]], sorted((d for d, _ in dates[lang]), reverse=True), lang)
        self.assertEqual(dates['en'], dates['hr'])
        self.assertEqual(dates['it'], dates['hr'])
        self.assertEqual(dates['de'], dates['hr'])

    def test_blog_articles_returns_slugs_without_extension(self):
        articles = build.blog_articles('en')
        self.assertTrue(articles)
        for slug, title in articles:
            self.assertTrue(slug.startswith('blog-') and not slug.endswith('.html'), slug)
            self.assertTrue(title)


ARTICLE = '''<html><head></head><body>
<article class="article">
    <ul class="page-related">
        <li><a href="blog-old.html">Old &rarr;</a></li>
    </ul>
</article></body></html>'''


class ReadNextTest(unittest.TestCase):

    def setUp(self):
        self.newest = build.blog_articles('en')[0]

    def test_newest_other_article_is_added_first(self):
        out = build.read_next(ARTICLE, 'blog-old.html', 'en')
        item = '<li><a href="%s.html">%s &rarr;</a></li>\n        <li><a href="blog-old.html">' % self.newest
        self.assertIn(item, out)

    def test_newest_article_links_to_the_one_after_it_not_to_itself(self):
        second = build.blog_articles('en')[1]
        out = build.read_next(ARTICLE, self.newest[0] + '.html', 'en')
        self.assertNotIn('href="%s.html"' % self.newest[0], out)
        self.assertIn('href="%s.html"' % second[0], out)

    def test_already_listed_article_is_not_added_twice(self):
        page = ARTICLE.replace('blog-old.html">Old', '%s.html">Newest' % self.newest[0])
        self.assertEqual(build.read_next(page, 'blog-x.html', 'en'), page)

    def test_non_blog_pages_are_unchanged(self):
        self.assertEqual(build.read_next(ARTICLE, 'pricing.html', 'en'), ARTICLE)


class AuthorLinksTest(unittest.TestCase):

    def test_author_name_in_article_meta_links_to_the_author_page(self):
        page = '<p class="article-meta"><time>1</time><span>%s</span></p>' % build.AUTHOR
        out = build.author_links(page, 'blog-x.html', 'en')
        self.assertIn(build.AUTHOR_LINK, out)
        self.assertNotIn('<span>%s</span>' % build.AUTHOR, out)

    def test_author_page_lists_every_article(self):
        page = '<main>\n    <!-- articles: filled in by tools/build.py -->\n</main>'
        out = build.author_links(page, 'author.html', 'de')
        for slug, _ in build.blog_articles('de'):
            self.assertIn('<a href="%s.html">' % slug, out)
        self.assertNotIn('<!-- articles', out)

    def test_other_pages_are_unchanged(self):
        page = '<p class="article-meta"><span>%s</span></p>' % build.AUTHOR
        self.assertEqual(build.author_links(page, 'pricing.html', 'en'), page)


if __name__ == '__main__':
    unittest.main()
