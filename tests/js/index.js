'use strict';
/* Entry point for `node --test tests/js/`: Node 22 runs a directory given
 * to --test as a module (this file), so it loads every *.test.js here.
 * `node --test tests/js/*.test.js` runs the same tests file by file. */

const fs = require('node:fs');
const path = require('node:path');

fs.readdirSync(__dirname)
    .filter((name) => name.endsWith('.test.js'))
    .sort()
    .forEach((name) => require(path.join(__dirname, name)));
