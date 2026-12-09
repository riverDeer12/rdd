'use strict';
/* Shared helpers for the browser-script tests: run a file from js/ in a
 * node:vm context with small hand-written fakes instead of a real DOM.
 * Not a test file itself. */

const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const REPO = path.resolve(__dirname, '..', '..');
const LANGS = ['hr', 'en', 'it', 'de'];

function read(...parts) {
    return fs.readFileSync(path.join(REPO, ...parts), 'utf8');
}

/* Intl puts narrow / non-breaking spaces around currency signs */
function plain(text) {
    return String(text).replace(/[  ]/g, ' ');
}

/* the object or array literal assigned to `const NAME = ...` in a script,
 * evaluated on its own (the script's data tables are plain literals) */
function extractConst(source, name) {
    const start = source.indexOf('const ' + name + ' = ');
    if (start === -1) throw new Error('no const ' + name);
    let i = source.indexOf('=', start) + 1;
    while (/\s/.test(source[i])) i++;
    const open = source[i];
    const close = open === '{' ? '}' : open === '[' ? ']' : null;
    if (!close) throw new Error(name + ' is not an object or array literal');
    let depth = 0;
    let quote = null;
    for (let j = i; j < source.length; j++) {
        const c = source[j];
        if (quote) {
            if (c === '\\') j++;
            else if (c === quote) quote = null;
            continue;
        }
        if (c === '"' || c === "'" || c === '`') quote = c;
        else if (c === open) depth++;
        else if (c === close && --depth === 0) {
            return vm.runInNewContext('(' + source.slice(i, j + 1) + ')');
        }
    }
    throw new Error('unbalanced literal ' + name);
}

class FakeStorage {
    constructor(initial) {
        this.data = new Map(Object.entries(initial || {}));
    }
    getItem(key) { return this.data.has(key) ? this.data.get(key) : null; }
    setItem(key, value) { this.data.set(key, String(value)); }
    removeItem(key) { this.data.delete(key); }
}

class BrokenStorage {
    getItem() { throw new Error('SecurityError'); }
    setItem() { throw new Error('SecurityError'); }
    removeItem() { throw new Error('SecurityError'); }
}

class ClassList {
    constructor() { this.set = new Set(); }
    add(...names) { names.forEach((n) => this.set.add(n)); }
    remove(...names) { names.forEach((n) => this.set.delete(n)); }
    contains(name) { return this.set.has(name); }
    toggle(name, force) {
        const on = force === undefined ? !this.set.has(name) : !!force;
        if (on) this.set.add(name); else this.set.delete(name);
        return on;
    }
}

/* addEventListener / dispatch for any fake object */
function eventTarget(obj) {
    const listeners = {};
    obj.addEventListener = function (type, fn) { (listeners[type] = listeners[type] || []).push(fn); };
    obj.removeEventListener = function (type, fn) {
        listeners[type] = (listeners[type] || []).filter((f) => f !== fn);
    };
    obj.dispatch = function (type, event) {
        const e = Object.assign({ type: type, preventDefault() { this.defaultPrevented = true; } }, event || {});
        (listeners[type] || []).slice().forEach((fn) => fn.call(obj, e));
        return e;
    };
    obj.dispatchEvent = function (event) { return obj.dispatch(event.type, event); };
    obj.listenerCount = (type) => (listeners[type] || []).length;
    return obj;
}

/* an element that knows its tag, attributes and classes, and answers
 * closest() for simple selectors: tag, .class, [attr], tag[attr="v"] */
function element(tag, attrs, parent) {
    const el = eventTarget({
        tagName: tag.toUpperCase(),
        attrs: Object.assign({}, attrs || {}),
        classList: new ClassList(),
        parent: parent || null,
        textContent: '',
        hidden: false,
        children: [],
        getAttribute(name) { return Object.prototype.hasOwnProperty.call(this.attrs, name) ? this.attrs[name] : null; },
        setAttribute(name, value) { this.attrs[name] = String(value); },
        hasAttribute(name) { return Object.prototype.hasOwnProperty.call(this.attrs, name); },
        matches(selector) { return matches(this, selector); },
        closest(selector) {
            for (let node = this; node; node = node.parent) if (matches(node, selector)) return node;
            return null;
        },
        appendChild(child) { child.parent = this; this.children.push(child); return child; },
        focus() {},
    });
    (el.attrs.class || '').split(/\s+/).filter(Boolean).forEach((c) => el.classList.add(c));
    return el;
}

function matches(el, selector) {
    return selector.split(',').some(function (one) {
        const m = /^([a-z]*)((?:\.[\w-]+)*)((?:\[[\w-]+(?:="[^"]*")?\])*)$/.exec(one.trim());
        if (!m) throw new Error('fake DOM cannot match selector ' + one);
        if (m[1] && el.tagName !== m[1].toUpperCase()) return false;
        const classes = m[2].split('.').filter(Boolean);
        if (!classes.every((c) => el.classList.contains(c))) return false;
        const attrs = m[3].match(/\[[^\]]+\]/g) || [];
        return attrs.every(function (a) {
            const [, name, value] = /^\[([\w-]+)(?:="([^"]*)")?\]$/.exec(a);
            if (!el.hasAttribute(name)) return false;
            return value === undefined || el.getAttribute(name) === value;
        });
    });
}

/* <html> element: getAttribute('lang') and .lang both work */
function htmlElement(lang, attrs) {
    const html = element('html', Object.assign({ lang: lang }, attrs || {}));
    Object.defineProperty(html, 'lang', {
        get() { return html.getAttribute('lang'); },
        set(v) { html.setAttribute('lang', v); },
    });
    return html;
}

/* wait until queued promise callbacks and timers of 0 ms have run */
function flush(times) {
    let p = Promise.resolve();
    for (let i = 0; i < (times || 5); i++) p = p.then(() => new Promise((r) => setImmediate(r)));
    return p;
}

/* run js/<file> with the given globals; window is the global object */
function run(file, globals) {
    const context = vm.createContext(Object.assign({
        console: console,
        setTimeout: setTimeout,
        clearTimeout: clearTimeout,
        URL: URL,
    }, globals));
    context.window = context;
    vm.runInContext(read('js', file), context, { filename: file });
    return context;
}

/* option values of the contact form's project-type select, and the
 * budget radio values (src/index.html) */
function contactFormChoices() {
    const index = read('src', 'index.html');
    const select = index.slice(index.indexOf('<select id="cf-type"'), index.indexOf('</select>', index.indexOf('<select id="cf-type"')));
    const types = [...select.matchAll(/<option value="([^"]*)"/g)].map((m) => m[1]);
    const budgets = [...index.matchAll(/<input type="radio" name="cf-budget" value="([^"]*)"/g)].map((m) => m[1]);
    return { types: types, budgets: budgets };
}

module.exports = {
    REPO, LANGS, read, plain, extractConst, FakeStorage, BrokenStorage, ClassList,
    eventTarget, element, htmlElement, flush, run, contactFormChoices,
};
