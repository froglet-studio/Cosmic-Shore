/* ============================================================================
   FROGLET ATLAS WEBSITE — THE STUDIO: who you are, our games, the chat, the people and sticky notes.
   Shombith, 2026-12-12: "Roles should be: Guest (read only onboarding), tadpole (read everything excluding credentials
   and API keys or passwords, edit anywhere but only suggest maybe in the form of sticky notes), froglets (everything
   of tadpole + planning ...) and last frogs they have all the permissions including enacting them ... There are only
   4 frogs as of now and they can assign roles we can have a discord like chat room and user online area as well ...
   Create another section here called our games with a playable 2x2 matrix."

   The rail's tabs (Atlas, Games, Chat, People) open a page over the map (#panel); the account sits top right (#me).
   The server side is ../server (accounts.js: accounts and roles, hub.js: the chat and who is online). With no server
   (the claude.ai preview, BASE empty) the pages show sample people and messages, and say so.
   Calm, as the rest of the site (WEBSITE.md): no counts, few labels, details folded away.
   ========================================================================== */
(() => {
const { $, esc, BASE, store } = FA;
const PREVIEW = !BASE;
const sfx = (n) => FA.audio && FA.audio.sfx(n);

/* the roles (model/access.yaml keeps the same four; what each can do is in web/PORT.md "Roles", not on the site:
   Shombith, 2026-12-12, "Dont need this info on the site") */
const LADDER = [{ id: 'view', name: 'Guest' }, { id: 'propose', name: 'Tadpole' }, { id: 'plan', name: 'Froglet' }, { id: 'initiate', name: 'Frog' }];
const ROLE_NAME = Object.fromEntries(LADDER.map((r) => [r.id, r.name]));
const roleClass = (name) => 'r-' + String(name || 'Guest').toLowerCase();

/* our games: one 2x2, galactic or planetary by tabletop or action RPG. Where a game sits is data, so moving one is a
   line here. Shombith, 2026-12-12: Cosmic Shore and Before the Sky are galactic action RPGs, Slipstream and Windrift
   planetary tabletop; today's Tumult game is to be named Windrift, and there is no "Tumult Landfall" (that is Before
   the Sky). A square with no game says Open; a game with no link yet says Coming; nothing about one is made up here. */
const COLS = [{ id: 'tabletop', name: 'Tabletop' }, { id: 'action', name: 'Action RPG' }];
const ROWS = [{ id: 'galactic', name: 'Galactic' }, { id: 'planetary', name: 'Planetary' }];
const GAMES = [
  { id: 'cosmicshore', name: 'Cosmic Shore', col: 'action', row: 'galactic', line: 'The party game for pilots: fly a vessel through the HyperSea.', art: 'assets/scenes/2.webp', play: 'https://www.froglet.games/play' },
  { id: 'beforethesky', name: 'Before the Sky', col: 'action', row: 'galactic', line: '', art: 'assets/scenes/7.webp', play: null },
  { id: 'slipstream', name: 'Slipstream', col: 'tabletop', row: 'planetary', line: '', art: 'assets/games/slipstream.webp', play: null },
  { id: 'windrift', name: 'Windrift', col: 'tabletop', row: 'planetary', line: 'A tabletop RPG crossed with a board game, played in the browser.', art: 'assets/games/windrift.webp', play: 'https://www.froglet.games/tumult/play/' },
];

/* ------------------------------------------------------------------ who you are */
const ME = { m: null };
async function api(p, opt) {
  const r = await fetch(BASE + p, { credentials: 'same-origin', ...(opt || {}), headers: { 'content-type': 'application/json', ...((opt && opt.headers) || {}) } });
  let j = null; try { j = await r.json(); } catch (_) {}
  if (!r.ok) { const e = new Error((j && j.message) || (j && j.error) || 'HTTP ' + r.status); e.status = r.status; throw e; }
  return j;
}
const initials = (n) => String(n || '?').trim().split(/[\s._-]+/).filter(Boolean).slice(0, 2).map((w) => w[0].toUpperCase()).join('') || '?';
const hue = (s) => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; return h % 360; };
const face = (p, cls = '') => `<span class="av ${cls}" style="--h:${hue(p.id || p.name)}" aria-hidden="true">${esc(initials(p.name))}</span>`;
const tag = (name) => `<span class="role ${roleClass(name)}">${esc(name || 'Guest')}</span>`;

async function loadMe() {
  if (PREVIEW) { // who you are in the preview is picked with "See it as" (pvSwitch below)
    const r = ROLE_NAME[FA.previewRole] ? FA.previewRole : FA.previewRole === 'guest' ? 'guest' : 'initiate';
    ME.m = r === 'guest' ? { userId: 'guest', name: 'Guest', guest: true, member: false, preview: true }
      : { userId: 'you', name: 'You', username: 'you', roleName: ROLE_NAME[r], atlasRole: r, member: r !== 'view', frog: r === 'initiate', preview: true };
  }
  else { try { ME.m = await api('api/me'); } catch (_) { ME.m = null; } }
  renderMe();
  if (ME.m && ME.m.member) live();
}
function renderMe() {
  const m = ME.m, box = $('#me'); if (!box) return;
  if (!m) { box.innerHTML = ''; return; }
  if (m.guest) { box.innerHTML = `<span class="who">${face({ id: 'guest', name: 'Guest' }, 'g')}<span><b>Guest</b><small>Looking around</small></span></span>${PREVIEW ? '' : `<a class="btn" href="${esc(BASE + 'signin?back=' + encodeURIComponent(location.pathname))}">Sign in</a>`}`; pvSwitch(box); return; }
  box.innerHTML = `<button class="who" type="button" aria-haspopup="true" aria-expanded="false">${face({ id: m.userId, name: m.name })}<span><b>${esc(m.name)}</b>${tag(m.roleName)}</span></button>
    <div class="menu" hidden><div class="cap">Signed in${m.username ? ' as @' + esc(m.username) : ''}</div><button type="button" data-p="people">People and roles</button>${PREVIEW ? '' : `<a href="${esc(BASE + 'auth/out')}">Sign out</a>`}</div>`;
  const b = box.querySelector('.who'), menu = box.querySelector('.menu');
  b.onclick = (e) => { e.stopPropagation(); menu.hidden = !menu.hidden; b.setAttribute('aria-expanded', !menu.hidden); sfx('click'); };
  menu.onclick = (e) => { const x = e.target.closest('[data-p]'); if (x) { menu.hidden = true; open(x.dataset.p); } };
  pvSwitch(box);
}
/* The preview only (no server): "See it as" a Guest, a Tadpole, a Froglet or a Frog, and replay the welcome. Picking
   one starts the page again as that person, from the welcome. Never on the website. */
const PV_ROLES = [['guest', 'Guest'], ['propose', 'Tadpole'], ['plan', 'Froglet'], ['initiate', 'Frog']];
function pvSwitch(box) {
  if (!PREVIEW) return;
  const cur = (ME.m && ME.m.guest) ? 'guest' : (ME.m && ME.m.atlasRole) || 'initiate';
  const w = document.createElement('div'); w.className = 'pvas';
  w.innerHTML = `<button class="btn" type="button" aria-haspopup="true" aria-expanded="false"><span>See it as</span><b>${esc((PV_ROLES.find((r) => r[0] === cur) || [0, 'Frog'])[1])}</b></button>
    <div class="pvmenu" hidden><div class="cap">Preview: see the atlas as</div>${PV_ROLES.map(([id, n]) => `<button type="button" data-r="${id}" aria-current="${id === cur}">${n}</button>`).join('')}<button type="button" data-r="welcome">Replay the welcome</button></div>`;
  box.appendChild(w);
  const b = w.querySelector('.btn'), menu = w.querySelector('.pvmenu');
  b.onclick = (e) => { e.stopPropagation(); menu.hidden = !menu.hidden; b.setAttribute('aria-expanded', !menu.hidden); sfx('click'); };
  menu.onclick = (e) => {
    const x = e.target.closest('[data-r]'); if (!x) return; sfx('select');
    const role = x.dataset.r === 'welcome' ? cur : x.dataset.r;
    store.set('pvRole', role); store.set('seen', 0); store.set('last', null); store.set('shelf', null);
    location.hash = 'as=' + role + '&welcome'; location.reload();
  };
  document.addEventListener('click', (e) => { if (!menu.hidden && !e.target.closest('.pvas')) { menu.hidden = true; b.setAttribute('aria-expanded', 'false'); } });
}
document.addEventListener('click', (e) => { const box = $('#me'), menu = box && box.querySelector('.menu'); if (menu && !menu.hidden && !e.target.closest('#me')) { menu.hidden = true; box.querySelector('.who').setAttribute('aria-expanded', 'false'); } });

/* ------------------------------------------------------------------ the page over the map */
const P = { page: null, room: 'general', game: null };
function open(page) {
  if (page === 'atlas') return close();
  P.page = page; document.body.classList.add('panel-on'); document.body.classList.remove('rail-on');
  $('#panel').hidden = false; $('#panel').dataset.page = page;
  tabs(); sfx('mode');
  ({ games, chat, people })[page]();
  history.replaceState(null, '', location.pathname + location.search + '#p=' + page);
}
function close() {
  if (!P.page) return;
  P.page = null; P.game = null; document.body.classList.remove('panel-on');
  $('#panel').hidden = true; $('#pb').innerHTML = ''; tabs();
  if (/^#p=/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search);
  FA.wake && FA.wake();
}
function tabs() { document.querySelectorAll('#studio button').forEach((b) => b.setAttribute('aria-current', (P.page || 'atlas') === b.dataset.p)); }
function head(kicker, title, sub) { $('#pk').textContent = kicker; $('#ph').textContent = title; $('#psub').textContent = sub || ''; }

/* ------------------------------------------------------------------ our games: the 2x2 */
function games() {
  P.game = null;
  head('Froglet', 'Our games', 'Where each game sits: how big its world is, and how it plays.');
  const tile = (g) => `<div class="gtile"><img src="${esc(g.art)}" alt="" loading="lazy"><span class="sh"></span>
      <div class="gtx"><b>${esc(g.name)}</b>${g.line ? `<p>${esc(g.line)}</p>` : ''}
      ${g.play ? `<button class="cta" type="button" data-play="${g.id}">Play</button>` : '<span class="soon">Coming</span>'}</div></div>`;
  const cell = (r, c) => {
    const gs = GAMES.filter((x) => x.row === r.id && x.col === c.id);
    if (!gs.length) return `<div class="gcell open" data-r="${r.id}" data-c="${c.id}"><span class="cap">${esc(r.name)} · ${esc(c.name)}</span><b>Open</b><p>Nothing here yet.</p></div>`;
    return `<div class="gcell" data-r="${r.id}" data-c="${c.id}"><span class="gq cap">${esc(r.name)} · ${esc(c.name)}</span><div class="gtiles">${gs.map(tile).join('')}</div></div>`;
  };
  $('#pb').innerHTML = `<div class="matrix">
    <span class="ax top">${esc(ROWS[0].name)}</span><span class="ax bottom">${esc(ROWS[1].name)}</span>
    <span class="ax left">${esc(COLS[0].name)}</span><span class="ax right">${esc(COLS[1].name)}</span>
    <div class="quad">${ROWS.map((r) => COLS.map((c) => cell(r, c)).join('')).join('')}<i class="cross h"></i><i class="cross v"></i></div></div>`;
  const m = $('#pb .matrix');
  m.onmouseover = (e) => { const c = e.target.closest('.gcell'); m.dataset.r = c ? c.dataset.r : ''; m.dataset.c = c ? c.dataset.c : ''; };
  m.onmouseleave = () => { m.dataset.r = ''; m.dataset.c = ''; };
  m.onclick = (e) => { const b = e.target.closest('[data-play]'); if (b) play(b.dataset.play); };
}
function play(id) {
  const g = GAMES.find((x) => x.id === id); if (!g || !g.play) return;
  P.game = id; sfx('select');
  FA.audio && FA.audio.pause && FA.audio.pause(); // the game has its own sound
  head('Our games', g.name, '');
  $('#pb').innerHTML = `<div class="gplay"><div class="gbar"><button class="btn" type="button" data-back>Our games</button><span class="cap">${esc(g.line)}</span><a class="btn" href="${esc(g.play)}" target="_blank" rel="noopener">Open in a new tab</a></div>
    <iframe src="${esc(g.play)}" title="${esc(g.name)}" allow="autoplay; fullscreen; gamepad; clipboard-write" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>`;
  $('#pb [data-back]').onclick = () => { sfx('click'); games(); };
}

/* ------------------------------------------------------------------ the live line: chat and who is online */
const L = { ws: null, wait: 2000, online: [], rooms: ['general', 'ideas', 'builds'], msgs: {}, unread: new Set(), ping: 0 };
const ROOMS = { general: 'Anything at all', ideas: 'Ideas for the games and the studio', builds: 'Builds, tests and what broke' };
function live() {
  if (PREVIEW) { sample(); return; }
  if (L.ws && L.ws.readyState < 2) return;
  const u = new URL(BASE + 'api/live', location.href); u.protocol = u.protocol === 'https:' ? 'wss:' : 'ws:';
  let ws; try { ws = new WebSocket(u); } catch (_) { return; }
  L.ws = ws;
  ws.onopen = () => { L.wait = 2000; clearInterval(L.ping); L.ping = setInterval(() => ws.readyState === 1 && ws.send(JSON.stringify({ op: 'ping' })), 45000); };
  ws.onmessage = (e) => {
    let m; try { m = JSON.parse(e.data); } catch (_) { return; }
    if (m.t === 'online') { L.online = m.online || []; drawOnline(); }
    if (m.t === 'chat' && m.msg) {
      (L.msgs[m.room] ||= []).push(m.msg);
      if (P.page === 'chat' && P.room === m.room) { drawMsgs(true); if (m.msg.by !== ME.m.userId) sfx('tick'); }
      else if (m.msg.by !== ME.m.userId) { L.unread.add(m.room); dots(); }
    }
    if (m.t === 'error' && m.message && P.page === 'chat') FA.toast(m.message);
  };
  ws.onclose = () => { clearInterval(L.ping); L.ws = null; setTimeout(live, L.wait); L.wait = Math.min(L.wait * 2, 30000); };
}
function dots() {
  const any = L.unread.size > 0;
  const t = document.querySelector('#studio [data-p=chat]'); if (t) t.classList.toggle('new', any);
  document.querySelectorAll('#chan button').forEach((b) => b.classList.toggle('new', L.unread.has(b.dataset.room)));
}
async function loadRoom(room) {
  if (L.msgs[room] && L.msgs[room].fetched) return;
  if (PREVIEW) return;
  try { const j = await api('api/chat?room=' + encodeURIComponent(room)); L.msgs[room] = Object.assign(j.messages || [], { fetched: true }); if (j.rooms) L.rooms = j.rooms; }
  catch (e) { L.msgs[room] = Object.assign([], { fetched: false }); }
}

function locked(what) {
  const m = ME.m || {};
  const ask = m.guest ? (PREVIEW ? '<p>On the website, a Guest signs in or makes an account here.</p>' : `<a class="cta" href="${esc(BASE + 'signin?back=' + encodeURIComponent(location.pathname))}">Sign in or make an account</a>`) : '<p>Ask one of the Frogs for a role. If you are a Frog, claim it on the People page.</p>';
  return `<div class="locked"><span class="cap">For Tadpoles and up</span><b>${esc(what)}</b><p>${m.guest ? 'Guests look around the onboarding maps.' : 'You are a Guest for now.'}</p>${ask}</div>`;
}

async function chat() {
  head('Studio', 'Chat', '');
  if (!ME.m || !ME.m.member) { $('#pb').innerHTML = locked('The chat'); return; }
  $('#pb').innerHTML = `<div class="chat"><nav id="chan" aria-label="Rooms"></nav>
    <section class="room"><header id="rhead"></header><div id="msgs" role="log" aria-live="polite"></div>
      <form id="say" autocomplete="off"><textarea id="sayt" rows="1" maxlength="2000" placeholder="Message"></textarea><button class="cta" type="submit">Send</button></form></section>
    <aside id="online" aria-label="Online now"></aside></div>`;
  $('#chan').onclick = (e) => { const b = e.target.closest('button'); if (b) { sfx('click'); room(b.dataset.room); } };
  const t = $('#sayt');
  t.oninput = () => { t.style.height = 'auto'; t.style.height = Math.min(t.scrollHeight, 160) + 'px'; };
  t.onkeydown = (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('#say').requestSubmit(); } };
  $('#say').onsubmit = (e) => { e.preventDefault(); send(t.value); t.value = ''; t.oninput(); };
  drawOnline(); await room(P.room);
}
async function room(r) {
  P.room = L.rooms.includes(r) ? r : 'general'; L.unread.delete(P.room); dots();
  $('#chan').innerHTML = `<span class="cap">Rooms</span>${L.rooms.map((x) => `<button type="button" data-room="${esc(x)}" aria-current="${x === P.room}"><i>#</i>${esc(x)}</button>`).join('')}`;
  dots();
  $('#rhead').innerHTML = `<b># ${esc(P.room)}</b><span>${esc(ROOMS[P.room] || '')}</span>`;
  $('#sayt').placeholder = 'Message #' + P.room;
  $('#msgs').innerHTML = '<p class="quiet">Loading…</p>';
  await loadRoom(P.room); drawMsgs(false); $('#sayt').focus();
}
const linkify = (s) => esc(s).replace(/\bhttps?:\/\/[^\s<]+[^\s<.,;:!?)\]'"]/g, (u) => `<a href="${u}" target="_blank" rel="noopener noreferrer">${u}</a>`);
const hhmm = (d) => d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
function dayOf(d) {
  const t = new Date(); t.setHours(0, 0, 0, 0);
  const x = new Date(d); x.setHours(0, 0, 0, 0);
  const n = Math.round((t - x) / 864e5);
  return n === 0 ? 'Today' : n === 1 ? 'Yesterday' : x.toLocaleDateString([], { weekday: 'long', month: 'short', day: 'numeric' });
}
function drawMsgs(keepBottom) {
  const box = $('#msgs'); if (!box) return;
  const near = box.scrollHeight - box.scrollTop - box.clientHeight < 80;
  const list = L.msgs[P.room] || [];
  if (!list.length) { box.innerHTML = `<p class="quiet">Nothing said in #${esc(P.room)} yet. Say hello.</p>`; return; }
  let h = '', prev = null, day = '';
  for (const m of list) {
    const d = new Date(m.at), dd = dayOf(d);
    if (dd !== day) { h += `<div class="day"><span>${esc(dd)}</span></div>`; day = dd; prev = null; }
    const cont = prev && prev.by === m.by && d - new Date(prev.at) < 5 * 60e3;
    h += cont ? `<div class="msg c"><time>${esc(hhmm(d))}</time><p>${linkify(m.text)}</p></div>`
      : `<div class="msg">${face({ id: m.by, name: m.name })}<div><div class="mh"><b>${esc(m.name)}</b>${tag(m.role)}<time>${esc(hhmm(d))}</time></div><p>${linkify(m.text)}</p></div></div>`;
    prev = m;
  }
  box.innerHTML = h;
  if (!keepBottom || near) box.scrollTop = box.scrollHeight;
}
function send(text) {
  text = String(text || '').trim(); if (!text) return;
  if (PREVIEW) { (L.msgs[P.room] ||= []).push({ id: String(Date.now()), by: ME.m.userId, name: ME.m.name, role: ME.m.roleName, text, at: new Date().toISOString() }); drawMsgs(false); sfx('click'); return; }
  if (!L.ws || L.ws.readyState !== 1) { FA.toast('Reconnecting… try again in a moment.'); live(); return; }
  L.ws.send(JSON.stringify({ op: 'chat', room: P.room, text })); sfx('click');
}
function drawOnline() {
  const box = $('#online'); if (!box) return;
  const list = [...L.online].sort((a, b) => String(a.name).localeCompare(String(b.name)));
  box.innerHTML = `<span class="cap">Online now</span>${list.length ? list.map((p) => `<div class="on">${face(p)}<span><b>${esc(p.name)}</b>${tag(p.role)}</span></div>`).join('') : '<p class="quiet">Only you.</p>'}`;
}

/* ------------------------------------------------------------------ people and roles */
async function people() {
  head('Studio', 'People', '');
  const m = ME.m || {};
  const claim = m.guest || m.frog || m.preview ? '' : `<details class="claim"><summary class="cap">Are you one of the Frogs?</summary><form id="claim"><p>The first Frogs claim the role once with the steward's secret (the atlas's <code>ATLAS_STEWARD_SECRET</code>). After that, Frogs give roles here.</p><input type="password" id="secret" autocomplete="off" placeholder="Steward's secret" aria-label="Steward's secret"><button class="btn" type="submit">Claim</button></form></details>`;
  if (!m.member) { $('#pb').innerHTML = `<div class="people">${locked('People and roles')}${claim}</div>`; bindClaim(); return; }
  $('#pb').innerHTML = `<div class="people"><p class="quiet">Loading…</p></div>`;
  let j;
  if (PREVIEW) j = { people: SAMPLE.people, canAssign: !!m.frog };
  else { try { j = await api('api/people'); } catch (e) { $('#pb').innerHTML = `<div class="people"><p class="quiet">${esc(e.message)}</p></div>`; return; } }
  const list = [...j.people].sort((a, b) => (b.online - a.online) || rank(b.role) - rank(a.role) || String(a.name).localeCompare(String(b.name)));
  const on = list.filter((p) => p.online);
  const row = (p) => `<div class="prow" data-id="${esc(p.id)}">${face(p)}<span class="pn"><b>${esc(p.name)}</b><small>${p.username ? '@' + esc(p.username) : ''}${p.cs ? ' · Cosmic Shore account' : ''}</small></span>${p.online ? '<i class="live" title="Online now"></i>' : '<i></i>'}
    ${j.canAssign ? `<select aria-label="Role for ${esc(p.name)}">${LADDER.map((r) => `<option value="${r.id}"${(p.role || 'view') === r.id ? ' selected' : ''}>${r.name}</option>`).join('')}</select>` : tag(p.roleName || ROLE_NAME[p.role])}</div>`;
  $('#pb').innerHTML = `<div class="people">
    <section><span class="cap">Online now</span><div class="onrow">${on.length ? on.map((p) => `<span class="chip">${face(p)}${esc(p.name)}</span>`).join('') : '<p class="quiet">Only you.</p>'}</div></section>
    <section><span class="cap">Everyone${j.canAssign ? ' · you give roles as a Frog' : ''}</span><div class="plist">${list.map(row).join('')}</div></section>
    ${claim}</div>`;
  $('#pb .plist').onchange = async (e) => {
    const s = e.target.closest('select'); if (!s) return;
    const id = s.closest('.prow').dataset.id, p = list.find((x) => x.id === id), was = p.role || 'view';
    if (PREVIEW) { p.role = s.value; FA.toast(`${p.name} is a ${ROLE_NAME[s.value]} now (preview).`); return; }
    s.disabled = true;
    try { await api(`api/people/${encodeURIComponent(id)}/role`, { method: 'POST', body: JSON.stringify({ role: s.value }) }); p.role = s.value; FA.toast(`${p.name} is a ${ROLE_NAME[s.value]} now.`); sfx('select'); if (id === m.userId) loadMe(); }
    catch (err) { s.value = was; FA.toast(err.message); }
    s.disabled = false;
  };
  bindClaim();
}
const rank = (r) => Math.max(0, LADDER.findIndex((x) => x.id === (r || 'view')));
function bindClaim() {
  const f = $('#claim'); if (!f) return;
  f.onsubmit = async (e) => {
    e.preventDefault();
    try { await api('api/claim-frog', { method: 'POST', body: JSON.stringify({ secret: $('#secret').value }) }); FA.toast('You are a Frog.'); sfx('select'); await loadMe(); people(); }
    catch (err) { FA.toast(err.message); $('#secret').select(); }
  };
}

/* ------------------------------------------------------------------ sticky notes on a card (Tadpoles suggest) */
// A suggestion is a pin (atlas/pins in atlas-rules.js: written by a Tadpole and up, their own; Froglets and Frogs
// may take any down). It sits on the card of the thing it is about, folded to one line until opened.
const NOTES = {};
FA.onCard = async (vid, id) => {
  const m = ME.m; if (!m || m.guest) return;
  const box = document.createElement('details'); box.className = 'stickies'; box.dataset.on = id;
  $('#cardbody').appendChild(box);
  let list = NOTES[id];
  if (!list) {
    if (PREVIEW) list = [];
    else { try { list = ((await api('api/db/pins?q=' + encodeURIComponent(JSON.stringify({ where: [['on', '==', id]], limit: 30 })))).docs || []).map((d) => ({ id: d.id, ...d.data })); } catch (_) { list = []; } }
    NOTES[id] = list;
  }
  if (!box.isConnected) return;
  const names = await namesOf(list.map((n) => n.by));
  const canWrite = m.member;
  box.innerHTML = `<summary class="cap">${list.length ? 'Sticky notes' : 'Suggest a change'}</summary>
    <div class="notes">${list.map((n) => `<div class="sticky" data-id="${esc(n.id)}"><p>${linkify(n.text)}</p><small>${esc(names[n.by] || 'Someone')}${n.by === m.userId ? ' · <button type="button" data-del>Take down</button>' : ''}</small></div>`).join('')}</div>
    ${canWrite ? `<form class="note"><textarea maxlength="2000" rows="3" placeholder="What would you change here? It goes up as a sticky note for the team."></textarea><button class="btn" type="submit">Put it up</button></form>` : ''}`;
  if (list.length) box.open = true;
  const f = box.querySelector('form');
  if (f) f.onsubmit = async (e) => {
    e.preventDefault(); const text = f.querySelector('textarea').value.trim(); if (!text) return;
    const nid = 'n' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    try {
      if (!PREVIEW) await api('api/db/pins/' + nid, { method: 'PUT', body: JSON.stringify({ data: { on: id, view: vid, text } }) });
      NOTES[id] = [...list, { id: nid, on: id, view: vid, text, by: m.userId }]; sfx('select'); box.remove(); FA.onCard(vid, id);
    } catch (err) { FA.toast(err.message); }
  };
  box.onclick = async (e) => {
    const d = e.target.closest('[data-del]'); if (!d) return;
    const nid = d.closest('.sticky').dataset.id;
    try { if (!PREVIEW) await api('api/db/pins/' + nid, { method: 'DELETE' }); NOTES[id] = list.filter((n) => n.id !== nid); box.remove(); FA.onCard(vid, id); }
    catch (err) { FA.toast(err.message); }
  };
};
const NAMES = {};
async function namesOf(ids) {
  const need = [...new Set(ids)].filter((x) => x && !(x in NAMES));
  if (ME.m) NAMES[ME.m.userId] = ME.m.name;
  if (need.length && !PREVIEW) { try { const j = await api('api/profiles?ids=' + need.join(',')); for (const [k, v] of Object.entries(j.profiles || {})) NAMES[k] = v.name; } catch (_) {} }
  return NAMES;
}

/* ------------------------------------------------------------------ the preview's sample (claude.ai, no server) */
// Pilots from the game stand in for people, so nothing here reads as a real person's words.
const SAMPLE = {
  people: [
    { id: 'p1', name: 'Cakoola', username: 'cakoola', role: 'initiate', online: true },
    { id: 'p2', name: 'Calio', username: 'calio', role: 'plan', online: true },
    { id: 'p3', name: 'Brisilia', username: 'brisilia', role: 'propose', online: false, cs: true },
    { id: 'p4', name: 'Anoth', username: 'anoth', role: 'propose', online: false },
    { id: 'p5', name: 'Belko', username: 'belko', role: 'view', online: false },
  ],
};
function sample() {
  const ago = (min) => new Date(Date.now() - min * 60e3).toISOString();
  L.online = [{ id: 'you', name: 'You', role: 'Frog' }, { id: 'p1', name: 'Cakoola', role: 'Frog' }, { id: 'p2', name: 'Calio', role: 'Froglet' }];
  L.msgs.general = [
    { id: 'a', by: 'p2', name: 'Calio', role: 'Froglet', text: 'Morning. The depth view reads much better with the sea behind it.', at: ago(1500) },
    { id: 'b', by: 'p1', name: 'Cakoola', role: 'Frog', text: 'Agreed. Next up is the Regatta pass, I will plan it in the atlas first.', at: ago(52) },
    { id: 'c', by: 'p1', name: 'Cakoola', role: 'Frog', text: 'Sticky notes on the cards are open for Tadpoles now.', at: ago(50) },
  ];
  L.msgs.ideas = [{ id: 'd', by: 'p3', name: 'Brisilia', role: 'Tadpole', text: 'What if the onboarding tour ended inside a game?', at: ago(240) }];
  L.msgs.builds = [];
}

/* ------------------------------------------------------------------ wiring */
$('#studio').onclick = (e) => { const b = e.target.closest('button'); if (!b) return; sfx('click'); open(b.dataset.p); };
$('#px').onclick = () => { sfx('click'); close(); };
// anything that goes to the map closes the page over it
for (const s of ['#maps', '#results', '#brand', '#trail']) $(s).addEventListener('click', (e) => { if (e.target.closest('button')) close(); }, true);
addEventListener('keydown', (e) => { if (e.key === 'Escape' && P.page && !(e.target.closest && e.target.closest('input,textarea,select'))) { e.preventDefault(); P.game ? games() : close(); } });
FA.studio = { open, close, me: () => ME.m };
loadMe().then(() => { const h = /^#p=(games|chat|people)$/.exec(location.hash); if (h) open(h[1]); });
})();
