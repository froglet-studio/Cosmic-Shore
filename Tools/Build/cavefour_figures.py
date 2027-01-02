#!/usr/bin/env python3
"""Four that live in the dark of a cave: an olm, a blind fish, a cave cricket and a whip spider."""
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

def who_needs_windows():
    """Four animals that live in the dark of a cave, two over two, icicles of stone hanging from the roof across the top: an olm, a long pale newt with no eyes, a feathery gill behind its head and tiny legs; a blind fish, with smooth skin where its eye should be; a cave
    cricket, humped, with feelers far longer than itself; and a whip spider, flat and round, with folded thorny arms and long thin legs reaching out sideways."""
    f = Figure()
    for i in range(34):
        f.plate(at(-94 + 5.7 * i, 92 + 1.5 * math.sin(i * 1.3)), NEAR, RIGHT, (7.0, 12.0, 5.4), "roof of the cave")
    for x, h in ((-86, 22), (-70, 11), (-54, 16), (-22, 12), (-6, 34), (10, 18), (30, 10), (52, 15), (74, 11), (88, 25)):
        for i in range(max(2, round(h / 4.6))):
            q = i * 4.6 / h
            f.plate(at(x, 86 - 4.6 * i), NEAR, UP, (6.4 * (1 - q) + 1.4, 6.0, 4.4), "stone icicle")
    # olm
    ox, oy = -54.0, 36.0
    P = [(-34, 14), (-24, 16), (-8, 10), (8, 2), (22, 2), (32, 10), (28, 22), (18, 24)]
    m = 30
    pts = []
    for i in range(m + 1):
        q = i / m * (len(P) - 1); k = min(len(P) - 2, int(q)); u = q - k
        a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(len(P) - 1, k + 2)]
        pts.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)))
    for i in range(m):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0); q = i / m
        w = 9.0 if q < 0.12 else 7.0 if q < 0.62 else 8.6 * (1 - (q - 0.62) / 0.45)
        if i == 0: w = 6.0
        f.plate(at(ox + (x0 + x1) / 2, oy + (y0 + y1) / 2), NEAR, RIGHT * ((x1 - x0) / L) + UP * ((y1 - y0) / L), (w, 6.0, L * 0.94), "olm")
    for a in (62, 92, 122):
        a = math.radians(a)
        chain(f, ((ox - 22 + 5 * math.cos(a), oy + 20, 3), (ox - 22 + 15 * math.cos(a), oy + 20 + 11 * math.sin(a), 3)), 2.0, 1.6, "feathery gill", 3.0, step=3.6)
        for e in (-1, 1):
            f.plate(at(ox - 22 + 12 * math.cos(a) + 2.4 * e, oy + 20 + 8 * math.sin(a), 3), NEAR, W.unit(UP + RIGHT * e), (1.2, 2.0, 5.0), "feather of the gill")
    for x, y in ((-14, 7), (12, -4)):
        chain(f, ((ox + x, oy + y + 1, 3), (ox + x - 3, oy + y - 7, 3), (ox + x - 8, oy + y - 9, 3)), 2.4, 2.0, "tiny leg", 3.0, step=3.8)
    # blind fish
    ox, oy = 52.0, 38.0
    B = [(-34, 0), (-27, 9), (-12, 15), (6, 13), (22, 5), (30, 11), (38, 15), (35, 0), (38, -15), (30, -10), (22, -5), (6, -12), (-12, -13), (-27, -8)]
    shape(f, B, ox, oy, 1.0, "blind fish", 1.0, 3.4, holes=[(-29 + 1.2 * i, -2.0, 1.5) for i in range(6)] + [(-14, y, 1.5) for y in (-7, -4, -1, 2, 5, 8)])
    for i in range(5):
        f.plate(at(ox - 6 + 4.6 * i, oy + 17.5 - 1.6 * i), NEAR, W.unit(UP + RIGHT * 0.5), (1.8, 2.4, 8.4), "fin")
        if i < 3:
            f.plate(at(ox - 2 + 4.6 * i, oy - 16 + 1.4 * i), NEAR, W.unit(-UP + RIGHT * 0.6), (1.8, 2.4, 7.4), "fin")
    # cave cricket
    ox, oy = -52.0, -52.0
    B = [(-20, -4), (-22, 4), (-14, 14), (0, 19), (14, 15), (25, 3), (28, -7), (14, -8), (-6, -9)]
    shape(f, B, ox, oy, 1.0, "cricket", 1.0, 3.4, holes=[(-9, y, 1.5) for y in (-6, -3, 0, 3, 6, 9, 12)] + [(4, y, 1.4) for y in (-6, -3, 0, 3, 6, 9, 12, 15)] + [(-16, 3, 1.8)])
    chain(f, ((ox + 6, oy - 4, 5), (ox + 26, oy + 26, 5)), 5.4, 3.0, "great hind leg", 4.0, step=4.8)
    chain(f, ((ox + 26, oy + 26, 5), (ox + 40, oy - 28, 5), (ox + 33, oy - 30, 5)), 2.0, 1.8, "shin", 3.0, step=5.0)
    for x0, xk, x1 in ((-14, -24, -30), (-6, -8, -14)):
        chain(f, ((ox + x0, oy - 6, 4), (ox + xk, oy - 12, 4), (ox + x1, oy - 29, 4)), 1.8, 1.6, "front leg", 3.0, step=4.6)
    chain(f, [(ox - 20 - 1.6 * i + 0.62 * i * i * 0.6, oy + 6 + 7.6 * i - 0.34 * i * i, 3) for i in range(12)], 1.4, 1.0, "endless feeler", 2.0, step=5.0)
    chain(f, [(ox - 21 - 4.4 * i, oy + 5 + 3.6 * i - 0.5 * i * i, 2) for i in range(6)], 1.4, 1.0, "endless feeler", 2.0, step=5.0)
    # whip spider
    ox, oy = 50.0, -50.0
    shape(f, [(8.4 * math.cos(TAU * i / 14) * 1.25, 8 * math.sin(TAU * i / 14) + 6) for i in range(14)], ox, oy, 1.0, "front half of the whip spider", 2.0, 3.0)
    shape(f, [(10.5 * math.cos(TAU * i / 14), 12 * math.sin(TAU * i / 14) - 13) for i in range(14)], ox, oy, 1.0, "hind half of the whip spider", 2.0, 3.0)
    for s in (-1, 1):
        chain(f, ((ox + 6 * s, oy + 13, 2), (ox + 21 * s, oy + 20, 2), (ox + 8 * s, oy + 29, 2)), 3.6, 2.8, "thorny arm", 3.6, step=4.2)
        for q in (0.3, 0.55, 0.8):
            f.plate(at(ox + (21 - 13 * q) * s, oy + 20 + 9 * q - 3.6, 2), NEAR, UP, (1.2, 2.0, 4.6), "thorn")
        for y0, xk, yk, x1, y1 in ((8, 28, 14, 46, -8), (3, 29, -3, 44, -24), (-1, 24, -17, 34, -38)):
            chain(f, ((ox + 9 * s, oy + y0, 0), (ox + xk * s, oy + yk, 3), (ox + x1 * s, oy + y1, 0)), 2.2, 1.4, "long thin leg", 3.0, step=5.0)
        chain(f, ((ox + 9 * s, oy + 11, 1), (ox + 28 * s, oy + 27, 1), (ox + 43 * s, oy + 40, 1), (ox + 46 * s, oy + 20, 1)), 1.4, 0.9, "whip", 2.0, step=5.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhoNeedsWindows": (who_needs_windows, "Four that live in the dark of a cave: an olm, a blind fish, a cave cricket and a whip spider.", "None of them has ever complained about the view. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
