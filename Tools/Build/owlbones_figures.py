#!/usr/bin/env python3
"""The skeleton of an owl on its branch: a head that is nearly all eyes, and claws round the wood."""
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


def mostly_eyes(seed=0):
    """An owl's skeleton perched on a branch, from in front: a very broad skull that is nearly all two great round tubes
    for the eyes, a small hooked bill between, a long neck of many small beads, a keeled breastbone under ribs, wing bones
    folded down both sides, and two legs with strong hooked claws round the branch."""
    f = Figure()
    skull = ((0, 112), (22, 110), (36, 98), (38, 82), (28, 68), (10, 62), (-10, 62), (-28, 68), (-38, 82), (-36, 98), (-22, 110))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 2.0, 3.6, holes=((17, 87, 11.4), (-17, 87, 11.4)))
    for s in (-1.0, 1.0):                                                 # the eye tubes
        for z, R in ((8.0, 12.0), (13.0, 11.0)):
            for i in range(14):
                a = TAU * i / 14
                u = at(math.cos(a), math.sin(a))
                f.plate(at(17.0 * s, 87.0, z) + u * R, u, at(-math.sin(a), math.cos(a)), (4.2, 2.4, TAU * R / 14 * 0.9), "eye tube")
    chain(f, ((0, 84, 16), (0, 74, 22), (0, 60, 23), (0, 52, 18)), 11.0, 4.0, "bill", 6.0, step=4.6)
    for i in range(7):
        f.plate(at(2.4 * math.sin(i * 0.9), 56.0 - 5.2 * i, -2.0), NEAR, UP, (5.4, 5.4, 4.4), "neck bone")
    shape(f, ((0, 22), (13, 18), (15, 2), (11, -18), (0, -34), (-11, -18), (-15, 2), (-13, 18)), 0.0, -14.0, 1.0, "breastbone", 5.0, 3.6)
    bar(f, at(0.0, 4.0, 18.0), at(0.0, -44.0, 16.0), 3.0, 8.0, "keel", 5.0)
    for s in (-1.0, 1.0):
        chain(f, ((2 * s, 16, 8), (20 * s, 24, 4)), 4.4, 4.4, "collarbone", 4.4, step=4.8)
        orb(f, 24.0 * s, 24.0, 2.0, 4.6, "shoulder")
        for i in range(6):
            y = 8.0 - 7.0 * i
            chain(f, ((14 * s, y - 6, 6), ((23 - 0.4 * (i - 2) ** 2) * s, y - 2, -2), (12 * s, y + 3, -8)), 2.6, 2.2, "rib", 2.8, step=5.0)
        chain(f, ((27 * s, 20, 2), (41 * s, -22, 2)), 5.4, 5.0, "wing's arm", 5.0, step=5.2)
        orb(f, 42.0 * s, -26.0, 2.0, 4.2, "elbow")
        for g in (-2.4, 2.4):
            chain(f, (((46 + g) * s, -22, 4), ((46 + g) * s, 30, 4)), 3.0, 2.8, "wing's forearm", 3.8, step=5.2)
        f.plate(at(46.0 * s, 34.0, 4.0), NEAR, UP, (8.4, 6.0, 6.0), "wrist")
        chain(f, ((52 * s, 32, 4), (56 * s, -6, 4), (52 * s, -40, 4)), 5.0, 2.4, "wing's hand", 4.0, step=5.2)
        shape(f, ((4, -56), (16, -52), (18, -62), (8, -70)), 0.0, 0.0, 1.0, "hip", 2.0, 3.4, flip=s)
        chain(f, ((15 * s, -62, 4), (24 * s, -76, 8)), 5.4, 5.0, "shin", 5.0, step=5.0)
        chain(f, ((24 * s, -80, 8), (20 * s, -92, 8)), 5.0, 5.0, "foot bone", 5.0, step=5.0)
        for g in (-1.0, 0.0, 1.0):
            chain(f, (((20 + 3 * g) * s, -95, 9), ((20 + 8 * g) * s, -98, 13), ((20 + 9 * g) * s, -107, 14), ((20 + 8 * g) * s, -114, 9)), 3.8, 2.0, "claw", 4.0, step=4.6)
    for i in range(27):
        x = -86.0 + 6.6 * i
        f.plate(at(x, -106.0 + 0.04 * x, 0.0), NEAR, RIGHT, (10.0 + 1.4 * math.sin(1.7 * i), 10.0, 6.1), "branch")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MostlyEyes": (mostly_eyes, "The skeleton of an owl on its branch: a head that is nearly all eyes, and claws round the wood.", "There was no room left to turn them, so it turns the head. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
