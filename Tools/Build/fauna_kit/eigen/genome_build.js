/* genome.html = genome_page.html with the export inlined: node genome_build.js <json> [out.html] */
/* node genome_build.js <json> <out.html> [extra.json]: the extra (genome_extras.py) is inlined as GD.extra */
const fs = require('fs'), d = __dirname, src = process.argv[2], out = process.argv[3] || d + '/genome.html', ex = process.argv[4];
const extra = ex ? 'GD.extra = ' + fs.readFileSync(ex, 'utf8').trim() + ';' : '';
fs.writeFileSync(out, fs.readFileSync(d + '/genome_page.html', 'utf8').replace('/*DATA*/', () => 'var GD = ' + fs.readFileSync(src, 'utf8').trim() + ';' + extra));
console.log('wrote', out, (fs.statSync(out).size / 1e6).toFixed(1), 'MB');
