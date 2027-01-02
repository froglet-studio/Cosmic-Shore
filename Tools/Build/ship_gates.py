#!/usr/bin/env python3
"""
The /ship gates: the ONE list of checks a branch passes before its pull request (/ship SKILL.md 1.5).

    python3 Tools/Build/ship_gates.py                    # every gate, one line each, then a verdict
    python3 Tools/Build/ship_gates.py --no-refcompile    # skip the headless C# compile (the Unity editor
                                                         # compiles for itself: Source Control passes this)
    python3 Tools/Build/ship_gates.py --list             # print the gates without running them
    python3 Tools/Build/ship_gates.py --jobs 1           # one gate at a time (default: one per CPU, at most 8)
    python3 Tools/Build/ship_gates.py --changed          # only the gates whose inputs this branch changed (a fast
                                                         # first pass while working; /ship still runs them all)
    python3 Tools/Build/ship_gates.py --full             # run the slow cell check even on a branch that changes none of
                                                         # the files it reads (SKIP_WHEN_UNCHANGED)
    bash .claude/skills/ship/gates.sh                    # the same thing; gates.sh only calls this file

Each gate prints `ok    <label>`, `FAIL  <label> :: <the last lines of its output>` or `SKIP  <label>: <why>`;
the last line is `GATES: ALL OK` or `GATES: FAILED`, and the exit code is 0 / 1.

WHY PYTHON: the list used to live in gates.sh, which a Windows machine without bash cannot run. The Unity
Source Control window (FrogletTools > Build > Source Control) runs these gates before a push, on every
collaborator's machine, so the list moved here and gates.sh became a one-line wrapper. There is one list:
add a gate HERE, never to a copy.

A READER: it runs the checks and writes nothing into the repo (the reference compile caches under the temp
directory, as before).
"""
import concurrent.futures
import glob
import importlib.util
import os
import subprocess
import sys
import threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GATE_TIMEOUT_S = 600
# The cell kit re-measures every shipped cell: 8,872 on 2026-12-30, when a four-core machine needed over two hours and the
# 30 minutes allowed here could only end in a timeout. The kit was made faster the same day (room.py, arenas.py).
# check_generated_assets.py: 4m41s by itself on a branch that parks cells (2026-12-30), beside eight other gates.
SLOW_GATES_S = {'Tools/Build/cell_kit/cell.py': 5400, 'Tools/Build/check_generated_assets.py': 1800}
# A slow gate beside the file that names what it reads (its is_input(path)). When the tree differs from the trunk commit the
# branch grew from in none of those files, the gate would re-measure what the trunk holds already, so it is skipped and
# says so; --full runs it all the same. The gate keeps its own list honest: cell.py fails on a read the list does not name
# (Yash, 2026-12-30: half an hour a run, on branches that touched no cell).
SKIP_WHEN_UNCHANGED = {'Tools/Build/cell_kit/cell.py': 'Tools/Build/cell_kit/inputs.py'}
TRUNK = 'origin/bleeding-edge'

# (label, script, arguments). Run with this interpreter from the repo root.
STATIC = [
    ('validate_project', 'Tools/CI/validate_project.py', []),
    ('conditional_compilation', 'Tools/Build/check_conditional_compilation.py', ['--root', 'Assets']),
    ('console_logging', 'Tools/Build/check_console_logging.py', []),
    ('voyage_grounds', 'Tools/Build/check_voyage_grounds.py', []),
    ('doc_summaries', 'Tools/Build/check_doc_summaries.py', []),
    ('doc_summaries_self_test', 'Tools/Build/check_doc_summaries.py', ['--self-test']),
    ('fairplay_paid_content', 'Tools/Build/check_fairplay_paid_content.py', []),
    ('fairplay_paid_self_test', 'Tools/Build/check_fairplay_paid_content.py', ['--self-test']),
    ('fairplay_device_reads', 'Tools/Build/check_fairplay_device_reads.py', []),
    ('fairplay_device_self_test', 'Tools/Build/check_fairplay_device_reads.py', ['--self-test']),
    ('economy_catalog', 'Tools/Build/author_economy_catalog.py', ['--check']),
    ('economy_catalog_self_test', 'Tools/Build/author_economy_catalog.py', ['--self-test']),
    ('colour_set_catalog', 'Tools/Build/author_colour_set_catalog.py', ['--check']),
    ('ecology_species_catalog', 'Tools/Build/author_ecology_species_catalog.py', ['--check']),
    ('ecology_species_catalog_self_test', 'Tools/Build/author_ecology_species_catalog.py', ['--self-test']),
    # The long lists name their assets by KEY, so the menu loads none of them as it starts (Docs/ON_DEMAND_ASSETS.md;
    # 573 worlds and 1,111 creatures by reference stopped the loading bar at "creating session", 2026-12-28). The
    # catalog check fails when a freestyle scene's Cell lists configs by reference again, or a listing has drifted
    # from its config; the handles check fails when a key has no handle to load it through.
    ('sky_shader', 'Tools/Build/check_sky_shader.py', []),
    ('sky_shader_self_test', 'Tools/Build/check_sky_shader.py', ['--self-test']),
    ('cell_catalog', 'Tools/Build/author_cell_catalog.py', ['--check']),
    # A cell that waits to be listed is kept in Parked/, outside what Unity imports; a listed one is under Assets/.
    # Fails when a cell is in the wrong place: a waiting cell under Assets/ is fifteen files every editor imports.
    ('parked_cells', 'Tools/Build/cell_kit/parked.py', ['--check']),
    ('parked_cells_self_test', 'Tools/Build/cell_kit/parked.py', ['--self-test']),
    ('cell_catalog_self_test', 'Tools/Build/author_cell_catalog.py', ['--self-test']),
    ('on_demand_handles', 'Tools/Build/on_demand.py', ['--check']),
    ('on_demand_handles_self_test', 'Tools/Build/on_demand.py', ['--self-test']),
    # The ecology sync's logic, run headless (Docs/Multiplayer/ECOLOGY_SYNC_RECHECK.md): the shipped stream, slot list,
    # config seam and wire against stand-ins, the slices' EditMode files, fuzz, and a two-peer simulation. Skips
    # (exit 0, and says so) on a machine with no dotnet SDK or no bash.
    ('ecology_sync_harness', 'Tools/Build/check_ecology_sync.py', []),
    ('ecology_sync_harness_self_test', 'Tools/Build/check_ecology_sync.py', ['--self-test']),
    # Every baked arena layout matches its generator (Docs/ECOSYSTEM.md 62.2b). Its harness had stopped compiling unseen,
    # which hid 15 stale or missing bakes until 2026-12-29. ~15 s each; skips (exit 0, and says so) with no dotnet SDK or bash.
    ('prism_layout_bakes', 'Tools/Build/bake_prism_layouts.py', ['--check']),
    ('prism_layout_bakes_self_test', 'Tools/Build/bake_prism_layouts.py', ['--self-test']),
    ('colour_set_catalog_self_test', 'Tools/Build/author_colour_set_catalog.py', ['--self-test']),
    ('gamelist_scenes', 'Tools/Build/check_gamelist_scenes.py', []),
    # Every card on the Arcade and Arena rosters has the standard arcade architecture (controller, spawner, shared
    # canvas with HUD / scoreboard / results / pause, turn monitors, scoring) and its configure-panel numbers agree
    # with its scene (Yash, 2026-12-13; Docs/Reports/ARCADE_CONTRACT.md). ~2 s; known findings are in its baseline.
    ('arcade_contract', 'Tools/Build/check_arcade_contract.py', ['--findings']),
    ('arcade_contract_self_test', 'Tools/Build/check_arcade_contract.py', ['--self-test']),
    # Every arcade card is playable in exactly one Maelstrom intensity tier (Garrett, 2026-11-16;
    # Docs/MaelstromSystem/INTENSITY_TIERS.md). A new card fails until `maelstrom_tiers.py --write` puts it in the Floor.
    ('maelstrom_tiers', 'Tools/Build/maelstrom_tiers.py', ['--check']),
    ('maelstrom_tiers_self_test', 'Tools/Build/maelstrom_tiers.py', ['--self-test']),
    ('hud_onscreen', 'Tools/Build/check_hud_onscreen.py', []),
    ('junie_skills', 'Tools/Build/check_junie_skills.py', []),
    # CLAUDE.md is read by every session on every turn; new rules go in Docs/claude/ topic files (2026-12-03).
    ('claude_md_size', 'Tools/Build/check_claude_md_size.py', []),
    ('claude_md_size_self_test', 'Tools/Build/check_claude_md_size.py', ['--self-test']),
    ('retire_call_to_action', 'Tools/Build/retire_call_to_action.py', ['--check']),
    ('graphic_canvas_renderer', 'Tools/Build/check_graphic_canvas_renderer.py', []),
    ('ai_no_state_writes', 'Tools/Build/check_ai_no_state_writes.py', ['--check']),
    ('arcade_mode_lib', 'Tools/Build/arcade_mode_lib.py', ['--self-test']),
    # Netcode keys every network prefab and in-scene NetworkObject on GlobalObjectIdHash. A prefab or scene copied on
    # disk keeps its donor's hash: two prefabs collide, or an editor and a build disagree on a scene's "Game" and "Cell"
    # and the guest never gets them (B52, Docs/PartySystem/BUGS.md; 154 stale scene hashes on 27 Nov). ~0.5 s.
    ('network_prefab_hashes', 'Tools/Build/check_network_prefab_hashes.py', []),
    ('network_prefab_hashes_self_test', 'Tools/Build/check_network_prefab_hashes.py', ['--self-test']),
    ('crew_vessels', 'Tools/Build/check_crew_vessels.py', []),
    ('crew_vessels_self_test', 'Tools/Build/check_crew_vessels.py', ['--self-test']),
    ('ship_gates_self_test', 'Tools/Build/ship_gates.py', ['--self-test']),
    ('push_checks_self_test', 'Tools/Build/push_checks.py', ['--self-test']),
    ('approvals_self_test', 'Tools/Build/approvals.py', ['--self-test']),
    # Swim lane hand-offs (Shombith, 2026-11-13): the tool, its generated /handoff-* skills, and the /ship triage.
    ('handoff_self_test', 'Tools/Build/handoff.py', ['--self-test']),
    ('handoff_skills', 'Tools/Build/handoff.py', ['skills', '--check']),
    ('ship_triage_self_test', 'Tools/Build/ship_triage.py', ['--self-test']),
    ('editor_themes', 'Tools/Build/author_editor_themes.py', ['--check']),
    ('editor_themes_self_test', 'Tools/Build/author_editor_themes.py', ['--self-test']),
    ('card_short_lines', 'Tools/Build/author_card_short_lines.py', ['--check']),
    ('card_short_lines_self_test', 'Tools/Build/author_card_short_lines.py', ['--self-test']),
    ('charge_wildlife', 'Tools/Build/author_charge_wildlife.py', ['--check']),
    ('charge_wildlife_self_test', 'Tools/Build/author_charge_wildlife.py', ['--self-test']),
    ('card_acts', 'Tools/Build/author_card_acts.py', ['--check']),
    ('card_acts_self_test', 'Tools/Build/author_card_acts.py', ['--self-test']),
    # Every colour comes from the colour set (Garrett, 2026-11-10, LOCKED; Docs/VesselModels/COLOR_TRACE.md): every
    # authored colour is traced, every set's values are kept apart, and every coloured texture is graded.
    ('colour_trace', 'Tools/Build/colour_trace.py', ['--check']),
    ('colour_trace_self_test', 'Tools/Build/colour_trace.py', ['--self-test']),
    ('colour_grade', 'Tools/Build/colour_grade.py', ['--check']),
    ('colour_grade_self_test', 'Tools/Build/colour_grade.py', ['--self-test']),
    # A vessel is mostly its base material, the domain racing stripes (Garrett, 2026-12-02): every hull's team colour
    # lands on its domain slot, read in Unity's first-use submesh order, and covers at most 30 % of it.
    ('domain_share', 'Tools/Build/vessel_model/domain_share.py', ['--check']),
    ('domain_share_self_test', 'Tools/Build/vessel_model/domain_share.py', ['--self-test']),
    # Every element flower is one petal sprite turned five times about its centre, so the sprite carries the layout:
    # the apex points INTO the centre, full size, matching ElementPetalGeometry's outline (Garrett, 2026-11-22, after
    # mass_petal.png sat flipped and shrunk for four weeks).
    ('element_petals', 'Tools/Build/check_element_petals.py', []),
    ('element_petals_self_test', 'Tools/Build/check_element_petals.py', ['--self-test']),
    # the list of what the cell check reads, which lets a branch that changes none of it skip that check (SKIP_WHEN_UNCHANGED)
    ('cell_inputs_self_test', 'Tools/Build/cell_kit/inputs.py', ['--self-test']),
]
# Every asset generator's drift gate, plus the two generators whose names do not end in _assets.
GENERATOR_GLOB = 'Tools/Build/author_*_assets.py'
GENERATOR_EXTRA = ['Tools/Build/author_skimrace_ai_config.py', 'Tools/Build/author_lifeform_heart_sizes.py',
                   'Tools/Build/pilot_art/author.py',   # the pilot portraits: re-finish every source, compare to disk
                   'Tools/Build/author_untested_lifeforms_cell.py',   # the Cell Selector's untested-lifeforms world
                   # the shapeshifters' prefabs, species table and cell (Garrett, 2026-12-12; /shapeshifter). It fails when
                   # a fauna species gains configs and the table was not regenerated: run the script (no --check).
                   'Tools/Build/author_shapeshifter_cell.py',
                   # every cell made by the cell kit: layout flush and balanced, assets equal to its Python (/cell-maker)
                   'Tools/Build/cell_kit/cell.py']


def generators(root=ROOT):
    out = sorted(os.path.relpath(p, root).replace(os.sep, '/') for p in glob.glob(os.path.join(root, GENERATOR_GLOB)))
    return out + [g for g in GENERATOR_EXTRA if os.path.isfile(os.path.join(root, g))]


def gate_list(root=ROOT):
    """Every (label, script, args) gate, in the order they run."""
    gates = [g for g in STATIC]
    gates += [(os.path.basename(g) + ' --check', g, ['--check']) for g in generators(root)]
    return gates


def tail(text, lines=3, width=220):
    """gates.sh's `tail -3 | tr '\\n' ' ' | cut -c1-220`: the last lines of a failure, on one line."""
    last = text.rstrip('\n').split('\n')[-lines:] if text.strip() else []
    return ' '.join(last)[:width]


def run_one(script, args, root=ROOT, env=None, timeout=None):
    """(exit code, combined output). A missing script or a timeout is a failure, never a pass."""
    timeout = timeout or SLOW_GATES_S.get(script, GATE_TIMEOUT_S)
    try:
        p = subprocess.run([sys.executable, script] + list(args), cwd=root, env=env, capture_output=True,
                           text=True, encoding='utf-8', errors='replace', timeout=timeout)
        return p.returncode, (p.stdout or '') + (p.stderr or '')
    except subprocess.TimeoutExpired:
        return 124, f'timed out after {timeout}s'
    except OSError as e:
        return 127, str(e)


def emit(line):
    print(line, flush=True)


def dotnet_exe():
    root = os.environ.get('DOTNET_ROOT') or os.path.join(os.path.expanduser('~'), '.dotnet')
    for name in ('dotnet', 'dotnet.exe'):
        p = os.path.join(root, name)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return root, p
    return root, None


def refcompile(dotnet_root, out=None):
    """The headless player + editor compile (Tools/Build/unity_refcompile), then the gate that needs its output.
    Returns the number of failures."""
    say = out.append if out is not None else emit
    env = dict(os.environ, DOTNET_ROOT=dotnet_root)
    env.setdefault('TMPDIR', os.environ.get('TMPDIR') or os.environ.get('TEMP') or '/tmp')
    here = 'Tools/Build/unity_refcompile'
    fails = 0
    rc, out = run_one(f'{here}/fetch.py', [], env=env)
    if rc != 0:
        say(f'FAIL  refcompile fetch :: {tail(out)}')
        return 1
    rc, out = run_one(f'{here}/build.py', ['--quiet-buckets'], env=env)
    if 'RESULT: OK' in out:
        say('ok    refcompile player')
    else:
        say('FAIL  refcompile player :: ' + ' '.join(l for l in out.splitlines() if 'RESULT' in l or 'error CS' in l)[:400])
        fails += 1
    # Editor config is approximate: only errors in files changed since bleeding-edge gate.
    rc, out = run_one(f'{here}/build.py', ['--config', 'editor', '--quiet-buckets'], env=env)
    if 'RESULT: OK' in out or '(0 in files changed since' in out:
        say('ok    refcompile editor (changed files)')
    else:
        say('FAIL  refcompile editor :: ' + ' '.join(l for l in out.splitlines() if 'RESULT' in l or 'CHANGED-TONIGHT' in l)[:400])
        fails += 1
    # check_generated_assets needs the player compile output, so it runs after it.
    rc, out = run_one('Tools/Build/check_generated_assets.py', [], env=env)
    say('ok    generated_assets' if rc == 0 else f'FAIL  generated_assets :: {tail(out)}')
    return fails + (rc != 0)


def default_jobs():
    return max(1, min(8, os.cpu_count() or 1))


def changed_paths(root=ROOT):
    """Files this branch changes from bleeding-edge, plus uncommitted ones (for --changed)."""
    def git(*a):
        r = subprocess.run(['git'] + list(a), cwd=root, capture_output=True, text=True)
        return r.stdout.split() if r.returncode == 0 else []
    return set(git('diff', '--name-only', 'origin/bleeding-edge...HEAD')) | set(git('diff', '--name-only', 'HEAD'))


def gate_touched(script, changed):
    """A gate is worth re-running when its own script changed, or when the branch touched Assets/, Docs/ or
    Tools/Build/ at all (most gates read those trees). A branch that only changed .claude/ or Port/ runs the self-tests."""
    if script in changed:
        return True
    return any(p.startswith(('Assets/', 'Parked/', 'Docs/', 'Tools/Build/', 'Tools/CI/', 'ProjectSettings/', 'Packages/')) for p in changed)


def tree_changes(root=ROOT):
    """(the trunk commit this branch grew from, every path that differs from it: committed, uncommitted or untracked),
    or (None, why) when that cannot be known, and then nothing is skipped."""
    def git(*a):
        r = subprocess.run(['git', '-c', 'core.quotepath=off'] + list(a), cwd=root, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        return r.stdout if r.returncode == 0 else None
    base = (git('merge-base', 'HEAD', TRUNK) or '').strip()
    if not base:
        return None, f'no {TRUNK} to compare with'
    differs, new = git('diff', '--name-only', '--no-renames', '-z', base), git('ls-files', '--others', '--exclude-standard', '-z')
    if differs is None or new is None:
        return None, 'git could not list the changes'
    return base, {p for p in (differs + new).split('\0') if p}


def is_input_of(script, root=ROOT):
    """The is_input(path) of a SKIP_WHEN_UNCHANGED gate, loaded from the file beside it."""
    spec = importlib.util.spec_from_file_location('gate_inputs', os.path.join(root, SKIP_WHEN_UNCHANGED[script]))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.is_input


def unchanged(script, base, changed, is_input=None):
    """Why the gate need not run ('' when it must): the tree changes none of the files it reads."""
    if script not in SKIP_WHEN_UNCHANGED or not base:
        return ''
    is_input = is_input or is_input_of(script)
    if any(is_input(p) for p in changed):
        return ''
    return f'this branch changes none of the files it reads, so it holds as it does on bleeding-edge ({base[:9]}); --full runs it'


def run_all(with_refcompile=True, jobs=None, only_changed=False, full=False):
    """Every gate, `jobs` at a time (they are independent READERS), printed in list order; the reference compile runs
    beside them on its own thread. The output is the same lines, in the same order, as one at a time."""
    jobs = jobs or default_jobs()
    gates = gate_list()
    if only_changed:
        changed = changed_paths()
        gates = [g for g in gates if gate_touched(g[1], changed) or g[0].endswith('self_test')]
    fails = 0
    ref_lines, ref_fails = [], [0]
    base, changes = (None, set()) if full or not any(g[1] in SKIP_WHEN_UNCHANGED for g in gates) else tree_changes()
    skipped = {script: why for _, script, _ in gates if (why := unchanged(script, base, changes))}

    def ref_job():
        root, exe = dotnet_exe()
        if not exe:
            ref_lines.append(f'SKIP  refcompile + generated_assets: no .NET SDK at {root} (install: see SKILL.md step 4)')
            return
        ref_fails[0] = refcompile(root, out=ref_lines)

    ref_thread = None
    if with_refcompile:
        ref_thread = threading.Thread(target=ref_job, daemon=True)
        ref_thread.start()
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futs = [None if script in skipped else pool.submit(run_one, script, args) for _, script, args in gates]
        for (label, script, _), fut in zip(gates, futs):
            if fut is None:
                emit(f'SKIP  {label}: {skipped[script]}')
                continue
            rc, out = fut.result()
            if rc == 0:
                emit(f'ok    {label}')
            else:
                emit(f'FAIL  {label} :: {tail(out)}')
                fails += 1
    if ref_thread:
        ref_thread.join()
        for l in ref_lines:
            emit(l)
        fails += ref_fails[0]
    else:
        emit('SKIP  refcompile + generated_assets: --no-refcompile (the Unity editor compiles the project itself)')
    if only_changed:
        emit(f'NOTE  --changed ran {len(gates)} of {len(gate_list())} gates; /ship runs them all before the PR')
    emit('GATES: ALL OK' if fails == 0 else 'GATES: FAILED')
    return 0 if fails == 0 else 1


def self_test():
    errs = []
    gates = gate_list()
    labels = [g[0] for g in gates]
    if len(labels) != len(set(labels)):
        errs.append('two gates share a label')
    for label, script, _ in gates:
        if not os.path.isfile(os.path.join(ROOT, script)):
            errs.append(f'gate {label}: {script} does not exist')
    if not any(l.startswith('author_thresher_assets.py') for l in labels):
        errs.append('the generator glob found no author_thresher_assets.py')
    if tail('a\nb\nc\nd\n') != 'b c d' or tail('') != '' or len(tail('x' * 500)) != 220:
        errs.append('tail() does not match gates.sh')
    # Negative control: a failing script is reported as a failure, with its last lines.
    rc, out = run_one('-c', ['import sys; print("one"); print("boom"); sys.exit(3)'])
    if rc != 3 or tail(out) != 'one boom':
        errs.append(f'run_one did not report a failing gate (rc={rc}, out={out!r})')
    rc, out = run_one('Tools/Build/does_not_exist.py', [])
    if rc == 0:
        errs.append('a missing gate script passed')
    # Parallel runs keep list order and still report a failure (negative control through the pool).
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        res = list(pool.map(lambda a: run_one('-c', [a]), ['import time; time.sleep(.3)', 'import sys; sys.exit(2)', 'pass']))
    if [r[0] for r in res] != [0, 2, 0]:
        errs.append(f'the parallel pool lost order or a failure: {[r[0] for r in res]}')
    if not gate_touched('Tools/Build/x.py', {'Assets/a.cs'}) or gate_touched('Tools/Build/x.py', {'.claude/skills/a.md'}):
        errs.append('--changed picks the wrong gates')
    # A slow gate is skipped only when nothing it reads changed, and never when the trunk is unknown.
    reads = lambda p: p.startswith('Assets/_Prefabs/')
    cell = 'Tools/Build/cell_kit/cell.py'
    if not unchanged(cell, 'abc', {'Assets/_Scripts/a.cs', 'Docs/a.md'}, reads):
        errs.append('a slow gate ran though nothing it reads changed')
    if unchanged(cell, 'abc', {'Assets/_Scripts/a.cs', 'Assets/_Prefabs/a.prefab'}, reads):
        errs.append('a slow gate was skipped though a file it reads changed')
    if unchanged(cell, None, set(), reads) or unchanged('Tools/Build/x.py', 'abc', set(), reads):
        errs.append('a gate was skipped with no trunk to compare with, or with no list of what it reads')
    for script, beside in SKIP_WHEN_UNCHANGED.items():
        if not os.path.isfile(os.path.join(ROOT, beside)):
            errs.append(f'{script}: {beside} does not exist')
        elif is_input_of(script)('Docs/TEAM.md') or not is_input_of(script)(script):
            errs.append(f'{beside}: is_input() does not name the gate itself, or names a doc')
    # gates.sh must stay a wrapper: a second list is how the two would drift.
    sh = open(os.path.join(ROOT, '.claude/skills/ship/gates.sh'), encoding='utf-8').read()
    if 'ship_gates.py' not in sh or 'author_' in sh:
        errs.append('gates.sh carries its own gate list again; it must only call Tools/Build/ship_gates.py')
    for e in errs:
        print('FAIL:', e)
    print('ship_gates self-test:', 'OK' if not errs else f'{len(errs)} failure(s)')
    return 1 if errs else 0


def main(argv):
    if '--self-test' in argv:
        return self_test()
    if '--list' in argv:
        for label, script, args in gate_list():
            print(f'{label}\t{script} {" ".join(args)}'.rstrip())
        return 0
    jobs = None
    if '--jobs' in argv:
        jobs = int(argv[argv.index('--jobs') + 1])
    return run_all(with_refcompile='--no-refcompile' not in argv, jobs=jobs, only_changed='--changed' in argv,
                   full='--full' in argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
