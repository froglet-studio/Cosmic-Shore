#!/usr/bin/env python3
"""Four seed pods letting go: a poppy's pepper pot, a pea pod, a milkweed with its silk and a cranesbill springing open."""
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

def everybody_out():
    """Four seed pods letting go, two above two: a poppy's round pot tipped over and shaking seeds from the holes under its lid; a pea pod split down its seam with the peas in a row;
    a milkweed pod gaping while its seeds float away on silk; and a cranesbill's beak springing open, its strips curled up from the middle post and seeds flying."""
    f = Figure()
    # poppy pot on a bent stalk
    ox, oy = -55.0, 48.0
    ax = W.unit(RIGHT * 0.62 + UP * 0.78)
    u = W.unit(np.cross(ax, NEAR))
    c = at(ox - 4, oy + 8)
    for j in range(7):
        t = -21 + 7 * j
        r = 21 * math.sqrt(max(0.06, 1 - (t / 25.0) ** 2))
        n = max(5, round(TAU * r / 8.0))
        for i in range(n):
            q = TAU * i / n
            o = u * math.cos(q) + NEAR * math.sin(q)
            if j == 6 and i % 2:
                continue
            f.plate(c + ax * t + o * r, W.unit(o + ax * t / 30), ax, (TAU * r / n * 0.88, 3.4, 6.4), "ribbed pot")
    for i in range(12):
        q = TAU * i / 12
        o = u * math.cos(q) + NEAR * math.sin(q)
        f.plate(c + ax * 31 + o * 12, ax, o, (6.0, 4.0, 16.0), "lid like a crown")
    chain(f, ((ox - 20, oy - 13, 0), (ox - 28, oy - 26, 0), (ox - 26, oy - 44, 0)), 5.0, 4.4, "stalk", 5.0, step=5.2)
    for x, y in ((33, 30), (40, 18), (29, 15), (36, 4), (44, -4), (30, -8), (39, -18)):
        f.plate(at(ox + x, oy + y), NEAR, UP, (4.0, 4.0, 4.0), "seed shaken out")
    # pea pod
    ox, oy = 55.0, 48.0
    q = math.radians(16)
    T = lambda P: [(x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q)) for x, y in P]
    rim(f, [(ox + x, oy + y) for x, y in T([(-46, 0), (-34, 11), (-16, 15), (6, 16), (26, 13), (40, 7), (48, 0), (40, -7), (26, -13), (6, -16), (-16, -15), (-34, -11)])], "open pod", 5.0, 9.0)
    for k in range(6):
        x, y = T([(-30 + 12.4 * k, 0)])[0]
        orb(f, ox + x, oy + y, 2, (4.4, 5.4, 6.0, 6.0, 5.4, 4.2)[k], "pea", 3.4)
    P = T([(-47, 0), (-56, 1)])
    chain(f, [(ox + x, oy + y, 0) for x, y in P], 5.0, 4.4, "stalk", 4.6, step=4.6)
    for s in (-1, 1):
        P = T([(-47, 3 * s), (-41, 14 * s), (-30, 20 * s)])
        chain(f, [(ox + x, oy + y, 3) for x, y in P], 5.0, 2.4, "sepal", 3.0, step=4.6)
    # milkweed
    ox, oy = -55.0, -54.0
    for s in (-1, 1):
        chain(f, ((ox - 14, oy - 32, 0), (ox - 14 + s * 13 - 2, oy - 18, 0), (ox - 14 + s * 15 - 4, oy - 2, 0), (ox - 14 + s * 8 - 6, oy + 14, 0), (ox - 14 + s * 2 - 8, oy + 26, 0) if s < 0 else (ox - 12, oy + 22, 0)), 9.0, 4.0, "half of the pod", 9.0, step=5.2)
    for j in range(5):
        for i in range(-1, 2):
            f.plate(at(ox - 15 + 5.4 * i, oy - 18 + 6.4 * j, 2), W.unit(NEAR + RIGHT * 0.3 * i), UP, (4.8, 3.0, 5.6), "seeds packed like scales")
    chain(f, ((ox - 14, oy - 37, 0), (ox - 14, oy - 48, 0)), 5.0, 4.4, "stalk", 5.0, step=4.8)
    for x, y, a in ((12, 4, 60), (30, 26, 40), (36, -8, 75)):
        f.plate(at(ox + x, oy + y), NEAR, UP, (5.6, 3.0, 8.0), "flat seed")
        for k in range(7):
            b = math.radians(a + 90 / 6 * (k - 3) * 1.5 + 20)
            e = RIGHT * math.cos(b) + UP * math.sin(b)
            f.plate(at(ox + x, oy + y + 4) + e * 12, NEAR, e, (1.8, 1.8, 14.0), "silk")
    # cranesbill
    ox, oy = 55.0, -52.0
    chain(f, ((ox, oy - 44, 0), (ox, oy - 34, 0)), 5.0, 5.0, "stalk", 4.4, step=5.0)
    chain(f, ((ox, oy - 27, 0), (ox, oy + 4, 0), (ox, oy + 44, 0)), 9.0, 3.0, "middle post", 6.0, step=5.0)
    for s in (-1, 1):
        for y0, r0, w in ((22, 13.0, 7.0),):
            P = [(ox + s * 5, oy + y0, 0), (ox + s * 14, oy + y0 + 3, 0)]
            for k in range(22):
                t = k / 21
                b = math.radians(90 - 470 * t)
                r = r0 * (1 - 0.66 * t)
                P.append((ox + s * (18 + r * math.cos(b) + 4), oy + y0 - 8 + r * math.sin(b), 0))
            chain(f, P, w, 2.8, "strip curled back", 6.0, step=4.4)
    for x, y in ((-40, 24), (-47, 4), (-36, -14), (-20, -28), (18, -30), (34, -16), (46, 2), (41, 24)):
        f.plate(at(ox + x, oy + y), NEAR, W.unit(RIGHT * x + UP * y), (4.6, 4.0, 6.6), "seed flying")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EverybodyOut": (everybody_out, "Four seed pods letting go: a poppy's pepper pot, a pea pod, a milkweed with its silk and a cranesbill springing open.", "One shakes, one splits, one floats and one goes off like a spring. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
