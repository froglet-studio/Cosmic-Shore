/* ============================================================================
   FROGLET ATLAS SERVER — LIVE RUNS STARTED BY THE SERVER ITSELF.
   On claude.ai a press could only fire one of the presser's own scheduled tasks (Docs/LoopAtlas/LIVE_RUNS.md). Here
   the server starts the work:

     POST /api/run  { prompt, item?, title? }  → { ok, run, url }

   1. The presser's role must allow `develop` (Initiate, the core four; model/access.yaml). That check is the
      server's, so the session needs no "may it be built?" step against a message.
   2. runs/<id> is written at once (stage `pressed`, the prompt, who, when): every open atlas sees it in Builds.
   3. The GitHub workflow .github/workflows/atlas-live-run.yml is dispatched with the run id. It reads runs/<id>
      with the steward's secret, runs Claude Code on a branch of bleeding-edge, and reports each step back into
      runs/<id> (started, model, built, pr, ci, ready, stopped), which the pages already draw.
   Without GITHUB_TOKEN the run is kept as `queued` for the steward, and the answer says so.
   ========================================================================== */
const newRunId = () => 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
const str = (v, n) => (typeof v === 'string' ? v.slice(0, n) : '');

export async function startRun({ docs, rules, user, env, body, changed }) {
  if (!user) return { status: 401, body: { error: 'unauthenticated' } };
  if (!rules.may(env, user, 'develop'))
    return { status: 403, body: { error: 'permission-denied', message: `starting work needs ${rules.needs('develop')}; your role is ${rules.roleOf(env, user)}` } };
  const prompt = str(body && body.prompt, 60000);
  if (!prompt.trim()) return { status: 400, body: { error: 'invalid-argument', message: 'a run needs a prompt' } };
  const id = newRunId();
  const now = new Date().toISOString();
  const run = {
    id, title: str(body.title, 120) || prompt.split('\n').find((l) => l.trim()).replace(/^[#\s]+/, '').slice(0, 90),
    item: str(body.item, 80), by: user.userId, byName: user.name || '', at: now, stage: 'pressed', steps: { pressed: now },
    msg: 'Starting the build.', prompt,
  };
  await docs.put('atlas/runs/' + id, null, run);
  await changed('runs/' + id);
  const repo = env.GITHUB_REPO || 'froglet-studio/Cosmic-Shore';
  if (!env.GITHUB_TOKEN) {
    run.stage = 'queued';
    run.msg = 'Queued: this server cannot start builds yet (GITHUB_TOKEN is not set), so the steward will pick it up.';
    await docs.put('atlas/runs/' + id, null, run);
    await changed('runs/' + id);
    return { status: 202, body: { ok: true, run: id, queued: true, message: run.msg } };
  }
  const res = await fetch(`https://api.github.com/repos/${repo}/actions/workflows/${env.RUN_WORKFLOW || 'atlas-live-run.yml'}/dispatches`, {
    method: 'POST',
    headers: {
      Authorization: 'Bearer ' + env.GITHUB_TOKEN,
      Accept: 'application/vnd.github+json',
      'User-Agent': 'froglet-atlas',
      'X-GitHub-Api-Version': '2022-11-28',
    },
    body: JSON.stringify({ ref: env.RUN_REF || 'bleeding-edge', inputs: { run: id } }),
  });
  if (!res.ok) {
    run.stage = 'stopped';
    run.msg = `GitHub refused to start the build (${res.status}).`;
    await docs.put('atlas/runs/' + id, null, run);
    await changed('runs/' + id);
    return { status: 502, body: { error: 'unavailable', message: run.msg, run: id } };
  }
  const url = `https://github.com/${repo}/actions/workflows/${env.RUN_WORKFLOW || 'atlas-live-run.yml'}`;
  run.session = url;
  run.msg = 'Build started on GitHub; Claude Code is starting.';
  await docs.put('atlas/runs/' + id, null, run);
  await changed('runs/' + id);
  return { status: 200, body: { ok: true, run: id, url } };
}
