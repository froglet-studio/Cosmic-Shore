/* ============================================================================
   FROGLET ATLAS SERVER — THE LIVE HUB (one Durable Object for the whole atlas).
   Every open atlas page keeps one WebSocket here (/api/live). Over it:

     → { op: 'watch', wid, path }        tell me when this document or collection changes
     → { op: 'unwatch', wid }
     ← { t: 'changed', wid, path }        it changed: read it again through /api/db (so the rules still decide)
     → { op: 'join', room }               rooms: 'atlas' is the lobby every page is in; join(name) adds one
     → { op: 'leave', room }
     → { op: 'presence', room, state }    my state (cursor, the node I look at), cleared when I leave
     ← { t: 'hello', peer }               this page's label (one per open page, new on reload)
     ← { t: 'peers', room, peers: [{ peer, by, state }] }
     → { op: 'emit', room, topic, data }  a moment to everyone in the room, the sender included (nothing is kept)
     ← { t: 'event', room, topic, data, peer, by }

   The Worker authenticates the socket (cookie) and passes the user in x-atlas-user; only roster people with at least
   View reach here. A guest-door visitor (auth.js) watches and is counted in a room, but sends no moments and no
   presence state. Writes reach it as POST /changed { path } from the Worker after the store kept them.
   Uses the hibernation API, so an idle atlas costs nothing.
   ========================================================================== */
const parentOf = (path) => path.split('/').slice(0, -1).join('/');

export class AtlasHub {
  constructor(state, env) {
    this.state = state;
    this.env = env;
  }

  att(ws) {
    return ws.deserializeAttachment() || { user: null, watches: {}, rooms: { atlas: null } };
  }
  save(ws, a) {
    ws.serializeAttachment(a);
  }
  send(ws, msg) {
    try {
      ws.send(JSON.stringify(msg));
    } catch (e) {
      /* closed */
    }
  }

  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === '/changed' && request.method === 'POST') {
      const { path } = await request.json();
      const parent = parentOf(path);
      for (const ws of this.state.getWebSockets()) {
        const a = this.att(ws);
        for (const [wid, p] of Object.entries(a.watches || {}))
          if (p === path || p === parent) this.send(ws, { t: 'changed', wid: Number(wid), path });
      }
      return new Response('ok');
    }
    if (request.headers.get('Upgrade') !== 'websocket') return new Response('expected a websocket', { status: 426 });
    const user = JSON.parse(request.headers.get('x-atlas-user') || 'null');
    if (!user) return new Response('unauthenticated', { status: 401 });
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    this.state.acceptWebSocket(server);
    const peer = Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => (b % 36).toString(36)).join('');
    this.save(server, { user: { id: user.userId, name: user.name || '', visitor: !!user.visitor }, peer, watches: {}, rooms: { atlas: null } });
    this.send(server, { t: 'hello', peer });
    this.peers('atlas');
    return new Response(null, { status: 101, webSocket: client });
  }

  /** Everyone in a room, sent to everyone in it (each sees which one is them). */
  peers(room) {
    const socks = this.state.getWebSockets().filter((ws) => ws.readyState !== 2 && ws.readyState !== 3 && room in (this.att(ws).rooms || {}));
    const list = socks.map((ws) => {
      const a = this.att(ws);
      return { peer: a.peer, by: a.user.id, state: a.rooms[room] };
    });
    for (const s of socks) this.send(s, { t: 'peers', room, peers: list });
  }

  async webSocketMessage(ws, raw) {
    let m;
    try {
      m = JSON.parse(raw);
    } catch (e) {
      return;
    }
    if (!m || typeof m !== 'object') return;
    const a = this.att(ws);
    const room = typeof m.room === 'string' && /^[A-Za-z0-9_.:-]{1,80}$/.test(m.room) ? m.room : 'atlas';
    switch (m.op) {
      case 'watch':
        if (Object.keys(a.watches).length >= 256) return this.send(ws, { t: 'error', wid: m.wid, code: 'resource_exhausted' });
        a.watches[m.wid] = String(m.path || '').slice(0, 1000);
        return this.save(ws, a);
      case 'unwatch':
        delete a.watches[m.wid];
        return this.save(ws, a);
      case 'join':
        if (!(room in a.rooms)) a.rooms[room] = null;
        this.save(ws, a);
        return this.peers(room);
      case 'leave':
        if (room === 'atlas') return;
        delete a.rooms[room];
        this.save(ws, a);
        return this.peers(room);
      case 'presence': {
        const s = a.user.visitor ? 'null' : JSON.stringify(m.state === undefined ? null : m.state); // a guest is seen, never heard
        if (s.length > 4096) return;
        a.rooms[room] = JSON.parse(s);
        this.save(ws, a);
        return this.peers(room);
      }
      case 'emit': {
        if (a.user.visitor) return;
        const d = JSON.stringify(m.data === undefined ? null : m.data);
        if (d.length > 16384 || typeof m.topic !== 'string') return;
        for (const s of this.state.getWebSockets())
          if (room in (this.att(s).rooms || {}))
            this.send(s, { t: 'event', room, topic: m.topic.slice(0, 80), data: JSON.parse(d), peer: a.peer, by: a.user.id });
        return;
      }
      case 'ping':
        return this.send(ws, { t: 'pong' });
    }
  }

  async webSocketClose(ws) {
    const rooms = Object.keys(this.att(ws).rooms || {});
    try {
      ws.close();
    } catch (e) {
      /* already */
    }
    for (const r of rooms) this.peers(r);
  }
  async webSocketError(ws) {
    return this.webSocketClose(ws);
  }
}
