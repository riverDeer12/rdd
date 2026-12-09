'use strict';
/* js/consent.js: Google Analytics only after consent, and the events
 * window.rddTrack() sends. */

const test = require('node:test');
const assert = require('node:assert/strict');
const h = require('./harness');

function site(options) {
    const o = Object.assign({ stored: {}, hostname: 'www.example.com', cookies: [] }, options);
    const head = h.element('head');
    const body = h.element('body');
    const written = [];
    const document = h.eventTarget({
        documentElement: h.htmlElement('en'),
        head: head,
        body: body,
        createElement: (tag) => h.element(tag),
    });
    Object.defineProperty(document, 'cookie', {
        get: () => o.cookies.join('; '),
        set: (value) => written.push(value),
    });
    const storage = new h.FakeStorage(o.stored);
    const ctx = h.run('consent.js', { document: document, localStorage: storage, location: { hostname: o.hostname } });
    // gtag() pushes its arguments objects; copy them out of the script's realm
    const events = () => JSON.parse(JSON.stringify(Array.from(ctx.dataLayer || [], (args) => Array.from(args))
        .filter((args) => args[0] === 'event').map((args) => args.slice(1))));
    return {
        ctx, head, body, storage, written, events, document,
        banner: () => body.children.find((el) => el.className === 'consent-banner'),
        analyticsScripts: () => head.children.filter((el) => /googletagmanager\.com\/gtag\/js\?id=G-/.test(el.src || '')),
        click(target) { return document.dispatch('click', { target: target }); },
    };
}

test('without a choice the banner is shown and nothing is loaded or sent', () => {
    const s = site();
    assert.ok(s.banner(), 'banner shown');
    assert.equal(s.banner().hidden, false);
    for (const lang of h.LANGS) assert.match(s.banner().innerHTML, new RegExp('data-lang="' + lang + '"'));
    // absolute privacy links (also right on 404.html at a nested address)
    for (const href of ['/privacy.html', '/en/privacy.html', '/it/privacy.html', '/de/privacy.html']) {
        assert.ok(s.banner().innerHTML.includes('href="' + href + '"'), href);
    }
    assert.doesNotMatch(s.banner().innerHTML, /href="privacy\.html"/);
    // the page here is English, so the banner is named in English
    assert.equal(s.banner().getAttribute('aria-label'), 'Cookies');
    assert.deepEqual(s.analyticsScripts(), []);
    s.ctx.rddTrack('test_event', {});
    assert.equal(s.ctx.dataLayer, undefined);
});

test('after "decline" analytics stay off and no banner is shown', () => {
    const s = site({ stored: { 'rdd-consent': 'denied' } });
    assert.equal(s.banner(), undefined);
    assert.deepEqual(s.analyticsScripts(), []);
    s.ctx.rddTrack('test_event', { a: 1 });
    assert.equal(s.ctx.dataLayer, undefined);
});

test('after "accept" analytics load and events are sent', () => {
    const s = site({ stored: { 'rdd-consent': 'granted' } });
    assert.equal(s.banner(), undefined);
    assert.equal(s.analyticsScripts().length, 1);
    assert.equal(s.analyticsScripts()[0].async, true);
    s.ctx.rddTrack('estimate_sent', { value: 1 });
    s.ctx.rddTrack('guide_open');
    assert.deepEqual(s.events(), [['estimate_sent', { value: 1 }], ['guide_open', {}]]);
});

test('accepting in the banner loads analytics once and remembers it', () => {
    const s = site();
    const accept = h.element('button', { 'data-consent': 'granted' });
    s.click(h.element('span', {}, accept));
    assert.equal(s.storage.getItem('rdd-consent'), 'granted');
    assert.equal(s.banner().hidden, true);
    assert.equal(s.analyticsScripts().length, 1);
    s.click(accept);
    assert.equal(s.analyticsScripts().length, 1, 'not loaded twice');
});

test('declining later stops events and deletes the _ga cookies on every parent domain', () => {
    const s = site({ stored: { 'rdd-consent': 'granted' }, cookies: ['_ga=GA1.1', '_ga_ABC=GS1', 'other=1'] });
    s.click(h.element('a', { 'data-consent-open': '', href: '#0' }));
    assert.equal(s.banner().hidden, false);
    s.click(h.element('button', { 'data-consent': 'denied' }));
    assert.equal(s.storage.getItem('rdd-consent'), 'denied');
    assert.equal(s.ctx['ga-disable-G-LM7LK5FY5W'], true);

    const expired = (name, domain) => name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + domain;
    assert.deepEqual(s.written.sort(), [
        expired('_ga', ''), expired('_ga', '; domain=.example.com'), expired('_ga', '; domain=.www.example.com'),
        expired('_ga_ABC', ''), expired('_ga_ABC', '; domain=.example.com'), expired('_ga_ABC', '; domain=.www.example.com'),
    ].sort());

    s.ctx.rddTrack('after_decline');
    assert.deepEqual(s.events().filter((e) => e[0] === 'after_decline'), []);
});

test('clicks on the way to an enquiry are counted, with consent', () => {
    const s = site({ stored: { 'rdd-consent': 'granted' } });
    const link = (attrs) => s.click(h.element('span', {}, h.element('a', attrs)));
    link({ href: 'mailto:info@example.com' });
    link({ href: 'tel:+385000000' });
    link({ href: 'https://www.linkedin.com/company/example' });
    link({ href: 'index.html#contact', 'data-cta': 'sticky' });
    link({ href: '../index.html#booking' });
    link({ href: 'pricing.html' });
    assert.deepEqual(s.events(), [
        ['contact_click', { method: 'email' }],
        ['contact_click', { method: 'phone' }],
        ['contact_click', { method: 'linkedin' }],
        ['cta_click', { cta: 'enquiry', cta_position: 'sticky' }],
        ['cta_click', { cta: 'booking', cta_position: 'page' }],
    ]);
});

test('the "cookie settings" link opens the banner again', () => {
    const s = site({ stored: { 'rdd-consent': 'denied' } });
    const event = s.click(h.element('a', { 'data-consent-open': '', href: '#0' }));
    assert.ok(event.defaultPrevented);
    assert.equal(s.banner().hidden, false);
});
