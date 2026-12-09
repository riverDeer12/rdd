'use strict';
/* js/calc-demo.js: the cleaning price calculator demo (price-calculator.html). */

const test = require('node:test');
const assert = require('node:assert/strict');
const h = require('./harness');

function calculator(lang, options) {
    const o = Object.assign({ area: '80', kind: 'deep', windows: false }, options);
    const html = h.htmlElement(lang);
    const kind = { value: o.kind };
    const windows = { checked: o.windows };
    const form = h.eventTarget({ elements: { namedItem: (n) => ({ kind: kind, windows: windows })[n] || null } });
    const area = h.eventTarget({ value: o.area });
    const range = h.eventTarget({ value: o.area });
    const price = { textContent: '' };
    const meta = { textContent: '' };
    const send = h.eventTarget({});
    const session = new h.FakeStorage();
    const tracked = [];
    const document = h.eventTarget({
        documentElement: html,
        getElementById: (id) => ({ 'calc-form': form, 'calc-area': area, 'calc-area-range': range,
            'calc-price': price, 'calc-meta': meta, 'calc-send': send })[id] || null,
    });
    h.run('calc-demo.js', { document: document, sessionStorage: session, Intl: Intl,
        rddTrack: (name, params) => tracked.push([name, params]) });
    return {
        html, area, range, session, tracked, document,
        price: () => h.plain(price.textContent),
        meta: () => h.plain(meta.textContent),
        set(changes) {
            if ('kind' in changes) kind.value = changes.kind;
            if ('windows' in changes) windows.checked = changes.windows;
            form.dispatch('change');
        },
        type(value) { area.value = value; area.dispatch('input'); },
        leave() { area.dispatch('change'); },
        slide(value) { range.value = value; range.dispatch('input'); },
        send() { send.dispatch('click'); return JSON.parse(session.getItem('rdd-estimate')); },
    };
}

test('the preselected deep cleaning of 80 m² shows a range rounded to 5 €', () => {
    const c = calculator('hr');
    assert.equal(c.price(), '200 – 255 €');            // 80 x 2.50 and 80 x 3.20 = 256 -> 255
    assert.equal(c.meta(), 'oko 2,50 – 3,20 € / m²');
});

test('English puts the euro sign in front', () => {
    const c = calculator('en');
    assert.equal(c.price(), '€200 – €255');
    assert.equal(c.meta(), 'about €2.50 – 3.20 / m²');
});

test('window cleaning adds its rate per m² of floor area', () => {
    const c = calculator('de', { area: '100', kind: 'regular' });
    assert.equal(c.price(), '120 – 150 €');
    c.set({ windows: true });
    assert.equal(c.price(), '180 – 230 €');
    assert.equal(c.meta(), 'ca. 1,80 – 2,30 € / m²');
});

test('small orders are raised to the minimum order and say so', () => {
    const c = calculator('hr', { area: '10', kind: 'regular' });
    assert.equal(c.price(), '50 €');
    assert.equal(c.meta(), 'oko 1,20 – 1,50 € / m². Uključen je minimalni iznos narudžbe od 50 €.');
});

test('only the low end raised to the minimum still mentions it', () => {
    const c = calculator('en', { area: '35', kind: 'regular' });   // 42 -> 50, 52.5 -> 55 (rounded to 5)
    assert.equal(c.price(), '€50 – €55');
    assert.match(c.meta(), /The minimum order of €50 is applied\.$/);
});

test('the area is kept between 10 and 500 m²', () => {
    const c = calculator('it', { kind: 'renovation' });
    c.type('1000');
    assert.equal(c.range.value, 500);
    assert.equal(c.price(), '1750 – 2250 €');          // 500 m² (Italian writes 4-digit numbers ungrouped)
    c.leave();
    assert.equal(c.area.value, 500);
    c.type('3');
    assert.equal(c.range.value, 10);
    c.type('abc');
    assert.equal(c.range.value, 10);
});

test('an empty field leaves the slider where it is but still shows a price', () => {
    const c = calculator('en', { kind: 'deep' });
    c.type('');
    assert.equal(c.range.value, '80');
    assert.equal(c.price(), '€50');                    // 10 m² minimum area -> minimum order
});

test('the slider fills in the number field', () => {
    const c = calculator('en', { kind: 'deep' });
    c.slide('200');
    assert.equal(c.area.value, '200');
    assert.equal(c.price(), '€500 – €640');
});

test('switching the page language redraws the result', () => {
    const c = calculator('hr');
    c.html.setAttribute('lang', 'de');
    c.document.dispatch('rdd:langchange');
    assert.equal(c.meta(), 'ca. 2,50 – 3,20 € / m²');
});

test('an unknown language falls back to Croatian', () => {
    assert.equal(calculator('fr').price(), '200 – 255 €');
});

test('asking about a calculator hands a ready message to the contact form', () => {
    const c = calculator('en', { area: '120', kind: 'regular', windows: true });
    assert.deepEqual(c.send(), {
        type: 'Web stranica',
        budget: '1.000 – 3.000 €',
        summary: 'I am interested in a website with a price calculator. I tried the demo: 120 m², ' +
            'regular cleaning + window cleaning, roughly €215 – €275.',
    });
    assert.deepEqual(JSON.parse(JSON.stringify(c.tracked)), [['cta_click', { cta: 'calculator_demo' }]]);
});

test('the hand-over uses values the contact form has', () => {
    const source = h.read('js', 'calc-demo.js');
    const m = /type: '([^']+)',\s*budget: '([^']+)'/.exec(source);
    const form = h.contactFormChoices();
    assert.ok(form.types.includes(m[1]), m[1]);
    assert.ok(form.budgets.includes(m[2]), m[2]);
});

test('every language has a name for every kind of cleaning', () => {
    const source = h.read('js', 'calc-demo.js');
    const rates = Object.keys(h.extractConst(source, 'RATES')).sort();
    const text = h.extractConst(source, 'TEXT');
    assert.deepEqual(Object.keys(text).sort(), [...h.LANGS].sort());
    for (const lang of h.LANGS) {
        assert.deepEqual(Object.keys(text[lang].kinds).sort(), rates, lang);
        assert.equal(text[lang].summary.split('%s').length - 1, 3, lang + ': summary needs three %s');
    }
});
