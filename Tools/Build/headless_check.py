#!/usr/bin/env python3
"""headless_check - ONE command that proves a branch as far as it can be proven with no Unity editor.

    python3 Tools/Build/headless_check.py                 # the FAST tier: every commit (4 to 7 minutes, see the doc)
    python3 Tools/Build/headless_check.py --full          # the FULL tier: before a merge (every harness, the EditMode
                                                          # tests on Amoebius against the base, the engine's own tests)
    python3 Tools/Build/headless_check.py --list          # the layers and every discovered harness, running nothing
    python3 Tools/Build/headless_check.py --only harness  # one layer (repeatable): dotnet, gates, selftests, harness,
                                                          # editmode, engine, party, unity. A named layer runs; the
                                                          # harness layer still follows the tier (add --full for all)
    python3 Tools/Build/headless_check.py --harness shapeshifter   # only harnesses whose name contains this
    python3 Tools/Build/headless_check.py --json out.json # the table as data
    python3 Tools/Build/headless_check.py --record        # with --full: write the measured harness times and states to
                                                          # headless_check.harnesses.json (the fast tier's budget)
    python3 Tools/Build/headless_check.py --strict        # exit 2 when a layer could not run (CI: nothing may be skipped)
    python3 Tools/Build/headless_check.py --no-blame      # skip re-running failed gates on the merge base (see WHOSE)
    python3 Tools/Build/headless_check.py --self-test     # plant defects; prove this tool fails on each
    bash Tools/Build/headless_check.sh [same arguments]   # the same thing

WHY. On 2026-12-13 the repo had 70 `*_harness` folders, 177 /ship gates, a reference compile, an Amoebius EditMode
runner and a five-process party harness, and no command that ran them together: two harnesses were wired into
anything, 17 had rotted red unnoticed, and a session with no dotnet saw `SKIP refcompile`, which read like a pass.
This is the one entry point. Docs/Testing/HEADLESS.md is the measured inventory and what each layer proves.

THE TABLE. One row per layer:
  PASS            it ran and nothing failed
  FAIL            it ran and something failed                       -> exit 1
  COULD NOT RUN   it needs something this machine lacks (named)     -> exit 0, or 2 with --strict
  NOT RUN         outside this tier or its time budget (named)      -> never counted as a pass
The last line counts each. A layer that did not run is never reported as passed, and a layer that ran zero checks is
COULD NOT RUN, not PASS.

THE HARNESSES are discovered (`Tools/Build/*_harness/` with a run.sh, run.py or run_tests.sh), never listed by hand,
so a new one is in the next run. `headless_check.harnesses.json` records, per harness, the last measured time and
whether it is KNOWN RED (failing on bleeding-edge for a reason that is not this branch's, with the reason). A
known-red harness still RUNS in the full tier; it is reported apart and does not fail the run, and one that starts
passing is reported as a stale entry and fails the run (the known_divergences rule), so the list cannot outlive the
breakage it describes. The fast tier runs the recorded-green harnesses, quickest first, inside its time budget.

WHOSE FAILURE. When a static gate fails, the failing gates (only those) are run again in a scratch worktree of the
merge base, and the row says which the branch introduced and which were already failing there. The verdict does not
change (a red gate is red, and exit 1): the point is that a person reading it knows whether to fix the branch or
call /trunk-doctor. On 2026-12-13 five gates were red on bleeding-edge itself.

Exit 0 = nothing that ran failed. 1 = a real failure. 2 = --strict and a layer could not run, or bad usage.
A READER: it writes nothing into the repo except with --record.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
HARNESS_BOOK = os.path.join(ROOT, 'Tools', 'Build', 'headless_check.harnesses.json')
ENTRIES = ('run.sh', 'run.py', 'run_tests.sh')
FAST_HARNESS_BUDGET_S = 75        # wall seconds the fast tier spends on harnesses (4 at a time)
HARNESS_TIMEOUT_S = 900
PASS, FAIL, CANNOT, NOTRUN = 'PASS', 'FAIL', 'COULD NOT RUN', 'NOT RUN'


def tail(text, n=3, width=230):
    lines = [l.strip() for l in (text or '').splitlines() if l.strip()]
    return ' | '.join(lines[-n:])[:width]


def run(cmd, timeout, env=None, cwd=ROOT):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           errors='replace', timeout=timeout, stdin=subprocess.DEVNULL)
        return p.returncode, p.stdout, time.time() - t0
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode(errors='replace') if isinstance(e.stdout, bytes) else (e.stdout or '')
        return 124, out + f'\nTIMED OUT after {timeout} s', time.time() - t0
    except FileNotFoundError as e:
        return 127, str(e), time.time() - t0


def row(layer, status, checks='', seconds=0.0, detail=''):
    return {'layer': layer, 'status': status, 'checks': checks, 'seconds': round(seconds, 1), 'detail': detail}


def tool_env():
    home = os.path.expanduser('~')
    env = dict(os.environ)
    env.setdefault('DOTNET_ROOT', os.path.join(home, '.dotnet'))
    env.setdefault('DOTNET10_ROOT', os.path.join(home, '.dotnet10'))
    env['PATH'] = env['DOTNET_ROOT'] + os.pathsep + env.get('PATH', '')
    env.update(DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_NOLOGO='1')
    return env


# ---------------------------------------------------------------- layers

def layer_dotnet(ctx):
    need10 = ctx['full'] or any(x in ctx['only'] for x in ('editmode', 'engine', 'party'))
    args = ['bash', 'Tools/Build/ensure_dotnet.sh'] + (['--sdk'] if need10 else [])
    rc, out, s = run(args, 600, ctx['env'])
    ctx['csc'] = 'compiler root ok' in out
    ctx['sdk8'] = '.NET 8 SDK ok' in out
    ctx['sdk10'] = '.NET 10 SDK ok' in out
    if not ctx['csc']:
        return [row('dotnet', CANNOT, '', s, 'no .NET compiler root: ' + tail(out, 2))]
    have = ['csc'] + (['SDK 8'] if ctx['sdk8'] else []) + (['SDK 10'] if ctx['sdk10'] else [])
    missing = ([] if ctx['sdk8'] else ['SDK 8']) + ([] if ctx['sdk10'] or not need10 else ['SDK 10'])
    return [row('dotnet', PASS, ' + '.join(have), s, ('missing: ' + ', '.join(missing)) if missing else '')]


def parse_gates(out):
    ok = len(re.findall(r'^ok\s', out, re.M))
    fails = re.findall(r'^FAIL\s+(.*)$', out, re.M)
    skips = re.findall(r'^SKIP\s+(.*)$', out, re.M)
    return ok, fails, skips


def gate_commands():
    """label -> command, from ship_gates.py --list (its one list)."""
    rc, out, _ = run([sys.executable, 'Tools/Build/ship_gates.py', '--list'], 120)
    return dict(l.split('\t', 1) for l in out.splitlines() if '\t' in l)


def blame_base(ctx, labels):
    """Which of these failing gates ALSO fail on the merge base? Runs each in a scratch worktree of the base and
    removes it. -> (also failing on the base, introduced by the branch), or None when the base cannot be checked.
    It changes no verdict: a failing gate is a failing gate. It says whose it is."""
    cmds = gate_commands()
    rc, sha, _ = run(['git', 'merge-base', 'HEAD', ctx['base']], 60)
    sha = sha.strip()
    if rc != 0 or not sha or not all(l in cmds for l in labels):
        return None
    wt = os.path.join(tempfile.gettempdir(), f'headless_check_base_{os.getpid()}')
    run(['git', 'worktree', 'remove', '--force', wt], 120)
    rc, out, _ = run(['git', 'worktree', 'add', '--detach', wt, sha], 900)
    if rc != 0:
        return None
    try:
        on_base, ours = [], []
        for label in labels:
            rc, _, _ = run([sys.executable] + cmds[label].split(), 900, ctx['env'], cwd=wt)
            (on_base if rc != 0 else ours).append(label)
        return on_base, ours
    finally:
        run(['git', 'worktree', 'remove', '--force', wt], 300)
        run(['git', 'worktree', 'prune'], 60)


def layer_gates(ctx):
    """The /ship gates (static checks + the generators' --check) and the reference compile, as two rows."""
    # The fast tier asks ship_gates for the gates whose inputs the branch changed (its own --changed); the full tier
    # runs all of them. ship_gates says how many it ran, and the row repeats it: a gate left out is not a pass.
    args = [sys.executable, 'Tools/Build/ship_gates.py'] + ([] if ctx.get('csc') else ['--no-refcompile']) \
        + ([] if ctx['full'] else ['--changed'])
    rc, out, s = run(args, 3600, ctx['env'])
    note = re.search(r'--changed ran (\d+) of (\d+) gates', out)
    partial = f' ({note.group(1)} of {note.group(2)} gates: those whose inputs the branch changed; --full runs all)' \
        if note and note.group(1) != note.group(2) else ''
    ok, fails, skips = parse_gates(out)
    ref = [l for l in out.splitlines() if 'refcompile' in l or 'generated_assets' in l]
    ref_fail = [l for l in fails if l.startswith('refcompile') or l.startswith('generated_assets')]
    static_fail = [l for l in fails if l not in ref_fail]
    ref_ok = sum(1 for l in ref if l.startswith('ok'))
    rows = []
    n_static = ok - ref_ok
    if n_static + len(static_fail) == 0:
        rows.append(row('static gates', CANNOT, '', s, 'ship_gates.py printed no gate result: ' + tail(out, 2)))
    else:
        detail = '; '.join(f[:160] for f in static_fail[:6])
        if static_fail and ctx.get('blame'):
            labels = [f.split(' :: ')[0].strip() for f in static_fail]
            who = blame_base(ctx, labels)
            if who:
                ctx['introduced'] = ctx.get('introduced', 0) + len(who[1])
                ctx['on_base'] = ctx.get('on_base', 0) + len(who[0])
                detail = (f'INTRODUCED BY THIS BRANCH ({len(who[1])}): {", ".join(who[1]) or "none"}. '
                          f'Already failing on the merge base ({len(who[0])}): {", ".join(who[0]) or "none"}. ') + detail
        rows.append(row('static gates', FAIL if static_fail else PASS,
                        f'{n_static} ok, {len(static_fail)} failed{partial}', s, detail))
    if not ctx.get('csc'):
        rows.append(row('reference compile', CANNOT, '', 0, 'no .NET compiler root (bash Tools/Build/ensure_dotnet.sh)'))
    elif ref_fail:
        rows.append(row('reference compile', FAIL, f'{ref_ok} ok, {len(ref_fail)} failed', 0, '; '.join(f[:300] for f in ref_fail[:3])))
    elif ref_ok == 0:
        why = next((k for k in skips if 'refcompile' in k), 'ship_gates.py did not report the compile')
        rows.append(row('reference compile', CANNOT, '', 0, why[:200]))
    else:
        rows.append(row('reference compile', PASS, f'{ref_ok} ok (player, editor, generated assets)', 0,
                        'timed with the static gates: they run together'))
    return rows


SELF_TESTS = [
    ('net_scenarios', [sys.executable, 'Tools/Build/net_scenarios.py', '--self-test']),
    ('net_logs', [sys.executable, 'Tools/Build/net_logs.py', '--self-test']),
    ('mp_auto', [sys.executable, 'Tools/Build/mp_auto.py', '--self-test']),
    ('ensure_dotnet', ['bash', 'Tools/Build/ensure_dotnet.sh', '--self-test']),
    ('editmode_headless', [sys.executable, 'Tools/Build/editmode_headless/run.py', '--self-test']),
    ('headless_check', [sys.executable, 'Tools/Build/headless_check.py', '--self-test']),
]


def layer_selftests(ctx):
    """The self-tests of the headless tools the gates do not already run (each plants a defect in itself)."""
    t0 = time.time()
    bad = []
    for name, cmd in SELF_TESTS:
        if name == 'headless_check' and ctx.get('in_self_test'):
            continue
        rc, out, _ = run(cmd, 300, ctx['env'])
        if rc != 0:
            bad.append(f'{name}: {tail(out, 1)}')
    n = len(SELF_TESTS)
    return [row('tool self-tests', FAIL if bad else PASS, f'{n - len(bad)} ok, {len(bad)} failed', time.time() - t0, '; '.join(bad))]


def discover_harnesses(base=None):
    """Every Tools/Build/*_harness folder -> [(name, entry or None)]. Discovery, never a list."""
    base = base or os.path.join(ROOT, 'Tools', 'Build')
    out = []
    for d in sorted(glob.glob(os.path.join(base, '*_harness'))):
        if os.path.isdir(d):
            entry = next((e for e in ENTRIES if os.path.isfile(os.path.join(d, e))), None)
            out.append((os.path.basename(d), entry))
    return out


def load_book(path=None):
    path = path or HARNESS_BOOK
    if os.path.isfile(path):
        return json.load(open(path, encoding='utf-8')).get('harnesses', {})
    return {}


def run_harness(base, name, entry, env):
    d = os.path.join(base, name)
    cmd = [sys.executable, os.path.join(d, entry)] if entry.endswith('.py') else ['bash', os.path.join(d, entry)]
    rc, out, s = run(cmd, HARNESS_TIMEOUT_S, env)
    return name, rc, out, s


def layer_harness(ctx, base=None, book=None):
    base = base or os.path.join(ROOT, 'Tools', 'Build')
    book = load_book() if book is None else book
    found = discover_harnesses(base)
    if ctx.get('harness_filter'):
        found = [(n, e) for n, e in found if any(f in n for f in ctx['harness_filter'])]
    t0 = time.time()
    no_entry = [n for n, e in found if e is None]
    runnable = [(n, e) for n, e in found if e]
    not_run = []
    if not ctx.get('csc'):
        return [row('harnesses', CANNOT, f'{len(runnable)} discovered', 0, 'no .NET compiler root (bash Tools/Build/ensure_dotnet.sh)')]
    if not ctx['full'] and not ctx.get('harness_filter'):
        # the fast tier: recorded-green harnesses, quickest first, while they fit the budget (4 run at once)
        green = sorted(((book[n].get('seconds', 9e9), n, e) for n, e in runnable
                        if n in book and not book[n].get('known_red')), key=lambda x: x[0])
        chosen, spent = [], 0.0
        for secs, n, e in green:
            if spent + secs / ctx['jobs'] > FAST_HARNESS_BUDGET_S:
                break
            chosen.append((n, e))
            spent += secs / ctx['jobs']
        names = {n for n, _ in chosen}
        not_run = [n for n, _ in runnable if n not in names]
        runnable = chosen
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=ctx['jobs']) as pool:
        for name, rc, out, s in pool.map(lambda ne: run_harness(base, ne[0], ne[1], ctx['env']), runnable):
            results[name] = (rc, out, s)
    passed, failed, known, stale = [], [], [], []
    for name, (rc, out, s) in sorted(results.items()):
        red = book.get(name, {}).get('known_red')
        if rc == 0:
            (stale if red else passed).append(name)
        else:
            (known if red else failed).append((name, tail(out, 1, 150)))
    ctx['harness_results'] = {n: {'rc': rc, 'seconds': round(s, 1), 'tail': tail(out, 1, 200)} for n, (rc, out, s) in results.items()}
    rows = []
    bad = [f'{n}: {t}' for n, t in failed] + [f'{n}: KNOWN RED but passing now, remove known_red from headless_check.harnesses.json' for n in stale]
    if not results:
        rows.append(row('harnesses', CANNOT, f'{len(found)} discovered', 0,
                        'none has a recorded time (run --full --record once)' if not ctx['full'] else 'none discovered'))
    else:
        rows.append(row('harnesses', FAIL if bad else PASS, f'{len(passed)} ok, {len(failed) + len(stale)} failed', time.time() - t0, '; '.join(bad[:8])))
    if known:
        rows.append(row('harnesses, known red', NOTRUN if not ctx['full'] else CANNOT, f'{len(known)} still failing', 0,
                        'red on bleeding-edge, reasons in headless_check.harnesses.json: ' + ', '.join(n for n, _ in known)))
    if no_entry:
        rows.append(row('harnesses, no entry point', CANNOT, f'{len(no_entry)}', 0, 'no run.sh / run.py / run_tests.sh: ' + ', '.join(no_entry)))
    if not_run:
        red = [n for n in not_run if book.get(n, {}).get('known_red')]
        rows.append(row('harnesses, full tier only', NOTRUN, f'{len(not_run)}', 0,
                        f'outside the fast tier ({FAST_HARNESS_BUDGET_S} s budget; {len(red)} known red): run --full'))
    return rows


def layer_editmode(ctx):
    if not ctx['full'] and 'editmode' not in ctx['only']:
        return [row('EditMode tests on Amoebius', NOTRUN, '', 0, 'full tier (about 10 minutes with the base): run --full')]
    if not ctx.get('sdk10'):
        return [row('EditMode tests on Amoebius', CANNOT, '', 0, 'no .NET 10 SDK (bash Tools/Build/ensure_dotnet.sh --sdk)')]
    out_json = os.path.join(tempfile.gettempdir(), 'headless_check_editmode.json')
    rc, out, s = run([sys.executable, 'Tools/Build/editmode_headless/run.py', '--base', ctx['base'], '--json', out_json], 3 * 3600, ctx['env'])
    summary = next((l for l in out.splitlines() if l.startswith('editmode_headless:') and 'tests ran' in l), '')
    counts = next((l.strip() for l in out.splitlines() if l.strip().startswith('regressed ')), '')
    m = re.search(r'(\d+) tests ran, (\d+) passed, (\d+) failed', summary)
    checks = f'{m.group(1)} ran, {m.group(2)} passed' if m else ''
    ctx['editmode_json'] = out_json if os.path.isfile(out_json) else None
    if rc == 0:
        return [row('EditMode tests on Amoebius', PASS, checks, s, counts)]
    if rc == 1:
        return [row('EditMode tests on Amoebius', FAIL, checks, s, counts)]
    if rc == 3:
        return [row('EditMode tests on Amoebius', CANNOT, checks, s, 'INCOMPLETE, nothing failed but coverage was lost: ' + counts)]
    return [row('EditMode tests on Amoebius', CANNOT, checks, s, tail(out, 3))]


def layer_engine(ctx):
    """Amoebius's own unit tests: the engine the EditMode layer stands on. Only when the branch touches Port/."""
    if not ctx['full'] and 'engine' not in ctx['only']:
        return [row('Amoebius engine tests', NOTRUN, '', 0, 'full tier: run --full')]
    if not ctx.get('sdk10'):
        return [row('Amoebius engine tests', CANNOT, '', 0, 'no .NET 10 SDK (bash Tools/Build/ensure_dotnet.sh --sdk)')]
    rc, diff, _ = run(['git', 'diff', '--name-only', f'{ctx["base"]}...HEAD', '--', 'Port'], 60)
    rc2, dirty, _ = run(['git', 'status', '--porcelain', '--', 'Port'], 60)
    if rc == 0 and not diff.strip() and not dirty.strip() and not ctx.get('force_engine'):
        return [row('Amoebius engine tests', NOTRUN, '', 0, 'the branch does not touch Port/ (--only engine runs them anyway)')]
    env = dict(ctx['env'], DOTNET_ROOT=ctx['env']['DOTNET10_ROOT'], PATH=ctx['env']['DOTNET10_ROOT'] + os.pathsep + ctx['env']['PATH'])
    rc, out, s = run(['dotnet', 'test', 'Port/tests/CosmicShore.Tests', '-nologo', '-v', 'q'], 3600, env)
    m = re.search(r'Failed:\s*(\d+), Passed:\s*(\d+)', out)
    checks = f'{m.group(2)} passed, {m.group(1)} failed' if m else ''
    if not m:
        return [row('Amoebius engine tests', FAIL if rc else CANNOT, '', s, tail(out, 3))]
    return [row('Amoebius engine tests', PASS if rc == 0 else FAIL, checks, s, '' if rc == 0 else tail(out, 2))]


def layer_party(ctx):
    """The five-process party scenarios. NOT a local test: since PR #1089 each of its five players signs in to the
    real UGS project (environment `amoebius`) and uses the real Lobby and Relay (measured 2026-12-13: the logs say
    `signed in to UGS (anonymous)` and `hosting through <a public relay address>`), whatever its README says. So it
    never runs from here unless a person has said so for this run: HEADLESS_ALLOW_LIVE_UGS=1 and `--only party`."""
    name = 'party scenarios (5 processes)'
    if os.environ.get('HEADLESS_ALLOW_LIVE_UGS') != '1':
        return [row(name, CANNOT, '', 0, 'it signs five anonymous players in to the LIVE UGS project (environment '
                    'amoebius): needs the multiplayer owner\'s go-ahead, then HEADLESS_ALLOW_LIVE_UGS=1 --only party')]
    if 'party' not in ctx['only']:
        return [row(name, NOTRUN, '', 0, 'opt-in, 10 minutes, live UGS: --only party')]
    if not ctx.get('sdk10'):
        return [row(name, CANNOT, '', 0, 'no .NET 10 SDK')]
    rc, out, s = run(['bash', 'Tools/Build/prisma_party_scenarios/run.sh'], 3600, ctx['env'])
    m = re.search(r'(\d+)/(\d+) passed', out)
    return [row(name, PASS if rc == 0 else FAIL, f'{m.group(1)} of {m.group(2)} scenarios' if m else '', s, tail(out, 3))]


def find_unity():
    if os.environ.get('UNITY') and os.path.isfile(os.environ['UNITY']):
        return os.environ['UNITY']
    try:
        ver = open(os.path.join(ROOT, 'ProjectSettings', 'ProjectVersion.txt')).read().split('m_EditorVersion:')[1].split()[0]
    except (OSError, IndexError):
        ver = ''
    cand = f'/opt/unity/{ver}/Editor/Unity'
    return cand if os.path.isfile(cand) else shutil.which('Unity')


def layer_unity(ctx):
    """The real editor in batchmode. Always a row, so a run without it says so."""
    unity = find_unity()
    if not unity:
        return [row('Unity editor (compile + EditMode)', CANNOT, '', 0,
                    'no Unity editor on this machine: on one that has it, bash Tools/Build/verify_unity.sh --project <worktree>')]
    if 'unity' not in ctx['only']:
        return [row('Unity editor (compile + EditMode)', NOTRUN, '', 0, f'found {unity}; opt-in (slow, takes the project lock): --only unity')]
    rc, out, s = run(['bash', 'Tools/Build/verify_unity.sh', '--project', ROOT, '--allow-dirty'], 4 * 3600, ctx['env'])
    status = PASS if rc == 0 else CANNOT if rc in (3, 4) else FAIL
    return [row('Unity editor (compile + EditMode)', status, '', s, tail(out, 3))]


LAYERS = [('dotnet', layer_dotnet), ('gates', layer_gates), ('selftests', layer_selftests), ('harness', layer_harness),
          ('editmode', layer_editmode), ('engine', layer_engine), ('party', layer_party), ('unity', layer_unity)]


# ---------------------------------------------------------------- the table and the verdict

def verdict(rows, strict=False):
    n = {s: sum(1 for r in rows if r['status'] == s) for s in (PASS, FAIL, CANNOT, NOTRUN)}
    if n[FAIL]:
        code = 1
    elif n[PASS] == 0:
        code = 2                      # nothing passed: a run of skips is not a pass
    elif strict and n[CANNOT]:
        code = 2
    else:
        code = 0
    word = {0: 'OK', 1: 'FAILED', 2: 'NOT PROVEN'}[code]
    line = (f'HEADLESS CHECK: {word} - {n[PASS]} passed, {n[FAIL]} failed, {n[CANNOT]} could not run, '
            f'{n[NOTRUN]} not run in this tier')
    return code, line


def print_table(rows):
    w = max(len(r['layer']) for r in rows)
    print(f"{'layer':{w}}  {'result':13}  {'time':>7}  checks")
    for r in rows:
        t = f"{r['seconds']:.0f} s" if r['seconds'] else ''
        print(f"{r['layer']:{w}}  {r['status']:13}  {t:>7}  {r['checks']}")
        if r['detail']:
            print(f"{'':{w}}  {'':13}  {'':>7}  -> {r['detail'][:600]}")


def record(ctx):
    """Write the measured harness times back. known_red and its reason are a person's entries: kept, never invented."""
    book = load_book()
    for name, res in (ctx.get('harness_results') or {}).items():
        e = book.setdefault(name, {})
        e['seconds'] = res['seconds']
        if res['rc'] != 0 and not e.get('known_red'):
            e['last_failure'] = res['tail']
        else:
            e.pop('last_failure', None)
    for name in list(book):
        if not os.path.isdir(os.path.join(ROOT, 'Tools', 'Build', name)):
            del book[name]
    json.dump({'_': 'Written by `headless_check.py --full --record`. seconds: the last measured run. known_red: '
                    'failing on bleeding-edge for a reason that is not the branch under test; add it by hand WITH '
                    'reason and since, and remove it when the harness is repaired (a known-red harness that passes '
                    'fails the run).', 'harnesses': dict(sorted(book.items()))},
              open(HARNESS_BOOK, 'w', encoding='utf-8'), indent=1)
    print(f'recorded {len(book)} harnesses in {os.path.relpath(HARNESS_BOOK, ROOT)}')


# ---------------------------------------------------------------- self-test

def self_test():
    ok = True

    def expect(label, cond):
        nonlocal ok
        if not cond:
            ok = False
            print(f'  FAIL {label}')

    # 1. the verdict: a failure fails; skips alone are never a pass; could-not-run is exit 0 only without --strict
    P, F, C, N = (row('a', s) for s in (PASS, FAIL, CANNOT, NOTRUN))
    expect('a failed layer exits 1', verdict([P, F, C])[0] == 1)
    expect('all-pass exits 0', verdict([P, P])[0] == 0)
    expect('pass + could-not-run exits 0 and says so', verdict([P, C])[0] == 0 and '1 could not run' in verdict([P, C])[1])
    expect('--strict turns could-not-run into exit 2', verdict([P, C], strict=True)[0] == 2)
    expect('nothing but skips is NOT a pass', verdict([C, N])[0] == 2 and verdict([N])[0] == 2)
    expect('a skipped layer is never counted as passed', '0 passed' in verdict([C, N])[1])

    # 2. the gate parser: a SKIP line is not an ok, a FAIL is found
    okn, fails, skips = parse_gates('ok    a\nFAIL  b :: boom\nSKIP  refcompile + generated_assets: no .NET SDK\nGATES: FAILED\n')
    expect('parse_gates counts ok/FAIL/SKIP apart', (okn, len(fails), len(skips)) == (1, 1, 1))

    # 3. discovery and the harness layer on a planted tree: one green, one red, one with no entry, one known red
    #    that still fails, one known red that passes (stale)
    with tempfile.TemporaryDirectory() as t:
        def mk(name, body):
            os.makedirs(os.path.join(t, name))
            if body is not None:
                open(os.path.join(t, name, 'run.sh'), 'w').write('#!/usr/bin/env bash\n' + body + '\n')
        mk('green_harness', 'echo ok; exit 0')
        mk('red_harness', 'echo "planted defect"; exit 1')
        mk('empty_harness', None)
        mk('oldred_harness', 'echo "still broken"; exit 1')
        mk('healed_harness', 'exit 0')
        os.makedirs(os.path.join(t, 'not_a_harness_dir'))
        found = dict(discover_harnesses(t))
        expect('discovery finds every *_harness folder and nothing else', sorted(found) == ['empty_harness', 'green_harness', 'healed_harness', 'oldred_harness', 'red_harness'])
        expect('a folder with no entry point is discovered as such', found['empty_harness'] is None)
        book = {'oldred_harness': {'known_red': True, 'reason': 'x'}, 'healed_harness': {'known_red': True, 'reason': 'x'},
                'green_harness': {'seconds': 1}, 'red_harness': {'seconds': 1}}
        ctx = {'full': True, 'csc': True, 'jobs': 2, 'env': dict(os.environ), 'harness_filter': []}
        rows = layer_harness(ctx, base=t, book=book)
        main_row = rows[0]
        expect('a failing harness fails the layer', main_row['status'] == FAIL and 'red_harness' in main_row['detail'])
        expect('a known-red harness that passes is a failure (stale entry)', 'healed_harness' in main_row['detail'])
        expect('a known-red harness that still fails is reported apart, not as a pass',
               any('known red' in r['layer'] and 'oldred_harness' in r['detail'] and r['status'] != PASS for r in rows))
        expect('a harness with no entry point is COULD NOT RUN', any(r['status'] == CANNOT and 'empty_harness' in r['detail'] for r in rows))
        expect('the green one is counted', main_row['checks'].startswith('1 ok'))
        # all green: the layer passes, and the verdict with it
        shutil.rmtree(os.path.join(t, 'red_harness'))
        shutil.rmtree(os.path.join(t, 'healed_harness'))
        rows = layer_harness(dict(ctx), base=t, book=book)
        expect('with the defects removed the layer passes', rows[0]['status'] == PASS)
        # no dotnet: the layer could not run, never a pass
        rows = layer_harness(dict(ctx, csc=False), base=t, book=book)
        expect('no compiler: COULD NOT RUN', rows[0]['status'] == CANNOT)
        # the fast tier runs only recorded-green harnesses and names the rest NOT RUN
        rows = layer_harness(dict(ctx, full=False), base=t, book={'oldred_harness': {'known_red': True}})
        expect('fast tier with nothing recorded green: could not run, and the rest named NOT RUN',
               rows[0]['status'] == CANNOT and any(r['status'] == NOTRUN for r in rows))
    print('headless_check self-test: ' + ('ok' if ok else 'FAILED'))
    return 0 if ok else 1


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--full', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--only', action='append', default=[], choices=[n for n, _ in LAYERS])
    ap.add_argument('--harness', action='append', default=[])
    ap.add_argument('--base', default='origin/bleeding-edge')
    ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 2))
    ap.add_argument('--json')
    ap.add_argument('--record', action='store_true')
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--no-blame', action='store_true',
                    help='do not re-run failing gates on the merge base to say whose they are')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.list:
        book = load_book()
        print('layers: ' + ', '.join(n for n, _ in LAYERS))
        for name, entry in discover_harnesses():
            e = book.get(name, {})
            state = 'no entry point' if not entry else 'KNOWN RED: ' + e.get('reason', '?') if e.get('known_red') else \
                f"{e['seconds']:.0f} s" if 'seconds' in e else 'never measured'
            print(f'  {name:36} {entry or "-":13} {state}')
        return 0
    if a.record and not a.full:
        print('headless_check: --record needs --full (it records what the full tier measured)', file=sys.stderr)
        return 2
    full = a.full
    only = a.only or (['harness'] if a.harness else [])
    ctx = {'full': full, 'env': tool_env(), 'jobs': max(1, a.jobs), 'base': a.base, 'only': only,
           'harness_filter': a.harness, 'force_engine': 'engine' in only, 'blame': not a.no_blame}
    rows = []
    t0 = time.time()
    for name, fn in LAYERS:
        if only and name not in only and name != 'dotnet':
            continue
        print(f'[headless_check] {name} ...', file=sys.stderr, flush=True)
        try:
            rows += fn(ctx)
        except Exception as e:  # a layer that crashes is a failure of that layer, and the rest still run
            rows.append(row(name, FAIL, '', 0, f'the layer itself crashed: {type(e).__name__}: {e}'))
    print()
    print_table(rows)
    code, line = verdict(rows, a.strict)
    print(f'\n{line}  ({"full" if a.full else "partial" if only else "fast"} tier, {time.time() - t0:.0f} s)')
    if 'introduced' in ctx:
        print(f"Failing gates introduced by this branch: {ctx['introduced']}; already failing on the merge base with "
              f"{a.base}: {ctx['on_base']} (still failures: the trunk is red there).")
    if a.json:
        json.dump({'rows': rows, 'exit': code, 'harnesses': ctx.get('harness_results'), 'editmode': ctx.get('editmode_json')},
                  open(a.json, 'w'), indent=1)
    if a.record:
        record(ctx)
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
