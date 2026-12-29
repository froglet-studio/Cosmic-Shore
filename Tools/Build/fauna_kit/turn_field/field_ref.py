#!/usr/bin/env python3
"""Write Tools/Build/shapeshifter_harness/turn_field_reference.json for bar B24: two of the bench's trajectories (a
wander and a jostled one, sim.py at 30 Hz, body length 1), the turn history z the bench makes at chosen frames
(feats.py zfeat), the weights A each field (and each single-matrix twin, fit_matrix.py) makes of it, phi at a few feature rows and the offsets they give.

    python3 Tools/Build/fauna_kit/turn_field/field_ref.py
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '../shapeshifter/turns_lab'))
from sim import trajectory
from feats import zfeat

t = np.tanh
def phi(W, f): return (t(t(f @ W['p1'] + W['b1']) @ W['p2'] + W['b2'])) @ W['p3'] + W['b3']
def A(W, z, M, zmax): return (t(np.clip(z, -zmax, zmax) @ W['z1']) @ W['z2'])

out = {'trajectories': [], 'fields': []}
rng = np.random.default_rng(3)
feats = np.concatenate([rng.uniform(-0.5, 0.5, (6, 3)), rng.uniform(0, 1.2, (6, 1)), rng.uniform(0, 0.6, (6, 1)), rng.integers(0, 2, (6, 1))], 1).astype(np.float32)
for kind, seed in (('wander', 201), ('jostle', 202)):
    tr = trajectory(seed, kind=kind); Z = zfeat(tr)
    frames = [5, 40, 120, len(Z) - 1]
    out['trajectories'].append({'kind': kind, 'X': tr['X'].round(7).tolist(), 'R': [r.round(7).ravel().tolist() for r in tr['R']],
                                'frames': frames, 'Z': [Z[f].tolist() for f in frames]})
for name in ('balanced', 'smooth', 'balanced-matrix', 'smooth-matrix'):
    twin = name.endswith('-matrix')
    d = json.load(open(os.path.join(HERE, f"field_{name.replace('-matrix', '')}.json"))); M = d['M']
    if twin: tw = json.load(open(os.path.join(HERE, f"field_{name.replace('-', '_')}.json")))
    W = {}
    hid = len(d['W']['b1']); hz = len(d['W']['z1']) // 48
    W['p1'] = np.array(d['W']['p1']).reshape(6, hid); W['b1'] = np.array(d['W']['b1'])
    W['p2'] = np.array(d['W']['p2']).reshape(hid, hid); W['b2'] = np.array(d['W']['b2'])
    W['p3'] = np.array(d['W']['p3']).reshape(hid, M); W['b3'] = np.array(d['W']['b3'])
    W['z1'] = np.array(d['W']['z1']).reshape(48, hz); W['z2'] = np.array(d['W']['z2']).reshape(hz, 6 * M)
    zmax = np.array(d['zmax'])
    rows = []
    for tr in out['trajectories']:
        for z in tr['Z']:
            if twin: a = np.clip(np.array(z), -zmax, zmax) @ np.array(tw['Wz'], np.float64).reshape(48, 6 * M)   # the single-matrix twin
            else: a = A(W, np.array(z), M, zmax)
            ph = phi(W, feats.astype(np.float64))
            w = (a[:3 * M].reshape(3, M) @ ph.T).T; dd = (a[3 * M:].reshape(3, M) @ ph.T).T; p = feats[:, :3].astype(np.float64)
            th = np.sqrt((w ** 2).sum(1, keepdims=True) + 1e-12); k = w / th
            off = p * np.cos(th) + np.cross(k, p) * np.sin(th) + k * (k * p).sum(1, keepdims=True) * (1 - np.cos(th)) - p + dd
            rows.append({'A': a.tolist(), 'offsets': off.tolist()})
    out['fields'].append({'name': name, 'phi': phi(W, feats.astype(np.float64)).tolist(), 'rows': rows})
out['features'] = feats.tolist()
p = os.path.abspath(os.path.join(HERE, '../../shapeshifter_harness/turn_field_reference.json'))
json.dump(out, open(p, 'w')); print('wrote', p, os.path.getsize(p) // 1024, 'KB')
