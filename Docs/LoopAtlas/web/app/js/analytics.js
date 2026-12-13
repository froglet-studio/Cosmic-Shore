/* FROGLET ANALYTICS IN THE ATLAS (web/WEBSITE.md "Froglet Analytics"). Shombith, 2026-12-13: "the instrumentation
   that we have in Froglet Analytics should be completely added to the atlas", in time for Ian's next play test.
   The Instrumentation map (views/data.py) already holds every event, its parameters, the envelope and the plan; this
   file lays what Froglet Analytics has actually received over it, read through the atlas's own server
   (server/src/analytics.js: the read key never reaches a browser, and only Froglets and Frogs get numbers):
   - each sent event's rim on the tree says where it stands: sent by the newest build, only by older builds, quiet for
     a month, or never seen; its card says when it was last seen, on which builds (and versions) and devices;
   - the Live test place watches a play test as it happens: the newest events, who is playing (a short tag per player,
     never their id), and which parameters arrived, updated every few seconds while its card is open.
   Calm by rule (Shombith, 2026-12-12): words and times, no big numbers. In the claude.ai preview (no server) it shows
   clearly marked sample data, so the look can be judged. */
(() => {
'use strict';
const { $, esc, BASE } = FA;
const PREVIEW = !BASE;
const PV_READ = PREVIEW && ['plan', 'initiate'].includes(FA.previewRole || 'initiate'); // the preview's Froglets and Frogs
const ST = {
  current: { col: '#5bd38a', word: 'Newest build', long: 'Sent by the newest build', open: false },
  recent: { col: '#f7c948', word: 'Older builds', long: 'Seen this month, but not from the newest build', open: true },
  earlier: { col: '#f0a35e', word: 'Quiet', long: 'Not seen for a month', open: true },
  never: { col: '#e8452c', word: 'Never seen', long: 'Froglet Analytics has never received it', open: true },
};
const BUILDS = { editor: 'Editor', web: 'Web', development: 'Development', release: 'Release', port: 'Amoebius' };
const DEVICES = { windows: 'Windows', mac: 'Mac', linux: 'Linux', web_desktop: 'Web on a computer', web_mobile: 'Web on a phone', web: 'Web',
  iphone: 'iPhone', ipad: 'iPad', ios: 'iOS', android_phone: 'Android phone', android_tablet: 'Android tablet', android: 'Android', other: 'Other' };
const S = { state: null, ins: null, at: 0, err: null, live: null, liveErr: null, q: { minutes: '15', build: 'all', who: '' }, timer: 0 };

async function get(p) {
  const r = await fetch(BASE + p, { credentials: 'same-origin' });
  let j = null; try { j = await r.json(); } catch (_) {}
  if (!r.ok) { const e = new Error((j && j.message) || 'HTTP ' + r.status); e.status = r.status; throw e; }
  return j;
}
async function state() {
  if (S.state) return S.state;
  if (PREVIEW) return (S.state = { on: true, mayRead: PV_READ, sample: true });
  try { S.state = await get('api/analytics'); } catch (_) { S.state = { on: false, mayRead: false }; }
  return S.state;
}
async function instrumentation(force) {
  const st = await state(); if (!st.on || !st.mayRead) return null;
  if (!force && S.ins && Date.now() - S.at < 5 * 60e3) return S.ins;
  try { S.ins = st.sample ? sampleIns() : await get('api/analytics/instrumentation'); S.at = Date.now(); S.err = null; }
  catch (e) { S.err = e.message; }
  FA.marks && FA.marks.forget('data'); FA.wake && FA.wake();
  return S.ins;
}

/* ------------------------------------------------------------------ words */
const rel = (ms) => {
  if (!ms) return '';
  const s = Math.max(0, (Date.now() - ms) / 1000);
  if (s < 60) return Math.round(s) + ' s ago'; if (s < 3600) return Math.round(s / 60) + ' min ago';
  if (s < 86400) return Math.round(s / 3600) + ' h ago';
  return new Date(ms).toLocaleDateString(undefined, { day: 'numeric', month: 'short' });
};
const dayWord = (d) => (d ? new Date(d + 'T12:00:00Z').toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: d.slice(0, 4) === String(new Date().getFullYear()) ? undefined : 'numeric' }) : '');
const when = (ms, day) => (ms ? rel(ms) : dayWord(day));
const buildName = (k) => BUILDS[k] || k;
const deviceName = (k) => DEVICES[k] || k;
const dot = (c) => `<i class="fa-dot" style="--c:${esc(c)}"></i>`;

/* ------------------------------------------------------------------ the tree: an event's rim (marks.js asks) */
function status(vid, id) {
  if (vid === 'data' && id === 'live:test') { // while its card is open: green as long as events keep coming
    const last = S.live && S.live.events && S.live.events[0];
    return last && Date.now() - last.ms < 120e3 ? { key: 'an-live', col: ST.current.col, word: 'Live now', open: false } : null;
  }
  if (vid !== 'data' || !id.startsWith('ev:')) return null;
  if (PV_READ && !S.ins && FA.A.recs.data) { S.state = S.state || { on: true, mayRead: true, sample: true }; S.ins = sampleIns(); }
  const e = S.ins && S.ins.events && S.ins.events[id.slice(3)]; if (!e || !ST[e.status]) return null;
  return { key: 'an-' + e.status, ...ST[e.status] };
}

/* ------------------------------------------------------------------ the card */
function eventPart(name) {
  const e = S.ins && S.ins.events && S.ins.events[name];
  if (!e) return `<p class="fa-quiet">Froglet Analytics does not list this event: it is proposed, not sent yet.</p>`;
  const s = ST[e.status], cur = S.ins.current || {};
  let h = `<p class="fa-st">${dot(s.col)}<b>${esc(s.long)}</b>${e.last_ms || e.last_day ? ` · last seen ${esc(when(e.last_ms, e.last_day))}` : ''}</p>`;
  const builds = Object.entries(e.builds || {}).sort((a, b) => (b[1].last_ms || 0) - (a[1].last_ms || 0) || String(b[1].last_day).localeCompare(String(a[1].last_day)));
  const rows = [];
  for (const [k, b] of builds) {
    const newest = cur[k] && cur[k].version, onNew = (e.on_current || []).includes(k);
    const vs = (b.versions || []).slice(0, 3).join(', ');
    rows.push(`<dt>${esc(buildName(k))}</dt><dd>${onNew ? dot(ST.current.col) : newest ? dot(ST.recent.col) : ''}${esc(vs || 'no version sent')}${newest && !onNew ? ` <span class="fa-quiet">(newest is ${esc(newest)})</span>` : ''} · ${esc(when(b.last_ms, b.last_day))}</dd>`);
  }
  const devs = Object.entries(e.devices || {}).sort((a, b) => (b[1].last_ms || 0) - (a[1].last_ms || 0)).map(([k]) => deviceName(k));
  if (rows.length) h += `<dl>${rows.join('')}${devs.length ? `<dt>Devices</dt><dd>${esc(devs.join(', '))}</dd>` : ''}${e.first_day ? `<dt>First seen</dt><dd>${esc(dayWord(e.first_day))}</dd>` : ''}</dl>`;
  if (e.history_only) h += `<p class="fa-quiet">Only in the history brought over from PostHog.</p>`;
  return h;
}
function summaryPart() {
  const ins = S.ins; if (!ins) return '';
  const n = { current: 0, recent: 0, earlier: 0, never: 0 };
  for (const e of Object.values(ins.events || {})) if (e.expected && n[e.status] !== undefined) n[e.status]++;
  const legend = Object.entries(n).filter(([, c]) => c).map(([k, c]) => `<span>${dot(ST[k].col)}${esc(ST[k].word)} <b>${c}</b></span>`).join('');
  const cur = Object.entries(ins.current || {}).sort((a, b) => (b[1].last_ms || 0) - (a[1].last_ms || 0)).map(([k, c]) => `${buildName(k)} ${c.version}`);
  return `<div class="fa-legend">${legend}</div>${cur.length ? `<p class="fa-quiet">Newest builds heard from: ${esc(cur.join(' · '))}</p>` : ''}`;
}
async function card(vid, id) {
  $('#card').classList.toggle('wide', vid === 'data' && id === 'live:test');
  if (vid !== 'data') return stopLive();
  const isEv = id.startsWith('ev:'), isLive = id === 'live:test', isTop = id === 'data' || id === 'bucket:data/events';
  if (!isLive) stopLive();
  if (!isEv && !isLive && !isTop) return;
  const st = await state(); if (FA.S.sel !== id) return;
  const box = document.createElement('section'); box.className = 'fa-an'; box.dataset.on = id;
  const head = `<h3 class="cap">${isLive ? 'Live' : 'Froglet Analytics'}${st.sample && st.mayRead ? ' <span class="fa-sample">Sample data</span>' : ''}</h3>`;
  if (!st.on) box.innerHTML = head + `<p class="fa-quiet">Froglet Analytics isn't connected to the atlas yet.</p>`;
  else if (!st.mayRead) { if (!isLive) return; box.innerHTML = head + `<p class="fa-quiet">Live data isn't open to your account.</p>`; }
  else if (isLive) { box.innerHTML = head + liveShell(st); }
  else {
    await instrumentation(); if (FA.S.sel !== id) return;
    box.innerHTML = head + (S.err && !S.ins ? `<p class="fa-quiet">Froglet Analytics didn't answer just now.</p>` : isEv ? eventPart(id.slice(3)) : summaryPart());
  }
  const acts = $('#cardbody .acts'); acts ? acts.before(box) : $('#cardbody').appendChild(box);
  if (isLive && st.on && st.mayRead) startLive(box);
}

/* ------------------------------------------------------------------ the Live test */
const MINUTES = [['5', 'Last 5 minutes'], ['15', 'Last 15 minutes'], ['60', 'Last hour'], ['180', 'Last 3 hours']];
function liveShell(st) {
  const opt = (list, v) => list.map(([k, n]) => `<option value="${esc(k)}"${k === v ? ' selected' : ''}>${esc(n)}</option>`).join('');
  return `${st.sample ? '<p class="fa-quiet">The preview has no connection to Froglet Analytics, so these events are made up to show the look.</p>' : ''}
    <div class="fa-ctl"><select data-q="build" aria-label="Build">${opt([['all', 'Every build'], ...Object.entries(BUILDS)], S.q.build)}</select>
    <select data-q="minutes" aria-label="Window">${opt(MINUTES, S.q.minutes)}</select></div>
    <h3 class="cap">Playing</h3><div class="chips fa-who"></div>
    <h3 class="cap">Events, newest first</h3><ol class="fa-feed"><li class="fa-quiet">Listening…</li></ol>
    <p class="fa-quiet fa-foot">Updates every few seconds while this card is open. Each player is a short tag, never their id.</p>`;
}
function liveRender(box) {
  const L = S.live, who = box.querySelector('.fa-who'), feed = box.querySelector('.fa-feed'); if (!who || !feed) return;
  if (S.liveErr && !L) { feed.innerHTML = `<li class="fa-quiet">Froglet Analytics didn't answer just now.</li>`; return; }
  if (!L) return;
  const tag = (p) => `${p.who.slice(0, 4)} · ${buildName(p.build_kind)}${p.app_version ? ' ' + p.app_version : ''} · ${deviceName(p.device)}${p.ai_test ? ' · AI test' : ''}`;
  who.innerHTML = L.players.length ? [`<button type="button" data-who="" aria-pressed="${!S.q.who}">Everyone</button>`,
    ...L.players.slice(0, 12).map((p) => `<button type="button" data-who="${esc(p.who)}" aria-pressed="${S.q.who === p.who}" title="Last event ${esc(rel(p.last_ms))}">${esc(tag(p))}</button>`)].join('')
    : '<span class="fa-quiet">Nobody in this window.</span>';
  const evs = S.q.who ? L.events.filter((e) => e.who === S.q.who) : L.events;
  feed.innerHTML = evs.length ? evs.slice(0, 80).map((e) => {
    const ps = Object.entries(e.params || {}), shown = ps.filter(([, v]) => v !== true).slice(0, 4).map(([k, v]) => `${k} ${v}`), rest = ps.length - shown.length;
    return `<li><time>${esc(rel(e.ms))}</time><button type="button" data-ev="${esc(e.event)}">${esc(e.event)}</button><small>${esc(buildName(e.build_kind))}${e.app_version ? ' ' + esc(e.app_version) : ''} · ${esc(deviceName(e.device))} · ${esc(e.who.slice(0, 4))}${e.ai_test ? ' · AI test' : ''}</small>`
      + (shown.length || rest ? `<span class="fa-p">${esc(shown.join(' · '))}${rest > 0 ? `${shown.length ? ' · ' : ''}${rest} more arrived` : ''}</span>` : '')
      + (e.missing && e.missing.length ? `<span class="fa-miss">${dot(ST.never.col)}Missing ${esc(e.missing.slice(0, 4).join(', '))}${e.missing.length > 4 ? '…' : ''}</span>` : '')
      + (e.listed === false ? `<span class="fa-miss">${dot(ST.recent.col)}Not in the event list</span>` : '') + '</li>';
  }).join('') : `<li class="fa-quiet">No events in this window yet. Start the game and they show up here.</li>`;
}
async function livePoll(box) {
  if (!box.isConnected || FA.S.sel !== 'live:test' || $('#card').classList.contains('off')) return stopLive();
  if (document.hidden) return;
  const q = new URLSearchParams({ minutes: S.q.minutes }); if (S.q.build !== 'all') q.set('build', S.q.build);
  try { S.live = S.state.sample ? sampleLive() : await get('api/analytics/live?' + q); S.liveErr = null; } catch (e) { S.liveErr = e.message; }
  liveRender(box);
  FA.marks && FA.marks.forget('data'); FA.wake && FA.wake(); // the place's own rim says whether events are coming
}
function startLive(box) {
  stopLive();
  box.onchange = (e) => { const s = e.target.closest('select'); if (!s) return; S.q[s.dataset.q] = s.value; S.q.who = ''; S.live = null; livePoll(box); };
  box.onclick = (e) => {
    const b = e.target.closest('button'); if (!b) return; FA.audio && FA.audio.sfx('click');
    if (b.dataset.who !== undefined) { S.q.who = b.dataset.who; liveRender(box); }
    if (b.dataset.ev) FA.goTo('ev:' + b.dataset.ev, 'data');
  };
  if (S.live) liveRender(box);
  livePoll(box); S.timer = setInterval(() => livePoll(box), 5000);
}
function stopLive() { if (S.timer) clearInterval(S.timer); S.timer = 0; }

/* ------------------------------------------------------------------ the preview's sample data (never on the website) */
function hash(s) { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; return h; }
function sampleIns() {
  const R = FA.A.recs.data || {}, now = Date.now(), events = {};
  const cur = { editor: { version: '0.4.2', last_ms: now - 4 * 60e3 }, web: { version: '0.4.1', last_ms: now - 3 * 3600e3 }, release: { version: '0.4.0', last_ms: now - 26 * 3600e3 } };
  for (const [id, r] of Object.entries(R)) {
    if (!id.startsWith('ev:') || r.st !== 'sent') continue;
    const h = hash(id) % 20, status = h < 14 ? 'current' : h < 17 ? 'recent' : h < 19 ? 'earlier' : 'never';
    const last = status === 'current' ? now - (h + 1) * 41 * 60e3 : status === 'recent' ? now - (h - 10) * 86400e3 : null;
    const day = status === 'earlier' ? new Date(now - (40 + h) * 86400e3).toISOString().slice(0, 10) : null;
    events[id.slice(3)] = { expected: true, status, last_ms: last, last_day: day || (last && new Date(last).toISOString().slice(0, 10)),
      first_day: status === 'never' ? null : '2026-10-02', on_current: status === 'current' ? ['editor', 'web'] : [],
      builds: status === 'never' ? {} : { editor: { last_ms: last, versions: status === 'current' ? ['0.4.2', '0.4.1'] : ['0.3.9'] }, web: { last_ms: last && last - 3600e3, versions: status === 'current' ? ['0.4.1'] : ['0.3.8'] } },
      devices: status === 'never' ? {} : { windows: { last_ms: last }, web_desktop: { last_ms: last && last - 3600e3 } }, history_only: status === 'earlier' };
  }
  return { sample: true, current: cur, events };
}
function sampleLive() {
  const R = FA.A.recs.data || {}, now = Date.now(), names = ['menu_ready', 'game_started', 'ui_action', 'game_completed', 'play_again_pressed', 'setting_changed'];
  const players = [{ who: 'a3f19c20', build_kind: 'editor', app_version: '0.4.2', device: 'windows' }, { who: '7be0d415', build_kind: 'web', app_version: '0.4.1', device: 'web_desktop' }];
  const t0 = Math.floor(now / 7000), events = [];
  for (let i = 0; i < 14; i++) {
    const p = players[(t0 - i) % 2 === 0 ? 0 : 1], name = names[(t0 - i) % names.length], rec = R['ev:' + name] || {}, params = {};
    for (const k of rec.c || []) { const q = R[k]; if (!q) continue; const n = q.n, t = (q.f || []).find((f) => f[0] === 'Type'); params[n] = /^(game_mode)$/.test(n) ? 'SkimRace' : /vessel_class/.test(n) ? 'Squirrel' : t && /int|long/.test(t[1]) ? 2 : t && t[1] === 'bool' ? false : true; }
    const missing = name === 'game_started' && i % 3 === 0 ? ['element'] : [];
    for (const m of missing) delete params[m];
    events.push({ ms: now - i * 17e3 - (now % 7000), event: name, who: p.who, build_kind: p.build_kind, app_version: p.app_version, device: p.device, params, missing, listed: true });
  }
  return { sample: true, players: players.map((p, i) => ({ ...p, last_ms: now - i * 17e3, events: 7 })), events };
}

FA.analytics = { state, instrumentation, status, card };
if (!PREVIEW) {
  setTimeout(() => instrumentation(), 1200); // the rims are ready before anyone reaches the Instrumentation map
  setInterval(() => { if (!document.hidden && S.state && S.state.on && S.state.mayRead) instrumentation(true); }, 5 * 60e3);
}
})();
