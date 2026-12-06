const fs = require('node:fs');
const path = require('node:path');
const cases = require('./casi.json');
const file = path.join(__dirname, 'CRIC-sei-prototipi-R2.html');
const html = fs.readFileSync(file, 'utf8');
const range = /\/\* CASES-START \*\/[\s\S]*?\/\* CASES-END \*\//g;
if ([...html.matchAll(range)].length !== 1) throw Error('Blocco dati mancante o duplicato');
const data = JSON.stringify(cases).replace(/</g, '\\u003c');
fs.writeFileSync(file, html.replace(range, () => '/* CASES-START */ ' + data + ' /* CASES-END */'));
