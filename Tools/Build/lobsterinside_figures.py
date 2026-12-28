#!/usr/bin/env python3
"""What is inside a lobster seen from above: a stomach with three teeth in it, a heart, and one gut straight down the tail."""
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




def teeth_in_the_stomach(seed=0):
    """What is inside a lobster, seen from above, head up: two great claws, one heavy and one slim, long feelers, eight legs
    and a ringed tail with its fan, all as outlines; and inside, a stomach right behind the eyes with three teeth in it, a
    heart behind that with vessels going out, and one gut straight down the tail."""
    f = Figure()
    for s in (-1.0, 1.0):
        k = 1.16 if s < 0 else 0.92
        chain(f, ((s * 17, 28, 0), (s * 34, 40, 0), (s * 44, 52, 0)), 6.0, 6.0, "arm", 7.0, step=5.2)
        ox, oy = s * 48, 56
        claw = ((0, 0), (12, 10), (17, 26), (12, 48), (6, 38), (2, 27), (-3, 40), (-10, 44), (-14, 28), (-10, 10))
        rim(f, [(ox + s * k * x, oy + k * y) for x, y in claw], "claw", 5.0, 8.0)
        chain(f, ((s * 7, 58, 0), (s * 15, 86, 0), (s * 24, 108, 0)), 2.6, 1.6, "feeler", 3.0, step=5.6)
        for i in range(4):
            y = 20 - 11 * i
            chain(f, ((s * 24, y, 0), (s * 44, y + 6 - 7 * i, 0), (s * 58, y - 6 - 9 * i, 0)), 3.6, 2.4, "leg", 4.0, step=5.6)
        orb(f, s * 9, 58, 3.0, 3.8, "eye")
    rim(f, ((-19, 24), (-15, 42), (-6, 54), (0, 62), (6, 54), (15, 42), (19, 24), (20, 0), (17, -22), (-17, -22), (-20, 0)), "shell", 4.6, 8.0)
    y = -26.0
    for i in range(6):                                                    # the tail, ring by ring
        w = 17.5 - 1.5 * i
        for s in (-1.0, 1.0):
            chain(f, ((s * w, y, 0), (s * (w + 1.5), y - 6, 0), (s * (w - 1), y - 9.6, 0)), 4.2, 4.2, "tail ring", 7.0, step=5.0)
            bar(f, at(s * w, y - 10), at(s * 4.5, y - 11), 2.0, 4.0, "tail ring", 5.6)
        y -= 11.0
    for d, L in ((-1.57, 20), (-1.12, 22), (-2.02, 22), (-0.70, 22), (-2.44, 22)):
        u, v = at(math.cos(d), math.sin(d)), at(-math.sin(d), math.cos(d))
        o = at(0, y + 2)
        for i in range(3):
            f.plate(o + u * (8 + 6.6 * i), NEAR, u, (5.0 + 2.2 * i, 4.0, 6.0), "tail fan")
    # inside
    n = 12
    rim(f, [(9.6 * math.cos(TAU * i / n), 36 + 10.4 * math.sin(TAU * i / n)) for i in range(n)], "stomach", 2.8, 5.0, 3.0, step=5.0)
    for d in (0.5, math.pi - 0.5, -math.pi / 2):
        f.plate(at(4.6 * math.cos(d), 36 + 5.0 * math.sin(d), 3), NEAR, at(math.cos(d), math.sin(d)), (4.0, 4.0, 4.6), "tooth in the stomach")
    shape(f, ((-7, 2), (-8, 11), (0, 15), (8, 11), (7, 2), (0, -4)), 0.0, 8.0, 1.0, "heart", 3.0, 3.3)
    for s in (-1.0, 1.0):
        bar(f, at(s * 9, 14, 3), at(s * 14, 26, 3), 1.8, 3.0, "vessel", 4.6)
    chain(f, ((0, 0, 3), (0, -40, 3), (0, -88, 3)), 3.4, 3.0, "gut", 4.0, step=5.6)
    lit(f, clear=6.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ChewsItTwice": (teeth_in_the_stomach, "What is inside a lobster seen from above: a stomach with three teeth in it, a heart, and one gut straight down the tail.", "Its teeth are in its stomach. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
