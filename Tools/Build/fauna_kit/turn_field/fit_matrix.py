#!/usr/bin/env python3
"""Fit the SINGLE-MATRIX twin of each shipped turn field: the network A(z) = tanh(z W1) W2 replaced by one matrix,
A(z) = clip(z) Wz, on the same per-vertex basis phi (so a mesh baked for the field needs no new bake).

    python3 Tools/Build/fauna_kit/turn_field/fit_matrix.py

Why (audit 2026-12-19, /mnt/project-files/vertex-turns/audit/AUDIT.md): a least-squares linear map explains ~99.5% of
what each network outputs. The twin ships BESIDE the network, never instead of it: FaunaTurnTrial picks which one a
body uses, so the two can be compared in the game before anything is replaced. Bench (9 unseen bodies x 4 unseen
paths, slip vs rigid, lower is better): balanced 0.260x network / 0.273x matrix calm, 0.333x / 0.336x jostled with the
0.2 s steering smoothing the game runs; smooth 0.444x / 0.453x, 0.514x / 0.518x.

Data: the turns lab's own trajectories (turns_lab/sim.py; seeds 0-39, i.e. not the bench's held-out 200-203), wander
and jostled, each with and without the 0.2 s steering smoothing, at 30 Hz (52,800 samples). Writes
field_<name>_matrix.json next to the field (Wz row-major 48 x 6M, and the parent field's zmax); export_fields.py puts
both in the bank.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '../shapeshifter/turns_lab'))
from sim import trajectory
from feats import zfeat

ZDIM = 48
SEEDS = range(0, 40)
KINDS = (('wander', 0.0), ('jostle', 0.0), ('wander', 0.2), ('jostle', 0.2))


def history():
    Z = []
    for s in SEEDS:
        for kind, tau in KINDS:
            Z.append(zfeat(trajectory(s, kind=kind, tau=tau, head_smooth=tau > 0)))
    return np.concatenate(Z)


def network_A(d, Z):
    W = d['W']; M = d['M']; hz = len(W['z1']) // ZDIM
    z1 = np.array(W['z1']).reshape(ZDIM, hz); z2 = np.array(W['z2']).reshape(hz, 6 * M)
    return np.tanh(Z @ z1) @ z2


if __name__ == '__main__':
    Z = history()
    for name in ('balanced', 'smooth'):
        d = json.load(open(os.path.join(HERE, f'field_{name}.json')))
        zmax = np.array(d['zmax']); Zc = np.clip(Z, -zmax, zmax)
        A = network_A(d, Zc)
        Wz, *_ = np.linalg.lstsq(Zc, A, rcond=None)
        r2 = 1 - ((Zc @ Wz - A) ** 2).sum() / ((A - A.mean(0)) ** 2).sum()
        out = {'label': f'Single-matrix twin of the {name} field (least squares on {len(Z)} turn-history samples)',
               'of': name, 'M': d['M'], 'param': d['param'], 'r2': round(float(r2), 5),
               'Wz': [float(x) for x in Wz.astype(np.float32).ravel()], 'zmax': d['zmax']}
        p = os.path.join(HERE, f'field_{name}_matrix.json')
        json.dump(out, open(p, 'w')); print(f'{name}: R2 {r2:.4f} -> {os.path.relpath(p)}')
