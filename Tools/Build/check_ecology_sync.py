#!/usr/bin/env python3
"""
The ecology sync gate: runs Tools/Build/ecology_sync_harness (the shipped fauna stream, flora slot list, cell config
seam and shapeshifter wire, compiled against small stand-ins and run headless: the slices' own EditMode test files,
fuzz round trips of every wire struct, and a two-peer simulation over a lossy in-memory network).

    python3 Tools/Build/check_ecology_sync.py              # the opt-in coverage, then the harness; exit 1 on any failure
    python3 Tools/Build/check_ecology_sync.py --self-test  # each planted defect must turn its bar red (both halves)

First, with no dotnet needed: every creature config the fauna stream can carry is opted in, or listed as local by
design with its reason (Tools/Build/ecology_opt_in.py; added 2026-12-19 after 29 new configs shipped off the stream).

It needs a dotnet 8 SDK and bash. Where either is missing it says so and exits 0 (a ship gate must run on a machine
without them, as the reference compile's gate does); the count it prints is what RAN, never a claim about Unity:
this is not a Unity compile and not an EditMode run (Docs/Multiplayer/ECOLOGY_SYNC_RECHECK.md says what it stands in for).
"""
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
RUN = ROOT / 'Tools/Build/ecology_sync_harness/run.sh'


def dotnet_root():
    for root in (os.environ.get('DOTNET_ROOT'), str(pathlib.Path.home() / '.dotnet'), '/opt/dotnet', '/usr/share/dotnet'):
        if root and (pathlib.Path(root) / 'dotnet').exists() and list((pathlib.Path(root) / 'sdk').glob('*/Roslyn/bincore/csc.dll')):
            return root
    return None


def main(argv):
    sys.path.insert(0, str(ROOT / 'Tools/Build'))
    import ecology_opt_in
    opt_in = ecology_opt_in.self_test() if '--self-test' in argv else ecology_opt_in.report()
    bash = shutil.which('bash')
    root = dotnet_root()
    if not bash or not root:
        print(f"ecology sync harness: SKIPPED ({'no bash' if not bash else 'no dotnet SDK with Roslyn under DOTNET_ROOT, ~/.dotnet, /opt/dotnet'})")
        return opt_in
    args = ['--self-test'] if '--self-test' in argv else []
    run = subprocess.run([bash, str(RUN)] + args, cwd=ROOT, capture_output=True, text=True,
                         env=dict(os.environ, DOTNET_ROOT=root, DOTNET_CLI_TELEMETRY_OPTOUT='1'))
    out = run.stdout + run.stderr
    failures = [l for l in out.splitlines() if l.startswith('  FAIL') or 'error CS' in l]
    for line in failures[:20]:
        print(line)
    verdict = [l for l in out.splitlines() if l.startswith(('RESULT:', 'SELF-TEST:'))]
    print(verdict[-1] if verdict else out[-600:])
    return 0 if run.returncode == 0 and opt_in == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
