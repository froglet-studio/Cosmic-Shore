#!/usr/bin/env python3
"""The skeleton of a kangaroo sat up on its long feet, with a tail as stout as a leg."""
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


def third_leg(seed=0):
    """A kangaroo's skeleton from the side, facing right, sat up: a small long skull held up, a curved neck and back, a
    short chest, small arms bent before it with fingers, broad hips with two small prongs in front, enormous folded back
    legs on very long flat feet, and a thick tail of big beads lying along the ground behind."""
    f = Figure()
    skull = ((30, 100), (38, 112), (52, 114), (68, 104), (82, 94), (80, 88), (62, 90), (44, 92))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 3.0, 3.5, holes=((52, 104, 4.2),))
    chain(f, ((40, 89, 0), (60, 85, 0), (77, 86, 0)), 4.0, 3.0, "jaw", 4.0, step=4.8)
    S = backbone(f, ((32, 96), (28, 84), (20, 72), (12, 58), (2, 40), (-12, 20), (-26, 0), (-36, -20), (-44, -40), (-56, -62), (-72, -84), (-92, -96), (-120, -102)), 6.0, 5.0, 6.2, lambda q: 7.0 if 0.2 < q < 0.62 else 0.0)
    for i, (x, y) in enumerate(S):                                        # the tail is as thick as a leg
        if y < -44.0:
            w = 10.4 - 5.0 * (i - 26) / max(1.0, len(S) - 26.0)
            f.plate(at(x, y, 4.0), NEAR, W.unit(at(-1.0, -0.5)), (w, w, 5.0), "tail")
    for i in range(8):                                                    # ribs, for an upright chest
        x, y = S[5 + i]
        L = 30.0 - 1.2 * (i - 3) ** 2
        for g in (-1.0, 1.0):
            chain(f, ((x + 3, y - 2, 4), (x + 0.45 * L, y - 0.05 * L, 4 + 12 * g), (x + 0.9 * L, y - 0.34 * L, 4 + 8 * g), (x + L, y - 0.5 * L, 4 + 2 * g)), 2.6, 2.0, "rib", 2.8, step=5.2)
    chain(f, ((26, 60, 14), (36, 40, 18)), 4.4, 4.0, "upper arm", 4.4, step=5.0)
    chain(f, ((37, 37, 18), (60, 44, 18)), 3.8, 3.4, "forearm", 4.0, step=5.0)
    for x, y in ((73, 52), (76, 46), (75, 40), (71, 35)):
        bar(f, at(62.0, 44.0, 18.0), at(x, y, 18.0), 2.2, 2.6, "finger", 4.8)
    shape(f, ((-42, -6), (-28, -4), (-20, -22), (-26, -44), (-38, -52), (-46, -34)), 0.0, 0.0, 1.0, "hip", 7.0, 3.8)
    for g in (-1.0, 1.0):
        bar(f, at(-20.0, -38.0, 4.0 + 5.0 * g), at(-4.0, -24.0 + 3 * g, 4.0 + 5.0 * g), 3.0, 3.0, "pouch bone", 5.0)
    for dx, z in ((0.0, 15.0), (-9.0, -9.0)):
        chain(f, ((-28 + dx, -36, z), (18 + dx, -36, z)), 8.0, 7.4, "thigh", 7.0, step=5.4)
        f.plate(at(22.0 + dx, -37.0, z), NEAR, UP, (9.4, 9.0, 9.4), "knee")
        chain(f, ((20 + dx, -45, z), (-24 + dx, -98, z)), 6.6, 5.6, "shin", 6.4, step=5.4)
        chain(f, ((-32 + dx, -105, z), (10 + dx, -109, z)), 7.4, 6.0, "long foot", 6.0, step=5.4)
        chain(f, ((13 + dx, -109, z), (44 + dx, -108, z)), 5.6, 3.2, "great toe", 5.0, step=5.4)
        chain(f, ((13 + dx, -113, z), (30 + dx, -114, z)), 3.0, 2.4, "side toe", 4.0, step=5.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThirdLeg": (third_leg, "The skeleton of a kangaroo sat up on its long feet, with a tail as stout as a leg.", "It walks on five. It only hops on two. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
