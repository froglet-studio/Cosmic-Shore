#!/usr/bin/env python3
"""A cicada from above, its body cut open: two ribbed drum skins, a muscle to each, and a hollow room for the sound."""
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


def clicks_like_a_tin_lid():
    """How a cicada sings: a cicada very large from above, head up, blunt head with an eye at each corner, four clear wings held out to the sides as open edges with a few veins; its long body is cut open: just behind the wings a ribbed drum skin at each side, bent like a shield, a thick muscle running from each of them slantwise in to one point at the middle of the belly, and behind that the body quite empty, a hollow room; from each side wide curved lines of sound go out."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 50, *a, **k)
    # head and chest
    rim(f, [(-26, 44), (-22, 52), (-8, 56), (8, 56), (22, 52), (26, 44), (20, 38), (-20, 38)], "head", 4.2, 9.0, step=4.8)
    for s in (-1, 1):
        for a in range(6):
            u = TAU * a / 6
            f.plate(at(s * 29 + 4 * math.cos(u), 46 + 4 * math.sin(u), 2), NEAR, UP, (4.0, 8.0, 4.0), "eye")
        chain(f, ((s * 8, 58, 0), (s * 14, 68, 0)), 2.0, 1.4, "feeler", 3.0, step=4.2)
    shape(f, [(-22, 34), (22, 34), (25, 20), (22, 6), (-22, 6), (-25, 20)], 0, 0, 1.0, "chest", 6.0, 4.6)
    # body cut open
    P = [(-24, 2), (-27, -14), (-26, -34), (-20, -58), (-10, -80), (0, -92), (10, -80), (20, -58), (26, -34), (27, -14), (24, 2)]
    rim(f, P, "body cut open", 4.6, 11.0, step=5.4)
    for s in (-1, 1):
        for i in range(6):
            g = -0.9 + 0.36 * i
            f.plate(at(s * (16 + 6.0 * math.cos(g)), -13 + 13 * math.sin(g), 3), NEAR, UP * math.cos(g) - RIGHT * s * math.sin(g), (3.4, 9.0, 4.4), "ribbed drum skin")
        chain(f, ((s * 16, -13, 3), (s * 9, -20, 3), (s * 2.6, -31, 3)), 4.6, 7.0, "muscle of the drum", 6.0, step=3.7)
        # wings
        W1 = [(27, 30), (52, 26), (80, 2), (94, -30), (95, -44), (84, -42), (62, -22), (32, 10)]
        rim(f, [(s * x, y) for x, y in W1], "clear wing", 3.2, 4.0, step=5.2)
        chain(f, ((s * 34, 20, 0), (s * 64, -2, 0), (s * 88, -36, 0)), 2.0, 1.6, "vein", 2.4, step=5.2)
        chain(f, ((s * 56, 16, 0), (s * 60, -12, 0)), 1.8, 1.6, "vein", 2.4, step=5.2)
        W2 = [(32, 2), (52, -20), (66, -44), (62, -54), (48, -44), (34, -22)]
        rim(f, [(s * x, y) for x, y in W2], "hind wing", 2.8, 4.0, step=5.2)
        # sound
        for k, r in enumerate((20, 30, 40)):
            chain(f, [(s * (28 + r * math.cos(g)), -66 + r * math.sin(g), 0) for g in np.linspace(-0.85, 0.45, 7)], 2.8, 2.8, "sound", 3.0, step=4.8)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ClicksLikeATinLid": (clicks_like_a_tin_lid, "A cicada from above, its body cut open: two ribbed drum skins, a muscle to each, and a hollow room for the sound.", "Most of it is room. The rest is noise. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
