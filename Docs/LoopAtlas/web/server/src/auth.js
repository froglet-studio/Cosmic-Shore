/* ============================================================================
   FROGLET ATLAS SERVER — WHO IS ASKING.
   The atlas has no accounts of its own: it uses the website's, the ones Tumult signs in with (the tumult-api Worker;
   TumultTTG docs/reference/ACCOUNTS.md), reached through a service binding (ACCOUNTS), so one Froglet account works
   in Tumult, Cosmic Shore and the atlas.

   Sign-in: /signin (a page of this Worker) asks tumult-api for a Google or Discord sign-in that returns to
   /auth/done; tumult-api sends the browser back with #tumult_session=<token> in the fragment (never sent to a
   server); /auth/done posts it to /auth/session, which checks it with tumult-api and keeps it in an HttpOnly cookie,
   so every file and API request of the atlas carries it and no page script can read it. Cosmic Shore's username
   and password go to tumult-api's /auth/cosmicshore the same way. /auth/out ends the session.

   The steward (the daily run, a live run's workflow) sends Authorization: Bearer <STEWARD_SECRET> instead. Agents
   (Claude Code sessions, the Amoebius agent) send Bearer <READER_TOKEN>, which opens the dictionary and nothing else.
   ========================================================================== */
export const COOKIE = 'fa_session';
const TTL = 60_000; // an account answer is reused this long inside one isolate
const cache = new Map(); // token → { user, until }

export function cookieOf(request, name = COOKIE) {
  const c = request.headers.get('Cookie') || '';
  for (const part of c.split(';')) {
    const i = part.indexOf('=');
    if (i > 0 && part.slice(0, i).trim() === name) return decodeURIComponent(part.slice(i + 1).trim());
  }
  return '';
}

/** Constant-time string compare (the steward's secret). */
export function same(a, b) {
  a = String(a || '');
  b = String(b || '');
  let d = a.length ^ b.length;
  for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i) || 0) ^ (b.charCodeAt(i) || 0);
  return d === 0;
}

/** Ask tumult-api who a session token belongs to: { userId, guest, name } or null. */
export async function accountOf(env, token) {
  if (!token || token.length > 200) return null;
  const hit = cache.get(token);
  if (hit && hit.until > Date.now()) return hit.user;
  let user = null;
  try {
    const res = await accounts(env, '/auth/me', { headers: { Authorization: 'Bearer ' + token } });
    if (res.ok) {
      const j = await res.json();
      const u = j && j.user;
      if (u && u.id) user = { userId: u.id, guest: !!u.guest, name: u.name || '', avatar: u.avatar || '' };
    }
  } catch (e) {
    user = null;
  }
  cache.set(token, { user, until: Date.now() + TTL });
  if (cache.size > 5000) cache.delete(cache.keys().next().value);
  return user;
}

/** A request to tumult-api: through the service binding when there is one, else over https (ACCOUNTS_URL). */
export function accounts(env, path, init = {}) {
  if (env.ACCOUNTS && typeof env.ACCOUNTS.fetch === 'function') return env.ACCOUNTS.fetch(new Request('https://accounts' + path, init));
  return fetch(String(env.ACCOUNTS_URL || '').replace(/\/$/, '') + path, init);
}

/** Who sent this request: the steward, an account (cookie or Bearer), or null. */
export async function authenticate(request, env) {
  const h = request.headers.get('Authorization') || '';
  const bearer = h.startsWith('Bearer ') ? h.slice(7).trim() : '';
  if (bearer && env.STEWARD_SECRET && same(bearer, env.STEWARD_SECRET))
    return { userId: 'steward', name: 'Atlas steward', guest: false, steward: true };
  if (bearer && env.READER_TOKEN && same(bearer, env.READER_TOKEN)) // agents: the dictionary only (index.js)
    return { userId: 'reader', name: 'Atlas reader', guest: false, reader: true };
  return accountOf(env, cookieOf(request) || bearer);
}

export function sessionCookie(token, maxAgeDays = 400) {
  return `${COOKIE}=${encodeURIComponent(token)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAgeDays * 86400}`;
}
export const clearCookie = () => `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
