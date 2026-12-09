'use strict';
/* js/i18n.js: which language version a visitor is sent to. */

const test = require('node:test');
const assert = require('node:assert/strict');
const h = require('./harness');

const VERSIONS = {
    hr: 'https://rdd.software/pricing.html',
    en: 'https://rdd.software/en/pricing.html',
    it: 'https://rdd.software/it/pricing.html',
    de: 'https://rdd.software/de/pricing.html',
    'x-default': 'https://rdd.software/en/pricing.html',
};

function page(options) {
    const o = Object.assign({ lang: 'hr', stored: {}, userAgent: 'Mozilla/5.0 Firefox/130.0', country: null, languages: [],
        hreflang: true, search: '', hash: '' }, options);
    const html = h.htmlElement(o.lang, o.htmlAttrs);
    const links = o.hreflang ? Object.entries(VERSIONS).map(([lang, href]) => {
        const link = h.element('link', { rel: 'alternate', hreflang: lang });
        link.href = href;
        return link;
    }) : [];
    const buttons = o.buttons || [];
    const document = h.eventTarget({
        documentElement: html,
        title: '',
        querySelectorAll(selector) {
            if (selector === 'link[rel="alternate"][hreflang]') return links;
            if (selector === '[data-set-lang]') return buttons;
            if (selector === '.lang-menu.is-open') return [];
            throw new Error('unexpected selector ' + selector);
        },
    });
    const replaced = [];
    const fetches = [];
    const storage = o.storage || new h.FakeStorage(o.stored);
    const fetch = function (url, init) {
        fetches.push(url);
        assert.equal(init.credentials, 'omit');
        if (o.country instanceof Error) return Promise.reject(o.country);
        if (o.country === 500) return Promise.resolve({ ok: false, text: () => Promise.resolve('') });
        return Promise.resolve({ ok: true, text: () => Promise.resolve(o.country) });
    };
    const ctx = h.run('i18n.js', {
        document: document,
        localStorage: storage,
        navigator: { userAgent: o.userAgent, languages: o.languages, language: o.languages[0] },
        location: { search: o.search, hash: o.hash, replace(url) { replaced.push(url); } },
        fetch: fetch,
        AbortController: AbortController,
        CustomEvent: function (type, init) { this.type = type; this.detail = init && init.detail; },
    });
    return { ctx, html, document, replaced, fetches, storage };
}

test('a language picked earlier sends the visitor from the Croatian page to it', () => {
    const p = page({ stored: { 'rdd-lang': 'de' }, search: '?a=1', hash: '#web' });
    assert.deepEqual(p.replaced, ['/de/pricing.html?a=1#web']);
    assert.deepEqual(p.fetches, []);
});

test('a visitor who picked Croatian stays on the Croatian page', () => {
    const p = page({ stored: { 'rdd-lang': 'hr' } });
    assert.deepEqual(p.replaced, []);
    assert.deepEqual(p.fetches, []);
});

test('an /en/, /it/ or /de/ address is never redirected', () => {
    for (const lang of ['en', 'it', 'de']) {
        const p = page({ lang: lang, stored: { 'rdd-lang': 'hr', 'rdd-lang-geo': 'hr' } });
        assert.deepEqual(p.replaced, [], lang);
        assert.deepEqual(p.fetches, [], lang);
    }
});

test('search engine crawlers are never redirected nor geolocated', () => {
    for (const ua of ['Googlebot/2.1', 'Mozilla/5.0 (compatible; bingbot/2.0)', 'Chrome-Lighthouse', 'facebookexternalhit/1.1']) {
        const p = page({ userAgent: ua, stored: { 'rdd-lang': 'en' } });
        assert.deepEqual(p.replaced, [], ua);
        assert.deepEqual(p.fetches, [], ua);
    }
});

test('the remembered country language is used without asking again', () => {
    const p = page({ stored: { 'rdd-lang-geo': 'it' } });
    assert.deepEqual(p.replaced, ['/it/pricing.html']);
    assert.deepEqual(p.fetches, []);
});

test('a picked language wins over the country language', () => {
    const p = page({ stored: { 'rdd-lang': 'en', 'rdd-lang-geo': 'de' } });
    assert.deepEqual(p.replaced, ['/en/pricing.html']);
});

test('unsupported stored values are ignored and the country is looked up', async () => {
    const p = page({ stored: { 'rdd-lang': 'fr', 'rdd-lang-geo': 'xx' }, country: 'AT' });
    assert.equal(p.fetches.length, 1);
    await h.flush();
    assert.deepEqual(p.replaced, ['/de/pricing.html']);
});

const COUNTRIES = [
    ['HR', 'hr'], ['BA', 'hr'], ['IT', 'it'], ['SM', 'it'], ['VA', 'it'],
    ['DE', 'de'], ['AT', 'de'], ['CH', 'de'], ['LI', 'de'], ['US', 'en'], ['SI', 'en'], ['FR', 'en'],
];

for (const [country, lang] of COUNTRIES) {
    test('first visit from ' + country + ' gets the ' + lang + ' version', async () => {
        const p = page({ country: country });
        assert.ok(p.html.classList.contains('i18n-pending'), 'page stays hidden while the country is looked up');
        await h.flush();
        assert.equal(p.storage.getItem('rdd-lang-geo'), lang);
        if (lang === 'hr') {
            assert.deepEqual(p.replaced, []);
            assert.ok(!p.html.classList.contains('i18n-pending'), 'page is shown again');
        } else {
            assert.deepEqual(p.replaced, [new URL(VERSIONS[lang]).pathname]);
        }
    });
}

test('the country code answer is trimmed and case-insensitive', async () => {
    const p = page({ country: ' at\n' });
    await h.flush();
    assert.deepEqual(p.replaced, ['/de/pricing.html']);
});

test('a failed lookup falls back to English without remembering anything', async () => {
    for (const failure of [500, new Error('offline')]) {
        const p = page({ country: failure });
        await h.flush();
        assert.equal(p.storage.getItem('rdd-lang-geo'), null);
        assert.deepEqual(p.replaced, ['/en/pricing.html']);
    }
});

test('a failed lookup uses the browser language before English', async () => {
    const stay = page({ country: new Error('blocked'), languages: ['hr-HR', 'en-US'] });
    await h.flush();
    assert.deepEqual(stay.replaced, []);
    assert.equal(stay.storage.getItem('rdd-lang-geo'), null);

    const de = page({ country: new Error('blocked'), languages: ['fr-FR', 'de-AT'] });
    await h.flush();
    assert.deepEqual(de.replaced, ['/de/pricing.html']);

    const other = page({ country: new Error('blocked'), languages: ['fr-FR'] });
    await h.flush();
    assert.deepEqual(other.replaced, ['/en/pricing.html']);
});

test('blocked storage does not break the page', async () => {
    const p = page({ storage: new h.BrokenStorage(), country: 'IT' });
    await h.flush();
    assert.deepEqual(p.replaced, ['/it/pricing.html']);
});

test('clicking the language switcher remembers the choice', () => {
    const p = page({ lang: 'en' });
    const link = h.element('a', { 'data-set-lang': 'it', href: '../it/pricing.html' });
    const span = h.element('span', {}, link);
    p.document.dispatch('click', { target: span });
    assert.equal(p.storage.getItem('rdd-lang'), 'it');
});

test('404 page (all languages side by side) switches in place', async () => {
    const buttons = h.LANGS.map((l) => h.element('button', { 'data-set-lang': l }));
    const p = page({ hreflang: false, stored: { 'rdd-lang': 'it' }, buttons: buttons,
        htmlAttrs: { 'data-title-it': 'Pagina non trovata', 'data-title-de': 'Seite nicht gefunden' } });
    assert.equal(p.html.getAttribute('lang'), 'it');
    const events = [];
    p.document.addEventListener('rdd:langchange', (e) => events.push(e.detail));
    p.document.dispatch('DOMContentLoaded');
    assert.equal(p.document.title, 'Pagina non trovata');
    assert.equal(buttons[2].getAttribute('aria-pressed'), 'true');
    assert.equal(buttons[0].getAttribute('aria-pressed'), 'false');

    p.document.dispatch('click', { target: buttons[3] });
    assert.equal(p.html.getAttribute('lang'), 'de');
    assert.equal(p.document.title, 'Seite nicht gefunden');
    assert.equal(p.storage.getItem('rdd-lang'), 'de');
    assert.deepEqual(events, ['it', 'de']);
    assert.deepEqual(p.replaced, []);
});

test('404 page on a first visit shows the country language', async () => {
    const p = page({ hreflang: false, country: 'DE' });
    assert.equal(p.html.getAttribute('lang'), 'en');
    await h.flush();
    assert.equal(p.html.getAttribute('lang'), 'de');
    assert.ok(!p.html.classList.contains('i18n-pending'));
});

test('the country table only uses languages the site has', () => {
    const table = h.extractConst(h.read('js', 'i18n.js'), 'COUNTRY_LANG');
    for (const [country, lang] of Object.entries(table)) {
        assert.match(country, /^[A-Z]{2}$/);
        assert.ok(h.LANGS.includes(lang), country + ' -> ' + lang);
    }
});
