"""tools/linkedin_post.py: the post text, escaping, API version and the
requests it would send. Every network call is replaced by a fake; no
real token is used."""

import contextlib
import datetime
import html
import io
import json
import os
import re
import tempfile
import types
import unittest
import urllib.error
from unittest import mock

import support
import linkedin_post

ARTICLE = {
    'title': 'Naslov (test) #1',
    'description': 'Kratki opis s [zagradama] i *zvjezdicom*.',
    'url': 'https://rdd.software/blog-example.html',
    'image': '',
    'image_url': 'https://example.com/image.jpg',
}


def setUpModule():
    support.ignore_resource_warnings()


class FakeResponse:
    def __init__(self, body='{}', headers=None):
        self.body = body.encode()
        self.headers = headers or {}

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class ArticleTest(unittest.TestCase):

    def setUp(self):
        self.env = mock.patch.dict(os.environ, {}, clear=False)
        self.env.start()
        os.environ.pop('GITHUB_REPOSITORY', None)

    def tearDown(self):
        self.env.stop()

    def test_every_blog_article_can_be_shared(self):
        slugs = [p[:-5] for p in support.src_pages() if p.startswith('blog-')]
        self.assertTrue(slugs)
        for slug in slugs:
            a = linkedin_post.article(slug)
            self.assertTrue(a['title'] and '<' not in a['title'], slug)
            self.assertTrue(a['description'] and '<' not in a['description'], slug)
            self.assertEqual(a['url'], 'https://rdd.software/%s.html' % slug)
            self.assertTrue(os.path.exists(a['image']), a['image'])

    def test_description_is_the_croatian_excerpt_from_the_blog_list(self):
        blog = support.read('src', 'blog.html')
        hr = blog[blog.index('<div class="page-body" data-lang="hr">'):blog.index('<div class="page-body" data-lang="en">')]
        slug, excerpt = re.search(r'<h2 class="blog-list__title"><a href="([^"]+)\.html">.*?'
                                  r'<p class="blog-list__excerpt">(.*?)</p>', hr, re.S).groups()
        expected = html.unescape(re.sub(r'<[^>]+>', '', excerpt)).strip()
        self.assertEqual(linkedin_post.article(slug)['description'], expected)

    def test_image_url_uses_the_repository_from_the_environment(self):
        slug = [p[:-5] for p in support.src_pages() if p.startswith('blog-')][0]
        os.environ['GITHUB_REPOSITORY'] = 'example/site'
        a = linkedin_post.article(slug)
        self.assertEqual(a['image_url'],
                         'https://github.com/example/site/blob/master/images/og/%s-hr.jpg?raw=true' % slug)

    def test_missing_article_fails(self):
        with self.assertRaises(OSError):
            linkedin_post.article('blog-does-not-exist')


class TextTest(unittest.TestCase):

    def test_post_text_has_title_description_and_link(self):
        self.assertEqual(linkedin_post.post_text(ARTICLE),
                         'Naslov (test) #1\n\nKratki opis s [zagradama] i *zvjezdicom*.\n\n'
                         'Pročitajte cijeli članak: https://rdd.software/blog-example.html')

    def test_little_text_escapes_linkedin_markup_characters(self):
        self.assertEqual(linkedin_post.little_text('a (b) [c] {d} <e> #f *g* _h_ ~i~ @j |k| \\l'),
                         r'a \(b\) \[c\] \{d\} \<e\> \#f \*g\* \_h\_ \~i\~ \@j \|k\| \\l')

    def test_little_text_leaves_ordinary_text_alone(self):
        text = 'Pročitajte članak: https://rdd.software/blog-x.html, 1.000 € - 50%!'
        self.assertEqual(linkedin_post.little_text(text), text)


class ApiVersionTest(unittest.TestCase):

    def version_on(self, day):
        class FixedDate(datetime.date):
            @classmethod
            def today(cls):
                return cls(day.year, day.month, day.day)
        fake = types.SimpleNamespace(date=FixedDate, timedelta=datetime.timedelta)
        with mock.patch.object(linkedin_post, 'datetime', fake), mock.patch.dict(os.environ, {'LINKEDIN_VERSION': ''}):
            return linkedin_post.api_version()

    def test_version_is_about_two_months_back(self):
        self.assertEqual(self.version_on(datetime.date(2026, 12, 9)), '202610')
        self.assertEqual(self.version_on(datetime.date(2026, 12, 31)), '202610')

    def test_version_crosses_the_year_boundary(self):
        self.assertEqual(self.version_on(datetime.date(2027, 1, 15)), '202611')
        self.assertEqual(self.version_on(datetime.date(2027, 2, 1)), '202612')

    def test_environment_variable_overrides_the_version(self):
        with mock.patch.dict(os.environ, {'LINKEDIN_VERSION': '202501'}):
            self.assertEqual(linkedin_post.api_version(), '202501')


class PostToLinkedInTest(unittest.TestCase):

    def test_uploads_the_image_then_posts_with_escaped_commentary(self):
        requests = []

        def fake_urlopen(request, timeout=None):
            requests.append(request)
            if 'initializeUpload' in request.full_url:
                return FakeResponse(json.dumps({'value': {'uploadUrl': 'https://example.com/upload',
                                                          'image': 'urn:li:image:1'}}))
            if request.full_url.endswith('/posts'):
                return FakeResponse('', {'x-restli-id': 'urn:li:share:42'})
            return FakeResponse('')

        # A closed file in a temporary folder: Windows will not let the code
        # open a NamedTemporaryFile a second time while the test holds it.
        with tempfile.TemporaryDirectory() as folder:
            image = os.path.join(folder, 'image.jpg')
            with open(image, 'wb') as f:
                f.write(b'\xff\xd8 fake jpeg')
            a = dict(ARTICLE, image=image)
            with mock.patch.object(linkedin_post.urllib.request, 'urlopen', fake_urlopen), \
                    mock.patch.dict(os.environ, {'LINKEDIN_VERSION': '202601'}):
                post_id = linkedin_post.post_to_linkedin(a, 'dummy-token', '123')

        self.assertEqual(post_id, 'urn:li:share:42')
        init, upload, post = requests
        self.assertEqual(init.get_method(), 'POST')
        self.assertEqual(init.get_header('Authorization'), 'Bearer dummy-token')
        self.assertEqual(init.get_header('Linkedin-version'), '202601')
        self.assertEqual(json.loads(init.data)['initializeUploadRequest']['owner'], 'urn:li:organization:123')
        self.assertEqual((upload.get_method(), upload.full_url), ('PUT', 'https://example.com/upload'))
        self.assertEqual(upload.data, b'\xff\xd8 fake jpeg')
        self.assertEqual(upload.get_header('Content-type'), 'application/octet-stream')
        body = json.loads(post.data)
        self.assertEqual(body['author'], 'urn:li:organization:123')
        self.assertEqual(body['commentary'], linkedin_post.little_text(linkedin_post.post_text(a)))
        self.assertEqual(body['content']['article'],
                         {'source': a['url'], 'title': a['title'], 'description': a['description'],
                          'thumbnail': 'urn:li:image:1'})
        self.assertEqual(body['lifecycleState'], 'PUBLISHED')


class OpenIssueTest(unittest.TestCase):

    def test_issue_mentions_the_owner_and_carries_the_ready_text(self):
        sent = []

        def fake_urlopen(request, timeout=None):
            sent.append(request)
            return FakeResponse(json.dumps({'html_url': 'https://example.com/issues/1'}))

        env = {'GITHUB_REPOSITORY': 'example-owner/site', 'GITHUB_TOKEN': 'dummy'}
        with mock.patch.dict(os.environ, env), mock.patch.dict(os.environ, {}, clear=False), \
                mock.patch.object(linkedin_post.urllib.request, 'urlopen', fake_urlopen), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            os.environ.pop('GITHUB_REPOSITORY_OWNER', None)
            linkedin_post.open_issue(ARTICLE, 'Razlog.')
        request, = sent
        self.assertEqual(request.full_url, 'https://api.github.com/repos/example-owner/site/issues')
        issue = json.loads(request.data)
        self.assertEqual(issue['title'], 'LinkedIn: ' + ARTICLE['title'])
        self.assertTrue(issue['body'].startswith('@example-owner članak **%s**' % ARTICLE['title']))
        self.assertIn('Razlog.', issue['body'])
        self.assertIn('```\n%s\n```' % linkedin_post.post_text(ARTICLE), issue['body'])
        self.assertIn('https://example.com/issues/1', out.getvalue())


class MainTest(unittest.TestCase):

    def run_main(self, env, post_side_effect=None):
        issues, posts = [], []
        with mock.patch.dict(os.environ, env), \
                mock.patch.object(linkedin_post, 'article', lambda slug: dict(ARTICLE, url=slug)), \
                mock.patch.object(linkedin_post, 'open_issue', lambda a, reason: issues.append((a['url'], reason))), \
                mock.patch.object(linkedin_post, 'post_to_linkedin',
                                  lambda a, token, org: posts.append((a['url'], token, org)) or
                                  (post_side_effect and post_side_effect())), \
                contextlib.redirect_stdout(io.StringIO()):
            linkedin_post.main(['blog-a', 'blog-b'])
        return issues, posts

    def test_without_credentials_every_article_becomes_an_issue(self):
        issues, posts = self.run_main({'LINKEDIN_ACCESS_TOKEN': ' ', 'LINKEDIN_ORG_ID': ''})
        self.assertEqual([url for url, _ in issues], ['blog-a', 'blog-b'])
        self.assertEqual(posts, [])
        self.assertIn('nema pristupnih podataka', issues[0][1])

    def test_with_credentials_articles_are_posted(self):
        issues, posts = self.run_main({'LINKEDIN_ACCESS_TOKEN': 'dummy', 'LINKEDIN_ORG_ID': '123'})
        self.assertEqual(issues, [])
        self.assertEqual(posts, [('blog-a', 'dummy', '123'), ('blog-b', 'dummy', '123')])

    def test_expired_token_opens_an_issue_that_says_to_renew_it(self):
        def refuse():
            raise urllib.error.HTTPError('https://example.com', 401, 'Unauthorized', {}, io.BytesIO(b'expired'))
        issues, _ = self.run_main({'LINKEDIN_ACCESS_TOKEN': 'dummy', 'LINKEDIN_ORG_ID': '123'}, refuse)
        self.assertEqual(len(issues), 2)
        self.assertIn('greška 401', issues[0][1])
        self.assertIn('LINKEDIN_ACCESS_TOKEN', issues[0][1])

    def test_other_refusals_do_not_blame_the_token(self):
        def refuse():
            raise urllib.error.HTTPError('https://example.com', 422, 'Bad', {}, io.BytesIO(b'bad'))
        issues, _ = self.run_main({'LINKEDIN_ACCESS_TOKEN': 'dummy', 'LINKEDIN_ORG_ID': '123'}, refuse)
        self.assertIn('greška 422', issues[0][1])
        self.assertNotIn('LINKEDIN_ACCESS_TOKEN', issues[0][1])


if __name__ == '__main__':
    unittest.main()
