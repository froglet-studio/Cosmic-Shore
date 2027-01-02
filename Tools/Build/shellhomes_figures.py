#!/usr/bin/env python3
"""Four that carry their house: a hermit crab, a nautilus, a box turtle half shut and a scallop swimming."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def never_locked_out():
    """Four that carry their house, two over two: a hermit crab leaning out of a borrowed spiral shell, one claw bigger than the other; a nautilus afloat, its striped coil above and a bunch of arms below one round eye;
    a box turtle half shut, head and front feet looking out between two domes; and a scallop swimming, two ribbed fans open with a row of eyes along the edge."""
    f = Figure()
    # hermit crab
    ox, oy = -55.0, 50.0
    strip(f, ox, oy - 34, "sand", 88.0)
    for j in range(7):
        t = j / 6
        cx, cy = ox - 8 - 26 * t, oy - 2 + 28 * t
        r = 21 * (1 - t) ** 0.8 + 2.4
        n = max(5, round(TAU * r / 7.2))
        ax = W.unit(RIGHT * -26 + UP * 28)
        u = W.unit(np.cross(ax, NEAR))
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n
            o = u * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(cx, cy) + o * r, W.unit(o + ax * 0.4), ax, (TAU * r / n * 0.9, 4.0, 6.0), "whorl of the shell")
    for (p, w0, w1, part) in ((((10, -8), (20, -4), (28, -9)), 7.0, 8.0, "big arm"), (((8, -16), (18, -20), (24, -28)), 4.4, 4.4, "small arm")):
        chain(f, [(ox + x, oy + y, 5) for x, y in p], w0, w1, part, 5.0, step=5.0)
    for v in (-1, 1):
        chain(f, ((ox + 29, oy - 9 + 2 * v, 5), (ox + 36, oy - 8 + 6 * v, 5), (ox + 44, oy - 9 + 2.4 * v, 5)), 7.4, 3.0, "big claw", 6.0, step=4.2)
        chain(f, ((ox + 4 + 8 * v, oy - 20, -3), (ox + 6 + 12 * v, oy - 30, -3)), 3.4, 2.2, "walking leg", 3.0, step=4.8)
    for x, y in ((14, 6), (21, 5)):
        chain(f, ((ox + x - 3, oy - 2, 2), (ox + x, oy + y + 2, 2)), 2.2, 2.0, "eye stalk", 2.2, step=4.4)
        f.plate(at(ox + x, oy + y + 6, 2), NEAR, UP, (4.2, 4.2, 4.2), "eye")
    chain(f, ((ox + 16, oy - 3, 0), (ox + 32, oy + 10, 0), (ox + 46, oy + 11, 0)), 1.6, 1.2, "feeler", 1.6, step=5.4)
    # nautilus
    ox, oy = 55.0, 52.0
    P = []
    for i in range(70):
        q = math.radians(-28) + TAU * 1.75 * i / 69
        r = 36 * math.exp(-1.35 * i / 69 * 1.75) + 0.5
        P.append((ox - 6 + r * math.cos(q), oy + 6 + r * math.sin(q), 0))
    for i in range(0, 38):
        x, y, _ = P[i]
        q = math.atan2(y - oy - 6, x - ox + 6)
        e = RIGHT * math.cos(q) + UP * math.sin(q)
        f.plate(at(x, y), NEAR, e, (5.6, 12.0, 15.0 if i % 3 else 21.0), "stripe of the shell")
    chain(f, P[34:], 12.0, 4.0, "inner coil", 9.0, step=5.2)
    beast(f, ox, oy, ((14, -10), (18, 2), (30, 4), (38, -4), (36, -16), (24, -20)), "hood and face", (27.0, -7.0), 4.4, 3.0, 1.0)
    for k in range(7):
        a = math.radians(-72 + 15 * k)
        x0, y0 = ox + 30 + 5 * math.cos(a), oy - 14 + 5 * math.sin(a)
        L = 20 + 3 * (k % 2)
        chain(f, ((x0, y0, 2 * (k % 3)), (x0 + 0.6 * L * math.cos(a), y0 + 0.6 * L * math.sin(a), 2 * (k % 3)), (x0 + L * math.cos(a - 0.25), y0 + L * math.sin(a - 0.25), 2 * (k % 3))), 2.8, 1.8, "arm", 2.6, step=4.8)
    # box turtle
    ox, oy = -55.0, -54.0
    strip(f, ox, oy - 30, "ground", 92.0)
    beast(f, ox, oy, ((-36, -2), (-32, 13), (-18, 26), (2, 29), (20, 21), (30, 7), (33, 0), (10, -2)), "high dome", None, 2.0, 4.0, 13.0)
    beast(f, ox, oy, ((-34, -10), (-26, -20), (-6, -23), (14, -21), (26, -14), (10, -9)), "lower shell", None, 2.0, 4.0, 13.0)
    beast(f, ox, oy, ((22, -12), (26, -2), (36, 2), (45, -1), (48, -8), (40, -12)), "head looking out", (38.0, -4.0), 2.4, 2.6, 1.0)
    for x, z in ((16, 7), (24, -6)):
        chain(f, ((ox + x, oy - 17, z), (ox + x + 7, oy - 26, z)), 7.0, 6.0, "front foot", 6.0, step=4.8)
    # scallop
    ox, oy = 55.0, -54.0
    hx, hy = ox - 34, oy + 2
    for a0, a1, part in ((8, 54, "upper fan"), (-54, -8, "lower fan")):
        for k in range(8):
            a = math.radians(a0 + (a1 - a0) * (k + 0.5) / 8)
            e = RIGHT * math.cos(a) + UP * math.sin(a)
            L = 62 + 5 * math.sin(math.pi * (k + 0.5) / 8)
            for t in range(9):
                r = 9 + (L - 9) * (t + 0.5) / 9
                f.plate(at(hx, hy, 5 * math.sin(math.pi * (k + 0.5) / 8) + (2.5 if k % 2 else 0)) + e * r, W.unit(NEAR + np.cross(NEAR, e) * (0.4 if k % 2 else -0.4)), e, (r * math.radians(5.4) + 1.0, 3.4, 5.8), part)
    for s in (-1, 1):
        f.plate(at(hx + 3, hy + 9 * s), NEAR, UP, (9.0, 5.0, 8.0), "ear of the shell")
    for s in (-1, 1):
        for k in range(8):
            r = 16 + 6.4 * k
            a = math.radians(4.0 * s)
            f.plate(at(hx + r * math.cos(a), hy + s * (1.4 + 0.075 * r), 6), NEAR, UP, (2.8, 2.8, 2.8), "one of its eyes")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverLockedOut": (never_locked_out, "Four that carry their house: a hermit crab, a nautilus, a box turtle half shut and a scallop swimming.", "The scallop has two hundred eyes and still bumps into things. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
