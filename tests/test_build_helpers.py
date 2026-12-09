"""tools/build.py: URL helpers, attribute helpers and breadcrumbs."""

import json
import re
import unittest

import support  # noqa: F401  (puts tools/ on sys.path)
import build


class PageUrlTest(unittest.TestCase):

    def test_croatian_home_page_is_the_site_root(self):
        self.assertEqual(build.page_url('index.html', 'hr'), 'https://rdd.software/')

    def test_other_languages_live_in_their_folder(self):
        self.assertEqual(build.page_url('index.html', 'en'), 'https://rdd.software/en/')
        self.assertEqual(build.page_url('pricing.html', 'de'), 'https://rdd.software/de/pricing.html')

    def test_croatian_page_has_no_language_prefix(self):
        self.assertEqual(build.page_url('pricing.html', 'hr'), 'https://rdd.software/pricing.html')

    def test_feed_url_per_language(self):
        self.assertEqual(build.feed_url('hr'), 'https://rdd.software/feed.xml')
        self.assertEqual(build.feed_url('it'), 'https://rdd.software/it/feed.xml')


class RelativeUrlTest(unittest.TestCase):

    def test_from_croatian_to_croatian_home_is_dot_slash(self):
        self.assertEqual(build.relative_url('index.html', 'hr', 'hr'), './')

    def test_from_croatian_into_a_language_folder(self):
        self.assertEqual(build.relative_url('pricing.html', 'hr', 'en'), 'en/pricing.html')
        self.assertEqual(build.relative_url('index.html', 'hr', 'de'), 'de/')

    def test_from_a_language_folder_back_to_croatian(self):
        self.assertEqual(build.relative_url('pricing.html', 'en', 'hr'), '../pricing.html')
        self.assertEqual(build.relative_url('index.html', 'it', 'hr'), '../')

    def test_between_two_language_folders(self):
        self.assertEqual(build.relative_url('blog.html', 'en', 'it'), '../it/blog.html')


class AttributeHelpersTest(unittest.TestCase):

    def test_raw_attr_reads_value_without_unescaping(self):
        tag = '<html lang="hr" data-title-en="Tom &amp; Jerry">'
        self.assertEqual(build.raw_attr(tag, 'data-title-en'), 'Tom &amp; Jerry')

    def test_raw_attr_does_not_match_a_longer_attribute_name(self):
        tag = '<meta data-content-en="x">'
        self.assertIsNone(build.raw_attr(tag, 'content'))

    def test_set_attr_replaces_an_existing_value(self):
        self.assertEqual(build.set_attr('<html lang="hr">', 'lang', 'en'), '<html lang="en">')

    def test_set_attr_adds_a_missing_attribute(self):
        self.assertEqual(build.set_attr('<img src="a.png">', 'alt', 'A'), '<img src="a.png" alt="A">')

    def test_set_attr_keeps_self_closing_tags_self_closing(self):
        self.assertEqual(build.set_attr('<meta name="x" />', 'content', 'y'), '<meta name="x" content="y"/>')

    def test_set_attr_value_with_backslashes_is_inserted_literally(self):
        self.assertEqual(build.set_attr('<a title="x">', 'title', r'C:\new'), r'<a title="C:\new">')

    def test_drop_attrs_removes_every_language_variant_only(self):
        tag = '<img data-alt-hr="a" data-alt-en="b" data-alt-it="c" data-alt-de="d" data-alt-fr="e" alt="">'
        self.assertEqual(build.drop_attrs(tag, 'alt'), '<img data-alt-fr="e" alt="">')

    def test_whole_lines_widens_to_the_line_when_alone_on_it(self):
        text = 'a\n    <p data-lang="en">x</p>\nb'
        start = text.index('<p')
        end = text.index('</p>') + 4
        self.assertEqual(build.whole_lines(text, start, end), (2, text.index('b')))

    def test_whole_lines_keeps_inline_ranges_untouched(self):
        text = 'a <span>x</span> b\n'
        start, end = 2, 16
        self.assertEqual(build.whole_lines(text, start, end), (start, end))


class ScannerTest(unittest.TestCase):

    def test_element_offsets_cover_start_and_end_tags(self):
        text = '<div>\n  <p data-lang="en">Hi</p>\n</div>'
        p = [e for e in build.Scanner(text).elements if e.tag == 'p'][0]
        self.assertEqual(text[p.start:p.end], '<p data-lang="en">Hi</p>')
        self.assertEqual(text[p.open_end:p.close_start], 'Hi')

    def test_unclosed_language_element_is_an_error(self):
        with self.assertRaisesRegex(ValueError, 'never closed'):
            build.Scanner('<div><span data-lang="en">open</div>')


class CrumbSectionTest(unittest.TestCase):

    def test_blog_articles_and_author_belong_to_the_blog(self):
        self.assertEqual(build.crumb_section('blog-website-cost.html'), 'blog')
        self.assertEqual(build.crumb_section('author.html'), 'blog')

    def test_blog_list_itself_has_no_section(self):
        self.assertIsNone(build.crumb_section('blog.html'))

    def test_service_pages_belong_to_services(self):
        for page in ('web-development.html', 'maintenance.html', 'apartment-websites.html'):
            self.assertEqual(build.crumb_section(page), 'services', page)

    def test_project_pages_belong_to_projects(self):
        self.assertEqual(build.crumb_section('topple-details.html'), 'projects')

    def test_other_pages_have_no_section(self):
        for page in ('pricing.html', 'privacy.html', 'demos.html', 'services.html'):
            self.assertIsNone(build.crumb_section(page), page)

    def test_every_service_page_exists_in_src(self):
        import support as s
        self.assertLessEqual(build.SERVICES, set(s.src_pages()))


def page_with_h1(h1, main_attrs=''):
    return ('<!DOCTYPE html>\n<html lang="de">\n<head>\n<title>t</title>\n</head>\n<body>\n'
            '<main class="s-content"%s>\n    <div class="row">\n'
            '        <div class="text-pretitle with-line">Pre</div>\n'
            '        <h1 class="page-title">%s</h1>\n    </div>\n</main>\n</body>\n</html>\n'
            % (main_attrs, h1))


def crumb_data(out):
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', out)
    return json.loads(m.group(1))


class BreadcrumbsTest(unittest.TestCase):

    def name(self, h1, page='pricing.html', lang='de'):
        data = crumb_data(build.breadcrumbs(page_with_h1(h1), page, lang))
        return data['itemListElement'][-1]['name']

    def test_hyphen_before_lower_case_word_joins_one_word(self):
        self.assertEqual(self.name('Websites für Ferien-<br>wohnungen'), 'Websites für Ferienwohnungen')

    def test_hyphen_before_capital_keeps_the_compound_hyphen(self):
        self.assertEqual(self.name('Website-<br>Erstellung. <br>'), 'Website-Erstellung')

    def test_soft_hyphen_entity_and_character_are_removed(self):
        self.assertEqual(self.name('Soft&shy;<br>ware'), 'Software')
        self.assertEqual(self.name('Soft\xadware'), 'Software')

    def test_plain_line_break_becomes_a_space(self):
        self.assertEqual(self.name('Our<br>services'), 'Our services')

    def test_tags_entities_and_space_before_punctuation_are_cleaned(self):
        self.assertEqual(self.name('Petro&amp;Bulk <span class="x">Solutions</span> !'), 'Petro&Bulk Solutions!')

    def test_trailing_full_stop_is_dropped(self):
        self.assertEqual(self.name('Naše usluge.'), 'Naše usluge')

    def test_blog_page_is_always_called_blog(self):
        self.assertEqual(self.name('Znanje i savjeti', page='blog.html', lang='hr'), 'Blog')

    def test_demos_page_has_a_fixed_name_per_language(self):
        expected = {'hr': 'Demo primjeri', 'en': 'Demos', 'it': 'Demo', 'de': 'Demos'}
        for lang, name in expected.items():
            self.assertEqual(self.name('Anything', page='demos.html', lang=lang), name)

    def test_home_page_gets_no_breadcrumb(self):
        text = page_with_h1('Home')
        self.assertEqual(build.breadcrumbs(text, 'index.html', 'en'), text)

    def test_page_without_h1_is_an_error(self):
        with self.assertRaisesRegex(ValueError, 'no <h1>'):
            build.breadcrumbs('<html><head></head><body><main></main></body></html>', 'pricing.html', 'en')

    def test_blog_article_trail_is_home_blog_article(self):
        out = build.breadcrumbs(page_with_h1('How much?'), 'blog-website-cost.html', 'en')
        items = crumb_data(out)['itemListElement']
        self.assertEqual([i['name'] for i in items], ['Home', 'Blog', 'How much?'])
        self.assertEqual([i['position'] for i in items], [1, 2, 3])
        self.assertEqual(items[1]['item'], 'https://rdd.software/en/blog.html')
        self.assertEqual(items[2]['item'], 'https://rdd.software/en/blog-website-cost.html')

    def test_project_trail_links_to_the_works_section_of_the_home_page(self):
        out = build.breadcrumbs(page_with_h1('Topple'), 'topple-details.html', 'it')
        items = crumb_data(out)['itemListElement']
        self.assertEqual(items[1], {'@type': 'ListItem', 'position': 2, 'name': 'Progetti',
                                    'item': 'https://rdd.software/it/#works'})
        self.assertIn('<li><a href="./#works">Progetti</a></li>', out)

    def test_visible_trail_is_placed_before_the_pretitle_and_marks_the_current_page(self):
        out = build.breadcrumbs(page_with_h1('Cjenik'), 'pricing.html', 'hr')
        nav = out.index('<nav class="breadcrumb" aria-label="Putanja">')
        self.assertLess(nav, out.index('<div class="text-pretitle'))
        self.assertIn('<li><a href="./">Početna</a></li><li aria-current="page">Cjenik</li>', out)

    def test_trail_goes_to_the_top_of_main_without_a_pretitle(self):
        text = page_with_h1('Rimap').replace('        <div class="text-pretitle with-line">Pre</div>\n', '')
        out = build.breadcrumbs(text, 'rimap-details.html', 'en')
        self.assertIn('<main class="s-content">\n        <nav class="breadcrumb"', out)

    def test_visible_names_are_html_escaped(self):
        out = build.breadcrumbs(page_with_h1('A &lt;b&gt; &amp; c'), 'pricing.html', 'en')
        self.assertIn('<li aria-current="page">A &lt;b&gt; &amp; c</li>', out)
        self.assertEqual(crumb_data(out)['itemListElement'][-1]['name'], 'A <b> & c')

    def test_structured_data_goes_into_head(self):
        out = build.breadcrumbs(page_with_h1('X'), 'pricing.html', 'en')
        self.assertLess(out.index('application/ld+json'), out.index('</head>'))


class ProjectDataTest(unittest.TestCase):

    PAGE = ('<html><head>\n<meta name="description" content="A &amp; B">\n'
            '<meta property="og:image" content="https://example.com/x.jpg">\n</head><body>'
            '<h1>Pulse<span>board</span></h1><p class="project-year">\n 2024</p>'
            '<div class="flex gap-4 project-links">\n<a href="https://example.com/live">live</a></div>'
            '</body></html>')

    def test_only_project_pages_get_project_data(self):
        self.assertEqual(build.project_data(self.PAGE, 'pricing.html', 'en'), self.PAGE)

    def test_project_page_gets_creative_work_data(self):
        out = build.project_data(self.PAGE, 'pulseboard-details.html', 'de')
        data = crumb_data(out)
        self.assertEqual(data['@type'], 'CreativeWork')
        self.assertEqual(data['name'], 'Pulseboard')
        self.assertEqual(data['description'], 'A & B')
        self.assertEqual(data['url'], 'https://rdd.software/de/pulseboard-details.html')
        self.assertEqual(data['inLanguage'], 'de')
        self.assertEqual(data['image'], 'https://example.com/x.jpg')
        self.assertEqual(data['dateCreated'], '2024')
        self.assertEqual(data['sameAs'], 'https://example.com/live')

    def test_optional_fields_are_left_out_when_missing(self):
        page = '<html><head></head><body><h1>X</h1></body></html>'
        data = crumb_data(build.project_data(page, 'x-details.html', 'en'))
        self.assertEqual(data['description'], '')
        for key in ('image', 'dateCreated', 'sameAs'):
            self.assertNotIn(key, data)


if __name__ == '__main__':
    unittest.main()
