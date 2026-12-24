#!/usr/bin/env python3
"""Write the learned turn fields the game reads (FaunaTurnField.Parse).

    python3 Tools/Build/fauna_kit/turn_field/export_fields.py [--check]

field_balanced.json is the vertex-turns lab's balanced rotation field (M 8, w_st 0.05), the one Garrett picked on
2026-12-17 ("the learned field balanced is perfect for the fauna"); field_smooth.json the same recipe retrained with a
ten times heavier jerk penalty on a mix with jostled turns (less jitter, stiffer: memory showcase-cell.md). Writes
Assets/_SO_Assets/Fauna Turn Fields/FaunaTurnFields.bytes: "FTFD", version, count, then per field its name, M, rotation
(1) or displacement (0), the network sizes and every weight (float32, row-major as the JSON holds them) and the
history's trained range (zmax). --check fails when the bank differs from what the JSON makes.

Version 2 (2026-12-20) adds each field's SINGLE-MATRIX twin after the two networks ("balanced-matrix",
"smooth-matrix", from fit_matrix.py): the same basis network (copied from its parent, so the same baked meshes serve
both) and hz = 0, which means A = clip(z) Wz with Wz 48 x 6M in place of the z1/z2 network. The networks keep their
indices 0 and 1, so FaunaTurnField.Choice is unchanged; FaunaTurnTrial picks a twin for comparison.
"""
import json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../../..'))
OUT = os.path.join(ROOT, 'Assets/_SO_Assets/Fauna Turn Fields/FaunaTurnFields.bytes')
FIELDS = [('balanced', 'field_balanced.json'), ('smooth', 'field_smooth.json')]
TWINS = [('balanced-matrix', 'field_balanced_matrix.json'), ('smooth-matrix', 'field_smooth_matrix.json')]
ZDIM = 48


def bank():
    b = bytearray(struct.pack('<iii', 0x44465446, 2, len(FIELDS) + len(TWINS)))
    for name, f in FIELDS:
        d = json.load(open(os.path.join(HERE, f))); W = d['W']; M = d['M']
        nin = len(W['p1']) // len(W['b1']); hid = len(W['b1']); hz = len(W['z1']) // ZDIM
        assert len(W['p2']) == hid * hid and len(W['p3']) == hid * M and len(W['z2']) == hz * 6 * M and len(d['zmax']) == ZDIM, name
        n = name.encode(); b += struct.pack('<i', len(n)) + n
        b += struct.pack('<iiiiii', M, 1 if d['param'] == 'rot' else 0, nin, hid, hz, ZDIM)
        for k in ('p1', 'b1', 'p2', 'b2', 'p3', 'b3', 'z1', 'z2'): b += struct.pack(f'<{len(W[k])}f', *W[k])
        b += struct.pack(f'<{ZDIM}f', *d['zmax'])
    for name, f in TWINS:
        t = json.load(open(os.path.join(HERE, f))); M = t['M']
        parent = json.load(open(os.path.join(HERE, f"field_{t['of']}.json")))['W']
        nin = len(parent['p1']) // len(parent['b1']); hid = len(parent['b1'])
        assert len(t['Wz']) == ZDIM * 6 * M and len(t['zmax']) == ZDIM, name
        n = name.encode(); b += struct.pack('<i', len(n)) + n
        b += struct.pack('<iiiiii', M, 1 if t['param'] == 'rot' else 0, nin, hid, 0, ZDIM)
        for k in ('p1', 'b1', 'p2', 'b2', 'p3', 'b3'): b += struct.pack(f'<{len(parent[k])}f', *parent[k])
        b += struct.pack(f'<{len(t["Wz"])}f', *t['Wz'])
        b += struct.pack(f'<{ZDIM}f', *t['zmax'])
    return bytes(b)


if __name__ == '__main__':
    data = bank()
    if '--check' in sys.argv:
        ok = os.path.exists(OUT) and open(OUT, 'rb').read() == data
        print(('OK - ' if ok else 'FAIL - ') + os.path.relpath(OUT, ROOT) + (' matches' if ok else ' differs: run export_fields.py'))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'wb').write(data); print(f'wrote {os.path.relpath(OUT, ROOT)} ({len(data) // 1024} KB, {len(FIELDS)} fields + {len(TWINS)} matrix twins)')
