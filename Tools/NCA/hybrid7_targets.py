"""Seven animals in the hybrid rule's common grid (22x44x44, seed cell 11,22,22).

The incumbent three (lizard, whale, jelly: the frames h1 trained on) plus the four natural animals of
the field-boids targets (humpback = mass, porcupinefish = charge, sea nettle = space, emperor
dragonfly = time; /mnt/project-files/field-boids/hifi-targets/natural/<kind>_R0.5.npy, 16 phases).
Natural phases are taken every other one (8 frames, the incumbent's clock), axes mapped from
(X head, Y up, Z side) to the grid's (D, H, W) so the long axis lies in W, and placed so the
densest point of frame 0 (alpha blurred by a 5-voxel box) lands on the seed cell.

Genome codes are DENSE: three channels, each animal a corner of the unit cube, so the incumbent's
one-hot codes are unchanged and every new animal sits where two or three of them mix.

    python3 Tools/NCA/hybrid7_targets.py --out /mnt/project-files/hybrid3d/h7/targets.npz
"""
import argparse
import numpy as np

GRID = (22, 44, 44)
SEED_AT = (11, 22, 22)
NAT = "/mnt/project-files/field-boids/hifi-targets/natural/{}_R0.5.npy"
INCUMBENT = "/mnt/project-files/hybrid3d/h1/frames.npy"
# name, source, genome code, axis permutation of (X, Y, Z) -> (D, H, W)
FORMS7 = [
    ("lizard", None, (1, 0, 0), None),
    ("whale", None, (0, 1, 0), None),
    ("jelly", None, (0, 0, 1), None),
    ("humpback", "mass", (1, 1, 0), (1, 2, 0)),
    ("dragonfly", "time", (1, 0, 1), (1, 2, 0)),
    ("nettle", "space", (0, 1, 1), (0, 2, 1)),     # long axis (tentacles) into W: no sense of up
    ("puffer", "charge", (1, 1, 1), (1, 2, 0)),
]


def box_blur(a, r=2):
    out = a.copy()
    for ax in range(a.ndim):
        c = np.cumsum(np.pad(out, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)]), axis=ax)
        hi = np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax)
        lo = np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)
        out = hi - lo
    return out


def build():
    inc = np.load(INCUMBENT).astype(np.float32)
    frames, seeds = [], []
    for i, (name, src, code, perm) in enumerate(FORMS7):
        if src is None:
            frames.append(inc[i]); continue
        a = np.load(NAT.format(src)).astype(np.float32)[::2]            # [8, X, Y, Z, 4]
        a = np.transpose(a, (0,) + tuple(p + 1 for p in perm) + (4,))
        b = box_blur(a[0, ..., 3])
        c = np.unravel_index(np.argmax(b), b.shape)
        g = np.zeros((8,) + GRID + (4,), np.float32)
        src_lo = [max(0, c[k] - SEED_AT[k]) for k in range(3)]
        dst_lo = [max(0, SEED_AT[k] - c[k]) for k in range(3)]
        n = [min(a.shape[k + 1] - src_lo[k], GRID[k] - dst_lo[k]) for k in range(3)]
        g[:, dst_lo[0]:dst_lo[0] + n[0], dst_lo[1]:dst_lo[1] + n[1], dst_lo[2]:dst_lo[2] + n[2]] = \
            a[:, src_lo[0]:src_lo[0] + n[0], src_lo[1]:src_lo[1] + n[1], src_lo[2]:src_lo[2] + n[2]]
        lost = 1 - g[..., 3].sum() / a[..., 3].sum()
        print(f"{name:10s} seed-source {c} lost alpha {lost:.4f}")
        assert lost < 0.01, name
        frames.append(g)
    return np.stack(frames), np.array([f[2] for f in FORMS7], np.float32), [f[0] for f in FORMS7]


def thicken(frames, names, which, gain=2.5, grow=0):
    """Faint thin animals (dragonfly wings, nettle tentacles) are cheap to lose: an empty grid scores almost as well.
    Make them solid: a (2*grow+1)^3 max filter, then alpha (and premultiplied colour) times gain, capped at 1."""
    from scipy.ndimage import maximum_filter
    out = frames.copy()
    for i, n in enumerate(names):
        if n not in which:
            continue
        for t in range(out.shape[1]):
            f = out[i, t]
            f = np.stack([maximum_filter(f[..., c], size=2 * grow + 1) for c in range(4)], -1) if grow else f
            k = np.minimum(gain, 1.0 / np.maximum(f[..., 3:4], 1e-6))
            out[i, t] = f * k
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--sheet", default=""); ap.add_argument("--thicken", default="")
    a = ap.parse_args()
    fr, codes, names = build()
    if a.thicken:
        fr = thicken(fr, names, a.thicken.split(","))
    np.savez_compressed(a.out, frames=fr.astype(np.float16), codes=codes, names=np.array(names))
    for n, f in zip(names, fr):
        print(n, "cells/frame", [int((k[..., 3] > 0.1).sum()) for k in f])
    if a.sheet:
        import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from nca3d import render
        from PIL import Image
        rows = [np.concatenate([render(f[k], px=120) for k in (0, 2, 4, 6)], 1) for f in fr]
        Image.fromarray((np.concatenate(rows, 0) * 255).astype(np.uint8)).save(a.sheet)
