/* ============================================================================
   FROGLET ACCOUNTS — the atlas's own (Shombith, 2026-12-12: "this is like a universal thing so maybe needs its own
   server; lets first create it here and then we will move it").

   Everything an account is lives in this file and its tables (migrations/0002_accounts.sql), behind one small
   surface, so moving it to a Froglet accounts Worker of its own later means moving this file and pointing the atlas
   at it. The atlas no longer asks tumult-api who anyone is.

     signUp(store, { username, name, password })          a new account: a Guest until a Frog gives it a role
     signIn(store, { username, password })                its username and password
     signInCosmicShore(store, env, { username, password }) its Cosmic Shore account (Unity Player Authentication,
                                                          UGS_PROJECT_ID / UGS_ENVIRONMENT), the same one the game uses
     googleStart(env, redirect, state) / signInGoogle(store, env, { code, redirect })
                                                          its Google account (OAuth code flow; GOOGLE_CLIENT_ID and
                                                          GOOGLE_CLIENT_SECRET are Worker secrets, web/PORT.md)
     newSession / sessionUser / endSession                 the cookie's token; only its SHA-256 is kept
     setRole(store, frog, id, role)                        a Frog gives a role (atlas-rules.js ROLES), or takes it away

   Passwords are kept as PBKDF2-SHA256 (100,000 rounds, the most Workers allow, and a random salt). A wrong password
   counts against the username; after FAILS of them it waits LOCK_MS.
   The store is an interface, D1 in the Worker and a Map in the tests, as the document store is (store.js).
   ========================================================================== */
const ROUNDS = 100000;
const SESSION_MS = 180 * 86400000;
const FAILS = 8;
const LOCK_MS = 10 * 60000;
const USERNAME = /^[a-z0-9._-]{3,20}$/;
export const ROLE_IDS = ['view', 'propose', 'plan', 'initiate'];

const enc = (s) => new TextEncoder().encode(String(s));
const b64 = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf)));
const unb64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const b64url = (buf) => b64(buf).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64url = (s) => unb64(s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4));
const randomId = (prefix, n = 12) => prefix + b64url(crypto.getRandomValues(new Uint8Array(n)));
const cleanName = (s) => String(s || '').replace(/[\u0000-\u001f<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, 40);
const no = (status, error, message) => ({ status, error, message });

export async function sha256(s) {
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256', enc(s)))].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function derive(password, salt, rounds) {
  const key = await crypto.subtle.importKey('raw', enc(password), 'PBKDF2', false, ['deriveBits']);
  return crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: rounds }, key, 256);
}
export async function hashPassword(password) {
  const salt = crypto.getRandomValues(new Uint8Array(16));
  return `pbkdf2-sha256$${ROUNDS}$${b64(salt)}$${b64(await derive(password, salt, ROUNDS))}`;
}
export async function checkPassword(password, kept) {
  const [kind, rounds, salt, hash] = String(kept || '').split('$');
  if (kind !== 'pbkdf2-sha256' || !salt || !hash) return false;
  const got = b64(await derive(password, unb64(salt), Number(rounds) || ROUNDS));
  let d = got.length ^ hash.length;
  for (let i = 0; i < Math.max(got.length, hash.length); i++) d |= (got.charCodeAt(i) || 0) ^ (hash.charCodeAt(i) || 0);
  return d === 0;
}

/** What others may see of an account. */
export const publicAccount = (a) => a && { id: a.id, name: a.name, username: a.username || '', role: ROLE_IDS.includes(a.role) ? a.role : null, cs: !!a.cs, google: !!a.google, seen: a.seen_at || null };

/* ───────────── the two stores ───────────── */

export function d1Accounts(db) {
  const one = (sql, ...args) => db.prepare(sql).bind(...args).first();
  const run = (sql, ...args) => db.prepare(sql).bind(...args).run();
  return {
    get: (id) => one('SELECT * FROM accounts WHERE id = ?', id),
    byUsername: (u) => one('SELECT * FROM accounts WHERE username = ?', u),
    byCs: (cs) => one('SELECT * FROM accounts WHERE cs = ?', cs),
    byGoogle: (g) => one('SELECT * FROM accounts WHERE google = ?', g),
    async insert(a) {
      await run('INSERT INTO accounts (id, username, name, pass, cs, google, role, created_at, seen_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
        a.id, a.username || null, a.name, a.pass || null, a.cs || null, a.google || null, a.role || null, a.created_at, a.seen_at || null);
    },
    async update(id, f) {
      const keys = Object.keys(f).filter((k) => ['name', 'role', 'role_by', 'role_at', 'seen_at', 'pass'].includes(k));
      if (keys.length) await run(`UPDATE accounts SET ${keys.map((k) => k + ' = ?').join(', ')} WHERE id = ?`, ...keys.map((k) => f[k]), id);
    },
    async list() {
      const r = await db.prepare('SELECT * FROM accounts ORDER BY created_at').all();
      return r.results || [];
    },
    sessionGet: (h) => one('SELECT account, expires_at FROM sessions WHERE token_hash = ?', h),
    sessionPut: (h, account, exp) => run('INSERT INTO sessions (token_hash, account, expires_at) VALUES (?, ?, ?)', h, account, exp),
    sessionDel: (h) => run('DELETE FROM sessions WHERE token_hash = ?', h),
    failGet: (k) => one('SELECT n, until FROM signin_fails WHERE key = ?', k),
    failPut: (k, n, until) => run('INSERT INTO signin_fails (key, n, until) VALUES (?, ?, ?) ON CONFLICT(key) DO UPDATE SET n = excluded.n, until = excluded.until', k, n, until),
    failDel: (k) => run('DELETE FROM signin_fails WHERE key = ?', k),
  };
}

export function memoryAccounts() {
  const accounts = new Map();
  const sessions = new Map();
  const fails = new Map();
  const find = (f) => [...accounts.values()].find(f) || null;
  return {
    accounts,
    get: async (id) => accounts.get(id) || null,
    byUsername: async (u) => find((a) => a.username === u),
    byCs: async (cs) => find((a) => a.cs === cs),
    byGoogle: async (g) => find((a) => a.google === g),
    async insert(a) {
      if (a.username && find((x) => x.username === a.username)) throw new Error('UNIQUE constraint failed: accounts.username');
      accounts.set(a.id, { ...a });
    },
    async update(id, f) {
      const a = accounts.get(id);
      if (a) accounts.set(id, { ...a, ...f });
    },
    list: async () => [...accounts.values()].sort((a, b) => a.created_at - b.created_at),
    sessionGet: async (h) => sessions.get(h) || null,
    sessionPut: async (h, account, exp) => void sessions.set(h, { account, expires_at: exp }),
    sessionDel: async (h) => void sessions.delete(h),
    failGet: async (k) => fails.get(k) || null,
    failPut: async (k, n, until) => void fails.set(k, { n, until }),
    failDel: async (k) => void fails.delete(k),
  };
}

/* ───────────── signing in ───────────── */

export async function signUp(store, { username, name, password } = {}) {
  const u = String(username || '').trim().toLowerCase();
  if (!USERNAME.test(u)) return no(400, 'bad_username', 'A username is 3 to 20 letters, numbers, dots, dashes or underscores.');
  if (String(password || '').length < 8 || String(password).length > 200) return no(400, 'bad_password', 'A password needs at least 8 characters.');
  if (await store.byUsername(u)) return no(409, 'taken', 'That username is taken.');
  const now = Date.now();
  const a = { id: randomId('a_'), username: u, name: cleanName(name) || u, pass: await hashPassword(password), cs: null, role: null, created_at: now, seen_at: now };
  try {
    await store.insert(a);
  } catch (e) {
    return no(409, 'taken', 'That username is taken.');
  }
  return { account: a };
}

export async function signIn(store, { username, password } = {}) {
  const u = String(username || '').trim().toLowerCase();
  const key = 'u:' + u;
  const f = USERNAME.test(u) ? await store.failGet(key) : null;
  if (f && f.until > Date.now()) return no(429, 'slow_down', 'Too many wrong passwords. Try again in a few minutes.');
  const a = USERNAME.test(u) ? await store.byUsername(u) : null;
  if (!a || !a.pass || !(await checkPassword(String(password || ''), a.pass))) {
    if (USERNAME.test(u)) {
      const n = ((f && f.n) || 0) + 1;
      await store.failPut(key, n >= FAILS ? 0 : n, n >= FAILS ? Date.now() + LOCK_MS : 0);
    }
    return no(401, 'wrong_login', "That username or password isn't right.");
  }
  if (f) await store.failDel(key);
  return { account: a };
}

/** The same account the game signs in with (Unity Player Authentication), tried in each environment named. */
export async function signInCosmicShore(store, env, { username, password } = {}, fetcher = fetch) {
  const project = String((env && env.UGS_PROJECT_ID) || '').trim();
  if (!/^[0-9a-f-]{36}$/i.test(project)) return no(404, 'not_offered', 'Cosmic Shore sign-in is not set up here yet.');
  const u = String(username || '').trim().toLowerCase();
  if (!/^[a-z0-9.@_-]{3,20}$/.test(u) || String(password || '').length < 8 || String(password).length > 30)
    return no(401, 'wrong_login', "That Cosmic Shore username or password isn't right.");
  const envs = [...new Set(String(env.UGS_ENVIRONMENT || '').split(',').map((s) => s.trim()).filter(Boolean))].slice(0, 4);
  const found = [];
  let slow = false;
  for (const environment of envs.length ? envs : ['']) {
    const headers = { 'Content-Type': 'application/json', ProjectId: project };
    if (environment) headers.UnityEnvironment = environment;
    let res;
    try {
      res = await fetcher('https://player-auth.services.api.unity.com/v1/authentication/usernamepassword/sign-in', { method: 'POST', headers, body: JSON.stringify({ username: u, password }) });
    } catch (e) {
      continue;
    }
    if (res.status === 429) slow = true;
    if (!res.ok) continue;
    const data = await res.json().catch(() => ({}));
    const id = data.userId || (data.user && data.user.id);
    if (id && !found.includes(String(id))) found.push(String(id));
  }
  if (!found.length) return slow ? no(429, 'slow_down', 'Cosmic Shore asked us to wait. Try again in a minute.') : no(401, 'wrong_login', "That Cosmic Shore username or password isn't right.");
  for (const cs of found) {
    const a = await store.byCs(cs);
    if (a) return { account: a };
  }
  const now = Date.now();
  const free = USERNAME.test(u) && !(await store.byUsername(u));
  const a = { id: randomId('a_'), username: free ? u : null, name: u, pass: null, cs: found[0], role: null, created_at: now, seen_at: now };
  await store.insert(a);
  return { account: a };
}

/* ───────────── Google ───────────── */

export const googleOn = (env) => !!(env && String(env.GOOGLE_CLIENT_ID || '').trim() && String(env.GOOGLE_CLIENT_SECRET || '').trim());

/** Where to send the browser: Google's consent page, coming back to `redirect` with `state`. */
export function googleStart(env, redirect, state) {
  const q = new URLSearchParams({ client_id: String(env.GOOGLE_CLIENT_ID).trim(), redirect_uri: redirect, response_type: 'code', scope: 'openid profile', state, prompt: 'select_account' });
  return 'https://accounts.google.com/o/oauth2/v2/auth?' + q;
}

/** The code Google sent back, traded for an ID token at Google's token endpoint (so the token needs no signature
 *  check: it came straight from Google over TLS, OpenID Connect Core 3.1.3.7). One atlas account per Google account. */
export async function signInGoogle(store, env, { code, redirect } = {}, fetcher = fetch) {
  if (!googleOn(env)) return no(404, 'not_offered', 'Google sign-in is not set up here yet.');
  if (!code || String(code).length > 2000) return no(400, 'bad_code', 'Google did not send a sign-in back. Try again.');
  const id = String(env.GOOGLE_CLIENT_ID).trim();
  let res;
  try {
    res = await fetcher('https://oauth2.googleapis.com/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ code, client_id: id, client_secret: String(env.GOOGLE_CLIENT_SECRET).trim(), redirect_uri: redirect, grant_type: 'authorization_code' }),
    });
  } catch (e) {
    return no(502, 'google_unreachable', 'Google could not be reached. Try again.');
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data.id_token) return no(401, 'google_refused', 'Google did not sign you in. Try again.');
  let claims;
  try {
    claims = JSON.parse(new TextDecoder().decode(unb64url(String(data.id_token).split('.')[1])));
  } catch (e) {
    return no(401, 'google_refused', 'Google did not sign you in. Try again.');
  }
  const okIss = claims.iss === 'https://accounts.google.com' || claims.iss === 'accounts.google.com';
  const okAud = claims.aud === id || (Array.isArray(claims.aud) && claims.aud.includes(id));
  if (!okIss || !okAud || !claims.sub || !(claims.exp * 1000 > Date.now())) return no(401, 'google_refused', 'Google did not sign you in. Try again.');
  const g = String(claims.sub);
  const a = await store.byGoogle(g);
  if (a) return { account: a };
  const now = Date.now();
  const made = { id: randomId('a_'), username: null, name: cleanName(claims.name || claims.given_name) || 'Google user', pass: null, cs: null, google: g, role: null, created_at: now, seen_at: now };
  await store.insert(made);
  return { account: made };
}

export async function newSession(store, accountId) {
  const token = b64url(crypto.getRandomValues(new Uint8Array(32)));
  await store.sessionPut(await sha256(token), accountId, Date.now() + SESSION_MS);
  return token;
}

/** Who a session token belongs to, as the atlas's user ({ userId, name, username, role }), or null. */
export async function sessionUser(store, token) {
  if (!token || token.length > 100) return null;
  const s = await store.sessionGet(await sha256(token));
  if (!s || s.expires_at <= Date.now()) return null;
  const a = await store.get(s.account);
  if (!a) return null;
  if (!a.seen_at || Date.now() - a.seen_at > 3600000) await store.update(a.id, { seen_at: Date.now() });
  return { userId: a.id, name: a.name, username: a.username || '', role: ROLE_IDS.includes(a.role) ? a.role : null, guest: false };
}

export async function endSession(store, token) {
  if (token) await store.sessionDel(await sha256(token));
}

/** A Frog gives a role or takes it away (null: back to Guest). The last Frog cannot stop being one. */
export async function setRole(store, frog, id, role) {
  if (role !== null && !ROLE_IDS.includes(role)) return no(400, 'bad_role', 'Not a role.');
  const a = await store.get(id);
  if (!a) return no(404, 'not_found', 'No such account.');
  if (a.role === 'initiate' && role !== 'initiate') {
    const frogs = (await store.list()).filter((x) => x.role === 'initiate');
    if (frogs.length <= 1) return no(409, 'last_frog', 'The atlas needs at least one Frog.');
  }
  await store.update(id, { role, role_by: frog.userId, role_at: Date.now() });
  return { account: { ...a, role } };
}
