/* ============================================================================
   FROGLET ATLAS SERVER — THE PAGES THE WORKER WRITES ITSELF: sign in, the sign-in's return, and "not on the roster".
   Everything else is the atlas build (froglet_atlas build --web), served from the Worker's static assets.
   ========================================================================== */
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

const shell = (title, body) => `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>${esc(title)}</title>
<style>
  :root { color-scheme: dark; }
  body { margin: 0; min-height: 100vh; display: grid; place-items: center; background: #0b1020; color: #e6ecff;
         font: 15px/1.5 system-ui, -apple-system, Segoe UI, sans-serif; }
  main { width: min(380px, 92vw); padding: 28px; border: 1px solid #26304d; border-radius: 14px; background: #10172b; }
  h1 { font-size: 20px; margin: 0 0 6px; } p { color: #a9b4d6; margin: 0 0 18px; }
  button, input { width: 100%; box-sizing: border-box; font: inherit; padding: 10px 12px; border-radius: 9px;
                  border: 1px solid #33406a; background: #182241; color: #e6ecff; margin: 0 0 10px; }
  button { cursor: pointer; font-weight: 600; } button:hover { border-color: #7aa2ff; }
  .sep { text-align: center; color: #6c789e; font-size: 13px; margin: 6px 0 12px; }
  #msg { color: #ffb4a8; min-height: 1.5em; font-size: 14px; }
  button.ghost { background: transparent; font-weight: 500; color: #a9b4d6; }
</style></head><body><main>${body}</main></body></html>`;

/** The guest door (auth.js): a read-only way in, with a code box when the door asks for one. '' when it is closed. */
function guestDoor(mode, back) {
  if (!mode) return '';
  return `<div class="sep">or just look around</div>
<form id="guest">${mode === 'code' ? '<input name="code" autocomplete="off" placeholder="Guest code">' : ''}
<button type="submit" class="ghost">Continue as a guest (read only)</button></form>
<script>
document.getElementById('guest').onsubmit = async (e) => {
  e.preventDefault();
  const code = new FormData(e.target).get('code') || '';
  try {
    const r = await fetch('/auth/guest', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.message || 'The guest door is closed.');
    location.replace(${JSON.stringify(back || '/')});
  } catch (err) { document.getElementById('msg').textContent = err.message; }
};
</script>`;
}

export function signinPage(env, back, mode = '') {
  return shell(
    'Froglet Atlas: sign in',
    `<h1>Froglet Atlas</h1><p>Sign in with your Froglet account (the one you use for Tumult and Cosmic Shore).</p>
<button data-p="google">Continue with Google</button>
<button data-p="discord">Continue with Discord</button>
<div class="sep">or your Cosmic Shore account</div>
<form id="cs"><input name="username" autocomplete="username" placeholder="Username">
<input name="password" type="password" autocomplete="current-password" placeholder="Password">
<button type="submit">Sign in</button></form>
${guestDoor(mode, back)}
<div id="msg"></div>
<script>
const BACK = ${JSON.stringify(back || '/')};
const done = location.origin + '/auth/done?back=' + encodeURIComponent(BACK);
const msg = (t) => (document.getElementById('msg').textContent = t);
for (const b of document.querySelectorAll('button[data-p]')) b.onclick = async () => {
  try {
    const r = await fetch('/auth/start/' + b.dataset.p, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ return: done }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !j.url) throw new Error(j.message || 'That sign-in is not available.');
    location.href = j.url;
  } catch (e) { msg(e.message); }
};
document.getElementById('cs').onsubmit = async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  try {
    const r = await fetch('/auth/cosmicshore', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username: f.get('username'), password: f.get('password') }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !j.token) throw new Error(j.message || 'That username or password is not right.');
    await keep(j.token);
  } catch (e2) { msg(e2.message); }
};
async function keep(token) {
  const r = await fetch('/auth/session', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token }) });
  if (!r.ok) throw new Error('The atlas could not keep that sign-in.');
  location.replace(BACK);
}
</script>`,
  );
}

/** Where tumult-api sends the browser back: the token is in the fragment, which only this script sees. */
export function donePage(back) {
  return shell(
    'Froglet Atlas: signing in',
    `<h1>Signing in…</h1><div id="msg"></div>
<script>
const h = new URLSearchParams(location.hash.slice(1)), BACK = ${JSON.stringify(back || '/')};
history.replaceState(null, '', location.pathname);
const t = h.get('tumult_session'), err = h.get('tumult_auth_error');
if (!t) document.getElementById('msg').textContent = err || 'That sign-in did not complete.';
else fetch('/auth/session', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: t }) })
  .then((r) => (r.ok ? location.replace(BACK) : (document.getElementById('msg').textContent = 'The atlas could not keep that sign-in.')));
</script>`,
  );
}

export function deniedPage(user, mode = '') {
  return shell(
    'Froglet Atlas',
    `<h1>Not on the atlas roster yet</h1>
<p>You are signed in as ${esc(user.name || 'a Froglet account')}${user.guest ? ' (a guest account: link Google, Discord or Cosmic Shore first)' : ''}.
The atlas is open to the studio's roster. Ask one of the core team to add your account id:</p>
<p><code>${esc(user.userId)}</code></p>
<form method="post" action="/auth/out"><button>Sign out</button></form>
${guestDoor(mode, '/')}
<div id="msg"></div>`,
  );
}

const safeBack = (v) => (typeof v === 'string' && v.startsWith('/') && !v.startsWith('//') ? v : '/');
export { safeBack };
