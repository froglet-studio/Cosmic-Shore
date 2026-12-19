#!/usr/bin/env python3
"""
The ecology sync gate: runs Tools/Build/ecology_sync_harness (the shipped fauna stream, flora slot list, cell config
seam and shapeshifter wire, compiled against small stand-ins and run headless: the slices' own EditMode test files,
fuzz round trips of every wire struct, and a two-peer simulation over a lossy in-memory network).

    python3 Tools/Build/check_ecology_sync.py              # the opt-in coverage, then the harness; exit 1 on any failure
    python3 Tools/Build/check_ecology_sync.py --self-test  # each planted defect must turn its bar red (both halves)

First, with no dotnet needed: every creature config the fauna stream can carry is opted in, or listed as local by
design with its reason (Tools/Build/ecology_opt_in.py; added 2026-12-19 after 29 new configs shipped off the stream).

It needs a dotnet SDK (8 or newer: run.sh compiles against ref/net8.0 where the SDK has that pack, else against the
newest pack it carries, so a machine with only the .NET 10 SDK runs the same cases) and bash. Where either is missing
it says so and exits 0 (a ship gate must run on a machine without them, as the reference compile's gate does); the
count it prints is what RAN, never a claim about Unity: this is not a Unity compile and not an EditMode run
(Docs/Multiplayer/ECOLOGY_SYNC_RECHECK.md says what it stands in for).
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
RUN = ROOT / 'Tools/Build/ecology_sync_harness/run.sh'


def usable(root):
    """True for a root run.sh can build with: the dotnet host, an SDK's Roslyn, and a reference pack to compile against
    (any ref/net*: run.sh picks). A root with Roslyn and no pack used to be taken, and run.sh then died on its `ls`."""
    r = pathlib.Path(root)
    return ((r / 'dotnet').exists() and any((r / 'sdk').glob('*/Roslyn/bincore/csc.dll'))
            and any((r / 'packs/Microsoft.NETCore.App.Ref').glob('*/ref/net*')))


def dotnet_root():
    for root in (os.environ.get('DOTNET_ROOT'), str(pathlib.Path.home() / '.dotnet'), '/opt/dotnet', '/usr/share/dotnet'):
        if root and usable(root):
            return root
    return None


def self_test_roots():
    """The root rule itself, on made-up roots: a .NET 10 only SDK is usable, one without a reference pack is not."""
    def root(tmp, name, *parts):
        r = pathlib.Path(tmp) / name
        for part in parts:
            (r / part).parent.mkdir(parents=True, exist_ok=True)
            (r / part).touch()
        return r
    with tempfile.TemporaryDirectory() as tmp:
        host, roslyn = 'dotnet', 'sdk/10.0.405/Roslyn/bincore/csc.dll'
        pack = 'packs/Microsoft.NETCore.App.Ref/10.0.16/ref/net10.0/System.Runtime.dll'
        cases = [(root(tmp, 'net10', host, roslyn, pack), True, 'a .NET 10 only SDK'),
                 (root(tmp, 'nopack', host, roslyn), False, 'an SDK with no reference pack'),
                 (root(tmp, 'noroslyn', host, pack), False, 'a runtime with no SDK'),
                 (root(tmp, 'empty'), False, 'an empty folder')]
        return [f'{what}: usable() says {usable(r)}, should be {want}' for r, want, what in cases if usable(r) != want]


def main(argv):
    if '--self-test' in argv:
        wrong = self_test_roots()
        if wrong:
            print('\n'.join('  FAIL ' + w for w in wrong))
            print('SELF-TEST: FAIL  the rule that picks the dotnet root')
            return 1
    sys.path.insert(0, str(ROOT / 'Tools/Build'))
    import ecology_opt_in
    opt_in = ecology_opt_in.self_test() if '--self-test' in argv else ecology_opt_in.report()
    bash = shutil.which('bash')
    root = dotnet_root()
    if not bash or not root:
        why = 'no bash' if not bash else ('no dotnet SDK with Roslyn and a reference pack under DOTNET_ROOT, ~/.dotnet, '
                                          '/opt/dotnet, /usr/share/dotnet')
        print(f"ecology sync harness: SKIPPED ({why})")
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
