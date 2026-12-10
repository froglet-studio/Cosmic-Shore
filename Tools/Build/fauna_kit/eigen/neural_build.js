/* neural.html = neural_page.html with the export inlined: node neural_build.js <nl.json> [out.html] */
const fs = require('fs'), d = __dirname, src = process.argv[2] || d + '/neural.json';
const out = process.argv[3] || d + '/neural.html';
const data = 'var NF = ' + fs.readFileSync(src, 'utf8').trim() + ';';
fs.writeFileSync(out, fs.readFileSync(d + '/neural_page.html', 'utf8').replace('/*DATA*/', () => data));
console.log('wrote', out, (fs.statSync(out).size / 1e6).toFixed(1), 'MB');
