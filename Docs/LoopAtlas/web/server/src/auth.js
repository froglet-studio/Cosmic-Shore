/* ============================================================================
   FROGLET ATLAS SERVER — WHO IS ASKING.
   The atlas has no accounts of its own: it uses the website's, the ones Tumult signs in with (the tumult-api Worker;
   TumultTTG docs/reference/ACCOUNTS.md), reached through a service binding (ACCOUNTS), so one Froglet account works
   in Tumult, Cosmic Shore and the atlas.

   Sign-in: /signin (a page of this Worker) asks for a Google or Discord sign-in that returns to /auth/done;
   tumult-api sends the browser back with #tumult_session=<token> in the fragment (never sent to a server);
   /auth/done posts it to /auth/session, which checks it with tumult-api and keeps it in an HttpOnly cookie, so every
   file and API request of the atlas carries it and no page script can read it. Cosmic Shore's username and password
   go to tumult-api's /auth/cosmicshore the same way. The page calls this Worker, which passes /auth/start and
   /auth/cosmicshore on to tumult-api (forward()), so the page needs no CORS from tumult-api; Google and Discord
   still need the atlas's address in tumult-api's ALLOWED_ORIGIN, because tumult-api only sends people back to
   pages it knows. /auth/out ends the session.

   The guest door (Shombith, 2026-12-12: "a guest account as well for just read"): /auth/guest gives a browser the
   fa_guest cookie, which reads the atlas as View and writes nothing (atlas-rules.js, `visitor`). It is closed
   unless the Worker has ATLAS_GUEST_CODE (the door asks for that code) or ATLAS_GUEST = "open" (anyone with the
   link); ATLAS_GUEST = "off" closes it whatever else is set. The cookie is an HMAC of the code, so a new code
   turns every old guest away.

   The steward (the daily run, a live run's workflow) sends Authorization: Bearer <STEWARD_SECRET> instead. Agents
   (Claude Code sessions, the Amoebius agent) send Bearer <READER_TOKEN>, which opens the dictionary and nothing else.
   ========================================================================== */
export const COOKIE = 'fa_session';
export const GUEST_COOKIE = 'fa_guest';
export const GUEST = Object.freeze({ userId: 'guest', name: 'Guest', guest: true, visitor: true });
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

/** A request to tumult-api: through the service binding when there is one, else over https (ACCOUNTS_URL). The
 *  binding's request still carries tumult-api's public address, because tumult-api builds the Google and Discord
 *  return address (redirect_uri) from the URL it is asked on. */
export function accounts(env, path, init = {}) {
  const base = String(env.ACCOUNTS_URL || '').replace(/\/$/, '');
  if (env.ACCOUNTS && typeof env.ACCOUNTS.fetch === 'function') return env.ACCOUNTS.fetch(new Request((base || 'https://accounts') + path, init));
  return fetch(base + path, init);
}

/** A sign-in step the page asks of this Worker, passed on to tumult-api with the asker's address (its rate limits). */
export async function forward(request, env, path) {
  let body = '{}';
  try {
    body = JSON.stringify(await request.json());
  } catch (e) {
    body = '{}';
  }
  const headers = { 'Content-Type': 'application/json' };
  const ip = request.headers.get('CF-Connecting-IP');
  if (ip) headers['CF-Connecting-IP'] = ip;
  try {
    const res = await accounts(env, path, { method: 'POST', headers, body });
    const text = await res.text();
    return new Response(text, { status: res.status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  } catch (e) {
    return Response.json({ error: 'unavailable', message: 'The sign-in server did not answer. Try again in a minute.' }, { status: 502 });
  }
}

/** Is the guest door open, and how: 'code' (ask for ATLAS_GUEST_CODE), 'open' (anyone with the link) or ''. */
export function guestMode(env) {
  const set = String((env && env.ATLAS_GUEST) || '').trim().toLowerCase();
  if (set === 'off') return '';
  if (String((env && env.ATLAS_GUEST_CODE) || '').length >= 6) return 'code';
  return set === 'open' ? 'open' : '';
}

/** The guest cookie's value for the door as it is now: an HMAC of the code (or of "open"), so it changes with it. */
export async function guestPass(env) {
  const mode = guestMode(env);
  if (!mode) return '';
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(mode === 'code' ? env.ATLAS_GUEST_CODE : 'open'), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode('froglet-atlas-guest:' + mode));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

/** Who sent this request: the steward, an account (cookie or Bearer), or null. */
export async function authenticate(request, env) {
  const h = request.headers.get('Authorization') || '';
  const bearer = h.startsWith('Bearer ') ? h.slice(7).trim() : '';
  if (bearer && env.STEWARD_SECRET && same(bearer, env.STEWARD_SECRET))
    return { userId: 'steward', name: 'Atlas steward', guest: false, steward: true };
  if (bearer && env.READER_TOKEN && same(bearer, env.READER_TOKEN)) // agents: the dictionary only (index.js)
    return { userId: 'reader', name: 'Atlas reader', guest: false, reader: true };
  const account = await accountOf(env, cookieOf(request) || bearer);
  if (account) return account;
  const pass = cookieOf(request, GUEST_COOKIE);
  return pass && same(pass, await guestPass(env)) && guestMode(env) ? { ...GUEST } : null;
}

export function sessionCookie(token, maxAgeDays = 400) {
  return `${COOKIE}=${encodeURIComponent(token)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAgeDays * 86400}`;
}
export const clearCookie = () => `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
export const guestCookie = (pass, maxAgeDays = 30) => `${GUEST_COOKIE}=${pass}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAgeDays * 86400}`;
export const clearGuestCookie = () => `${GUEST_COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
