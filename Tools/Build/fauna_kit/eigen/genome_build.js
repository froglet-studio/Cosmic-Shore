/* genome.html = genome_page.html with the export inlined: node genome_build.js <json> [out.html] */
const fs = require('fs'), d = __dirname, src = process.argv[2], out = process.argv[3] || d + '/genome.html';
fs.writeFileSync(out, fs.readFileSync(d + '/genome_page.html', 'utf8').replace('/*DATA*/', () => 'var GD = ' + fs.readFileSync(src, 'utf8').trim() + ';'));
console.log('wrote', out, (fs.statSync(out).size / 1e6).toFixed(1), 'MB');
