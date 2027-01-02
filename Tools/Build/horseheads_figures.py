#!/usr/bin/env python3
"""Four horses' heads and their moods: ears pricked, ears flat with teeth bared, top lip curled up, and asleep with its lip hanging."""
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




def watch_the_ears(seed=0):
    """Four horses' heads side on, facing right, two above two, and what each is saying: interested, both ears pricked
    forward; angry, ears flat back and teeth bared; something smells, nose up and its top lip curled right over; and
    asleep, eye shut, ears out sideways and its lower lip hanging."""
    f = Figure()

    def head(ox, oy, lean, eye=True):
        c, s = math.cos(lean), math.sin(lean)

        def t(x, y, z=0.0):
            return at(ox + c * x - s * y, oy + s * x + c * y, z)
        pts = [(-6, 16), (8, 14), (26, 2), (42, -8), (47, -14), (45, -22), (38, -24), (28, -19), (14, -16), (4, -20), (-8, -14), (-10, 2)]
        shape(f, [(c * x - s * y, s * x + c * y) for x, y in pts], ox, oy, 1.0, "head", 6.0, 3.5, holes=((c * 9 - s * 5, s * 9 + c * 5, 3.0),) if eye else ())
        if eye:
            f.plate(t(9, 5, 2), NEAR, UP, (2.6, 2.6, 2.6), "eye")
        else:
            bar(f, t(4, 5, 10), t(15, 1, 10), 2.0, 2.0, "shut eye", 5.0)
        return t

    def neck(ox, oy, a, b, c, d):
        shape(f, (a, b, c, d), ox, oy, 1.0, "neck", 7.0, 4.0)

    def mane(p0, p1, n, out):
        for i in range(n):
            q = i / (n - 1)
            x, y = p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q
            bar(f, at(x, y), at(x + out[0], y + out[1]), 4.0, 3.0, "mane", 4.8)
    # interested
    ox, oy = -58.0, 70.0
    t = head(ox, oy, 0.0)
    neck(ox, oy, (-10, 14), (2, -20), (-10, -56), (-46, -50))
    mane((ox - 15, oy + 13), (ox - 50, oy - 42), 7, (-9, 1))
    for x in (-4, 5):
        bar(f, t(x, 19), t(x + 8, 34), 5.0, 4.0, "ear", 4.8)
    # angry
    ox, oy = 48.0, 66.0
    t = head(ox, oy, 0.30)
    neck(ox, oy, (-12, 8), (4, -20), (-12, -52), (-46, -34))
    mane((ox - 16, oy + 10), (ox - 50, oy - 28), 6, (-7, 5))
    for y in (17, 23):
        bar(f, t(-4, y), t(-22, y + 3), 4.4, 4.0, "ear", 4.8)
    for i in range(4):                                                    # teeth and open jaw
        f.plate(t(30 + 4.6 * i, -24 + 1.0 * i, 3), NEAR, UP, (3.4, 4.0, 4.4), "tooth")
    bar(f, t(16, -23), t(42, -33), 4.6, 6.0, "jaw", 5.0)
    # lip curled
    ox, oy = -62.0, -66.0
    t = head(ox, oy, 0.72)
    neck(ox, oy, (-14, 6), (8, -20), (0, -50), (-38, -46))
    mane((ox - 18, oy + 7), (ox - 43, oy - 38), 6, (-9, 2))
    for y in (18, 24):
        bar(f, t(-6, y), t(-14, y + 13), 4.4, 4.0, "ear", 4.8)
    chain(f, [tuple(np.array([float(t(x, y) @ RIGHT), float(t(x, y) @ UP), 2.0])) for x, y in ((46, -8), (54, -2), (52, 8), (45, 7))], 6.0, 4.6, "curled lip", 7.0, step=4.4)
    for i in range(3):
        f.plate(t(50, -13 - 4.4 * i, 3), NEAR, UP, (4.4, 4.0, 3.6), "tooth")
    # asleep
    ox, oy = 52.0, -56.0
    t = head(ox, oy, -0.62, eye=False)
    neck(ox, oy, (-8, 16), (-6, -14), (-22, -54), (-52, -42))
    mane((ox - 14, oy + 17), (ox - 56, oy - 34), 7, (-7, 5))
    bar(f, t(-6, 20), t(-20, 24), 5.0, 4.0, "ear", 4.8)
    bar(f, t(2, 20), t(12, 28), 5.0, 4.0, "ear", 4.8)
    chain(f, [tuple(np.array([float(t(x, y) @ RIGHT), float(t(x, y) @ UP), 2.0])) for x, y in ((36, -26), (45, -30), (50, -27))], 5.0, 4.0, "hanging lip", 6.0, step=4.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WatchTheEars": (watch_the_ears, "Four horses' heads and their moods: ears pricked, ears flat with teeth bared, top lip curled up, and asleep with its lip hanging.", "Ask before you pat the second one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
