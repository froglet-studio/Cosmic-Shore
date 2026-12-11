/* ============================================================================
   FROGLET ATLAS — THE PAGE PROVIDER FOR OUR OWN SERVERS (Docs/LoopAtlas/web/PORT.md).
   On claude.ai the atlas pages talk to `window.claude.use('db' | 'user' | 'room' | 'mcp')`, which the artifact
   viewer serves. Here this file serves the same calls from the atlas's own Worker (web/server), so every page runs
   unchanged:

     db    doc(path) / collection(path): get, set, update, delete, onSnapshot; where, orderBy, limit; add
           (the artifact database's shapes: snapshots with id, exists, data(), metadata; docs, size, empty,
           docChanges()), over /api/db, with changes pushed over one WebSocket (/api/live)
     user  id(), me(), profiles(ids), can(name), canEdit(), isOwner(), and role(), steps() (the atlas role)
     room  emit, on, presence, onPeers, join(name) → { emit, on, presence, onPeers, leave }
     run   start({ prompt, item, title }) → { run, url }: the server starts the build itself (start.js uses it)

   The froglet_atlas web build (--web) loads this before each page's own script. On claude.ai it is never loaded,
   and if window.claude is already there it does nothing.
   ========================================================================== */
(function () {
  if (window.claude && window.claude.use) return;
  const BASE = '';

  /* ───────────── HTTPS ───────────── */
  const fail = (code, message) => Object.freeze({ code, message: message || code });
  const CODE = { 'permission-denied': 'invalid_argument', 'invalid-argument': 'invalid_argument', 'too-large': 'invalid_argument',
    unauthenticated: 'revoked', 'not-found': 'invalid_argument', unavailable: 'unavailable' };
  async function call(method, path, body) {
    let res;
    try {
      res = await fetch(BASE + path, {
        method, credentials: 'same-origin',
        headers: body === undefined ? {} : { 'Content-Type': 'application/json' },
        body: body === undefined ? undefined : JSON.stringify(body),
      });
    } catch (e) {
      throw fail('unavailable', 'the atlas server did not answer');
    }
    let out = null;
    try { out = await res.json(); } catch (e) { out = null; }
    if (res.status === 401) { location.href = '/signin?back=' + encodeURIComponent(location.pathname + location.search + location.hash); }
    if (!res.ok) throw fail(CODE[(out && out.error) || ''] || 'unavailable', (out && out.message) || 'http ' + res.status);
    return out;
  }
  const enc = (p) => p.split('/').map(encodeURIComponent).join('/');

  /* ───────────── the live socket ───────────── */
  const Live = {
    ws: null, open: null, n: 0, tries: 0, peer: null, me: null, conn: new Set(),
    watches: new Map(), // wid → { path, fn }
    rooms: new Map(),   // room → { presence, peers: Set(fn), topics: Map(topic → Set(fn)), last }
    connect() {
      if (this.open) return this.open;
      this.open = new Promise((ok, no) => {
        const ws = new WebSocket(location.origin.replace(/^http/, 'ws') + BASE + '/api/live');
        ws.onopen = () => {
          this.ws = ws; this.tries = 0;
          for (const fn of this.conn) fn(true);
          for (const [wid, w] of this.watches) this.raw({ op: 'watch', wid, path: w.path });
          for (const [room, r] of this.rooms) {
            this.raw({ op: 'join', room });
            if (r.presence !== undefined) this.raw({ op: 'presence', room, state: r.presence });
          }
          ok(ws);
        };
        ws.onmessage = (e) => this.receive(e.data);
        ws.onclose = () => this.closed(ws);
        ws.onerror = () => no(fail('unavailable', 'no live connection'));
      });
      this.open.catch(() => {});
      return this.open;
    },
    closed(ws) {
      if (this.ws && this.ws !== ws) return;
      this.ws = null; this.open = null;
      for (const fn of this.conn) fn(false);
      const wait = Math.min(15000, 500 * 2 ** this.tries++);
      setTimeout(() => { if (this.watches.size || this.rooms.size) this.connect(); }, wait);
      for (const [, w] of this.watches) w.fn(); // read again: something may have changed while we were away
    },
    raw(msg) { if (this.ws && this.ws.readyState === 1) this.ws.send(JSON.stringify(msg)); },
    send(msg) { this.connect().then(() => this.raw(msg), () => {}); },
    watch(path, fn) {
      const wid = ++this.n;
      this.watches.set(wid, { path, fn });
      this.send({ op: 'watch', wid, path });
      return () => { this.watches.delete(wid); this.raw({ op: 'unwatch', wid }); };
    },
    receive(text) {
      let m; try { m = JSON.parse(text); } catch (e) { return; }
      if (m.t === 'hello') this.peer = m.peer;
      else if (m.t === 'changed') { const w = this.watches.get(m.wid); if (w) w.fn(); }
      else if (m.t === 'peers') { const r = this.rooms.get(m.room); if (r) setPeers(r, m.peers); }
      else if (m.t === 'event') {
        const r = this.rooms.get(m.room), fns = r && r.topics.get(m.topic);
        if (fns) { const msg = Object.freeze(Object.assign(sender(m.peer, m.by), { topic: m.topic, data: m.data })); for (const fn of [...fns]) fn(msg); }
      }
    },
    room(name) {
      if (!this.rooms.has(name)) { this.rooms.set(name, { presence: undefined, peers: new Set(), topics: new Map(), list: Object.freeze([]), byPeer: new Map() }); this.send({ op: 'join', room: name }); }
      return this.rooms.get(name);
    },
  };

  /* ───────────── db: the artifact database's surface ───────────── */
  const SEG = /^[A-Za-z0-9_\-.~:@+]{1,200}$/;
  function checkPath(path, docLike) {
    const p = String(path || '').replace(/^\/+|\/+$/g, '');
    const segs = p.split('/');
    if (!p || segs.some((s) => !SEG.test(s) || s === '.' || s === '..')) throw new TypeError('bad path: ' + path);
    if ((segs.length % 2 === 0) !== docLike) throw new TypeError((docLike ? 'a document' : 'a collection') + ' path needs an ' + (docLike ? 'even' : 'odd') + ' number of segments, got ' + segs.length);
    return p;
  }
  const META = Object.freeze({ fromCache: false, hasPendingWrites: false });
  const docSnap = (id, exists, data) => Object.freeze({ id, exists, data: () => (exists ? JSON.parse(JSON.stringify(data)) : undefined), metadata: META });
  const newId = () => Date.now().toString(36) + Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => (b % 36).toString(36)).join('');

  function docRef(path) {
    path = checkPath(path, true);
    const id = path.split('/').pop();
    const ref = {
      id, path,
      async get() { const r = await call('GET', '/api/db/' + enc(path)); return docSnap(id, !!r.exists, r.data); },
      async set(data) { await call('PUT', '/api/db/' + enc(path), { data }); },
      async update(data) { await call('PATCH', '/api/db/' + enc(path), { data }); },
      async delete() { await call('DELETE', '/api/db/' + enc(path)); },
      async acquire(o) { // a cooperative lease, kept in the document (single server, so set-if-not-busy is close enough)
        const s = await ref.get(), d = (s.exists && s.data()) || {}, now = Date.now();
        const lease = d.__lease;
        if (lease && lease.until > now && lease.holder !== o.holder) return { acquired: false, expiresAt: new Date(lease.until).toISOString() };
        const until = now + Math.max(1000, Math.min(600000, o.ttlMs || 30000));
        await ref.set(Object.assign({}, d, o.data || {}, { __lease: { holder: o.holder, until } }));
        return { acquired: true, holder: o.holder, expiresAt: new Date(until).toISOString() };
      },
      onSnapshot(next, error) {
        let alive = true, last = null;
        const read = () => ref.get().then((s) => { const k = JSON.stringify([s.exists, s.exists && s.data()]); if (alive && k !== last) { last = k; next(s); } },
          (e) => { if (alive && e.code !== 'unavailable') { alive = false; stop(); (error || reportError)(e); } });
        const stop = Live.watch(path, read);
        read();
        return () => { alive = false; stop(); };
      },
      collection(sub) { return collRef(path + '/' + sub); },
    };
    return Object.freeze(ref);
  }

  function query(path, q) {
    const qs = () => (q.where.length || q.orderBy || q.limit ? '?q=' + encodeURIComponent(JSON.stringify(q)) : '');
    const self = {
      where(f, op, v) { if (q.where.length >= 10) throw new TypeError('at most 10 filters'); return query(path, Object.assign({}, q, { where: q.where.concat([[f, op, v]]) })); },
      orderBy(f, dir) { return query(path, Object.assign({}, q, { orderBy: [f, dir === 'desc' ? 'desc' : 'asc'] })); },
      limit(n) { return query(path, Object.assign({}, q, { limit: Math.max(1, Math.min(1000, n | 0)) })); },
      async get() { const r = await call('GET', '/api/db/' + enc(path) + qs()); return qsnap((r && r.docs) || [], null).snap; },
      onSnapshot(next, error) {
        let alive = true, prev = null, last = null;
        const read = () => call('GET', '/api/db/' + enc(path) + qs()).then((r) => {
          const docs = (r && r.docs) || [], k = JSON.stringify(docs);
          if (!alive || k === last) return;
          last = k;
          const out = qsnap(docs, prev);
          prev = out.byId;
          next(out.snap);
        }, (e) => { if (alive && e.code !== 'unavailable') { alive = false; stop(); (error || reportError)(e); } });
        const stop = Live.watch(path, read);
        read();
        return () => { alive = false; stop(); };
      },
    };
    return self;
  }
  /** A query snapshot, with docChanges() against the listener's previous one. */
  function qsnap(rows, prev) {
    const byId = new Map();
    const docs = rows.map((d, i) => {
      const old = prev && prev.get(d.id);
      const s = old && JSON.stringify(old.raw) === JSON.stringify(d.data) ? old.snap : docSnap(d.id, true, d.data);
      byId.set(d.id, { snap: s, raw: d.data, i });
      return s;
    });
    const changes = [];
    if (prev) for (const [id, o] of prev) if (!byId.has(id)) changes.push({ type: 'removed', doc: o.snap, oldIndex: o.i, newIndex: -1 });
    for (const [id, n] of byId) {
      const o = prev && prev.get(id);
      if (!o) changes.push({ type: 'added', doc: n.snap, oldIndex: -1, newIndex: n.i });
      else if (o.snap !== n.snap || o.i !== n.i) changes.push({ type: 'modified', doc: n.snap, oldIndex: o.i, newIndex: n.i });
    }
    const snap = Object.freeze({ docs, size: docs.length, empty: !docs.length, docChanges: () => changes.slice(), metadata: META });
    return { snap, byId };
  }
  function collRef(path) {
    path = checkPath(path, false);
    const q = query(path, { where: [], orderBy: null, limit: 0 });
    return Object.freeze(Object.assign({}, q, {
      path,
      doc(id) { return docRef(path + '/' + (id || newId())); },
      async add(data) { const r = docRef(path + '/' + newId()); await r.set(data); return r; },
    }));
  }
  const DB = Object.freeze({ doc: docRef, collection: collRef });

  /* ───────────── user ───────────── */
  let ME = null;
  const meReady = () => (ME ||= call('GET', '/api/me').then((m) => { Live.me = m && m.userId; return m; }, () => null));
  const PROFILES = new Map();
  const USER = Object.freeze({
    async id() { const m = await meReady(); return (m && m.userId) || null; },
    async me() { const m = await meReady(); return m ? { id: m.userId, name: m.name || '', guest: !!m.guest, atlasRole: m.atlasRole || 'none', canEdit: !!m.canEdit } : { id: null, name: '', guest: true }; },
    async profiles(ids) {
      const want = [...new Set((ids || []).filter((x) => typeof x === 'string' && x && !PROFILES.has(x)))];
      if (want.length) {
        try {
          const r = await call('GET', '/api/profiles?ids=' + want.map(encodeURIComponent).join(','));
          for (const id of want) { const p = (r && r.profiles && r.profiles[id]) || {}; PROFILES.set(id, { id, name: p.name || '', avatar: p.avatar || '' }); }
        } catch (e) { /* names stay blank: the page writes "Someone" */ }
      }
      const out = {};
      for (const id of ids || []) out[id] = PROFILES.get(id) || { id, name: '', avatar: '' };
      return out;
    },
    async search() { return []; },
    async isOwner() { const m = await meReady(); return !!(m && m.atlasRole === 'initiate'); },
    async canEdit() { const m = await meReady(); return !!(m && m.canEdit); },
    async can(name) {
      const m = await meReady();
      if (!m) return false;
      if (name === 'data.write') return (m.atlasSteps || []).includes('note');
      return (m.atlasSteps || []).includes(name);
    },
    async role() { const m = await meReady(); return (m && m.atlasRole) || 'none'; },
    async steps() { const m = await meReady(); return (m && m.atlasSteps) || []; },
  });

  /* ───────────── room: the artifact room's surface (emit, on, presence, peers, onPeers, join) ───────────── */
  function sender(peer, by) {
    const me = Live.me;
    return { peer, by: by || null, isMe: !!(me && by === me), sameTab: peer === Live.peer, kind: 'viewer', guest: false };
  }
  /** A new peers list from the hub: frozen peers, the same object when unchanged, and the net change. */
  function setPeers(r, rows) {
    const next = new Map(), joined = [], updated = [];
    for (const row of rows) {
      const old = r.byPeer.get(row.peer), pres = row.state || {};
      const same = old && JSON.stringify(old.presence) === JSON.stringify(pres);
      const p = same ? old : Object.freeze(Object.assign(sender(row.peer, row.by), { presence: Object.freeze(JSON.parse(JSON.stringify(pres))), updatedAt: Date.now() }));
      next.set(row.peer, p);
      if (!old) joined.push(p); else if (!same) updated.push(p);
    }
    const left = [...r.byPeer.values()].filter((p) => !next.has(p.peer));
    r.byPeer = next;
    r.list = Object.freeze([...next.values()]);
    const change = Object.freeze({ peers: r.list, joined: Object.freeze(joined), left: Object.freeze(left), updated: Object.freeze(updated) });
    for (const fn of [...r.peers]) fn(change);
  }
  const TOPIC = /^[a-z][a-z0-9_.-]{0,47}$/;
  const rej = (code, message) => Promise.reject(fail(code, message));
  function roomOf(name) {
    const r = Live.room(name);
    let gone = false;
    const api = {
      name,
      emit(topic, data) {
        if (gone) return rej('invalid_argument', 'left this room');
        if (!TOPIC.test(String(topic))) return rej('invalid_argument', 'topic grammar');
        if (JSON.stringify(data === undefined ? null : data).length > 4096) return rej('invalid_argument', 'data over 4 KiB');
        Live.raw({ op: 'emit', room: name, topic, data }); // dropped while disconnected, as on claude.ai
        return Promise.resolve();
      },
      on(topic, handler) {
        if (typeof handler !== 'function') throw new TypeError('handler must be a function');
        if (!r.topics.has(topic)) r.topics.set(topic, new Set());
        const fn = (m) => handler(m);
        r.topics.get(topic).add(fn);
        return () => r.topics.get(topic) && r.topics.get(topic).delete(fn);
      },
      presence(patch) {
        if (gone) return rej('invalid_argument', 'left this room');
        const next = Object.assign({}, r.presence || {});
        for (const [k, v] of Object.entries(patch || {})) { if (v === null) delete next[k]; else next[k] = v; }
        if (JSON.stringify(next).length > 4096) return rej('invalid_argument', 'presence over 4 KiB');
        r.presence = next;
        Live.send({ op: 'presence', room: name, state: next });
        return Promise.resolve();
      },
      peers() { return r.list; },
      onPeers(handler) {
        if (typeof handler !== 'function') throw new TypeError('handler must be a function');
        r.peers.add(handler);
        Promise.resolve().then(() => { if (r.peers.has(handler) && r.list.length) handler(Object.freeze({ peers: r.list, joined: r.list, left: Object.freeze([]), updated: Object.freeze([]) })); });
        return () => r.peers.delete(handler);
      },
      connected() { return !!(Live.ws && Live.ws.readyState === 1); },
      onConnection(handler) {
        const fn = (c) => handler(c);
        Live.conn.add(fn);
        Promise.resolve().then(() => Live.conn.has(fn) && fn(api.connected()));
        return () => Live.conn.delete(fn);
      },
      leave() {
        if (name === 'atlas' || gone) return Promise.resolve();
        gone = true;
        Live.rooms.delete(name);
        Live.raw({ op: 'leave', room: name });
        return Promise.resolve();
      },
    };
    if (name === 'atlas') {
      const named = new Map();
      api.join = (other) => {
        const n = String(other);
        if (!/^[a-z0-9][a-z0-9_.-]{0,47}$/.test(n)) return rej('invalid_argument', 'room name grammar');
        if (!named.has(n) || !Live.rooms.has(n)) named.set(n, roomOf(n));
        return Promise.resolve(named.get(n));
      };
      api.canSendToClaudeSession = () => Promise.resolve('off');
      api.sendToClaudeSession = () => rej('claude_unavailable', 'no Claude conversation beside the atlas on this site');
      delete api.leave;
    }
    return Object.freeze(api);
  }

  /* ───────────── run: live runs the server starts itself ───────────── */
  const RUN = Object.freeze({
    async start(o) { return call('POST', '/api/run', { prompt: String((o && o.prompt) || ''), item: (o && o.item) || '', title: (o && o.title) || '' }); },
  });

  const CAPS = { db: () => DB, user: () => USER, room: () => roomOf('atlas'), run: () => RUN };
  const memo = {};
  window.claude = Object.freeze({
    use(name) {
      if (!(name in CAPS)) return Promise.resolve(null);
      return (memo[name] ||= meReady().then((m) => (m && (m.atlasRole !== 'none' || m.steward) ? CAPS[name]() : null)));
    },
  });
  window.__FROGLET_WEB__ = true;
})();
