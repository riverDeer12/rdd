'use strict';
/* js/estimate.js: the quick price estimate on the price list, run against
 * the real choices of src/pricing.html. */

const test = require('node:test');
const assert = require('node:assert/strict');
const h = require('./harness');

const PRICING = h.read('src', 'pricing.html');
const OPTION = /<label class="estimate__option"><input type="(radio|checkbox)" name="(\w+)" value="(\w+)"( checked)?><span class="estimate__option-name">(.*?)<\/span><span class="estimate__option-note">/g;

function optionName(spans, lang) {
    const m = new RegExp('<span data-lang="' + lang + '">(.*?)</span>').exec(spans);
    return m[1].replace(/&nbsp;/g, ' ');
}

function estimatePage(lang, extra, labelLang) {
    const inputs = [...PRICING.matchAll(OPTION)].map(([, type, name, value, checked, spans]) => {
        const label = h.element('label', { class: 'estimate__option' });
        const nameEl = { textContent: '  ' + optionName(spans, labelLang || lang) + '\n' };
        label.querySelector = (sel) => (sel === '.estimate__option-name' ? nameEl : null);
        const input = h.element('input', { type: type, name: name, value: value }, label);
        input.value = value;
        input.name = name;
        input.type = type;
        input.checked = !!checked;
        return input;
    });
    assert.ok(inputs.length >= 13, 'estimate choices found in src/pricing.html');
    const checkedOf = (name) => inputs.filter((i) => i.name === name && i.checked);
    const form = h.eventTarget({
        querySelector(sel) {
            const m = /^input\[name="(\w+)"\]:checked$/.exec(sel);
            return checkedOf(m[1])[0] || null;
        },
        querySelectorAll(sel) {
            const m = /^input\[name="(\w+)"\]:checked$/.exec(sel);
            return checkedOf(m[1]);
        },
    });
    const price = { textContent: '' };
    const meta = { textContent: '' };
    const send = h.eventTarget({});
    const tracked = [];
    const session = new h.FakeStorage();
    const ids = { 'estimate-form': form, 'estimate-price': price, 'estimate-meta': meta, 'estimate-send': send };
    h.run('estimate.js', Object.assign({
        document: { documentElement: h.htmlElement(lang), getElementById: (id) => ids[id] || null },
        sessionStorage: session,
        rddTrack: (name, params) => tracked.push([name, params]),
        Intl: Intl,
    }, extra));

    return {
        price: () => h.plain(price.textContent),
        meta: () => h.plain(meta.textContent),
        session, tracked,
        choose(name, value) {
            inputs.filter((i) => i.name === name).forEach((i) => {
                if (i.type === 'radio') i.checked = i.value === value;
                else if (i.value === value) i.checked = !i.checked;
            });
            form.dispatch('change');
        },
        click() {
            send.dispatch('click');
        },
        send() {
            send.dispatch('click');
            return JSON.parse(session.getItem('rdd-estimate'));
        },
    };
}

test('the preselected choice shows the starting price of a small website', () => {
    const p = estimatePage('hr');
    assert.equal(p.price(), '1.000 € – 1.300 €');
    assert.equal(p.meta(), 'Okvirni rok: 2–4 tjedna');
});

test('prices are formatted for the page language', () => {
    assert.equal(estimatePage('en').price(), '€1,000 – €1,300');
    assert.equal(estimatePage('de').price(), '1.000 € – 1.300 €');
    const it = estimatePage('it');
    it.choose('type', 'mobile');
    it.choose('scope', 'large');
    assert.equal(it.price(), '10.000 € – 15.000 €');
});

test('scope multiplies the starting price and results are rounded to 100 €', () => {
    const p = estimatePage('en');
    p.choose('type', 'webapp');
    p.choose('scope', 'medium');
    assert.equal(p.price(), '€4,600 – €7,000');       // 3,500 x 1.3 = 4,550 -> 4,600
    assert.equal(p.meta(), 'Typical timeline: 2–4 months or more');
});

test('identity and one-off extras are added to both ends of the range', () => {
    const p = estimatePage('en');
    p.choose('type', 'mobile');
    p.choose('scope', 'large');
    p.choose('identity', 'identity');
    p.choose('extra', 'prototype');
    p.choose('extra', 'analysis');
    assert.equal(p.price(), '€12,100 – €17,100');     // 10,000 + 800 + 700 + 600
});

test('maintenance is shown as a monthly price and not added to the project', () => {
    const p = estimatePage('de');
    p.choose('type', 'shop');
    p.choose('extra', 'maintenance');
    assert.equal(p.price(), '2.000 € – 2.600 €');
    assert.equal(p.meta(), 'Richtwert Dauer: 4–8 Wochen · Wartung ab 50 € pro Monat');
    p.choose('type', 'webapp');
    assert.match(p.meta(), /Wartung ab 150 € pro Monat$/);
});

test('an unknown page language falls back to English texts', () => {
    const p = estimatePage('fr', {}, 'en');
    assert.equal(p.price(), '€1,000 – €1,300');
    assert.equal(p.meta(), 'Typical timeline: 2–4 weeks');
});

test('"request a quote" hands project type, budget and summary to the contact form', () => {
    const p = estimatePage('en');
    p.choose('type', 'webapp');
    p.choose('scope', 'medium');
    p.choose('identity', 'logo');
    p.choose('extra', 'analysis');
    const handed = p.send();
    assert.deepEqual(handed, {
        type: 'Web aplikacija',
        budget: '3.000 – 10.000 €',
        summary: 'Estimate from the price list: Web application, Medium, Logo only, Process analysis and digitalisation plan (€5,500 – €7,900).',
    });
    assert.deepEqual(JSON.parse(JSON.stringify(p.tracked)),
        [['estimate_sent', { project_type: 'Web aplikacija', value: 6700, currency: 'EUR' }]]);
});

test('the budget follows the middle of the range', () => {
    const cases = [
        [['website', 'small'], '1.000 – 3.000 €'],      // 1,150
        [['shop', 'large'], '3.000 – 10.000 €'],        // 5,000
        [['mobile', 'large'], 'Više od 10.000 €'],      // 12,500
    ];
    for (const [[type, scope], budget] of cases) {
        const p = estimatePage('hr');
        p.choose('type', type);
        p.choose('scope', scope);
        assert.equal(p.send().budget, budget, type + ' ' + scope);
    }
});

test('the hand-over does not fail when sessionStorage is blocked', () => {
    const p = estimatePage('en', { sessionStorage: new h.BrokenStorage() });
    assert.doesNotThrow(() => p.click());
    assert.equal(p.tracked.length, 1, 'the click was still tracked');
});

test('every project type and budget it hands over exists in the contact form', () => {
    const source = h.read('js', 'estimate.js');
    const form = h.contactFormChoices();
    for (const project of Object.values(h.extractConst(source, 'PROJECTS'))) {
        assert.ok(form.types.includes(project.contact), 'no contact form option "' + project.contact + '"');
    }
    for (const budget of h.extractConst(source, 'BUDGETS')) {
        assert.ok(form.budgets.includes(budget.value), 'no budget pill "' + budget.value + '"');
    }
});

test('starting prices match the notes shown next to each choice on the price list', () => {
    const source = h.read('js', 'estimate.js');
    const tables = { type: h.extractConst(source, 'PROJECTS'), identity: h.extractConst(source, 'IDENTITY'),
        extra: h.extractConst(source, 'EXTRAS') };
    const note = /<input type="(?:radio|checkbox)" name="(\w+)" value="(\w+)"[^>]*>.*?<span class="estimate__option-note"><span data-lang="hr">(?:\+ )?od ([\d.]+)&nbsp;€/g;
    let checked = 0;
    for (const [, name, value, amount] of PRICING.matchAll(note)) {
        const entry = tables[name][value];
        const price = typeof entry === 'number' ? entry : entry.from;
        assert.equal(price, Number(amount.replace('.', '')), name + '=' + value);
        checked++;
    }
    assert.ok(checked >= 8, 'price notes found: ' + checked);
});

test('the page without the estimate form is left alone', () => {
    assert.doesNotThrow(() => h.run('estimate.js', {
        document: { documentElement: h.htmlElement('hr'), getElementById: () => null },
    }));
});

test('the price counts to the new range, ends on the exact figures and keeps screen readers waiting meanwhile', () => {
    const frames = [];
    const result = h.element('div', { class: 'estimate__result' });
    let p;
    const attrs = {};
    result.setAttribute = (k, v) => { attrs[k] = v; };
    const extra = {
        requestAnimationFrame: (fn) => frames.push(fn),
        cancelAnimationFrame: () => {},
        matchMedia: () => ({ matches: false }),
    };
    // estimate-price lives inside the result box
    const origRun = h.run;
    h.run = (file, globals) => {
        const price = globals.document.getElementById('estimate-price');
        price.closest = (sel) => (sel === '.estimate__result' ? result : null);
        return origRun(file, globals);
    };
    try {
        p = estimatePage('hr', extra);
    } finally {
        h.run = origRun;
    }
    assert.equal(p.price(), '1.000 € – 1.300 €', 'first render is instant');
    assert.equal(frames.length, 0);

    p.choose('type', 'shop');
    assert.equal(attrs['aria-busy'], 'true');
    frames.shift()(1000);
    frames.shift()(1100);
    assert.notEqual(p.price(), '2.000 € – 2.600 €', 'still counting');
    frames.shift()(1500);
    assert.equal(p.price(), '2.000 € – 2.600 €');
    assert.equal(attrs['aria-busy'], 'false');
    assert.equal(frames.length, 0);
    assert.match(h.plain(p.send().summary), /\(2\.000 € – 2\.600 €\)\.$/);
});

test('with reduced motion the price changes at once', () => {
    const frames = [];
    const p = estimatePage('hr', {
        requestAnimationFrame: (fn) => frames.push(fn),
        cancelAnimationFrame: () => {},
        matchMedia: () => ({ matches: true }),
    });
    p.choose('type', 'shop');
    assert.equal(frames.length, 0);
    assert.equal(p.price(), '2.000 € – 2.600 €');
});
