/* ============================================================================
   FROGLET ATLAS SERVER — WHO IS ASKING.
   The atlas keeps its own Froglet accounts (accounts.js, migrations/0002_accounts.sql; Shombith, 2026-12-12), so
   nothing here asks another server. /signin (pages.js) signs in with a username and password, or with the Cosmic
   Shore account the game uses; the session's token rides in an HttpOnly cookie, so every file and API request of the
   atlas carries it and no page script can read it. /auth/out ends it.

   The guest door (Shombith: "Guest (read only onboarding)"): /auth/guest gives a browser the fa_guest cookie, which
   reads the onboarding-safe atlas as a Guest and writes nothing (atlas-rules.js, `visitor`). ATLAS_GUEST = "open"
   lets anyone with the link in; "off" closes it; a secret ATLAS_GUEST_CODE makes it ask for that code. The cookie is
   an HMAC of the code, so a new code turns every old guest away.

   The steward (the daily run, a live run's workflow) sends Authorization: Bearer <STEWARD_SECRET> instead. Agents
   (Claude Code sessions, the Amoebius agent) send Bearer <READER_TOKEN>, which opens the dictionary and nothing else.
   ========================================================================== */
import { sessionUser } from './accounts.js';

export const COOKIE = 'fa_session';
export const GUEST_COOKIE = 'fa_guest';
export const GUEST = Object.freeze({ userId: 'guest', name: 'Guest', guest: true, visitor: true });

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

/** Who sent this request: the steward, the reader, an account (cookie or Bearer), a guest, or null. */
export async function authenticate(request, env, store) {
  const h = request.headers.get('Authorization') || '';
  const bearer = h.startsWith('Bearer ') ? h.slice(7).trim() : '';
  if (bearer && env.STEWARD_SECRET && same(bearer, env.STEWARD_SECRET))
    return { userId: 'steward', name: 'Atlas steward', guest: false, steward: true };
  if (bearer && env.READER_TOKEN && same(bearer, env.READER_TOKEN)) // agents: the dictionary only (index.js)
    return { userId: 'reader', name: 'Atlas reader', guest: false, reader: true };
  const account = store ? await sessionUser(store, cookieOf(request) || bearer) : null;
  if (account) return account;
  const pass = cookieOf(request, GUEST_COOKIE);
  return pass && guestMode(env) && same(pass, await guestPass(env)) ? { ...GUEST } : null;
}

export function sessionCookie(token, maxAgeDays = 180) {
  return `${COOKIE}=${encodeURIComponent(token)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAgeDays * 86400}`;
}
export const clearCookie = () => `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
export const guestCookie = (pass, maxAgeDays = 30) => `${GUEST_COOKIE}=${pass}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAgeDays * 86400}`;
export const clearGuestCookie = () => `${GUEST_COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
