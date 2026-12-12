/* THE PLAYER AND THE INTERFACE SOUNDS (web/WEBSITE.md).
   Music: the game's own soundtrack (music/tracks.json, written at build time by froglet_atlas/music.py from
   Assets/_Audio/Music) plus any tracks a person adds, kept in this browser's IndexedDB. Interface sounds are
   synthesised, short and quiet, and can be turned off; music never starts by itself. */
(() => {
'use strict';
const { $, store, esc } = FA;
const AU = (FA.audio = {});
let ctx = null, musicGain = null, sfxGain = null, analyser = null, freq = null, routed = false;
const el = new Audio(); el.preload = 'metadata';
let game = [], mine = [], cur = store.get('track', { src: 'game', i: 0 }), sfxOn = store.get('sfx', true), vizRaf = 0;
const all = () => [...game.map((t, i) => ({ ...t, src: 'game', i })), ...mine.map((t, i) => ({ ...t, src: 'mine', i }))];
const fmt = (s) => (isFinite(s) ? `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}` : '');

function unlock() {
  if (!ctx) {
    try {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      musicGain = ctx.createGain(); sfxGain = ctx.createGain(); analyser = ctx.createAnalyser();
      analyser.fftSize = 128; analyser.smoothingTimeConstant = 0.82; freq = new Uint8Array(analyser.frequencyBinCount);
      musicGain.gain.value = +$('#vol').value; sfxGain.gain.value = 0.9;
      musicGain.connect(analyser); analyser.connect(ctx.destination); sfxGain.connect(ctx.destination);
    } catch (_) { ctx = null; }
  }
  if (ctx && ctx.state === 'suspended') ctx.resume();
}
AU.unlock = unlock;
function route() { // the music through the analyser, so the little meter can move with it
  if (routed || !ctx) return;
  try { ctx.createMediaElementSource(el).connect(musicGain); routed = true; el.volume = 1; } catch (_) { el.volume = +$('#vol').value; }
}

/* ------------------------------------------------------------------ interface sounds */
const last = {};
function tone(f0, f1, dur, type, vol, delay = 0) {
  const t = ctx.currentTime + delay, o = ctx.createOscillator(), gn = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur);
  gn.gain.setValueAtTime(0.0001, t); gn.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.012, dur / 4)); gn.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(gn); gn.connect(sfxGain); o.start(t); o.stop(t + dur + 0.02);
}
AU.sfx = (name, n) => {
  if (!sfxOn || !ctx || ctx.state !== 'running') return;
  const now = performance.now(); if (now - (last[name] || 0) < (name === 'tick' ? 60 : 90)) return; last[name] = now;
  if (name === 'tick') tone(2400, 2400, 0.02, 'sine', 0.012);
  else if (name === 'click') tone(1500, 1150, 0.045, 'triangle', 0.03);
  else if (name === 'select') { tone(660, 660, 0.09, 'sine', 0.03); tone(990, 990, 0.12, 'sine', 0.024, 0.055); }
  else if (name === 'in') { tone(180, 360, 0.32, 'sine', 0.035); tone(720, 720, 0.18, 'sine', 0.01, 0.2); }
  else if (name === 'out') { tone(360, 180, 0.3, 'sine', 0.03); }
  else if (name === 'layer') { const f = 620 * Math.pow(0.94, Math.min(12, n || 1)); tone(f, f, 0.16, 'sine', 0.018); tone(f * 1.5, f * 1.5, 0.2, 'sine', 0.008, 0.03); }
  else if (name === 'mode') { tone(330, 330, 0.16, 'sine', 0.025); tone(495, 495, 0.2, 'sine', 0.02, 0.04); }
};
AU.pause = () => el.pause(); // a game opened over the map has its own sound (studio.js)
AU.setSfx = (on) => { sfxOn = !!on; store.set('sfx', sfxOn); $('#sfx').setAttribute('aria-pressed', sfxOn); if (on) unlock(); };

/* ------------------------------------------------------------------ your own tracks: IndexedDB */
const DB = { db: null };
function db() {
  if (DB.db) return Promise.resolve(DB.db);
  return new Promise((ok, no) => { const r = indexedDB.open('froglet-atlas-music', 1); r.onupgradeneeded = () => r.result.createObjectStore('tracks', { keyPath: 'id' }); r.onsuccess = () => ok((DB.db = r.result)); r.onerror = () => no(r.error); });
}
async function idb(mode, fn) { const d = await db(); return new Promise((ok, no) => { const tx = d.transaction('tracks', mode), st = tx.objectStore('tracks'), req = fn(st); tx.oncomplete = () => ok(req && req.result); tx.onerror = () => no(tx.error); }); }
async function loadMine() { try { mine = ((await idb('readonly', (s) => s.getAll())) || []).sort((a, b) => a.at - b.at).map((t) => ({ id: t.id, title: t.title, blob: t.blob, secs: t.secs })); } catch (_) { mine = []; } }
$('#file').addEventListener('change', async (e) => {
  const files = [...e.target.files].filter((f) => f.type.startsWith('audio/') || /\.(mp3|ogg|wav|m4a|aac|flac|opus|webm)$/i.test(f.name));
  for (const f of files) { const t = { id: 'u' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), title: f.name.replace(/\.[^.]+$/, ''), blob: f, at: Date.now() }; try { await idb('readwrite', (s) => s.put(t)); } catch (_) {} mine.push(t); }
  e.target.value = '';
  if (files.length) { FA.toast(`Added ${files.length} track${files.length > 1 ? 's' : ''}. They stay in this browser.`); list(true); play(all().length - files.length); }
});

/* ------------------------------------------------------------------ playing */
let objUrl = null;
function load(k) {
  const L = all(); if (!L.length) return null;
  k = ((k % L.length) + L.length) % L.length; const t = L[k];
  if (objUrl) { URL.revokeObjectURL(objUrl); objUrl = null; }
  el.src = t.src === 'game' ? t.file : (objUrl = URL.createObjectURL(t.blob));
  cur = { src: t.src, i: t.i }; store.set('track', cur);
  $('#trk').innerHTML = `<b title="${esc(t.title)}">${esc(t.title)}</b><small>${t.src === 'game' ? 'Cosmic Shore soundtrack' : 'Your music'}</small>`;
  const ci = $('#coverimg'); if (ci) ci.src = `assets/scenes/${(t.src === 'game' ? t.i : 5) % 11}.webp`; // each game track wears a scene from the game
  if ('mediaSession' in navigator) navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: t.src === 'game' ? 'Cosmic Shore' : '', album: 'Froglet Atlas' });
  list(); return t;
}
const index = () => { const L = all(), k = L.findIndex((t) => t.src === cur.src && t.i === cur.i); return k < 0 ? 0 : k; };
function play(k) {
  unlock(); route();
  if (k !== undefined || !el.src) load(k === undefined ? index() : k);
  el.play().catch(() => FA.toast('This browser blocked playback. Press play again.'));
}
el.addEventListener('play', () => { $('#playg').setAttribute('d', 'M3 1.5h3v11H3zM8 1.5h3v11H8z'); $('#play').setAttribute('aria-label', 'Pause'); viz(); });
el.addEventListener('pause', () => { $('#playg').setAttribute('d', 'M3 1.5l9 5.5-9 5.5z'); $('#play').setAttribute('aria-label', 'Play'); });
el.addEventListener('ended', () => play(index() + 1));
el.addEventListener('timeupdate', () => { const p = el.duration ? el.currentTime / el.duration : 0; $('#seek i').style.width = p * 100 + '%'; $('#seek').setAttribute('aria-valuenow', Math.round(p * 100)); $('#time').textContent = `${fmt(el.currentTime)} / ${fmt(el.duration)}`; });
el.addEventListener('error', () => { if (el.src) FA.toast('That track would not play here.'); });
$('#play').onclick = () => (el.paused ? play() : el.pause());
$('#prev').onclick = () => { if (el.currentTime > 4) el.currentTime = 0; else { const was = !el.paused; load(index() - 1); if (was) play(); } };
$('#next').onclick = () => { const was = !el.paused; load(index() + 1); if (was) play(); };
$('#vol').oninput = () => { const v = +$('#vol').value; store.set('vol', v); if (routed && musicGain) musicGain.gain.value = v; else el.volume = v; };
const seekTo = (e) => { const r = $('#seek').getBoundingClientRect(); if (el.duration) el.currentTime = FA.clamp((e.clientX - r.left) / r.width, 0, 1) * el.duration; };
$('#seek').addEventListener('pointerdown', (e) => { seekTo(e); $('#seek').setPointerCapture(e.pointerId); $('#seek').onpointermove = seekTo; });
$('#seek').addEventListener('pointerup', () => ($('#seek').onpointermove = null));
$('#seek').addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') el.currentTime += 10; if (e.key === 'ArrowLeft') el.currentTime -= 10; });
$('#sfx').onclick = () => { AU.setSfx(!sfxOn); AU.sfx('click'); };
$('#lst').onclick = () => list(!$('#list').classList.contains('on'));
if ('mediaSession' in navigator) { const ms = navigator.mediaSession; ms.setActionHandler('play', () => play()); ms.setActionHandler('pause', () => el.pause()); ms.setActionHandler('nexttrack', () => $('#next').onclick()); ms.setActionHandler('previoustrack', () => $('#prev').onclick()); }

function list(open) {
  if (open !== undefined) { $('#list').classList.toggle('on', open); $('#lst').setAttribute('aria-pressed', open); }
  if (!$('#list').classList.contains('on')) return;
  const L = all(), k = index();
  const row = (t, j) => `<button type="button" data-k="${j}" aria-current="${j === k}"><span>${esc(t.title)}</span>${t.src === 'mine' ? `<span class="x" data-del="${esc(t.id)}" title="Remove from this browser">×</span>` : `<small>${fmt(t.secs)}</small>`}</button>`;
  const g = L.filter((t) => t.src === 'game'), m = L.filter((t) => t.src === 'mine');
  $('#list').innerHTML = (g.length ? `<h5 class="cap">Cosmic Shore</h5>${g.map((t) => row(t, L.indexOf(t))).join('')}` : '<h5 class="cap">No soundtrack in this build</h5>') + `<h5 class="cap">Yours</h5>` + (m.length ? m.map((t) => row(t, L.indexOf(t))).join('') : `<button type="button" data-add><span>Add music from this computer…</span></button>`);
}
$('#list').onclick = async (e) => {
  const del = e.target.closest('[data-del]');
  if (del) { e.stopPropagation(); const id = del.dataset.del; try { await idb('readwrite', (s) => s.delete(id)); } catch (_) {} const playingIt = cur.src === 'mine' && mine[cur.i] && mine[cur.i].id === id; mine = mine.filter((t) => t.id !== id); if (playingIt) { el.pause(); cur = { src: 'game', i: 0 }; load(0); } list(); return; }
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.add !== undefined) { $('#file').click(); return; }
  play(+b.dataset.k);
};

/* ------------------------------------------------------------------ the meter: nine bars, only while music plays */
function viz() {
  const c = $('#viz'), g = c.getContext('2d'), T = FA.T();
  cancelAnimationFrame(vizRaf);
  const draw = () => {
    const W = c.width, H = c.height; g.clearRect(0, 0, W, H);
    const n = 9, bw = W / (n * 1.6), live = !el.paused && analyser && routed;
    if (live) analyser.getByteFrequencyData(freq);
    for (let i = 0; i < n; i++) {
      const v = live ? freq[Math.min(freq.length - 1, Math.floor(Math.pow(i / n, 1.6) * freq.length * 0.7) + 1)] / 255 : 0.12 + 0.08 * Math.sin(i * 1.7);
      const h = Math.max(3, v * H * 0.78); g.fillStyle = i % 3 === 1 ? FA.T().cta : FA.T().a1; g.globalAlpha = live ? 0.95 : 0.5;
      g.fillRect(W * 0.12 + i * bw * 1.6, (H - h) / 2, bw, h);
    }
    g.globalAlpha = 1;
    if (!el.paused) vizRaf = requestAnimationFrame(draw);
  };
  void T; draw();
}

AU.init = async () => {
  const v = store.get('vol', 0.6); $('#vol').value = v; el.volume = v;
  $('#sfx').setAttribute('aria-pressed', sfxOn);
  try { const j = await (await fetch('music/tracks.json')).json(); game = j.tracks || []; } catch (_) { game = []; }
  await loadMine();
  const L = all(); if (L.length) { if (!L.find((t) => t.src === cur.src && t.i === cur.i)) cur = { src: 'game', i: 0 }; load(index()); }
  else $('#trk').innerHTML = '<b>No music yet</b><small>Add your own with Add music</small>';
  viz();
};
const first = () => { unlock(); removeEventListener('pointerdown', first, true); removeEventListener('keydown', first, true); };
addEventListener('pointerdown', first, true); addEventListener('keydown', first, true);
})();
