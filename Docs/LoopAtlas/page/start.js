// Start in Claude: one click on an atlas page starts a Claude Code cloud session with a prompt, instead of copying the
// prompt to paste into a session. Shared by index.html (the Froglet Atlas) and vessels.html (the vessel workbench);
// Tools/Build/froglet_atlas copies this file beside them as start.js.
//
// How: claude.ai gives a page only the scheduled-task tools of the Claude Code Remote connector (never create_session),
// so the first click makes the viewer ONE scheduled task with no schedule, "Froglet Atlas: start from the atlas", in
// their Claude Code environment; every click fires it with the prompt as that run's message, and each fire starts a fresh
// session. Nothing here deletes that task: deleting a scheduled task deletes every session it started.
//
// API (window.FrogletStart): ready (a Promise of true/false), available(), run(prompt) starts a session and shows how it
// went in the start bar, offer(prompt) shows "Prompt copied" with a Start button. Pages without the mcp capability (a
// saved copy, an outside viewer) get available() === false and keep copying.
(function () {
  'use strict';
  const CCR = 'Claude Code Remote';
  const NAME = 'Froglet Atlas: start from the atlas';
  const NEEDS = ['list_environments', 'list_triggers', 'create_trigger', 'fire_trigger'];
  const BRIEF = [
    'You were started from the Froglet Atlas (the Cosmic Shore studio hub, https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw)',
    'by its "Start in Claude" button. The next message is the work: a prompt the atlas wrote for one item, the same text',
    'its "Copy prompt" button copies. Work in the GitHub repository froglet-studio/Cosmic-Shore: if it is not in your',
    'container, attach it with add_repo and clone it first. Then read its CLAUDE.md and do the work that message asks.',
  ].join(' ');
  const S = {mcp: null, ok: false, busy: false, trig: null};

  const ready = new Promise(resolve => {
    if (!window.claude || !window.claude.use) { resolve(false); return; }
    window.claude.use('mcp').then(mcp => {
      if (!mcp) return false;
      S.mcp = mcp;
      return mcp.listTools(CCR).then(r => {
        const srv = ((r && r.servers) || []).find(x => x.server === CCR);
        const have = new Set(((srv && srv.tools) || []).map(t => t.name));
        S.ok = NEEDS.every(n => have.has(n));
        return S.ok;
      });
    }).then(ok => resolve(!!ok), () => resolve(false));
  });

  const call = (tool, input) => S.mcp.callTool(CCR, tool, input).then(r => (r && r.payload) || {});
  const pick = (text, re) => (String(typeof text === 'string' ? text : JSON.stringify(text || '')).match(re) || [])[0] || null;
  const listOf = (p, ...keys) => { for (const k of keys) if (Array.isArray(p && p[k])) return p[k]; return Array.isArray(p) ? p : []; };

  function environment() {
    return call('list_environments', {limit: 50}).then(p => {
      const all = listOf(p, 'environments', 'data').filter(e => e && (e.environment_id || e.id) && (!e.state || e.state === 'active'));
      const env = all.find(e => /cosmic|shore|froglet/i.test(e.name || '')) || all[0];
      if (!env) throw {message: 'You have no active Claude Code environment yet: open claude.ai/code once to make one, then press Start again.'};
      return env.environment_id || env.id;
    });
  }
  function findTask() {
    return call('list_triggers', {limit: 100, enabled: true}).then(p => {
      const t = listOf(p, 'triggers', 'data').find(x => x && x.name === NAME && x.enabled !== false);
      return t ? (t.id || t.trigger_id) : null;
    });
  }
  function task() {
    if (S.trig) return Promise.resolve(S.trig);
    return findTask().then(id => id || environment().then(env => call('create_trigger', {
      name: NAME, prompt: BRIEF, create_new_session_on_fire: true, environment_id: env, initiation: 'human_request',
    })).then(p => (p.trigger && p.trigger.id) || p.id || pick(p, /trig_[A-Za-z0-9]+/))).then(id => {
      if (!id) throw {message: 'Claude Code Remote did not say which scheduled task it made: check claude.ai/code before pressing again.'};
      S.trig = id; return id;
    });
  }
  function sessionOf(p) {
    const sid = pick(p, /session_[A-Za-z0-9]+/);
    if (sid) return Promise.resolve(sid);
    return call('list_triggers', {limit: 100, enabled: true}).then(q => {
      const t = listOf(q, 'triggers', 'data').find(x => x && (x.id || x.trigger_id) === S.trig);
      return (t && t.last_run && t.last_run.session_id) || null;
    }, () => null);
  }
  function why(e, fired) {
    const c = e && e.code;
    if (c === 'server_not_connected') return 'Claude Code Remote is not connected for your account: add it in claude.ai Settings, Connectors.';
    if (c === 'needs_reauth') return 'Reconnect Claude Code Remote in claude.ai Settings, Connectors.';
    if (c === 'selection_required') return 'Choose which Claude Code Remote connector this page uses when claude.ai asks, then press Start again.';
    if (c === 'not_in_manifest' || c === 'approval_required' || c === 'consent_required') return 'The atlas needs your OK to use Claude Code Remote: allow it when claude.ai asks, then press Start again.';
    if (c === 'blocked_by_policy') return 'Your organization does not let pages start Claude Code sessions.';
    if (fired && (c === 'server_unavailable' || c === 'upstream_error' || c === 'cancelled')) return 'No answer came back, so the session may have started anyway: check claude.ai/code before pressing again.';
    if (c === 'tool_error') return 'Claude Code Remote refused: ' + String((e && e.message) || '').slice(0, 200);
    return String((e && e.message) || 'Claude Code Remote failed' + (c ? ' (' + c + ')' : '')).slice(0, 240);
  }

  // Start one session with the prompt. Resolves {sid, link}; rejects {message, maybe} (maybe: it may have started).
  function start(prompt) {
    if (!S.ok) return Promise.reject({message: 'Starting a session needs the atlas open in claude.ai, signed in, with Claude Code Remote connected.'});
    if (S.busy) return Promise.reject({message: 'A session is already starting.'});
    S.busy = true;
    let fired = false;
    const fire = id => { fired = true; return call('fire_trigger', {trigger_id: id, text: String(prompt).slice(0, 60000)}); };
    return task().then(id => fire(id).catch(e => {
      // a task deleted since we found it: make a new one once, then fire that
      if (e && e.code === 'tool_error' && /not.?found/i.test(e.message || '')) { S.trig = null; fired = false; return task().then(fire); }
      throw e;
    })).then(sessionOf).then(sid => ({sid, link: sid ? 'https://claude.ai/code/' + sid : 'https://claude.ai/code'}))
      .catch(e => { throw {message: why(e, fired), maybe: fired}; })
      .finally(() => { S.busy = false; });
  }

  // ------------------------------------------------------------------------------------------------ the start bar
  let bar = null;
  function el(tag, css, text) { const x = document.createElement(tag); if (css) x.style.cssText = css; if (text) x.textContent = text; return x; }
  const BTN = 'font:inherit;font-size:12px;border-radius:7px;padding:3px 10px;cursor:pointer;border:1px solid var(--line);background:var(--surf2);color:var(--ink)';
  function show(parts, linger) {
    if (!bar) {
      bar = el('div', 'position:fixed;left:50%;bottom:56px;transform:translateX(-50%);z-index:40;display:flex;gap:8px;align-items:center;flex-wrap:wrap;' +
        'max-width:min(92vw,620px);padding:8px 12px;border-radius:10px;border:1px solid var(--line);background:var(--surf);color:var(--ink);font-size:13px;box-shadow:0 6px 24px rgba(0,0,0,.35)');
      bar.setAttribute('role', 'status'); bar.setAttribute('aria-live', 'polite'); bar.id = 'startbar';
      document.body.appendChild(bar);
    }
    bar.replaceChildren(...parts, closeBtn());
    bar.style.display = 'flex';
    clearTimeout(show.t);
    if (linger) show.t = setTimeout(hide, linger);
  }
  function hide() { if (bar) bar.style.display = 'none'; }
  function closeBtn() { const b = el('button', BTN + ';padding:1px 7px', '×'); b.type = 'button'; b.title = 'Close'; b.setAttribute('aria-label', 'Close'); b.onclick = hide; return b; }
  function copyQuiet(text) { try { return navigator.clipboard.writeText(text).then(() => true, () => false); } catch (e) { return Promise.resolve(false); } }

  function run(prompt) {
    show([el('span', '', 'Starting a Claude Code session…')]);
    return start(prompt).then(r => {
      const a = el('a', 'color:var(--sel)', r.sid ? 'open the session ↗' : 'open claude.ai/code ↗'); a.href = r.link; a.target = '_blank'; a.rel = 'noopener';
      show([el('span', '', 'Started in Claude Code (it takes a minute to begin): '), a], 20000);
      return r;
    }, e => {
      return copyQuiet(prompt).then(ok => {
        const parts = [el('span', '', e.message + (ok && !e.maybe ? ' The prompt is copied: paste it into any Claude session.' : ''))];
        if (e.maybe) { const a = el('a', 'color:var(--sel)', 'claude.ai/code ↗'); a.href = 'https://claude.ai/code'; a.target = '_blank'; a.rel = 'noopener'; parts.push(a); }
        show(parts, 20000);
        return null;
      });
    });
  }
  function offer(prompt, lead) {
    if (!S.ok) return false;
    const b = el('button', BTN + ';background:var(--cta);border-color:var(--cta);color:var(--bg);font-weight:700', '▶ Start it in Claude Code');
    b.type = 'button'; b.onclick = () => run(prompt);
    show([el('span', '', lead || 'Prompt copied.'), b], 15000);
    return true;
  }

  window.FrogletStart = Object.freeze({ready, available: () => S.ok, start, run, offer});
})();
