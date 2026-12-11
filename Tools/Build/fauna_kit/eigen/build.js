/* index.html = page.html with eigenfauna.json inlined: node build.js <eigenfauna.json> */
const fs = require('fs'), d = __dirname, j = JSON.parse(fs.readFileSync(process.argv[2] || d + '/eigenfauna.json', 'utf8'));
const data = 'var EF = ' + JSON.stringify(j) + ';\nvar EF_ERR = ' + JSON.stringify(j.err) + ';';
fs.writeFileSync(d + '/index.html', fs.readFileSync(d + '/page.html', 'utf8').replace('/*DATA*/', () => data));
console.log('wrote index.html');
