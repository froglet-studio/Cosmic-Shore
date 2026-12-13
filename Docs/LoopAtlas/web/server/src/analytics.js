/* FROGLET ANALYTICS IN THE ATLAS (Shombith, 2026-12-13: "the instrumentation that we have in Froglet Analytics should
   be completely added to the atlas", and it must be there before Ian's next test).

   The game keeps sending its events to Froglet Analytics on the Oracle VM (Tools/Analytics/server); only the reading
   moves into the atlas. This Worker reads the VM with a read key that never leaves the server (the GitHub environment
   `atlas` secret ATLAS_ANALYTICS_READ_KEY, pushed as ANALYTICS_READ_KEY by atlas-site.yml) and hands the pages on:

     GET /api/analytics                     { on }: whether the key and the address are set (anyone signed in)
     GET /api/analytics/<page>?<params>     one read page of the VM (/v1/<page>), Froglets and Frogs only

   The pages are the console's read pages (totals only). Player profiles (/v1/people, /v1/person, /v1/segments), the
   raw schema, SQL and the Ask box stay on the VM for the people allowed there: they are not in PAGES, so nothing here
   can reach them. Only the query parameters the read pages use are passed on. */

// the VM's read pages the atlas may show; nothing else is forwarded
export const PAGES = new Set([
  'instrumentation', 'live', 'health', 'overview', 'retention', 'matches', 'audience', 'ftue', 'economy', 'social',
  'sessions', 'balance', 'quits', 'invites', 'errors', 'signins', 'playtypes', 'cohorts', 'series', 'eras', 'releases',
  'freestyle', 'dashboards', 'dashboards/tile', 'funnel/steps', 'digest',
]);
const PARAMS = new Set(['build', 'days', 'play', 'era', 'device', 'game', 'minutes', 'version', 'who', 'limit', 'span', 'a', 'b',
  'measure', 'by', 'over', 'id', 'tile']);

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });

/** Is Froglet Analytics wired up on this Worker? */
export const analyticsOn = (env) => !!(env.ANALYTICS_URL && env.ANALYTICS_READ_KEY);

/**
 * /api/analytics and /api/analytics/<page>. `mayRead` says whether this person may see the studio's numbers (Froglet
 * and up). Returns a Response, or null when the path is not ours.
 */
export async function analyticsRoute(url, env, mayRead, fetcher = fetch) {
  const path = url.pathname;
  if (path === '/api/analytics') return json({ on: analyticsOn(env), mayRead: !!mayRead });
  const m = path.match(/^\/api\/analytics\/([a-z]+(?:\/[a-z]+)?)$/);
  if (!m) return null;
  if (!mayRead) return json({ error: 'permission-denied', message: "the studio's numbers are for Froglets and Frogs" }, 403);
  if (!PAGES.has(m[1])) return json({ error: 'not-found', message: 'no such analytics page here' }, 404);
  if (!analyticsOn(env)) return json({ error: 'unavailable', message: 'Froglet Analytics is not connected yet (ATLAS_ANALYTICS_READ_KEY)' }, 503);
  const q = new URLSearchParams();
  for (const [k, v] of url.searchParams) if (PARAMS.has(k) && v.length <= 80) q.set(k, v);
  const target = String(env.ANALYTICS_URL).replace(/\/+$/, '') + '/v1/' + m[1] + (q.size ? '?' + q : '');
  let r;
  try {
    r = await fetcher(target, { headers: { Authorization: 'Bearer ' + env.ANALYTICS_READ_KEY, Accept: 'application/json' }, signal: AbortSignal.timeout(9000) });
  } catch (_) {
    return json({ error: 'unreachable', message: 'Froglet Analytics did not answer' }, 502);
  }
  let body;
  try { body = await r.json(); } catch (_) { return json({ error: 'bad-answer', message: 'Froglet Analytics sent something that is not JSON' }, 502); }
  if (!r.ok) return json({ error: 'analytics', status: r.status, message: (body && body.error) || 'Froglet Analytics refused' }, r.status === 401 || r.status === 403 ? 502 : r.status);
  return json(body);
}
