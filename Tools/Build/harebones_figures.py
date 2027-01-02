#!/usr/bin/env python3
"""The skeleton of a hare in full flight, its long back legs swinging past its front ones."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)




def ribs(f, spine, first, n, long, wide, lean=2.0, z0=4.0, w=2.6, taper=0.8):
    """A cage of ribs hung from the points of a backbone, both sides, longest a third of the way back."""
    for i in range(n):
        x, y = spine[first + i]
        L = long * (1.0 - taper * ((i - 0.35 * n) / n) ** 2)
        for g in (-1.0, 1.0):
            chain(f, ((x, y - 4, z0), (x - lean, y - 0.4 * L, z0 + wide * g), (x + lean, y - 0.8 * L, z0 + 0.8 * wide * g), (x + 2.5 * lean, y - L, z0 + 0.3 * wide * g)), w, w * 0.8, "rib", 2.8, step=5.4)


def backbone(f, pts, w0, w1, step=6.4, spike=None, z=4.0):
    """Bead after bead along a line of points; spike(q) is how long the spine on top of each bead is. Gives the beads."""
    out, carry = [], 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        s = carry
        while s < L:
            out.append((a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L, (b[0] - a[0]) / L, (b[1] - a[1]) / L))
            s += step
        carry = s - L
    for i, (x, y, dx, dy) in enumerate(out):
        q = i / max(1.0, len(out) - 1.0)
        w = w0 + (w1 - w0) * q
        f.plate(at(x, y, z), NEAR, at(dx, dy), (w, w, step * 0.86), "backbone")
        L = spike(q) if spike else 0.0
        if L > 2.0:
            ox, oy = (-dy, dx) if dx > 0 else (dy, -dx)
            bar(f, at(x + ox * w / 2, y + oy * w / 2, z), at(x + ox * (w / 2 + L) + (-0.3 * L if dx > 0 else 0.3 * L) * -1.0, y + oy * (w / 2 + L), z), 2.6, 2.8, "spine", 5.2)
    return [(x, y) for x, y, _, _ in out]


def already_gone(seed=0):
    """A hare's skeleton at full stretch over the grass, from the side, facing right: a small skull with two long front
    teeth and a big eye hole, two thin outlines of long ears laid back, a backbone bowed like a bridge, slim ribs, thin
    front legs reaching down ahead, and huge back legs swung forward past them; grass below."""
    f = Figure()
    skull = ((56, 44), (62, 56), (74, 60), (88, 52), (98, 40), (96, 34), (82, 36), (66, 38))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 2.0, 3.4, holes=((75, 50, 4.8),))
    for x in (95.0, 91.5):
        f.plate(at(x, 29.0), NEAR, UP, (2.6, 3.0, 8.0), "front tooth")
    chain(f, ((68, 32, 0), (80, 28, 0), (90, 26, 0)), 4.6, 3.0, "jaw", 4.0, step=4.6)
    for dy, z in ((0.0, 5.0), (12.0, -5.0)):
        e = ((64, 58 + dy * 0.3), (48, 72 + dy), (26, 84 + dy), (8, 86 + dy), (24, 74 + dy), (46, 62 + dy), (60, 53 + dy * 0.3))
        for a, b in zip(e, e[1:]):
            bar(f, at(a[0], a[1], z), at(b[0], b[1], z), 2.4, 2.8, "ear", 5.6)
    S = backbone(f, ((58, 44), (48, 36), (36, 32), (16, 38), (-8, 44), (-32, 42), (-52, 28), (-64, 10)), 5.6, 7.0, 6.0, lambda q: 7.0 if q > 0.2 else 0.0)
    ribs(f, S, 4, 9, 30.0, 11.0, -1.0, w=2.4, taper=0.9)
    shape(f, ((28, 34), (36, 30), (42, 8), (36, 6), (30, 18)), 0.0, 0.0, 1.0, "shoulder blade", 7.0, 3.4)
    shape(f, ((-50, 34), (-42, 26), (-54, 6), (-66, -2), (-70, 8), (-60, 24)), 0.0, 0.0, 1.0, "hip", 6.0, 3.5)
    chain(f, ((-68, 8, 4), (-78, 14, 4), (-84, 22, 4)), 4.0, 2.6, "scut", 4.0, step=4.6)
    for d, z in ((0.0, 11.0), (-12.0, -8.0)):
        chain(f, ((39 + d * 0.3, 4, z), (28 + d, -18, z)), 4.4, 4.0, "upper arm", 4.4, step=5.0)
        for g in (-1.8, 1.8):
            chain(f, ((29 + d + g, -23, z), (40 + d * 1.6 + g, -56, z)), 2.6, 2.4, "forearm", 3.4, step=5.0)
        chain(f, ((41 + d * 1.6, -60, z), (47 + d * 1.6, -78, z)), 4.0, 3.0, "paw", 4.0, step=5.0)
    for d, z in ((0.0, 14.0), (-13.0, -11.0)):
        chain(f, ((-58 + d * 0.3, 2, z), (-22 + d, -8, z)), 6.4, 5.8, "thigh", 6.0, step=5.2)
        f.plate(at(-18.0 + d, -9.0, z), NEAR, UP, (7.6, 7.4, 7.6), "knee")
        chain(f, ((-20 + d, -15, z), (-46 + d, -56, z)), 5.6, 4.6, "shin", 5.4, step=5.2)
        chain(f, ((-46 + d, -62, z), (-14 + d, -76, z), (8 + d, -82, z)), 5.6, 3.4, "long foot", 4.8, step=5.2)
    for i in range(24):
        x = -92.0 + 8.0 * i
        h = 11.0 + 6.0 * abs(math.sin(2.3 * i))
        bar(f, at(x, -99.0, 6.0 * (-1) ** i), at(x + 3.0 * math.sin(1.7 * i), -99.0 + h, 6.0 * (-1) ** i), 2.6, 2.6, "grass", 5.4)
    for i in range(29):
        f.plate(at(-95.0 + 6.8 * i, -102.0), UP, RIGHT, (16.0, 3.0, 6.3), "ground")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AlreadyGone": (already_gone, "The skeleton of a hare in full flight, its long back legs swinging past its front ones.", "You saw where it was. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
