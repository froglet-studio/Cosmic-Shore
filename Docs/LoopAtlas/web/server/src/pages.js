/* ============================================================================
   FROGLET ATLAS SERVER — THE PAGES THE WORKER WRITES ITSELF: the sign-in (Shombith, 2026-12-12: "make the login screen
   better") and "not on the roster". Everything else is the atlas build (froglet_atlas build --web), served from the
   Worker's static assets. The sign-in wears the website's look (web/app: the HyperSea, Chakra Petch over Inter, cut
   corners); its art is the only part of the site served before sign-in (index.js PUBLIC_ART).
   ========================================================================== */
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

const shell = (title, body) => `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex"><title>${esc(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root { color-scheme: dark; --bg:#00041F; --tx:#E6E9FF; --tx2:#A2A8D4; --ln:rgba(116,123,173,.38); --cta:#99FF80; --on:#00041F;
          --a1:#00D4FF; --a2:#C04BFF; --a3:#FFAE00; --disp:"Chakra Petch","Inter",system-ui,sans-serif; --body:"Inter",system-ui,sans-serif;
          --cut:polygon(12px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 12px); --e:cubic-bezier(.22,1,.36,1); }
  * { box-sizing: border-box; }
  html, body { margin: 0; min-height: 100%; background: var(--bg); color: var(--tx); font: 15px/1.5 var(--body); }
  body { min-height: 100vh; min-height: 100dvh; display: grid; grid-template-columns: minmax(0,1.15fr) minmax(340px,440px); }
  #art { position: fixed; inset: 0; z-index: 0; overflow: hidden; }
  #art img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
  #art .sea { filter: saturate(1.1) brightness(.55); transform: scale(1.06); }
  #art .scene { opacity: .38; mix-blend-mode: screen; mask-image: radial-gradient(70% 80% at 30% 50%, #000 30%, transparent 75%); -webkit-mask-image: radial-gradient(70% 80% at 30% 50%, #000 30%, transparent 75%); }
  #art::after { content: ""; position: absolute; inset: 0; background: linear-gradient(90deg, rgba(0,4,31,.15) 0%, rgba(0,4,31,.35) 50%, rgba(0,2,14,.92) 100%); }
  .hero { position: relative; z-index: 1; display: flex; flex-direction: column; justify-content: flex-end; padding: 6vh 6vw 9vh; min-height: 100%; }
  .brand { position: absolute; top: 5vh; left: 6vw; display: flex; align-items: center; gap: 12px; }
  .brand img { height: 30px; padding-right: 12px; border-right: 1px solid var(--ln); }
  .brand b { font: 700 16px/1 var(--disp); letter-spacing: .22em; }
  .eyebrow { font: 600 12px/1 var(--disp); letter-spacing: .2em; text-transform: uppercase; color: var(--a1); margin: 0 0 14px; }
  .hero h1 { font: 700 clamp(34px, 5.2vw, 64px)/1.02 var(--disp); letter-spacing: .02em; margin: 0 0 16px; max-width: 11em;
             text-shadow: 0 2px 30px rgba(0,0,0,.5); }
  .hero h1 em { font-style: normal; background: linear-gradient(90deg, var(--a1), var(--a2)); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .hero p { color: var(--tx2); max-width: 30em; margin: 0; font-size: 16px; }
  aside { position: relative; z-index: 1; display: flex; align-items: center; padding: 28px; background: rgba(0,2,16,.55);
          backdrop-filter: blur(22px) saturate(1.2); -webkit-backdrop-filter: blur(22px) saturate(1.2); border-left: 1px solid var(--ln); }
  main { width: 100%; }
  .tabs { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin: 0 0 22px; }
  .tabs button { font: 600 12px/1 var(--disp); letter-spacing: .16em; text-transform: uppercase; padding: 13px 0; color: var(--tx2);
                 background: rgba(34,38,69,.4); border: 1px solid var(--ln); clip-path: var(--cut); cursor: pointer; }
  .tabs button[aria-selected="true"] { color: var(--tx); border-color: var(--a1); background: linear-gradient(90deg, rgba(0,212,255,.16), rgba(192,75,255,.14)); }
  form { display: grid; gap: 10px; }
  form[hidden] { display: none; }
  label { font: 600 11px/1 var(--disp); letter-spacing: .16em; text-transform: uppercase; color: var(--tx2); margin-top: 4px; }
  input { width: 100%; font: inherit; color: var(--tx); padding: 12px 14px; background: rgba(4,8,36,.7); border: 1px solid var(--ln); clip-path: var(--cut); }
  input:focus { outline: none; border-color: var(--a1); box-shadow: inset 0 0 0 1px var(--a1); }
  .kind { display: grid; grid-template-columns: 1fr 1fr; border: 1px solid var(--ln); clip-path: var(--cut); margin-bottom: 2px; }
  .kind button { padding: 10px 0; font: 500 13px/1 var(--body); color: var(--tx2); background: transparent; border: 0; cursor: pointer; }
  .kind button[aria-pressed="true"] { color: var(--on); background: var(--tx); font-weight: 600; }
  .go { margin-top: 8px; padding: 14px 0; font: 700 13px/1 var(--disp); letter-spacing: .2em; text-transform: uppercase; color: var(--on);
        background: var(--cta); border: 0; clip-path: var(--cut); cursor: pointer; transition: filter .2s var(--e); }
  .go:hover { filter: brightness(1.08); } .go:disabled { opacity: .6; cursor: wait; }
  .hint { color: var(--tx2); font-size: 13px; margin: 2px 0 0; }
  .sep { display: flex; align-items: center; gap: 12px; color: var(--tx2); font: 600 11px/1 var(--disp); letter-spacing: .16em; text-transform: uppercase; margin: 22px 0 12px; }
  .sep::before, .sep::after { content: ""; flex: 1; height: 1px; background: var(--ln); }
  .ghost { width: 100%; padding: 13px 0; font: 600 13px/1 var(--disp); letter-spacing: .14em; text-transform: uppercase; color: var(--tx);
           background: transparent; border: 1px solid var(--a1); clip-path: var(--cut); cursor: pointer; }
  .ghost:hover { background: rgba(0,212,255,.1); }
  .google { display: flex; align-items: center; justify-content: center; gap: 12px; width: 100%; padding: 13px 0; margin: 0 0 4px;
            background: #fff; color: #1f1f1f; font: 600 14px/1 var(--body, Inter, system-ui, sans-serif); text-decoration: none; clip-path: var(--cut); }
  .google:hover { background: #eef3ff; }
  .google svg { width: 18px; height: 18px; }
  #msg { color: #FFB4A8; min-height: 1.4em; font-size: 14px; margin-top: 12px; }
  code { font-size: 13px; background: rgba(4,8,36,.7); padding: 6px 8px; display: inline-block; border: 1px solid var(--ln); }
  @media (max-width: 820px) {
    body { grid-template-columns: 1fr; }
    .hero { min-height: auto; padding: 96px 24px 24px; }
    .hero p { font-size: 15px; }
    aside { border-left: 0; border-top: 1px solid var(--ln); padding: 24px; }
  }
  @media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style></head><body>
<div id="art" aria-hidden="true"><img class="sea" src="/app/assets/sea/0.webp" alt=""><img class="scene" src="/app/assets/scene.webp" alt=""></div>
${body}
</body></html>`;

const hero = `<section class="hero">
  <div class="brand"><img src="/app/assets/froglet-logo.svg" alt="Froglet"><b>ATLAS</b></div>
  <p class="eyebrow">Froglet Games · the studio atlas</p>
  <h1>Everything we make, <em>one map</em> deep.</h1>
  <p>Our games and the studio behind them: every loop, vessel, idea and decision, from the galaxy down to one living cell.</p>
</section>`;

/** The guest door (auth.js): a read-only way in, with a code box when the door asks for one. '' when it is closed. */
function guestDoor(mode, back) {
  if (!mode) return '';
  return `<div class="sep">or</div>
<form id="guest">${mode === 'code' ? '<input name="code" autocomplete="off" placeholder="Guest code" aria-label="Guest code">' : ''}
<button type="submit" class="ghost">Look around as a guest</button>
<p class="hint">Read only: the onboarding atlas, nothing to sign up for.</p></form>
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

const GOOGLE_G = '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.7 13.3l7.9 6.1C12.5 13.6 17.8 9.5 24 9.5z"/><path fill="#4285F4" d="M46.1 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.4c-.5 2.9-2.2 5.3-4.6 7l7.2 5.6c4.2-3.9 7.1-9.6 7.1-17.1z"/><path fill="#FBBC05" d="M10.6 28.6c-.5-1.4-.8-2.9-.8-4.6s.3-3.2.8-4.6l-7.9-6.1C1 16.6 0 20.2 0 24s1 7.4 2.7 10.7l7.9-6.1z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.2-5.6c-2 1.4-4.7 2.3-8.7 2.3-6.2 0-11.5-4.1-13.4-9.8l-7.9 6.1C6.6 42.6 14.6 48 24 48z"/></svg>';

export function signinPage(env, back, mode = '', message = '') {
  const cs = /^[0-9a-f-]{36}$/i.test(String((env && env.UGS_PROJECT_ID) || '').trim());
  const google = !!(env && String(env.GOOGLE_CLIENT_ID || '').trim() && String(env.GOOGLE_CLIENT_SECRET || '').trim());
  return shell(
    'Froglet Atlas: sign in',
    `${hero}
<aside><main>
${google ? `<a class="google" href="/auth/google?back=${encodeURIComponent(back || '/')}">${GOOGLE_G}Continue with Google</a><div class="sep">or</div>` : ''}
<div class="tabs" role="tablist"><button type="button" role="tab" id="t-in" aria-selected="true">Sign in</button><button type="button" role="tab" id="t-up" aria-selected="false">Create account</button></div>
<form id="in">
  ${cs ? '<div class="kind" role="group" aria-label="Which account"><button type="button" data-k="froglet" aria-pressed="true">Froglet account</button><button type="button" data-k="cs" aria-pressed="false">Cosmic Shore account</button></div>' : ''}
  <label for="in-u">Username</label><input id="in-u" name="username" autocomplete="username" required>
  <label for="in-p">Password</label><input id="in-p" name="password" type="password" autocomplete="current-password" required>
  <button class="go" type="submit">Sign in</button>
  ${cs ? '<p class="hint" id="cs-hint" hidden>The username and password you play Cosmic Shore with.</p>' : ''}
</form>
<form id="up" hidden>
  <label for="up-u">Username</label><input id="up-u" name="username" autocomplete="username" required minlength="3" maxlength="20" pattern="[A-Za-z0-9._-]{3,20}">
  <label for="up-n">Your name</label><input id="up-n" name="name" autocomplete="nickname" maxlength="40" placeholder="What others see">
  <label for="up-p">Password</label><input id="up-p" name="password" type="password" autocomplete="new-password" required minlength="8">
  <button class="go" type="submit">Create account</button>
  <p class="hint">You start as a Guest. A Frog gives you your role.</p>
</form>
${guestDoor(mode, back)}
<div id="msg" role="alert">${esc(message)}</div>
</main></aside>
<script>
const BACK = ${JSON.stringify(back || '/')};
const $ = (s) => document.querySelector(s), msg = (t) => ($('#msg').textContent = t);
let kind = 'froglet';
for (const b of document.querySelectorAll('.kind button')) b.onclick = () => {
  kind = b.dataset.k;
  for (const x of document.querySelectorAll('.kind button')) x.setAttribute('aria-pressed', String(x === b));
  const h = $('#cs-hint'); if (h) h.hidden = kind !== 'cs';
};
const tab = (up) => { $('#t-in').setAttribute('aria-selected', String(!up)); $('#t-up').setAttribute('aria-selected', String(up)); $('#in').hidden = up; $('#up').hidden = !up; msg(''); };
$('#t-in').onclick = () => tab(false); $('#t-up').onclick = () => tab(true);
async function send(path, body, btn) {
  btn.disabled = true; msg('');
  try {
    const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.message || 'That did not work. Try again.');
    location.replace(BACK);
  } catch (e) { msg(e.message); btn.disabled = false; }
}
$('#in').onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target); send('/auth/signin', { username: f.get('username'), password: f.get('password'), cosmicshore: kind === 'cs' }, e.target.querySelector('.go')); };
$('#up').onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target); send('/auth/signup', { username: f.get('username'), name: f.get('name'), password: f.get('password') }, e.target.querySelector('.go')); };
</script>`,
  );
}

export function deniedPage(user, mode = '') {
  return shell(
    'Froglet Atlas',
    `${hero}
<aside><main>
<h2 style="font:700 22px/1.2 var(--disp);margin:0 0 10px">Not on the atlas yet</h2>
<p class="hint">You are signed in as ${esc(user.name || 'a Froglet account')}. Ask a Frog to give you a role. Your account id:</p>
<p><code>${esc(user.userId)}</code></p>
<form method="post" action="/auth/out"><button class="ghost" type="submit">Sign out</button></form>
${guestDoor(mode, '/')}
<div id="msg" role="alert"></div>
</main></aside>`,
  );
}

const safeBack = (v) => (typeof v === 'string' && v.startsWith('/') && !v.startsWith('//') ? v : '/');
export { safeBack };
