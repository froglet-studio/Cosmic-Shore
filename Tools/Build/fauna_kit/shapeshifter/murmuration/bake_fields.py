#!/usr/bin/env python3
"""Bake every colony's mimic-murmuration target and recipe into the game's bank.

    python3 Tools/Build/fauna_kit/shapeshifter/murmuration/bake_fields.py [--src DIR] [--check]

Reads g_<key>.json (the colony's solid shape per phase and its stations, made from the game's own library by the lab's
build_giant.py / export_page.py) and settings_<key>.json (its learned recipe: the colony's own when it beat the balanced
recipe on held-out swarms, else the balanced one) from DIR (default /mnt/project-files/showcase-cell/murmuration, falling
back to the copies beside this file), and writes Assets/_SO_Assets/Shapeshifters/ShapeshifterMurmurationFields.bytes:
gzip of the layout ShapeshifterMurmuration.Bank.Parse reads. --check fails when the bank differs from what the sources make.
"""
import argparse, base64, glob, gzip, io, json, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../../../..'))
OUT = os.path.join(ROOT, 'Assets/_SO_Assets/Shapeshifters/ShapeshifterMurmurationFields.bytes')
MAGIC, VERSION = 0x464D5353, 1
SPINE = 5.0        # the spine guide's radius in voxels (the lab's SPINE=5: a tube along the stations members follow)
# A built field holds 4 blur levels and their local maxima, one byte a voxel each, at every phase: 8 bytes a voxel-phase.
# Above this many voxel-phases a colony keeps every other phase (down to 12), then halves its grid (a 2x2x2 block is solid
# when any voxel of it is), so no field costs the game more than about 56 MB while it is built.
BUDGET = 7_000_000


def s_(b, v):
    v = v.encode('utf-8'); b.write(struct.pack('<i', len(v))); b.write(v)


def bake(src):
    keys = sorted(os.path.basename(p)[2:-5] for p in glob.glob(os.path.join(src, 'g_*.json')))
    b = io.BytesIO(); b.write(struct.pack('<iii', MAGIC, VERSION, len(keys))); rows = []
    for key in keys:
        g = json.load(open(os.path.join(src, f'g_{key}.json')))
        sp = os.path.join(src, f'settings_{key}.json')
        if not os.path.exists(sp): sp = os.path.join(src, 'recipe_balanced.json')
        settings = json.load(open(sp))
        D, H, W = g['dims']; K = g['K']
        packed = base64.b64decode(g['occ'])
        if len(packed) != K * ((D * H * W + 7) // 8): sys.exit(f'{key}: shape is {len(packed)} bytes, expected {K * ((D * H * W + 7) // 8)}')
        st = sorted(g['stations'], key=lambda s: s['P'][0][0])       # school.js makeField: sorted along the body at phase 0
        h, area = g['h'], g['area']; P = np.array([s['P'] for s in st], dtype=np.float64)    # [stations, K, 3] grid units
        occ = np.unpackbits(np.frombuffer(packed, np.uint8).reshape(K, -1), axis=1)[:, :D * H * W].reshape(K, D, H, W).astype(bool)
        thin = []
        while D * H * W * K > BUDGET:
            if K > 12: occ = occ[::2]; P = P[:, ::2]; K = occ.shape[0]; thin.append('phases/2'); continue
            pad = [(0, x % 2) for x in occ.shape[1:]]
            occ = np.pad(occ, [(0, 0)] + pad); k_, d, hh, w = occ.shape
            occ = occ.reshape(k_, d // 2, 2, hh // 2, 2, w // 2, 2).any(axis=(2, 4, 6)); D, H, W = occ.shape[1:]
            P = P / 2.0; h *= 2.0; thin.append('grid/2')
        packed = np.packbits(occ.reshape(K, -1), axis=1).tobytes()
        s_(b, key); b.write(struct.pack('<iiiifff', D, H, W, K, h, area, SPINE / (2 ** thin.count('grid/2'))))
        b.write(struct.pack('<i', len(st)))
        for k in range(K):
            for j in range(len(st)): b.write(struct.pack('<fff', *P[j, k]))
        names = sorted(settings)
        b.write(struct.pack('<i', len(names)))
        for n in names: s_(b, n); b.write(struct.pack('<f', float(settings[n])))
        b.write(struct.pack('<i', len(packed))); b.write(packed)
        rows.append((key, g.get('tier'), f'{W}x{H}x{D}', K, round(h, 2), len(st), 'own' if os.path.basename(sp).startswith('settings_') else 'balanced', ' '.join(thin) or '-'))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode='wb', compresslevel=9, mtime=0) as z: z.write(b.getvalue())
    return out.getvalue(), rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src', default='/mnt/project-files/showcase-cell/murmuration'); ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    src = a.src if os.path.isdir(a.src) and glob.glob(os.path.join(a.src, 'g_*.json')) else None
    if src is None:
        if a.check:
            print(f'SKIP - the sources ({a.src}) are not on this machine; the bank was not re-derived'); return 0
        sys.exit(f'no g_<key>.json in {a.src}')
    data, rows = bake(src)
    for r in rows: print('  %-16s tier %s  grid %-11s K %2d  voxel %6.2f u  stations %2d  recipe %-8s thinned %s' % r)
    if a.check:
        old = open(OUT, 'rb').read() if os.path.exists(OUT) else b''
        if old != data: print(f'FAIL - {os.path.relpath(OUT, ROOT)} differs from what {src} makes: run bake_fields.py'); return 1
        print(f'OK - {len(rows)} colonies match'); return 0
    open(OUT, 'wb').write(data)
    print(f'wrote {os.path.relpath(OUT, ROOT)}: {len(rows)} colonies, {len(data) // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
