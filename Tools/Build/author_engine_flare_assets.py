#!/usr/bin/env python3
"""Author the ENGINE material every hull's boost glow is found by.

`VesselAnimation.FlareEngine` (the boost glow) brightens every material slot wearing one of the hull's
`VesselCustomization._engineMaterials`, whatever index Unity gave it, because Unity orders an FBX's submeshes by the order
the polygons first use each material, not by the file's material list (Docs/VesselModels/COLOR.md).
The flare used to brighten slot 3, which is the glass or the domain on ten hulls. Finding the slot by
identity needs two facts to hold on every hull, and this script authors both:

1. Every VesselCustomization (any subclass) on a vessel prefab lists `EngineVesselMaterial` in
   `_engineMaterials` (added when missing; any other entry a person authored is kept).
2. On every model a vessel prefab instantiates, the FBX's engine-role material (named `Engine`, or
   `N` / `N.005` by the older exports) is REMAPPED BY NAME to `EngineVesselMaterial` in the model's
   .meta (`externalObjects`), and no prefab places `EngineVesselMaterial` on that model by an
   `m_Materials.Array.data[i]` override. An index override is the positional bug again: the Goby
   copied the Squirrel's `data[3]` override, and the Goby's slot 3 is its Window, so its glass wore
   the engine material and its engine wore the FBX's embedded colour (outside the colour set).

    python3 Tools/Build/author_engine_flare_assets.py            # write
    python3 Tools/Build/author_engine_flare_assets.py --check    # fail on drift (a /ship gate: author_*_assets.py)
    python3 Tools/Build/author_engine_flare_assets.py --self-test

Writes only the lines it owns; every guid and fileID is kept. The reader of the same facts is
Tools/Build/vessel_model/domain_share.py, which also fails when the boost flare would light anything but the engine.
"""

import argparse
import glob
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ENGINE_MATERIAL = 'Assets/_Graphics/Materials/EngineVesselMaterial.mat'
CUSTOMIZATION_BASE = 'VesselCustomization'
VESSEL_PREFABS = 'Assets/_Prefabs/Spacevessels/*.prefab'
SCRIPTS = 'Assets/_Scripts'


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8', newline='') as f:
        return f.read()


def guid_of(path):
    return re.search(r'^guid: ([0-9a-f]{32})', read(path + '.meta'), re.M).group(1)


def engine_ref(guid):
    return '{fileID: 2100000, guid: %s, type: 2}' % guid


# ------------------------------------------------------------------ 1. VesselCustomization._engineMaterials

def script_guids(base=CUSTOMIZATION_BASE):
    """The script guids of `base` and every class deriving from it, transitively."""
    parents = {}
    files = {}
    for path in glob.glob(os.path.join(ROOT, SCRIPTS, '**', '*.cs'), recursive=True):
        with open(path, encoding='utf-8', errors='ignore') as f:
            text = f.read()
        for m in re.finditer(r'\bclass\s+(\w+)\s*:\s*([\w.]+)', text):
            parents[m.group(1)] = m.group(2).split('.')[-1]
            files[m.group(1)] = path
    derived = {base}
    grew = True
    while grew:
        grew = False
        for child, parent in parents.items():
            if parent in derived and child not in derived:
                derived.add(child)
                grew = True
    guids = set()
    for name in derived:
        path = files.get(name)
        # A MonoBehaviour is bound to an asset only through a file that carries its name.
        if path and os.path.splitext(os.path.basename(path))[0] == name and os.path.isfile(path + '.meta'):
            guids.add(guid_of(os.path.relpath(path, ROOT)))
    return guids


BLOCK = re.compile(r'^--- !u!114 &-?\d+\n(?:.*\n)*?(?=^--- |\Z)', re.M)


LIST = r'^  %s:(?: \[\]\n|\n((?:  - \{[^}\n]*\}\n)+))'


def wire_customization(text, guids, engine):
    """Every VesselCustomization block lists the engine material in _engineMaterials, right after
    _domainReplacesMaterials (the field's declaration order) when the field is missing. Entries a person
    added are kept. Returns (text, number of blocks)."""
    ref = '  - ' + engine_ref(engine) + '\n'
    count = 0

    def fix(m):
        nonlocal count
        block = m.group(0)
        script = re.search(r'^  m_Script: \{fileID: 11500000, guid: ([0-9a-f]{32})', block, re.M)
        if not script or script.group(1) not in guids:
            return block
        count += 1
        field = re.search(LIST % '_engineMaterials', block, re.M)
        if field:
            entries = field.group(1) or ''
            if ref in entries:
                return block
            return block[:field.start()] + '  _engineMaterials:\n' + entries + ref + block[field.end():]
        anchor = re.search(LIST % '_domainReplacesMaterials', block, re.M)
        if not anchor:
            raise SystemExit('a VesselCustomization block has no _domainReplacesMaterials field to anchor on')
        return block[:anchor.end()] + '  _engineMaterials:\n' + ref + block[anchor.end():]

    return BLOCK.sub(fix, text), count


# ------------------------------------------------------------------ 2. model remap, no index overrides

def is_engine_role(name):
    base = re.sub(r'\.\d+$', '', name).lower()
    return base in ('engine', 'n')


def fbx_material_names(fbx):
    import fbx_binary as F
    nodes, _version, _footer = F.read(os.path.join(ROOT, fbx))
    objects = next(n for n in nodes if n.name == 'Objects')
    names = []
    for o in objects.children:
        if o.name == 'Material' and len(o.props) > 1:
            raw = o.props[1][1]
            text = raw.decode('utf-8', 'replace') if isinstance(raw, (bytes, bytearray)) else str(raw)
            names.append(text.split('\x00')[0])
    return names


ENTRY = re.compile(r'  - first:\n      type: UnityEngine:Material\n      assembly: [^\n]*\n      name: ([^\n]*)\n'
                   r'    second: \{[^\n]*\}\n')


def remap_engine(meta, names, engine):
    """The meta's externalObjects remap every engine-role material name to the engine material,
    entries kept in Unity's ordinal name order."""
    engines = [n for n in names if is_engine_role(n)]
    if not engines:
        return meta
    block = re.search(r'^  externalObjects:(?: \[\])?\n((?:  - first:\n(?:      .*\n)+    second: .*\n)*)', meta, re.M)
    if not block:
        raise SystemExit('a model .meta has no externalObjects block')
    entries = {m.group(1): m.group(0) for m in ENTRY.finditer(block.group(1))}
    if sum(len(e) for e in entries.values()) != len(block.group(1)):
        # An entry this script does not parse (a non-material remap): leave the model to a person.
        raise SystemExit('a model .meta has an externalObjects entry this script cannot read')
    for name in engines:
        entries[name] = ('  - first:\n      type: UnityEngine:Material\n      assembly: UnityEngine.CoreModule\n'
                         '      name: %s\n    second: %s\n' % (name, engine_ref(engine)))
    body = ''.join(entries[k] for k in sorted(entries))
    return meta[:block.start()] + '  externalObjects:\n' + body + meta[block.end():]


MODIFICATION = re.compile(r'^    - target: \{fileID: -?\d+,\s+guid: ([0-9a-f]{32}),\s+type: 3\}\n'
                          r"      propertyPath: '?m_Materials\.Array\.data\[\d+\]'?\n"
                          r'      value: ?\n'
                          r'      objectReference: \{fileID: 2100000, guid: ([0-9a-f]{32}), type: 2\}\n', re.M)


def drop_engine_overrides(text, remapped_models, engine):
    """Remove every m_Materials index override that puts the engine material on a model whose
    meta remaps its engine by name. Returns (text, number removed)."""
    removed = 0

    def fix(m):
        nonlocal removed
        if m.group(1) in remapped_models and m.group(2) == engine:
            removed += 1
            return ''
        return m.group(0)

    return MODIFICATION.sub(fix, text), removed


# ------------------------------------------------------------------ the run

def plan():
    """{path: new text} for every file whose text this script owns, plus a report."""
    engine = guid_of(ENGINE_MATERIAL)
    customization_guids = script_guids()
    models = {}
    for meta in glob.glob(os.path.join(ROOT, 'Assets', '_Models', '**', '*.fbx.meta'), recursive=True):
        rel = os.path.relpath(meta, ROOT).replace(os.sep, '/')
        models[guid_of(rel[:-5])] = rel[:-5]

    out, report = {}, []
    prefabs = sorted(os.path.relpath(p, ROOT).replace(os.sep, '/')
                     for p in glob.glob(os.path.join(ROOT, VESSEL_PREFABS)))
    used = set()
    for prefab in prefabs:
        for g in re.findall(r'm_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})', read(prefab)):
            if g in models:
                used.add(g)

    remapped = set()
    for g in sorted(used, key=lambda k: models[k]):
        fbx = models[g]
        names = fbx_material_names(fbx)
        if not any(is_engine_role(n) for n in names):
            continue
        remapped.add(g)
        meta = read(fbx + '.meta')
        new = remap_engine(meta, names, engine)
        out[fbx + '.meta'] = new
        if new != meta:
            report.append('%s: remap %s to the engine material' % (fbx, [n for n in names if is_engine_role(n)]))

    for prefab in prefabs:
        text = read(prefab)
        new, blocks = wire_customization(text, customization_guids, engine)
        new, removed = drop_engine_overrides(new, remapped, engine)
        if not blocks:
            continue
        out[prefab] = new
        if new != text:
            report.append('%s: %d VesselCustomization wired, %d engine index override(s) removed' % (prefab, blocks, removed))
    return out, report


def self_test():
    engine = 'e' * 32
    head = '--- !u!114 &5\nMonoBehaviour:\n  m_Script: {fileID: 11500000, guid: %s, type: 3}\n' % ('a' * 32)
    domain = '  _domainReplacesMaterials:\n  - {fileID: 2100000, guid: %s, type: 2}\n' % ('d' * 32)
    tail = '--- !u!114 &6\nMonoBehaviour:\n  m_Script: {fileID: 11500000, guid: %s, type: 3}\n' % ('b' * 32)
    want = '  _engineMaterials:\n  - ' + engine_ref(engine) + '\n'
    for before in ('', '  _engineMaterials: []\n'):
        wired, n = wire_customization(head + domain + before + tail, {'a' * 32}, engine)
        assert n == 1 and wired == head + domain + want + tail, wired
        assert wire_customization(wired, {'a' * 32}, engine)[0] == wired, 'not idempotent'
    extra = '  _engineMaterials:\n  - {fileID: 2100000, guid: %s, type: 2}\n' % ('f' * 32)
    kept, _n = wire_customization(head + domain + extra + tail, {'a' * 32}, engine)
    assert kept == head + domain + extra + '  - ' + engine_ref(engine) + '\n' + tail, 'an authored entry is kept'
    assert wire_customization(head + domain + tail, set(), engine)[1] == 0, 'another script is left alone'

    meta = ('  externalObjects:\n'
            '  - first:\n      type: UnityEngine:Material\n      assembly: UnityEngine.CoreModule\n      name: Body\n'
            '    second: {fileID: 2100000, guid: %s, type: 2}\n'
            '  - first:\n      type: UnityEngine:Material\n      assembly: UnityEngine.CoreModule\n      name: Window\n'
            '    second: {fileID: 2100000, guid: %s, type: 2}\n  materials:\n' % ('1' * 32, '2' * 32))
    mapped = remap_engine(meta, ['Domain', 'Body', 'Window', 'Engine'], engine)
    assert mapped.index('name: Body') < mapped.index('name: Engine') < mapped.index('name: Window'), mapped
    assert remap_engine(mapped, ['Engine'], engine) == mapped, 'remap not idempotent'
    assert remap_engine(meta, ['Body', 'Window'], engine) == meta, 'a model with no engine is left alone'
    assert is_engine_role('N.005') and is_engine_role('Engine') and not is_engine_role('Material.012')

    override = ("    - target: {fileID: 7, guid: %s,\n        type: 3}\n      propertyPath: 'm_Materials.Array.data[3]'\n"
                '      value: \n      objectReference: {fileID: 2100000, guid: %s, type: 2}\n')
    keep = override % ('c' * 32, '3' * 32)
    text = override % ('c' * 32, engine) + keep
    dropped, removed = drop_engine_overrides(text, {'c' * 32}, engine)
    assert removed == 1 and dropped == keep, dropped
    assert drop_engine_overrides(text, set(), engine)[1] == 0, 'an un-remapped model keeps its override'
    print('self-test: ok')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='fail on drift, write nothing')
    ap.add_argument('--self-test', action='store_true')
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0

    out, report = plan()
    drift = [p for p, t in out.items() if t != read(p)]
    for line in report:
        print(('DRIFT ' if args.check else 'write ') + line)
    if args.check:
        if drift:
            print('author_engine_flare_assets: %d file(s) drifted; run without --check to write them' % len(drift))
            return 1
        print('author_engine_flare_assets: %d files checked, no drift' % len(out))
        return 0
    for path in drift:
        with open(os.path.join(ROOT, path), 'w', encoding='utf-8', newline='') as f:
            f.write(out[path])
    print('author_engine_flare_assets: %d file(s) written, %d checked' % (len(drift), len(out)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
