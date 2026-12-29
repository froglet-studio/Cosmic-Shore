#!/usr/bin/env python3
"""editmode_headless - run EVERY shipped EditMode test with no Unity editor, and judge a branch against its base.

    python3 Tools/Build/editmode_headless/run.py                    # every test file, judged against origin/bleeding-edge
    python3 Tools/Build/editmode_headless/run.py --base <ref>       # ...against another base
    python3 Tools/Build/editmode_headless/run.py --no-base          # run and count only; a failing test fails the run
    python3 Tools/Build/editmode_headless/run.py --only Fauna       # only test files whose path contains this (repeatable)
    python3 Tools/Build/editmode_headless/run.py --json out.json    # the full per-test result, for another tool
    python3 Tools/Build/editmode_headless/run.py --classify         # the three-way table of every test file, no verdict
    python3 Tools/Build/editmode_headless/run.py --self-test        # the judge's logic on planted results (no dotnet)

WHAT IT IS. `unity_refcompile` proves the tests COMPILE; its reference assemblies have no method bodies, so it can
run nothing. Amoebius (Port/) re-implements the Unity runtime in .NET and compiles the real Assets/_Scripts against
it. `Tools/Build/prisma_edit_mode_tests/run.sh` (2026-10-08) used that to run a hand-picked list of 48 test files;
one compile error anywhere stopped all of it (it stopped building on 2026-11-01). This runner is the general form:

  1. it takes EVERY .cs under an `Assets/**/Tests/**` folder (704 files on 2026-12-13), not a list;
  2. a test file that does not compile on Amoebius is DROPPED and named, with its first error, and the rest still
     run (the drop loop repeats until the project builds), so one unported API costs one file, not the suite;
  3. it judges the branch against its BASE, built and run the same way with the SAME engine, so a test that fails
     only because Amoebius is not Unity fails on both sides and is not blamed on the branch.

It reads the WORKING TREE (Assets/ and Port/, committed or not) and writes only under its work folder
($EDITMODE_HEADLESS_WORK, default $TMPDIR/editmode_headless). Nothing in the repo is touched.

THE VERDICT (exit code 1 if any of the first three is non-empty):
  REGRESSED     passes on the base, fails on the branch.            The branch broke it.
  NEW FAILING   not on the base (a test the branch adds), fails.    Real bug or engine divergence: read it. To accept
                                                                    a divergence, list the test in known_divergences.txt
                                                                    with the reason (a listed test that passes is an error).
  STALE         listed in known_divergences.txt and now passes.     Remove the entry.
  LOST          ran on the base, cannot run on the branch (its file no longer compiles on Amoebius).
  NOT RUN       in the test assembly with no result (its fixture hung twice, so the rest of it was not asked).
                Neither is a failure of the branch's code, and neither is a pass: exit code 3 when nothing above fired.
  UNSTABLE      hung (no result for EDITMODE_HEADLESS_TEST_TIMEOUT_S, default 300) or killed its process, on either
                side. The run goes on without it; it is not compared, and it makes the run incomplete (exit 3).
                With --no-base a hang is simply a failing test.
  failing on both / fixed / passing: counted, never hidden.
Exit 0 = every test that could run headless is no worse than on the base. Exit 2 = could not run at all (no SDK,
the engine itself does not build). It never reports a dropped file or an unrun test as passed.

WHAT A PASS DOES NOT PROVE. Amoebius has no Edit Mode (AddComponent runs Awake, Destroy destroys) and is not
Unity's engine: NGO's internals, physics, rendering and the asset importer are its own. A test that passes here ran
the game's real C# on a different runtime. The real editor (Tools/Build/verify_unity.sh) is still the last word.

Needs the .NET 10 SDK: `bash Tools/Build/ensure_dotnet.sh --sdk` (10 s in a cloud session).
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PRISMA = os.path.join(REPO, 'Tools', 'Build', 'prisma_edit_mode_tests')
SCRIPT_ROOTS = ['_Scripts', 'FTUE', 'Resolvers', 'ArcadeDPadNav.cs']  # SyncUnitySources.targets LiveScriptRoots
MAX_DROP_ROUNDS = 12


def say(msg):
    print(msg, flush=True)


def sh(cmd, cwd=None, env=None, timeout=None):
    p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors='replace', timeout=timeout)
    return p.returncode, p.stdout


# ---------------------------------------------------------------- the judge (pure: --self-test exercises it)

def judge(head, base, known):
    """head / base: {'tests': {name: 'pass'|'fail'}, 'dropped': {file: why}, 'ran': bool}; base may be None.
    known: {name: reason}. Returns the verdict dict; nothing here touches the disk."""
    v = collections.OrderedDict((k, []) for k in
                                ('regressed', 'new_failing', 'stale', 'lost', 'failing_both', 'fixed', 'known'))
    ht = head['tests']
    bt = base['tests'] if base else {}
    # A test that hung or killed its process on EITHER side is not compared: on 2026-12-13 one simulation suite
    # (HeadlongDebrisTests) finished in seconds in two runs and outlasted the 300 s limit in two others, on the same
    # code. Calling that a regression (or a fix) would be noise; it is listed as UNSTABLE and the run is incomplete.
    flaky = set(head.get('killed') or ()) | set((base or {}).get('killed') or ())
    v['unstable'] = sorted(flaky)
    for name, res in sorted(ht.items()):
        if name in flaky and base is not None:
            continue
        if name in known:
            (v['stale'] if res == 'pass' else v['known']).append(name)
            continue
        if res == 'pass':
            if bt.get(name) == 'fail':
                v['fixed'].append(name)
            continue
        if base is None or name not in bt:
            v['new_failing'].append(name)
        elif bt[name] == 'pass':
            v['regressed'].append(name)
        else:
            v['failing_both'].append(name)
    for name in sorted(bt):
        if name not in ht and name not in flaky:
            v['lost'].append(name)
    v['notrun'] = list(head.get('notrun') or [])
    v['passed'] = sum(1 for r in ht.values() if r == 'pass')
    v['ran'] = len(ht)
    if not head.get('ran') or not ht:
        v['exit'] = 2          # nothing ran: never a pass
    elif v['regressed'] or v['new_failing'] or v['stale']:
        v['exit'] = 1
    elif v['lost'] or head.get('notrun') or (v['unstable'] and base is not None):
        v['exit'] = 3
    else:
        v['exit'] = 0
    return v


def self_test():
    ok = True

    def expect(label, got, want):
        nonlocal ok
        if got != want:
            ok = False
            say(f'  FAIL {label}: got {got}, want {want}')

    base = {'ran': True, 'tests': {'A.a': 'pass', 'A.b': 'fail', 'A.c': 'pass', 'A.gone': 'pass'}, 'dropped': {}}
    clean = {'ran': True, 'tests': {'A.a': 'pass', 'A.b': 'fail', 'A.c': 'pass', 'A.gone': 'pass'}, 'dropped': {}}
    expect('an unchanged branch passes', judge(clean, base, {})['exit'], 0)
    # planted defect 1: the branch breaks a test that passes on the base
    broke = {'ran': True, 'tests': dict(clean['tests'], **{'A.a': 'fail'}), 'dropped': {}}
    v = judge(broke, base, {})
    expect('a regression fails the run', (v['exit'], v['regressed']), (1, ['A.a']))
    # planted defect 2: the branch adds a test that fails
    added = {'ran': True, 'tests': dict(clean['tests'], **{'B.new': 'fail'}), 'dropped': {}}
    v = judge(added, base, {})
    expect('a new failing test fails the run', (v['exit'], v['new_failing']), (1, ['B.new']))
    expect('...unless it is a listed divergence', judge(added, base, {'B.new': 'why'})['exit'], 0)
    # planted defect 3: a listed divergence that passes is a stale entry
    v = judge(clean, base, {'A.a': 'why'})
    expect('a stale divergence entry fails the run', (v['exit'], v['stale']), (1, ['A.a']))
    # planted defect 4: a test that ran on the base and did not run on the branch is not a pass
    lost = {'ran': True, 'tests': {k: r for k, r in clean['tests'].items() if k != 'A.gone'}, 'dropped': {'X.cs': 'e'}}
    v = judge(lost, base, {})
    expect('lost coverage is exit 3, not 0', (v['exit'], v['lost']), (3, ['A.gone']))
    # planted defect 5: nothing ran
    # planted defect 7: a test that hung on one side only is neither a regression nor a pass
    v = judge(dict(broke, killed=['A.a']), base, {})
    expect('a hang on the branch is UNSTABLE and exit 3, not a regression', (v['exit'], v['regressed'], v['unstable']), (3, [], ['A.a']))
    v = judge(clean, dict(base, killed=['A.gone'], tests={k: r for k, r in base['tests'].items()}), {})
    expect('a hang on the base is UNSTABLE and exit 3, not a pass', (v['exit'], v['unstable']), (3, ['A.gone']))
    v = judge(dict(clean, notrun=['A.never']), base, {})
    expect('a listed test with no result is exit 3, not 0', (v['exit'], v['notrun']), (3, ['A.never']))
    expect('an empty run is exit 2, not 0', judge({'ran': True, 'tests': {}, 'dropped': {}}, base, {})['exit'], 2)
    expect('a run that never started is exit 2', judge({'ran': False, 'tests': {'A.a': 'pass'}, 'dropped': {}}, base, {})['exit'], 2)
    # a test failing on both sides is counted, never a pass and never blamed
    v = judge(clean, base, {})
    expect('failing on both is listed', v['failing_both'], ['A.b'])
    # with no base, every failure is the branch's
    expect('--no-base: a failing test fails', judge(clean, None, {})['exit'], 1)
    # the error parser maps a compiler line back to the test file it came from
    errs = parse_errors('/w/proj/src/mp/0001__FooTests.cs(12,3): error CS0103: The name \'X\' does not exist [/w/p.csproj]\n'
                        '/w/Port/src/CosmicShore.Engine/A.cs(1,1): error CS1002: ; expected [/w/e.csproj]\n',
                        {'0001__FooTests.cs': 'Assets/_Scripts/Tests/Editor/FooTests.cs'})
    expect('a test-file error names the test file', errs[0], {'Assets/_Scripts/Tests/Editor/FooTests.cs': "CS0103: The name 'X' does not exist"})
    expect('an engine error is not a test-file error', len(errs[1]), 1)
    # planted defect 6: a shard that died mid-test. The test it was in is found, and the shard did not "end".
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, '0.tsv')
        open(f, 'w').write('S\tNs.A.a\tA.a\nR\tA.a\tpass\t\t\tNs.A.a\nS\tNs.A.skipped\tA.skipped\n'
                           'K\tNs.A.skipped\tA.skipped\nS\tNs.B.12.9in tablet\tB.12.9in tablet\n')
        results, done, running, ended, skipped = read_shard(f)
        expect('a dead shard names the test it died in, by the key a finished test would have',
               (running, ended), (('Ns.B.12.9in tablet', 'B.12.9in tablet'), False))
        expect('...and keeps what finished', (results.get('A.a', ('',))[0], done, skipped), ('pass', ['Ns.A.a', 'Ns.A.skipped'], {'A.skipped'}))
        open(f, 'a').write('R\tB.hangs(1,"x.y")\tfail\tboom\tat X\tNs.B.hangs(1,"x.y")\nE\t2\n')
        results, done, running, ended, skipped = read_shard(f)
        expect('a shard that reached its end says so', (running, ended, results['B.hangs(1,"x.y")'][0]), (None, True, 'fail'))
    say('editmode_headless self-test: ' + ('ok' if ok else 'FAILED'))
    return 0 if ok else 1


# ---------------------------------------------------------------- building and running one side

def parse_errors(log, staged):
    """-> ({test file: first error}, [errors outside the staged test files])."""
    per_file, other, seen = {}, [], set()
    for m in re.finditer(r'^\s*(\S[^\n(]*?)\((\d+),(\d+)\): error (CS\d+): ([^\n\[]*)', log, re.M):
        path, _, _, code, msg = m.groups()
        name = os.path.basename(path)
        if name in staged:
            per_file.setdefault(staged[name], f'{code}: {msg.strip()}')
        else:
            line = f'{os.path.basename(path)}({m.group(2)}): {code}: {msg.strip()}'
            if line not in seen:
                seen.add(line)
                other.append(line)
    return per_file, other


def find_tests(assets, only):
    out = []
    for root in SCRIPT_ROOTS:
        top = os.path.join(assets, root)
        if not os.path.isdir(top):
            continue
        for d, _, files in os.walk(top):
            parts = os.path.relpath(d, assets).replace(os.sep, '/').split('/')
            if 'Tests' not in parts:
                continue
            for f in files:
                if f.endswith('.cs'):
                    rel = 'Assets/' + '/'.join(parts) + '/' + f
                    if not only or any(o in rel for o in only):
                        out.append(rel)
    return sorted(out)


def dotnet_env():
    root = os.environ.get('DOTNET10_ROOT') or os.path.join(os.path.expanduser('~'), '.dotnet10')
    env = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_NOLOGO='1')
    if os.path.isfile(os.path.join(root, 'dotnet')):
        env['DOTNET_ROOT'] = root
        env['PATH'] = root + os.pathsep + env.get('PATH', '')
    rc, out = sh(['dotnet', '--list-sdks'], env=env) if shutil.which('dotnet', path=env['PATH']) else (1, '')
    return env if rc == 0 and re.search(r'^10\.', out, re.M) else None


SKIP_DIRS = {'bin', 'obj', 'dist', 'artifacts', '.vs'}


def sync_tree(src, dst):
    """Make dst a copy of src, touching only what differs, and leaving dst's bin/ and obj/ alone: the second run
    of a side is an incremental build (the engine is ~60 s of every cold build)."""
    keep = set()
    for d, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        rel = os.path.relpath(d, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in files:
            s, t = os.path.join(d, f), os.path.join(dst, rel, f)
            keep.add(os.path.normpath(t))
            try:
                same = os.path.isfile(t) and open(s, 'rb').read() == open(t, 'rb').read()
            except OSError:
                same = False
            if not same:
                shutil.copyfile(s, t)      # content compare, not mtime: gapfill rewrites files in dst
    for d, dirs, files in os.walk(dst):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            t = os.path.normpath(os.path.join(d, f))
            if t not in keep:
                os.remove(t)


def stage_side(work, side, assets_src, port_src):
    """work/<side>/{Port (a copy), Assets (the tree to compile and read), proj}. Returns the paths."""
    top = os.path.join(work, side)
    port = os.path.join(top, 'Port')
    os.makedirs(top, exist_ok=True)
    sync_tree(port_src, port)
    rc, out = sh([sys.executable, os.path.join(PRISMA, 'gapfill.py'), top])
    if rc != 0:
        raise RuntimeError('gapfill.py failed:\n' + out[-800:])
    # Tests read repo files by path (Docs/, Tools/, ProjectSettings/ ...): every top-level entry is linked in beside
    # Port (ours) and Assets (below). On the base side these are the BRANCH's files, like the non-script assets.
    for entry in os.listdir(REPO):
        if entry in ('Assets', 'Port', '.git') or os.path.lexists(os.path.join(top, entry)):
            continue
        os.symlink(os.path.join(REPO, entry), os.path.join(top, entry))
    link = os.path.join(top, 'Assets')
    if os.path.islink(link):
        os.unlink(link)
    elif os.path.isdir(link):
        shutil.rmtree(link)
    os.symlink(assets_src, link)
    return top, port


def base_assets(work, base_sha):
    """The base's Assets as a folder: its scripts from git, every other entry a link to the working tree's (the
    .asset / .prefab files tests read are the branch's; see the README for what that can hide)."""
    dst = os.path.join(work, 'base_assets')
    stamp = os.path.join(dst, '.sha2')
    if os.path.isfile(stamp) and open(stamp).read().strip() == base_sha:
        return dst
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    roots = ['Assets/' + r for r in SCRIPT_ROOTS]
    have = [r for r in roots if sh(['git', '-C', REPO, 'cat-file', '-e', f'{base_sha}:{r}'])[0] == 0]
    ar = subprocess.Popen(['git', '-C', REPO, 'archive', base_sha, '--'] + have, stdout=subprocess.PIPE)
    # everything under the script roots, not only *.cs: the .cs.meta files carry the script GUIDs every .asset and
    # .prefab resolves its components through (without them the base loaded no ScriptableObject and 311 tests
    # "failed on the base" that pass in the editor: measured 2026-12-13, the first base run)
    tx = subprocess.run(['tar', '-x', '-C', dst, '--strip-components=1'], stdin=ar.stdout)
    ar.wait()
    if ar.returncode != 0 or tx.returncode != 0:
        raise RuntimeError(f'could not read the base scripts at {base_sha}')
    real = os.path.join(REPO, 'Assets')
    for entry in os.listdir(real):
        if entry not in SCRIPT_ROOTS and not os.path.lexists(os.path.join(dst, entry)):
            os.symlink(os.path.join(real, entry), os.path.join(dst, entry))
    open(stamp, 'w').write(base_sha)
    return dst


def run_side(work, side, assets_src, port_src, only, env, known_names=()):
    """Build and run one side. -> {'ran', 'tests', 'dropped', 'files', 'engine_errors', 'seconds', 'aborted'}."""
    t0 = time.time()
    res = {'ran': False, 'tests': {}, 'dropped': {}, 'files': 0, 'engine_errors': [], 'aborted': '', 'messages': {}}
    top, port = stage_side(work, side, assets_src, port_src)
    proj = os.path.join(top, 'proj')
    shutil.rmtree(os.path.join(proj, 'src'), ignore_errors=True)
    shutil.rmtree(os.path.join(proj, 'shim'), ignore_errors=True)
    os.makedirs(os.path.join(proj, 'src', 'mp'))
    shutil.copytree(os.path.join(PRISMA, 'shim'), os.path.join(proj, 'shim'))
    files = find_tests(assets_src, only)
    res['files'] = len(files)
    staged = {}
    for i, rel in enumerate(files):
        name = f'{i:04d}__{os.path.basename(rel)}'
        staged[name] = rel
        shutil.copyfile(os.path.join(assets_src, rel[len('Assets/'):]), os.path.join(proj, 'src', 'mp', name))
    live_rel = os.path.relpath(os.path.join(proj, 'obj', 'live-tests'), os.path.join(port, 'src', 'CosmicShore.Live'))
    tmpl = open(os.path.join(PRISMA, 'PortTests.csproj.in'), encoding='utf-8').read()
    tmpl = tmpl.replace('@WT@', top).replace('@PROJ@', proj).replace('@LIVE_REL@', live_rel)
    # Our own driver instead of `dotnet test` (Runner.cs says why): an exe, NUnit alone, no test adapter.
    tmpl = re.sub(r'\s*<PackageReference Include="(Microsoft\.NET\.Test\.Sdk|NUnit3TestAdapter)"[^>]*/>', '', tmpl)
    tmpl = tmpl.replace('<IsPackable>false</IsPackable>',
                        '<IsPackable>false</IsPackable>\n    <OutputType>Exe</OutputType>\n'
                        '    <StartupObject>EditModeHeadlessRunner</StartupObject>\n'
                        '    <GenerateProgramFile>false</GenerateProgramFile>')
    assert '<OutputType>Exe</OutputType>' in tmpl and 'NUnit3TestAdapter' not in tmpl, 'PortTests.csproj.in changed shape'
    shutil.copyfile(os.path.join(HERE, 'Runner.cs'), os.path.join(proj, 'shim', 'EditModeHeadlessRunner.cs'))
    open(os.path.join(proj, 'PortTests.csproj'), 'w', encoding='utf-8').write(tmpl)

    for rnd in range(1, MAX_DROP_ROUNDS + 1):
        # Debug (so DEBUG and the Live project's DEVELOPMENT_BUILD stay defined, as in the editor) but optimised:
        # the course and ruins suites are simulations, and unoptimised they outlast the per-test limit.
        rc, log = sh(['dotnet', 'build', proj, '-c', 'Debug', '-p:Optimize=true', '-v', 'q', '-nologo'], env=env, timeout=3600)
        open(os.path.join(top, f'build.{rnd}.log'), 'w', encoding='utf-8').write(log)
        if rc == 0:
            break
        per_file, other = parse_errors(log, staged)
        if other and not per_file:
            res['engine_errors'] = other[:40]
            res['seconds'] = time.time() - t0
            return res                       # the game or the engine does not build on Amoebius: nothing can run
        if not per_file:
            res['engine_errors'] = ['dotnet build failed with no parsable error; see ' + os.path.join(top, f'build.{rnd}.log')]
            res['seconds'] = time.time() - t0
            return res
        for rel, why in per_file.items():
            res['dropped'][rel] = why
            name = next(n for n, r in staged.items() if r == rel)
            os.remove(os.path.join(proj, 'src', 'mp', name))
            del staged[name]
        say(f'  [{side}] build round {rnd}: dropped {len(per_file)} file(s) that do not compile on Amoebius, '
            f'{len(staged)} left')
    else:
        res['engine_errors'] = [f'still not building after {MAX_DROP_ROUNDS} drop rounds']
        res['seconds'] = time.time() - t0
        return res

    dll = os.path.join(proj, 'bin', 'Debug', 'net10.0', 'Assembly-CSharp-Editor.dll')
    if not os.path.isfile(dll):
        res['aborted'] = 'the build wrote no ' + dll
        res['seconds'] = time.time() - t0
        return res
    run_shards(top, dll, env, res)
    res['ran'] = bool(res['tests'])
    res['seconds'] = time.time() - t0
    return res


def read_shard(path):
    """-> (results {key: (outcome, msg, where)}, finished full names, the (full name, key) it died in or None,
    reached the end, keys skipped by [Ignore])."""
    results, done, running, ended, skipped = {}, [], None, False, set()
    if os.path.isfile(path):
        for line in open(path, encoding='utf-8', errors='replace'):
            cols = line.rstrip('\n').split('\t')
            if cols[0] == 'S' and len(cols) > 2:
                running = (cols[1], cols[2])           # (full name, key)
            elif cols[0] == 'K' and len(cols) > 2:
                done.append(cols[1]); skipped.add(cols[2]); running = None
            elif cols[0] == 'R' and len(cols) > 5:
                key, outcome = cols[1], cols[2]
                # one key can run twice (two fixtures of one class name): any failure is a failure
                if outcome == 'fail' or key not in results:
                    results[key] = (outcome, cols[3], cols[4])
                done.append(cols[5]); running = None
            elif cols[0] == 'E':
                ended = True
    return results, done, running, ended, skipped


def run_shards(top, dll, env, res):
    """Start SHARDS copies of the test assembly; a copy that goes quiet for TEST_TIMEOUT_S or dies is restarted
    without the test it was in, and that test is a failure (a hang or a crash), never a silent gap."""
    # More shards than cores, a core's worth at a time: the simulation suites are far heavier than the rest, and
    # with one shard per core the unlucky shard ran three times as long as the others (measured 2026-12-13).
    workers = max(1, int(os.environ.get('EDITMODE_HEADLESS_WORKERS') or min(4, os.cpu_count() or 2)))
    shards = max(1, int(os.environ.get('EDITMODE_HEADLESS_SHARDS') or workers * 4))
    limit = int(os.environ.get('EDITMODE_HEADLESS_TEST_TIMEOUT_S') or 300)
    out_dir = os.path.join(top, 'shards')
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(out_dir)
    procs = {}
    # Every test the assembly holds, so a test that never produced a result is COUNTED (not run), never invisible.
    listing = os.path.join(out_dir, 'all.txt')
    sh(['dotnet', dll, 'list', listing], env=dict(env, PORTTESTS_PROJECT_ROOT=top), timeout=600)
    universe = {}          # key -> (full name, class)
    if os.path.isfile(listing):
        for line in open(listing, encoding='utf-8', errors='replace'):
            cols = line.rstrip('\n').split('\t')
            if len(cols) > 2:
                universe[cols[2]] = (cols[0], cols[1])
    hung_in = collections.Counter()   # class -> tests that hung or died in it

    def start(i):
        home = os.path.join(out_dir, f'home{i}')
        cwd = os.path.join(top, 'cwd', str(i))     # under the staged project, so a walk up from here finds it
        os.makedirs(cwd, exist_ok=True)
        os.makedirs(os.path.join(home, 'tmp'), exist_ok=True)
        # its own HOME and temp folder: two shards must not share PlayerPrefs or save files
        penv = dict(env, PORTTESTS_PROJECT_ROOT=top, HOME=home, XDG_CONFIG_HOME=os.path.join(home, '.config'),
                    XDG_DATA_HOME=os.path.join(home, '.local', 'share'), TMPDIR=os.path.join(home, 'tmp'),
                    DOTNET_gcServer='0')
        log = open(os.path.join(out_dir, f'console{i}.log'), 'ab')
        p = subprocess.Popen(['dotnet', dll, str(i), str(shards), os.path.join(out_dir, f'{i}.tsv'),
                              os.path.join(out_dir, f'skip{i}.txt')], env=penv, stdout=log, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, cwd=cwd)
        procs[i] = {'p': p, 'size': -1, 'since': time.time(), 'restarts': procs.get(i, {}).get('restarts', 0)}

    waiting = list(range(shards))
    for i in waiting:
        open(os.path.join(out_dir, f'skip{i}.txt'), 'w').close()
    killed = {}
    while procs or waiting:
        while waiting and len(procs) < workers:
            start(waiting.pop(0))
        time.sleep(1)
        for i in list(procs):
            st = procs[i]
            tsv = os.path.join(out_dir, f'{i}.tsv')
            size = os.path.getsize(tsv) if os.path.isfile(tsv) else 0
            if size != st['size']:
                st['size'], st['since'] = size, time.time()
            rc = st['p'].poll()
            hung = rc is None and time.time() - st['since'] > limit
            if rc is None and not hung:
                continue
            if hung:
                st['p'].kill()
                st['p'].wait()
            results, done, running, ended, _ = read_shard(tsv)
            if ended and not hung:
                del procs[i]
                continue
            # it died or hung: blame the test it was in, skip it and everything finished, and go again
            why = (f'no result for {limit} s (a hang, or slower than the limit)' if hung
                   else f'the test process died (exit code {rc}) in this test')
            given_up = []
            if running:
                killed[running[1]] = why
                cls = universe.get(running[1], ('', ''))[1]
                hung_in[cls] += 1
                if cls and hung_in[cls] >= 2:
                    # a fixture that hangs twice is not asked a third time: the rest of it is NOT RUN, and counted
                    given_up = [full for full, c in universe.values() if c == cls]
            elif not hung and st['restarts'] >= 3:
                res['aborted'] = f'shard {i} keeps dying outside any test (exit code {rc}); see {out_dir}/console{i}.log'
                del procs[i]
                continue
            skip_path = os.path.join(out_dir, f'skip{i}.txt')
            prev = [l.rstrip('\n') for l in open(skip_path, encoding='utf-8')] if os.path.isfile(skip_path) else []
            with open(skip_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(sorted(set(prev + done + given_up + ([running[0]] if running else [])) - {''})) + '\n')
            if st['restarts'] >= 40:
                res['aborted'] = f'shard {i} was restarted 40 times; giving up on the rest of it'
                del procs[i]
                continue
            st['restarts'] += 1
            start(i)
    skipped = set()
    for i in range(shards):
        results, _, _, _, skip_i = read_shard(os.path.join(out_dir, f'{i}.tsv'))
        skipped |= skip_i
        for key, (outcome, msg, where) in results.items():
            if outcome == 'fail' or key not in res['tests']:
                res['tests'][key] = outcome
            if outcome == 'fail':
                res['messages'][key] = (msg[:220], where[:200])
    for key, why in killed.items():
        res['tests'][key] = 'fail'
        res['messages'][key] = (why, '')
    res['killed'] = sorted(killed)
    # in the assembly, not [Ignore]d, and no result: NOT RUN (its fixture hung twice, or a shard gave up)
    res['notrun'] = sorted(k for k in universe if k not in res['tests'] and k not in skipped)
    res['listed'] = len(universe)


def load_known(path):
    known = {}
    if os.path.isfile(path):
        for line in open(path, encoding='utf-8'):
            line = line.strip()
            if line and not line.startswith('#'):
                key, _, why = line.partition(' ')
                known[key] = why.strip()
    return known


def fingerprint(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(str(p).encode())
        h.update(b'\0')
    return h.hexdigest()[:16]


def tree_hash(path_in_repo, ref=None):
    """A hash of a folder's content: the git tree at ref, or the working tree (tracked + untracked + modified)."""
    if ref:
        return sh(['git', '-C', REPO, 'rev-parse', f'{ref}:{path_in_repo}'])[1].strip()
    head = sh(['git', '-C', REPO, 'rev-parse', f'HEAD:{path_in_repo}'])[1].strip()
    dirty = sh(['git', '-C', REPO, 'status', '--porcelain', '--', path_in_repo])[1]
    diff = sh(['git', '-C', REPO, 'diff', 'HEAD', '--', path_in_repo])[1] if dirty.strip() else ''
    return fingerprint(head, dirty, diff)


def print_group(title, names, messages, limit=40):
    if not names:
        return
    say(f'\n== {title} ({len(names)})')
    by_suite = collections.defaultdict(list)
    for n in names:
        by_suite[n.split('.')[0]].append(n)
    shown = 0
    for suite, items in sorted(by_suite.items(), key=lambda kv: -len(kv[1])):
        for n in items[:3]:
            if shown >= limit:
                break
            m = messages.get(n)
            say(f'   {n}' + (f'\n      {m[0]}\n      at {m[1]}' if m else ''))
            shown += 1
        if len(items) > 3:
            say(f'   ... {len(items)} in {suite}')
    if shown >= limit:
        say(f'   ... (--json has all {len(names)})')


def classify(head):
    """The three-way table: per test FILE, does it run headless? (By what happened, not by reading its usings.)"""
    say('\nclass                                files')
    say(f"runs on Amoebius                     {head['files'] - len(head['dropped'])}")
    why = collections.Counter()
    for rel, err in head['dropped'].items():
        m = re.search(r"'(UnityEditor|CosmicShore\.Editor)|namespace name '(\w+)'|name '(\w+)'", err)
        why[re.sub(r'\d+', '#', err)[:90]] += 1
    say(f"does not compile on Amoebius         {len(head['dropped'])}")
    for err, n in why.most_common(15):
        say(f'   {n:4}  {err}')


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', default='origin/bleeding-edge')
    ap.add_argument('--no-base', action='store_true')
    ap.add_argument('--only', action='append', default=[])
    ap.add_argument('--json')
    ap.add_argument('--classify', action='store_true')
    ap.add_argument('--known', default=os.path.join(HERE, 'known_divergences.txt'))
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()

    env = dotnet_env()
    if env is None:
        say('editmode_headless: COULD NOT RUN - no .NET 10 SDK (bash Tools/Build/ensure_dotnet.sh --sdk)')
        return 2
    work = os.environ.get('EDITMODE_HEADLESS_WORK') or os.path.join(tempfile.gettempdir(), 'editmode_headless')
    os.makedirs(work, exist_ok=True)
    port_src = os.path.join(REPO, 'Port')
    known = load_known(a.known)

    say(f'editmode_headless: the branch (working tree), work folder {work}')
    head = run_side(work, 'head', os.path.join(REPO, 'Assets'), port_src, a.only, env)
    if not head['ran']:
        say('editmode_headless: COULD NOT RUN - ' + (head['aborted'] or 'the game does not build on Amoebius:'))
        for e in head['engine_errors']:
            say('   ' + e)
        return 2

    base = None
    if not a.no_base:
        rc, sha = sh(['git', '-C', REPO, 'merge-base', 'HEAD', a.base])
        sha = sha.strip()
        if rc != 0 or not sha:
            say(f'editmode_headless: COULD NOT RUN - no merge base with {a.base} (git fetch origin bleeding-edge?)')
            return 2
        key = fingerprint(sha, tree_hash('Port'), tree_hash('Tools/Build/editmode_headless'),
                          tree_hash('Tools/Build/prisma_edit_mode_tests'), ' '.join(a.only))
        cache = os.path.join(work, f'base_{key}.json')
        if os.path.isfile(cache):
            base = json.load(open(cache))
            say(f'editmode_headless: the base {sha[:10]} (cached result)')
        else:
            say(f'editmode_headless: the base {sha[:10]} (merge base with {a.base}), same engine')
            base = run_side(work, 'base', base_assets(work, sha), port_src, a.only, env)
            if base['ran']:
                json.dump(base, open(cache, 'w'))
        if not base['ran']:
            say('editmode_headless: the BASE could not run on this engine, so the branch is judged alone:')
            for e in (base['engine_errors'] or [base['aborted']])[:8]:
                say('   ' + e)
            base = None

    v = judge(head, base, known)
    if a.classify:
        classify(head)
    msgs = head['messages']
    print_group('REGRESSED: passes on the base, fails on the branch', v['regressed'], msgs)
    print_group('NEW FAILING: a test the branch adds (or no base to compare), failing', v['new_failing'], msgs)
    print_group('STALE known_divergences.txt entries: now passing, remove them', v['stale'], msgs)
    print_group('LOST: ran on the base, did not run on the branch', v['lost'], {})
    print_group('NOT RUN: in the test assembly, but its fixture hung twice or its shard gave up', v['notrun'], {}, limit=12)
    print_group('UNSTABLE: hung or killed its process on the branch or on the base, so not compared', v['unstable'], msgs, limit=12)
    if head['dropped']:
        newly = sorted(set(head['dropped']) - set(base['dropped'] if base else ()))
        say(f"\n== test files that do not compile on Amoebius: {len(head['dropped'])}"
            + (f' ({len(newly)} only on the branch)' if base else ''))
        for rel in newly[:30] if base else sorted(head['dropped'])[:30]:
            say(f"   {rel}: {head['dropped'][rel][:150]}")
    if head['aborted']:
        say('\n== ' + head['aborted'])
    say('')
    say(f"editmode_headless: {head['files']} test files, {head['files'] - len(head['dropped'])} compiled, "
        f"{v['ran']} tests ran, {v['passed']} passed, {v['ran'] - v['passed']} failed "
        f"({head['seconds']:.0f} s" + (f", base {base.get('seconds', 0):.0f} s" if base else '') + ')')
    say(f"   regressed {len(v['regressed'])} | new failing {len(v['new_failing'])} | stale {len(v['stale'])} | "
        f"lost {len(v['lost'])} | not run {len(v['notrun'])} | unstable {len(v['unstable'])} | failing on base too {len(v['failing_both'])} | fixed {len(v['fixed'])} | "
        f"known divergences {len(v['known'])}")
    if a.json:
        json.dump({'verdict': v, 'head': head, 'base': base}, open(a.json, 'w'), indent=1)
    say('editmode_headless: ' + {0: 'OK - no test is worse than on the base',
                                 1: 'FAILED',
                                 2: 'COULD NOT RUN',
                                 3: 'INCOMPLETE - nothing failed, but some tests did not run (lost or not run above)'}[v['exit']])
    return v['exit']


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
