'use strict';
/* js/theme.js: light / dark theme from the saved choice or the system. */

const test = require('node:test');
const assert = require('node:assert/strict');
const h = require('./harness');

function themed(options) {
    const o = Object.assign({ stored: {}, systemLight: false }, options);
    const html = h.htmlElement('hr');
    const query = h.eventTarget({ matches: o.systemLight });
    const buttons = [h.element('button', { 'data-toggle-theme': '' }), h.element('button', { 'data-toggle-theme': '' })];
    const document = h.eventTarget({
        documentElement: html,
        querySelectorAll: (sel) => (sel === '[data-toggle-theme]' ? buttons : []),
    });
    const storage = o.storage || new h.FakeStorage(o.stored);
    h.run('theme.js', {
        document: document,
        localStorage: storage,
        matchMedia: o.noMatchMedia ? undefined : (q) => { assert.equal(q, '(prefers-color-scheme: light)'); return query; },
    });
    return {
        theme: () => html.getAttribute('data-theme'),
        query, buttons, document, storage,
        systemChanges(light) { query.matches = light; query.dispatch('change'); },
        click(target) { return document.dispatch('click', { target: target }); },
    };
}

test('the saved theme is used before the page is painted', () => {
    assert.equal(themed({ stored: { 'rdd-theme': 'light' } }).theme(), 'light');
    assert.equal(themed({ stored: { 'rdd-theme': 'dark' }, systemLight: true }).theme(), 'dark');
});

test('without a saved theme the system preference decides, dark by default', () => {
    assert.equal(themed({ systemLight: true }).theme(), 'light');
    assert.equal(themed({ systemLight: false }).theme(), 'dark');
    assert.equal(themed({ noMatchMedia: true }).theme(), 'dark');
});

test('an unknown saved value or blocked storage falls back to the system', () => {
    assert.equal(themed({ stored: { 'rdd-theme': 'blue' }, systemLight: true }).theme(), 'light');
    assert.equal(themed({ storage: new h.BrokenStorage(), systemLight: true }).theme(), 'light');
});

test('the page follows system changes until the visitor picks a theme', () => {
    const t = themed({ systemLight: false });
    t.systemChanges(true);
    assert.equal(t.theme(), 'light');

    const picked = themed({ stored: { 'rdd-theme': 'dark' } });
    picked.systemChanges(true);
    assert.equal(picked.theme(), 'dark');
});

test('the toggle switches the theme, remembers it and updates every toggle', () => {
    const t = themed({ systemLight: false });
    t.document.dispatch('DOMContentLoaded');
    assert.equal(t.buttons[0].getAttribute('aria-pressed'), 'false');

    const event = t.click(h.element('span', {}, t.buttons[1]));
    assert.ok(event.defaultPrevented);
    assert.equal(t.theme(), 'light');
    assert.equal(t.storage.getItem('rdd-theme'), 'light');
    assert.deepEqual(t.buttons.map((b) => b.getAttribute('aria-pressed')), ['true', 'true']);

    t.click(t.buttons[0]);
    assert.equal(t.theme(), 'dark');
    assert.equal(t.storage.getItem('rdd-theme'), 'dark');
});

test('clicks elsewhere do not change the theme', () => {
    const t = themed({});
    t.document.dispatch('DOMContentLoaded');
    t.click(h.element('a', { href: 'pricing.html' }));
    assert.equal(t.theme(), 'dark');
    assert.equal(t.storage.getItem('rdd-theme'), null);
});
