'use strict';
/* js/guide.js: the prepared conversation (FLOW) and its texts (TEXT).
 * The widget itself builds a lot of DOM and is not run here; its data
 * tables are checked against each other and against the site. */

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const h = require('./harness');

const SOURCE = h.read('js', 'guide.js');
const FLOW = h.extractConst(SOURCE, 'FLOW');
const TEXT = h.extractConst(SOURCE, 'TEXT');
const NODES = Object.keys(FLOW);

/* the guide's "unsure" answer hands over a project type the contact form's
 * <select> has no option for; reported, kept visible here so the test
 * fails once it is fixed and the exception can go */
const KNOWN_MISSING_CONTACT_OPTIONS = ['Još ne znam'];

function idsOf(page) {
    return new Set([...h.read('src', page).matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));
}

test('every language has the same texts', () => {
    assert.deepEqual(Object.keys(TEXT).sort(), [...h.LANGS].sort());
    const shape = (o) => Object.keys(o).sort().map((k) => (typeof o[k] === 'object' ? k + ':' + shape(o[k]) : k)).join(',');
    for (const lang of h.LANGS) assert.equal(shape(TEXT[lang]), shape(TEXT.hr), lang);
    for (const lang of h.LANGS) {
        for (const [key, value] of Object.entries(TEXT[lang])) {
            if (typeof value === 'string') assert.ok(value.trim(), lang + '.' + key);
        }
    }
});

test('every choice leads to a node of the conversation', () => {
    for (const [id, node] of Object.entries(FLOW)) {
        for (const next of node.choices || []) assert.ok(next in FLOW, id + ' -> ' + next);
    }
});

test('every node can be reached from the start', () => {
    const seen = new Set(['start']);
    const queue = ['start'];
    while (queue.length) {
        for (const next of FLOW[queue.shift()].choices || []) {
            if (!seen.has(next)) { seen.add(next); queue.push(next); }
        }
    }
    assert.deepEqual(NODES.filter((id) => !seen.has(id)), []);
});

test('every choice has a button label and every answer a reply in all four languages', () => {
    for (const lang of h.LANGS) {
        const t = TEXT[lang];
        for (const id of NODES) {
            if (id !== 'start') assert.ok(t.choice[id], lang + ': no choice label for ' + id);
            if (!FLOW[id].direct) assert.ok(t.reply[id], lang + ': no reply for ' + id);
        }
        assert.deepEqual(Object.keys(t.choice).filter((id) => !(id in FLOW)), [], lang + ': unused choice labels');
        assert.deepEqual(Object.keys(t.reply).filter((id) => !(id in FLOW)), [], lang + ': unused replies');
    }
});

test('every node offers the visitor a way on: links, choices or the contact form', () => {
    for (const [id, node] of Object.entries(FLOW)) {
        assert.ok(node.direct || (node.links || []).length || (node.choices || []).length, id);
    }
});

test('every link has a label in all four languages', () => {
    const links = new Set(NODES.flatMap((id) => FLOW[id].links || []));
    for (const lang of h.LANGS) {
        for (const href of links) assert.ok(TEXT[lang].link[href], lang + ': no label for ' + href);
        assert.deepEqual(Object.keys(TEXT[lang].link).filter((href) => !links.has(href)), [],
            lang + ': labels for links the guide never shows');
    }
});

test('every link points to an existing page and anchor', () => {
    const links = new Set(NODES.flatMap((id) => FLOW[id].links || []));
    links.add('index.html#contact');                    // the "open the contact form" link
    for (const href of links) {
        const [page, anchor] = href.split('#');
        assert.ok(fs.existsSync(path.join(h.REPO, 'src', page)), href + ': no src/' + page);
        if (anchor) assert.ok(idsOf(page).has(anchor), href + ': no id "' + anchor + '" in ' + page);
    }
    assert.match(SOURCE, /a\.href = 'index\.html#contact'/);
});

test('every project type the guide hands over exists in the contact form', () => {
    const options = h.contactFormChoices().types;
    const types = [...new Set(NODES.map((id) => FLOW[id].contact).filter(Boolean))];
    const missing = types.filter((type) => !options.includes(type));
    assert.deepEqual(missing, KNOWN_MISSING_CONTACT_OPTIONS);
});

test('the prices the guide quotes match the price estimate', () => {
    const projects = h.extractConst(h.read('js', 'estimate.js'), 'PROJECTS');
    const amount = (lang, n) => (lang === 'en' ? '€' + n.toLocaleString('en-GB') : n.toLocaleString('de-DE') + ' €');
    for (const lang of h.LANGS) {
        const price = TEXT[lang].reply.price;
        for (const key of ['website', 'shop', 'webapp', 'mobile']) {
            assert.ok(price.includes(amount(lang, projects[key].from)), lang + ': price reply lacks ' + amount(lang, projects[key].from));
        }
        for (const key of ['website', 'shop', 'mobile']) {
            assert.ok(TEXT[lang].reply[key].includes(amount(lang, projects[key].from)), lang + '.' + key);
        }
        assert.ok(TEXT[lang].reply.webapp.includes(amount(lang, projects.webapp.from)), lang + '.webapp');
        assert.ok(TEXT[lang].reply.maint.includes(amount(lang, projects.website.maintenance)), lang + '.maint');
        assert.ok(TEXT[lang].reply.maint.includes(amount(lang, projects.webapp.maintenance)), lang + '.maint (apps)');
    }
});

test('the guide is loaded on the home page, where it can fill the contact form directly', () => {
    const index = h.read('src', 'index.html');
    assert.match(index, /<script src="js\/guide\.js/);
    assert.ok(idsOf('index.html').has('contact-form'));
    assert.ok(idsOf('index.html').has('contact'));
});
