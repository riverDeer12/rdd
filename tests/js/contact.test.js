'use strict';
/* js/contact.js: validation and payload of the contact form, and picking
 * up what the price estimate / calculator / guide handed over. */

const test = require('node:test');
const assert = require('node:assert/strict');
const h = require('./harness');

const CHOICES = h.contactFormChoices();
const STORAGE_KEY = 'rdd-estimate';

function contactPage(lang, options) {
    const o = Object.assign({ stored: {}, values: {}, response: { ok: true, json: { success: 'true' } } }, options);
    const field = (name, value) => ({ name: name, value: value || '' });
    const select = { tagName: 'SELECT', value: '',
        querySelector(sel) {
            const m = /^option\[value="(.*)"\]$/.exec(sel);
            return CHOICES.types.includes(m[1]) ? {} : null;
        } };
    const budget = CHOICES.budgets.map((value) => ({ tagName: 'INPUT', value: value, checked: false }));
    const email = Object.assign(field('email', o.values.email), {
        checkValidity() { return this.value === '' || /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(this.value); },
    });
    const fields = {
        name: field('name', o.values.name), email: email, company: field('company', o.values.company),
        'cf-type': select, 'cf-budget': budget, message: field('message', o.values.message),
        'cf-source': field('cf-source', o.values.source),
        _honey: field('_honey', ''),
    };
    const submit = { disabled: false, innerHTML: '<span>Send</span>', textContent: '' };
    let resets = 0;
    const form = h.eventTarget({
        elements: { namedItem: (n) => fields[n] || null },
        querySelector: (sel) => (sel === 'button[type="submit"]' ? submit : null),
        querySelectorAll: () => [],
        reset() { resets++; },
    });
    const status = { textContent: '', hidden: true, classList: new h.ClassList() };
    const requests = [];
    const fetch = (url, init) => {
        requests.push({ url: url, init: init, payload: JSON.parse(init.body) });
        if (o.response instanceof Error) return Promise.reject(o.response);
        return Promise.resolve({ ok: o.response.ok, json: () => Promise.resolve(o.response.json) });
    };
    const tracked = [];
    const session = o.session || new h.FakeStorage(o.stored);
    const document = h.eventTarget({
        documentElement: h.htmlElement(lang),
        getElementById: (id) => ({ 'contact-form': form, 'cf-status': status })[id] || null,
    });
    const timers = [];
    h.run('contact.js', { document: document, sessionStorage: session, fetch: fetch,
        setTimeout: (fn, ms) => timers.push({ fn: fn, ms: ms }),
        rddTrack: (name, params) => tracked.push([name, params]) });
    return {
        fields, select, budget, status, submit, requests, tracked, session,
        resets: () => resets,
        runTimers() { timers.splice(0).forEach((t) => t.fn()); },
        timers,
        submitForm() { return form.dispatch('submit'); },
    };
}

test('a handed-over estimate preselects project type and budget and starts the message', () => {
    const stored = { [STORAGE_KEY]: JSON.stringify({ type: 'Web trgovina', budget: '3.000 – 10.000 €', summary: 'Estimate: shop.' }) };
    const p = contactPage('en', { stored: stored });
    assert.equal(p.select.value, 'Web trgovina');
    assert.deepEqual(p.budget.filter((b) => b.checked).map((b) => b.value), ['3.000 – 10.000 €']);
    assert.equal(p.fields.message.value, 'Estimate: shop.\n\n');
    assert.equal(p.session.getItem(STORAGE_KEY), null, 'used once, then forgotten');
});

test('a project type the form does not offer is ignored', () => {
    const stored = { [STORAGE_KEY]: JSON.stringify({ type: 'Svemirski brod', budget: '', summary: 'x' }) };
    const p = contactPage('hr', { stored: stored });
    assert.equal(p.select.value, '');
    assert.ok(p.budget.every((b) => !b.checked));
});

test('a message the visitor already typed is not overwritten', () => {
    const stored = { [STORAGE_KEY]: JSON.stringify({ type: 'Web stranica', summary: 'Estimate' }) };
    const p = contactPage('hr', { stored: stored, values: { message: 'Moja poruka' } });
    assert.equal(p.fields.message.value, 'Moja poruka');
    assert.equal(p.select.value, 'Web stranica');
});

test('nothing handed over, broken JSON or blocked storage leave the form empty', () => {
    for (const options of [{}, { stored: { [STORAGE_KEY]: '{oops' } }, { session: new h.BrokenStorage() }]) {
        const p = contactPage('en', options);
        assert.equal(p.select.value, '');
        assert.equal(p.fields.message.value, '');
    }
});

test('the price estimate hand-over arrives in the contact form', () => {
    // run js/estimate.js's hand-over format through js/contact.js with a shared sessionStorage
    const session = new h.FakeStorage();
    const projects = h.extractConst(h.read('js', 'estimate.js'), 'PROJECTS');
    for (const project of Object.values(projects)) {
        session.setItem(STORAGE_KEY, JSON.stringify({ type: project.contact, budget: 'Više od 10.000 €', summary: 's' }));
        const p = contactPage('de', { session: session });
        assert.equal(p.select.value, project.contact);
        assert.ok(p.budget.some((b) => b.checked && b.value === 'Više od 10.000 €'));
    }
});

test('empty name, message or an invalid email is refused before sending', () => {
    const cases = [
        { name: '', email: 'ana@example.com', message: 'Hi' },
        { name: 'Ana', email: 'ana@example.com', message: '   ' },
        { name: 'Ana', email: 'not-an-email', message: 'Hi' },
        { name: 'Ana', email: '', message: 'Hi' },
    ];
    for (const values of cases) {
        const p = contactPage('it', { values: values });
        const event = p.submitForm();
        assert.ok(event.defaultPrevented);
        assert.equal(p.requests.length, 0, JSON.stringify(values));
        assert.equal(p.status.hidden, false);
        assert.ok(p.status.classList.contains('is-error'));
        assert.equal(p.status.textContent, 'Inserisci nome, un indirizzo e-mail valido e un messaggio.');
    }
});

test('a valid enquiry is sent with Croatian field names and the visitor language', async () => {
    const p = contactPage('de', { values: { name: ' Ana Example ', email: 'ana@example.com', message: ' Hallo ' } });
    p.select.value = 'Web stranica';
    p.submitForm();
    assert.equal(p.submit.disabled, true);
    assert.equal(p.submit.textContent, 'Wird gesendet…');
    assert.equal(p.requests.length, 1);
    const { url, init, payload } = p.requests[0];
    assert.match(url, /^https:\/\/formsubmit\.co\/ajax\/[0-9a-f]+$/);
    assert.equal(init.method, 'POST');
    assert.equal(payload['Ime i prezime'], 'Ana Example');
    assert.equal(payload.email, 'ana@example.com');
    assert.equal(payload['Tvrtka'], '-');
    assert.equal(payload['Vrsta projekta'], 'Web stranica');
    assert.equal(payload['Okvirni budžet'], '-');
    assert.equal(payload['Poruka'], 'Hallo');
    assert.equal(payload['Kako su nas našli'], '-');
    assert.equal(payload['Jezik posjetitelja'], 'DE');
    assert.equal(payload._subject, 'Novi upit s rdd.software: Ana Example');
    assert.match(payload._autoresponse, /^Vielen Dank für Ihre Anfrage!/);

    await h.flush();
    assert.equal(p.resets(), 1);
    assert.equal(p.status.textContent, 'Vielen Dank! Ihre Anfrage wurde gesendet, wir melden uns in Kürze.');
    assert.ok(!p.status.classList.contains('is-error'));
    // the button confirms for a moment, then is ready for another enquiry
    assert.equal(p.submit.textContent, 'Gesendet');
    assert.equal(p.submit.disabled, true);
    assert.deepEqual(p.timers.map((t) => t.ms), [2500]);
    p.runTimers();
    assert.equal(p.submit.disabled, false);
    assert.equal(p.submit.innerHTML, '<span>Send</span>');
    assert.deepEqual(JSON.parse(JSON.stringify(p.tracked)),
        [['generate_lead', { method: 'contact_form', project_type: 'Web stranica', budget: 'none' }]]);
});

test('how the visitor found us goes into the email, not into Analytics', async () => {
    const p = contactPage('hr', { values: { name: 'Ana', email: 'ana@example.com', message: 'Bok', source: 'Preporuka' } });
    p.submitForm();
    assert.equal(p.requests[0].payload['Kako su nas našli'], 'Preporuka');
    await h.flush();
    assert.ok(!JSON.stringify(p.tracked).includes('Preporuka'));
});

test('a refused or failed sending shows the error and keeps the form filled', async () => {
    for (const response of [{ ok: true, json: { success: 'false', message: 'no' } },
        { ok: false, json: {} }, new Error('offline')]) {
        const p = contactPage('hr', { response: response,
            values: { name: 'Ana', email: 'ana@example.com', message: 'Bok' } });
        p.submitForm();
        await h.flush();
        assert.equal(p.resets(), 0);
        assert.match(p.status.textContent, /^Upit nije poslan zbog tehničke greške/);
        assert.ok(p.status.classList.contains('is-error'));
        assert.equal(p.submit.disabled, false);
        assert.equal(p.submit.innerHTML, '<span>Send</span>');
        assert.deepEqual(p.timers, []);
        assert.deepEqual(p.tracked, []);
    }
});

test('an unknown page language uses English messages', () => {
    const p = contactPage('fr', { values: { name: '' } });
    p.submitForm();
    assert.equal(p.status.textContent, 'Please fill in your name, a valid email address and a message.');
});

test('every script that hands over to the contact form uses the key contact.js reads', () => {
    const read = /sessionStorage\.getItem\('([^']+)'\)/.exec(h.read('js', 'contact.js'))[1];
    assert.equal(read, STORAGE_KEY);
    for (const file of ['estimate.js', 'calc-demo.js', 'guide.js']) {
        const written = [...h.read('js', file).matchAll(/sessionStorage\.setItem\('([^']+)'/g)].map((m) => m[1]);
        assert.ok(written.length > 0, file);
        for (const key of written) assert.equal(key, read, file);
    }
});
