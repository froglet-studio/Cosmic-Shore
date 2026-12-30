#!/usr/bin/env python3
"""Author Scarab Rally's Track Forge laps: one recipe line in, the four laps the game races out.

Track Forge (Docs/Studios/TRACK_FORGE.md) is the tool a Time-game track is made and confirmed in. A track there is ONE
line of text (the recipe); the same line makes all four intensities. This script keeps that line in the repo
(Tools/Build/track_forge/scarab_rally_recipe.json), runs the tool's own generator on it in Node
(Docs/Studios/TrackForge/track.js through Tools/Build/track_forge/export_scarab_laps.cjs), cuts each centre line into
the lap samples the game uses (ScarabRallyCircuit.Step, 12 u) and writes them as numbers into

    Assets/_Scripts/Controller/Arcade/ScarabRally/ScarabRallyTrackForgeData.cs

WHY C# NUMBERS and not an asset or a run-time generator: every peer, the arcade card's preview (which has no scene) and
the edit-mode tests must build the SAME lap with no seed. Numbers compiled into the build are the same bytes everywhere,
load with nothing to look up and nothing a scene override can null, and do not depend on a second copy of the tool's
maths in C# (sines and sixty rounds of relaxing would not match bit for bit across platforms).

    python3 Tools/Build/author_scarab_rally_track_forge_assets.py                      # write from the stored line
    python3 Tools/Build/author_scarab_rally_track_forge_assets.py --line "<line>" --confirmed
                                                                                       # store a new line (the one Yash
                                                                                       # confirmed in the tool) and write
    python3 Tools/Build/author_scarab_rally_track_forge_assets.py --unconfirmed        # back to "not confirmed"
    python3 Tools/Build/author_scarab_rally_track_forge_assets.py --check              # fail when the output is stale
    python3 Tools/Build/author_scarab_rally_track_forge_assets.py --report             # each lap's measurements

"confirmed" is what makes the mode race these laps by default: ScarabRallyTrackForgeData.Confirmed is the default of
the controller's "Race Track Forge Laps" switch and of the card preview's course source. --confirmed also sets that
switch in MinigameScarabRally.unity if the scene serializes it.

--check never needs Node: the file carries a hash of its inputs (the line, the confirmed flag, track.js, the exporter,
this script) and of its own body, so a changed input or a hand edit fails anywhere. When Node is there it also makes the
laps again and fails if any number moved by more than 0.05 (different Node versions may differ in a last digit).
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RECIPE = 'Tools/Build/track_forge/scarab_rally_recipe.json'
EXPORTER = 'Tools/Build/track_forge/export_scarab_laps.cjs'
TRACK_JS = 'Docs/Studios/TrackForge/track.js'
OUT = 'Assets/_Scripts/Controller/Arcade/ScarabRally/ScarabRallyTrackForgeData.cs'
SCENE = 'Assets/_Scenes/Multiplayer Scenes/MinigameScarabRally.unity'
SWITCH = 'raceTrackForgeLaps'
TOLERANCE = 0.05
WIDTH = 170


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


def write(rel, text):
    with open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def sha(*texts):
    h = hashlib.sha256()
    for t in texts:
        h.update(t.encode('utf-8'))
        h.update(b'\0')
    return h.hexdigest()[:24]


def inputs_hash(recipe):
    return sha(recipe['line'], str(bool(recipe['confirmed'])), read(TRACK_JS), read(EXPORTER), read(os.path.relpath(__file__, ROOT)))


def export(line):
    node = shutil.which('node')
    if not node:
        return None
    p = subprocess.run([node, os.path.join(ROOT, EXPORTER), line], capture_output=True, text=True, encoding='utf-8', cwd=ROOT)
    if p.returncode != 0:
        sys.exit('the Track Forge export failed: ' + (p.stderr or p.stdout).strip()[-600:])
    return json.loads(p.stdout)


def num(x, digits):
    s = '%.*f' % (digits, x)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return ('0' if s in ('-0', '') else s) + 'f'


def rows(values, indent):
    """The values as C# float literals, wrapped to WIDTH."""
    out, line = [], indent
    for v in values:
        if len(line) + len(v) + 2 > WIDTH:
            out.append(line.rstrip())
            line = indent
        line += v + ', '
    out.append(line.rstrip())
    return '\n'.join(out)


def per_rung(laps, pick, digits):
    return ', '.join(num(pick(l), digits) for l in laps)


def body(recipe, data):
    laps = data['laps']
    I = ' ' * 8
    o = []
    o.append('namespace CosmicShore.Gameplay')
    o.append('{')
    o.append('    /// <summary>')
    o.append("    /// Scarab Rally's Track Forge laps as numbers (Docs/Studios/TRACK_FORGE.md): the centre line of each intensity,")
    o.append('    /// cut every 12 u, cell-local, in Unity units. GENERATED: change the recipe line and run')
    o.append('    /// <c>python3 Tools/Build/author_scarab_rally_track_forge_assets.py</c>; never edit this file.')
    o.append('    /// <see cref="ScarabRallyTrackForge"/> turns it into a <see cref="ScarabRallyLap"/>.')
    o.append('    /// </summary>')
    o.append('    public static class ScarabRallyTrackForgeData')
    o.append('    {')
    o.append('        /// <summary>The recipe every lap below was made from: one line of Track Forge text.</summary>')
    o.append(I + 'public const string RecipeLine = ' + json.dumps(recipe['line']) + ';')
    o.append('')
    o.append('        /// <summary>Whether a person confirmed this recipe in the tool. True makes these laps the ones the mode races')
    o.append('        /// by default (the controller\'s switch and the card preview\'s course source read it).</summary>')
    o.append(I + 'public const bool Confirmed = ' + ('true' if recipe['confirmed'] else 'false') + ';')
    o.append('')
    o.append('        /// <summary>Per intensity (I1..I4), as the tool measured them: the lap (u), how unlike itself the lap is (the')
    o.append('        /// miss when it is laid over itself turned, backward or mirrored, as a share of its own radius; the tool asks')
    o.append('        /// for 0.15), how far it leaves its plane (0 flat, 1 as deep as wide), its tightest bend and its corner floor (u).</summary>')
    o.append(I + 'public static readonly float[] Length = { ' + per_rung(laps, lambda l: l['length'], 1) + ' };')
    o.append(I + 'public static readonly float[] Asymmetry = { ' + per_rung(laps, lambda l: l['stats']['asymmetry'], 3) + ' };')
    o.append(I + 'public static readonly float[] Depth = { ' + per_rung(laps, lambda l: l['stats']['depth'], 3) + ' };')
    o.append(I + 'public static readonly float[] Tightest = { ' + per_rung(laps, lambda l: l['stats']['toolTightest'], 0) + ' };')
    o.append(I + 'public static readonly float[] CornerFloor = { ' + per_rung(laps, lambda l: l['stats']['toolFloor'], 0) + ' };')
    o.append('')
    o.append('        /// <summary>Per intensity: the lap sample each ring stands on, in race order. Ring 0 is the start line\'s.</summary>')
    o.append(I + 'public static readonly int[][] Rings =')
    o.append(I + '{')
    for l in laps:
        o.append(I + '    new[] { ' + ', '.join(str(r) for r in l['rings']) + ' },')
    o.append(I + '};')
    for name, key, digits, doc in (('Points', 'points', 2, 'the centre line, x y z per sample'),
                                   ('Ups', 'ups', 4, "the road's up, x y z per sample (unit length, close to square to the line)")):
        o.append('')
        o.append('        /// <summary>Per intensity: ' + doc + '.</summary>')
        o.append(I + 'public static readonly float[][] ' + name + ' =')
        o.append(I + '{')
        for l in laps:
            o.append(I + '    new[]   // I%d: %d samples' % (l['intensity'], l['count']))
            o.append(I + '    {')
            o.append(rows([num(x, digits) for p in l[key] for x in p], I + '        '))
            o.append(I + '    },')
        o.append(I + '};')
    o.append('    }')
    o.append('}')
    return '\n'.join(o) + '\n'


def render(recipe, data):
    b = body(recipe, data)
    head = ('// GENERATED by Tools/Build/author_scarab_rally_track_forge_assets.py from ' + RECIPE + '. Do not edit.\n'
            '// inputs %s body %s\n' % (inputs_hash(recipe), sha(b)))
    return head + b


def numbers(text):
    return [float(m) for m in re.findall(r'-?\d+(?:\.\d+)?(?=f?[,; }])', text.split('\n', 2)[2])]


def set_scene_switch(confirmed):
    """The controller's switch in the scene, when the scene serializes it. Returns True when the scene was changed."""
    path = os.path.join(ROOT, SCENE)
    if not os.path.isfile(path):
        return False
    with open(path, encoding='utf-8', newline='') as f:
        text = f.read()
    new, n = re.subn(r'(\n  %s: )[01]' % SWITCH, r'\g<1>%d' % (1 if confirmed else 0), text)
    if n == 0 or new == text:
        return False
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(new)
    return True


def report(data):
    for l in data['laps']:
        s = l['stats']
        print('I%d: lap %.0f u in %d samples, rings on %s' % (l['intensity'], l['length'], l['count'], l['rings']))
        print('    the tool: tightest %s u against a floor of %s u, %s corners, asymmetry %s, depth %s, strands %s u apart, par lap %s s'
              % (s['toolTightest'], s['toolFloor'], s['corners'], s['asymmetry'], s['depth'], s['clearance'], s['parLap']))
        print('    the game: tightest %s u at the road\'s own 48 u measure; centre line %s-%s u out; %.1f%% of samples straight '
              '(wider than 1500 u); %.0f%% of bent samples bend more up-down than across; %s u straight behind the start ring'
              % (s['tightest'], s['radiusMin'], s['radiusMax'], 100 * s['straightShare'], 100 * s['verticalBendShare'], s['straightBehindStart']))


def main():
    args = sys.argv[1:]
    recipe = json.loads(read(RECIPE))
    check = '--check' in args
    changed = False
    if '--line' in args:
        recipe['line'] = args[args.index('--line') + 1].strip()
        recipe['source'] = 'given on the command line (--line)'
        changed = True
    if '--confirmed' in args:
        recipe['confirmed'] = True
        changed = True
    if '--unconfirmed' in args:
        recipe['confirmed'] = False
        changed = True
    if check and changed:
        sys.exit('--check reads the stored recipe; do not pass --line, --confirmed or --unconfirmed with it')

    if check:
        have = read(OUT)
        lines = have.split('\n', 2)
        m = re.match(r'// inputs (\w+) body (\w+)$', lines[1])
        if not m:
            sys.exit(OUT + ' has no hash line: run this script without --check')
        if m.group(1) != inputs_hash(recipe):
            sys.exit('STALE: the recipe line, track.js, the exporter or this script changed since ' + OUT +
                     ' was written. Run: python3 Tools/Build/author_scarab_rally_track_forge_assets.py')
        if m.group(2) != sha(lines[2]):
            sys.exit('EDITED: ' + OUT + ' was changed by hand. Run: python3 Tools/Build/author_scarab_rally_track_forge_assets.py')
        data = export(recipe['line'])
        if data is None:
            print('check OK (by hash; Node is not installed, so the laps were not made again)')
            return
        want = render(recipe, data)
        if want == have:
            print('check OK (hashes, and the laps made again are the same text)')
            return
        a, b = numbers(have), numbers(want)
        worst = max((abs(x - y) for x, y in zip(a, b)), default=0.0)
        if len(a) != len(b) or worst > TOLERANCE:
            sys.exit('STALE: this machine\'s Node makes different laps (%d numbers against %d, worst difference %.3f)' % (len(b), len(a), worst))
        print('check OK (hashes; the laps made again differ by at most %.3f, inside %.2f)' % (worst, TOLERANCE))
        return

    data = export(recipe['line'])
    if data is None:
        sys.exit('Node is needed to make the laps (the generator is ' + TRACK_JS + '); install Node 18+ and run again')
    if '--report' in args:
        report(data)
        return
    if changed:
        write(RECIPE, json.dumps(recipe, indent=2, ensure_ascii=False) + '\n')
    write(OUT, render(recipe, data))
    scene = set_scene_switch(recipe['confirmed']) if changed else False
    report(data)
    print('wrote ' + OUT + (' and ' + RECIPE if changed else '') + (' and the switch in ' + SCENE if scene else ''))
    print('recipe (%s): %s' % ('confirmed' if recipe['confirmed'] else 'NOT confirmed', recipe['line']))


if __name__ == '__main__':
    main()
