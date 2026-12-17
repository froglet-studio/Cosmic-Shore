/* ============================================================================
   FROGLET ATLAS ON THE WEBSITE — WHO MAY READ AND WRITE WHAT IN THE ATLAS DATABASE.
   Docs/LoopAtlas/ACCESS.md has the whole story. This is the server half of the atlas's roles, written to drop into
   the same kind of Worker store Tumult uses (TumultTTG server/src/rules.js and store.js): a path's rule says who
   reads, who writes, what is kept. Nothing here trusts the page: `by` and `at` are stamped from the signed-in
   account and the server's clock, and every step is checked against the author's role.

   Roles are cumulative, View < Propose < Plan < Initiate (Docs/LoopAtlas/model/access.yaml), named on the website
   (Shombith, 2026-12-12) Guest < Tadpole < Froglet < Frog. A website account's role is the one a Frog gave it
   (user.role, server/src/accounts.js); else ATLAS_ROLES, the roster, then `default`. The atlas build writes
   them to views/access.json; bundle that file with the Worker, and use ATLAS_ROLES ("<account id>:<role>,...") for a
   change that cannot wait for a redeploy, as Tumult does with CANON_LEADS.

     atlas/notes/<id>       a note or suggestion on a card   read: view   write: propose (own; plan+ may delete)
     atlas/pins/<id>        a comment pinned on a node       read: view   write: propose (own; plan+ may delete)
     atlas/requests/<id>    an idea, rework, ask, test,      read: view   write: the role its step needs
                            sign-off (the `step` says which)
     atlas/decisions/<id>   plan, enact (develop), drop      read: view   write: the role its step needs
     atlas/moves/<user>     the same steps, kept per person  read: view   write: only that person, each new step
                            (what the claude.ai page writes)              checked against their role
     atlas/verdicts/<note>  accept or decline a suggestion   read: view   write: plan
     atlas/applied/<id>     what the steward applied         read: view   write: the steward only
     atlas/passes/<user>    concept tests passed             read: view   write: only that person (view)
     atlas/prefs/<user>     saved views                      read: that person only
     atlas/viewvotes/<user> how a person's use and teaching   read: view   write: only that person (teach: propose)
                            vote for each form (Dynamic learns; FORMS.md)
     atlas/tasks/<id>       a task (the Tasks page; TASKS.md) read: MEMB    write: propose (task); changing its jog or
                                                                          setting Critical needs plan (jog); delete
                                                                          needs plan (task-delete)
     atlas/taskcomments/<id> a comment on a task             read: MEMB    write: propose (own; plan+ may delete)
     atlas/calls/<id>       a team call's notes, triaged      read: MEMB    write: propose (triage)
     atlas/triage/<id>      a call line made into a task or   read: MEMB    write: propose (triage)
                            marked handled
     atlas/runs/<id>        a live run's progress            read: view   write: the steward and the Worker's own
                                                                          /api/run (web/server, PORT.md)
     atlas/taskmeta/<id>    the Tasks page's own settings     read: MEMB    write: propose (own; plan+ may change)
   MEMB is a member, Tadpole (propose) or above (Shombith, 2026-12-12; web/PORT.md "Sensitive content").
   Area owners (an item's area owner decides graduation there) are checked by the steward, which reads the model;
   this file checks roles only. A stranger (not on the roster) and a guest get `default` and `guest` (`none`: no
   access, so not even read). A visitor through the website's guest door (`user.visitor`, server/src/auth.js) reads
   as View and writes nothing: `own()` is false for every guest, and no other step is View's.
   ========================================================================== */

export const ROLES = ['view', 'propose', 'plan', 'initiate'];
const ID = /^[A-Za-z0-9_-]{1,64}$/;
const str = (v, n) => (typeof v === 'string' ? v.slice(0, n) : '');
const rank = (r) => ROLES.indexOf(r);

/**
 * The rules for one roster. `access` is views/access.json; `refuse(status, code, message)` throws the store's own
 * refusal (Tumult: rules.js `refuse`), so a refused write answers like every other store write.
 */
export function atlasRules({ access, refuse }) {
  const steps = access.steps || {};
  const needs = (step) => steps[step] || 'initiate'; // a step nobody listed is closed until access.yaml lists it

  /** A person's role: ATLAS_ROLES, else the roster (their website id), else default; a guest gets `guest`. */
  function roleOf(env, user) {
    if (user && user.visitor) return 'view'; // the website's guest door (server/src/auth.js): reads, never writes
    if (user && !user.guest && ROLES.includes(user.role)) return user.role; // given by a Frog on the website (accounts.js)
    const id = user && user.userId;
    if (!id) return access.guest || 'none';
    for (const pair of String((env && env.ATLAS_ROLES) || '').split(',')) {
      const [who, role] = pair.split(':').map((s) => s && s.trim());
      if (who === id && ROLES.includes(role)) return user.guest ? 'view' : role;
    }
    if (user.guest) return access.guest || 'none'; // a guest account (no sign-in linked) is never on the roster
    const p = (access.people || []).find((x) => x.ids && x.ids.froglet === id);
    return p ? p.role : access.default || 'none';
  }
  const may = (env, user, step) => rank(roleOf(env, user)) >= rank(needs(step));
  const mayRead = (env, user) => may(env, user, 'read');
  /** A member: Tadpole (propose) or above. Shombith, 2026-12-12: a Guest reads the onboarding-safe atlas only; a
   *  Tadpole "reads everything excluding credentials". So the team's working material, the Tasks page's
   *  collections and the call notes with their triage (SENSITIVE), and the views the Worker serves from the
   *  guest-safe build below it (server/src/index.js), open at Tadpole. (Garrett, 2026-12-11, had put them at the top
   *  role; Docs/Approvals has the entry.) */
  const isMember = (env, user) => rank(roleOf(env, user)) >= rank('propose');

  const DECISION_STEPS = ['plan', 'develop', 'drop', 'decline', 'start', 'done'];
  const REQUEST_STEPS = { idea: 'idea', rework: 'rework', test: 'test', signoff: 'signoff', plan: 'ask', develop: 'ask', drop: 'ask' };

  function checkStep(env, user, step, table) {
    const as = table[step];
    if (!as) refuse(400, 'invalid-argument', `unknown step ${String(step).slice(0, 20)}`);
    if (!may(env, user, as)) refuse(403, 'permission-denied', `${step} needs ${needs(as)}; your role is ${roleOf(env, user)}`);
  }
  const stamp = (user) => ({ by: user.userId, at: new Date().toISOString() });
  const fieldsOf = (f) => {
    const out = {};
    if (f && typeof f === 'object') for (const k of Object.keys(f).slice(0, 12)) if (/^[a-z]{1,20}$/.test(k)) out[k] = str(f[k], 2000);
    return out;
  };
  /** A rework's changes: {<element or game:<id>>: {<field>: text}}, at most 12 by 12, every value a string. */
  const changesOf = (c) => {
    const out = {};
    if (!c || typeof c !== 'object' || Array.isArray(c)) return out;
    for (const k of Object.keys(c).slice(0, 12)) {
      const v = c[k];
      if (!/^[A-Za-z0-9:_-]{1,60}$/.test(k) || !v || typeof v !== 'object' || Array.isArray(v)) continue;
      out[k] = {};
      for (const f of Object.keys(v).slice(0, 12)) if (/^[A-Za-z]{1,20}$/.test(f)) out[k][f] = str(String(v[f] == null ? '' : v[f]), 300);
    }
    return out;
  };

  function validNote(d, user) {
    return { loop: str(d.loop, 300), name: str(d.name, 120), layer: str(d.layer, 20), kind: str(d.kind, 20), text: str(d.text, 2000), ...stamp(user) };
  }
  function validPin(d, user) {
    return { on: str(d.on, 300), view: str(d.view, 40), text: str(d.text, 2000), ...stamp(user) };
  }
  function validRequest(d, user, env) {
    checkStep(env, user, d.step, REQUEST_STEPS);
    const changes = changesOf(d.changes);
    return {
      step: d.step, target: str(d.target, 80), on: str(d.on, 300), area: str(d.area, 40), wb: str(d.wb, 40), name: str(d.name, 80),
      note: str(d.note, 2000), vessel: str(d.vessel, 40), from: str(d.from, 80), fields: fieldsOf(d.fields), changes, ...stamp(user),
    };
  }
  function validDecision(d, user, env) {
    checkStep(env, user, d.step, Object.fromEntries(DECISION_STEPS.map((s) => [s, s])));
    return { step: d.step, target: str(d.target, 80), name: str(d.name, 80), note: str(d.note, 2000), req: str(d.req, 64), ...stamp(user) };
  }
  /** moves/<me>: the page rewrites the whole list. validate keeps the shape; allow (which sees what was there before)
   *  keeps every earlier entry exactly as it was and checks each new one against the author's role. */
  function validMoves(d) {
    const list = [];
    for (const m of (d && Array.isArray(d.list) ? d.list : []).slice(-200)) {
      if (!m || !ID.test(String(m.id || ''))) continue;
      list.push({ id: m.id, step: str(m.step, 20), target: str(m.target, 80), name: str(m.name, 80), note: str(m.note, 2000), req: str(m.req, 64), at: str(m.at, 40) });
    }
    return { list };
  }
  function allowMoves(before, kept, user, env) {
    const had = new Map(((before && before.list) || []).map((m) => [m.id, m]));
    kept.list = kept.list.map((m) => {
      if (had.has(m.id)) return had.get(m.id); // an earlier step cannot be rewritten
      checkStep(env, user, m.step, Object.fromEntries(DECISION_STEPS.map((s) => [s, s])));
      return { ...m, at: new Date().toISOString() };
    });
  }
  function validVerdict(d, user) {
    if (!['accepted', 'declined'].includes(d.s)) refuse(400, 'invalid-argument', 'a verdict is accepted or declined');
    return { s: d.s, ...stamp(user) };
  }
  function validPasses(d) {
    const passed = {};
    for (const [k, v] of Object.entries((d && d.passed) || {}).slice(0, 500)) if (ID.test(k)) passed[k] = str(v, 40);
    return { passed, at: new Date().toISOString() };
  }

  const TASK_TEXT = { title: 300, status: 20, priority: 20, jog: 30, cat: 30, type: 60, note: 4000, froglet: 60, project: 80, call: 80 };
  function validTask(d, before, user, env) {
    const t = {};
    for (const [k, n] of Object.entries(TASK_TEXT)) if (k in d) t[k] = str(d[k], n);
    for (const k of ['who', 'x']) if (Array.isArray(d[k])) t[k] = d[k].filter((s) => typeof s === 'string').map((s) => s.slice(0, 80)).slice(0, 12);
    if (Array.isArray(d.due)) t.due = d.due.map((x) => str(x, 10)).slice(0, 2);
    if (Number.isInteger(d.n)) t.n = d.n;
    if (Array.isArray(d.log)) t.log = d.log.slice(-50);
    if (d.gone === true) t.gone = true;
    const b = before || {};
    const planning = ('jog' in t && t.jog !== (b.jog || '')) || (t.priority === '0 - Critical' && b.priority !== '0 - Critical');
    if (planning && !may(env, user, 'jog')) refuse(403, 'permission-denied', 'planning a jog needs Plan');
    if (t.gone && !may(env, user, 'task-delete')) refuse(403, 'permission-denied', 'removing a task needs Plan');
    return { ...t, by: b.by || (user && user.userId), at: b.at || new Date().toISOString(), editedBy: user && user.userId, edited: new Date().toISOString() };
  }
  function validCall(d, user) {
    const lines = (Array.isArray(d.lines) ? d.lines : []).slice(0, 800).map((l) => ({ t: str(l && l.t, 2000), m: str(l && l.m, 12), ...(l && typeof l.task === 'string' ? { task: l.task.slice(0, 40) } : {}) }));
    return { date: str(d.date, 10), title: str(d.title, 120), speakers: (Array.isArray(d.speakers) ? d.speakers : []).map((x) => str(x, 40)).slice(0, 12), lines, ...stamp(user) };
  }

  /** Kept as given within the size cap: the Tasks page's settings, and a live run's report (steward only). */
  const OPEN = ['taskmeta'];
  const SENSITIVE = ['tasks', 'taskcomments', 'calls', 'triage', 'taskmeta']; // read by members only (isMember)
  const plain = (d, max) => {
    const out = d && typeof d === 'object' && !Array.isArray(d) ? JSON.parse(JSON.stringify(d)) : {};
    if (JSON.stringify(out).length > max) refuse(413, 'too-large', `at most ${max} bytes here`);
    return out;
  };
  const own = (user, uid) => !!(user && user.userId && user.userId === uid && !user.guest);
  const ownOr = (user, env, step) => (old) => !old || old.by === (user && user.userId) || may(env, user, step);

  /**
   * The rule for one path under atlas/, or a refusal. `kind` is 'doc' or 'list', as in Tumult's store. Returns
   * { read, write, owner, max, validate(data, before) → data to keep, writeIf?, deleteIf? }.
   */
  function ruleFor(path, kind, user, env) {
    const p = String(path || '').split('/');
    if (p[0] !== 'atlas' || !p.slice(1).every((s) => ID.test(s))) refuse(400, 'invalid-argument', 'not an atlas path');
    const top = p[1];
    const read = mayRead(env, user) && (!SENSITIVE.includes(top) || isMember(env, user));
    if (kind === 'list') {
      if (p.length === 2 && top === 'prefs') refuse(404, 'not-found', 'no such collection');
      if (p.length === 2 && ['notes', 'pins', 'requests', 'decisions', 'moves', 'verdicts', 'applied', 'passes', 'viewvotes', 'tasks', 'taskcomments', 'calls', 'triage', 'runs', ...OPEN].includes(top)) return { read };
      refuse(404, 'not-found', 'no such collection');
    }
    if (p.length !== 3) return { read: false, write: false };
    const me = user && user.userId;
    const steward = !!(user && user.steward); // set by the Worker for the steward's own secret (ACCESS.md)
    switch (top) {
      case 'notes':
        return { read, write: may(env, user, 'note'), owner: me, max: 8 * 1024, writeIf: ownOr(user, env, 'verdict'), deleteIf: ownOr(user, env, 'verdict'), validate: (d) => validNote(d || {}, user) };
      case 'pins':
        return { read, write: may(env, user, 'pin'), owner: me, max: 8 * 1024, writeIf: ownOr(user, env, 'verdict'), deleteIf: ownOr(user, env, 'verdict'), validate: (d) => validPin(d || {}, user) };
      case 'requests':
        return { read, write: may(env, user, 'idea') || may(env, user, 'ask'), owner: me, max: 16 * 1024, writeIf: ownOr(user, env, 'decline'), deleteIf: ownOr(user, env, 'decline'), validate: (d) => validRequest(d || {}, user, env) };
      case 'decisions':
        return { read, write: may(env, user, 'plan') || steward, owner: me, max: 8 * 1024, writeIf: (old) => !old || steward, deleteIf: () => may(env, user, 'develop') || steward, validate: (d) => validDecision(d || {}, user, env) };
      case 'moves':
        return { read, write: own(user, p[2]) && may(env, user, 'plan'), owner: p[2], max: 64 * 1024, validate: validMoves, allow: (before, kept) => allowMoves(before, kept, user, env) };
      case 'verdicts':
        return { read, write: may(env, user, 'verdict'), owner: me, max: 1024, validate: (d) => validVerdict(d || {}, user) };
      case 'applied':
        return { read, write: steward, owner: null, max: 2048, validate: (d) => ({ ok: !(d && d.ok === false), msg: str(d && d.msg, 300), pr: str(d && d.pr, 200), at: new Date().toISOString() }) };
      case 'passes':
        return { read, write: own(user, p[2]) && may(env, user, 'pass'), owner: p[2], max: 32 * 1024, validate: validPasses };
      case 'viewvotes': // Dynamic's votes (web/FORMS.md section 4): your own only; guests learn in their browser
        return { read, write: own(user, p[2]) && may(env, user, 'teach'), owner: p[2], max: 48 * 1024, validate: validVotes };
      case 'prefs':
        return { read: own(user, p[2]), write: own(user, p[2]) && may(env, user, 'prefs'), owner: p[2], max: 32 * 1024, validate: (d) => ({ views: Array.isArray(d && d.views) ? d.views.slice(0, 50) : [] }) };
      case 'runs':
        return { read, write: steward, owner: null, max: 64 * 1024, validate: (d) => plain(d, 64 * 1024) };
      case 'tasks':
        return { read, write: may(env, user, 'task'), owner: null, max: 32 * 1024, deleteIf: () => may(env, user, 'task-delete'), validate: (d, before) => validTask(d || {}, before, user, env) };
      case 'taskcomments':
        return { read, write: may(env, user, 'task'), owner: me, max: 8 * 1024, writeIf: ownOr(user, env, 'jog'), deleteIf: ownOr(user, env, 'jog'), validate: (d) => ({ task: str(d && d.task, 60), text: str(d && d.text, 2000), ...stamp(user) }) };
      case 'calls':
        return { read, write: may(env, user, 'triage'), owner: null, max: 256 * 1024, validate: (d) => validCall(d || {}, user) };
      case 'triage':
        return { read, write: may(env, user, 'triage'), owner: null, max: 2048, validate: (d) => ({ line: str(d && d.line, 120), mark: str(d && d.mark, 12), task: str(d && d.task, 40), ...stamp(user) }) };
      default:
        if (OPEN.includes(top))
          return { read, write: may(env, user, 'note'), owner: me, max: 64 * 1024, writeIf: ownOr(user, env, 'verdict'), deleteIf: ownOr(user, env, 'verdict'), validate: (d) => ({ ...plain(d, 64 * 1024), by: (d && d.by) || me, at: (d && d.at) || new Date().toISOString(), editedBy: me }) };
        return { read: false, write: false };
    }
  }

  /** Dynamic's votes: { v: { <situation>: { <form>: [weight, day] } } }, at most 400 situations, known forms only. */
  const FORMS = ['circles', 'grid', 'branch', 'timeline', 'spiral', 'orbit', 'ladder', 'rows'];
  function validVotes(d) {
    const v = {}, src = (d && typeof d.v === 'object' && d.v) || {};
    for (const [sit, forms] of Object.entries(src).slice(0, 400)) {
      if (typeof sit !== 'string' || sit.length > 160 || !forms || typeof forms !== 'object') continue;
      const o = {};
      for (const [f, wd] of Object.entries(forms)) if (FORMS.includes(f) && Array.isArray(wd) && isFinite(wd[0]) && isFinite(wd[1])) o[f] = [Math.max(0, Math.min(1000, +wd[0])), Math.floor(+wd[1])];
      if (Object.keys(o).length) v[sit] = o;
    }
    return { v, at: new Date().toISOString() };
  }

  /** What /api/me adds for the atlas page: the role and the steps it allows, so the page shows the right buttons. */
  function me(env, user) {
    const role = roleOf(env, user);
    const open = Object.keys(steps).filter((s) => rank(role) >= rank(needs(s)));
    return { atlasRole: role, atlasSteps: user && user.visitor ? open.filter((s) => s === 'read' || s === 'copy-prompt') : open };
  }

  return { roleOf, may, mayRead, isMember, needs, ruleFor, me };
}
