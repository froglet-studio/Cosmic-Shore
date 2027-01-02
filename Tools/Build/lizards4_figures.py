#!/usr/bin/env python3
"""Four lizards: a chameleon, a frilled lizard, a thorny devil and a Komodo dragon."""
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


def four_ways_to_be_a_lizard(seed=0):
    """Four lizards, two over two: a chameleon on a branch with its curled tail and turret eye; a frilled lizard with its frill
    thrown open; a thorny devil covered in spikes; and a Komodo dragon, long and heavy with its forked tongue out."""
    f = Figure()
    # chameleon
    ox, oy = -56.0, 44.0
    chain(f, ((ox - 40, oy - 14, 0), (ox, oy - 11, 0), (ox + 42, oy - 15, 0)), 5.4, 4.6, "branch", 6.0, step=6.0)
    beast(f, ox, oy, ((-24, 2), (-22, 16), (-8, 26), (8, 25), (18, 30), (27, 38), (31, 28), (42, 18), (43, 12), (32, 8), (20, 6), (12, 0), (-10, -2)), "arched back and casque", (29, 19), 6.0, 3.6)
    f.plate(at(ox + 29, oy + 19, 5), NEAR, UP, (5.6, 5.0, 5.6), "turret eye")
    chain(f, [(ox - 26 - 15 * math.sin(a) * (1 - 0.085 * a), oy - 14 + 15 * math.cos(a) * (1 - 0.085 * a), 4) for a in [0.42 * i for i in range(20)]], 5.6, 2.2, "curled tail", 4.0, step=4.0)
    for x, z in ((-13, 6), (13, -6), (-6, -6), (18, 6)):
        chain(f, ((ox + x, oy + 1, z), (ox + x + 5, oy - 4, z), (ox + x, oy - 11, z)), 4.6, 5.0, "gripping leg", 3.6, step=4.0)
    # frilled lizard, side on and up on its hind legs
    ox, oy = 50.0, 18.0
    strip(f, ox, oy, "sand")
    beast(f, ox, oy, ((-16, 22), (-12, 34), (-2, 46), (6, 58), (12, 62), (18, 54), (12, 40), (4, 26), (-6, 18)), "body leaning up")
    beast(f, ox, oy, ((10, 60), (12, 70), (22, 74), (34, 70), (42, 68), (26, 62), (38, 54), (28, 54), (16, 54)), "head with open jaws", (22, 68), 3.4, 3.0, 5.0)
    for i in range(11):
        a = math.radians(62 + 25 * i)
        if 75 < (62 + 25 * i) < 320:
            chain(f, ((ox + 13 + 9 * math.cos(a), oy + 64 + 9 * math.sin(a), -3), (ox + 11 + 32 * math.cos(a), oy + 64 + 32 * math.sin(a), -5)), 5.0, 9.0, "rib of the wide frill", 2.6, step=4.4)
    chain(f, ((ox - 12, oy + 24, 0), (ox - 28, oy + 14, 0), (ox - 46, oy + 8, 0)), 8.0, 2.4, "long tail", 4.4, step=4.8)
    for x, z in ((-8, 6), (0, -6)):
        chain(f, ((ox + x, oy + 24, z), (ox + x + 10, oy + 17, z), (ox + x + 2, oy + 5, z), (ox + x + 12, oy + 4, z)), 6.4, 3.0, "bent hind leg", 4.0, step=4.2)
    chain(f, ((ox + 11, oy + 46, 5), (ox + 20, oy + 38, 7)), 3.6, 2.4, "small arm", 3.0, step=4.2)
    # thorny devil
    ox, oy = -56.0, -74.0
    strip(f, ox, oy, "sand")
    legs(f, ox, oy, (-16, -10, 12, 18), 16, 4.6)
    beast(f, ox, oy, ((-25, 18), (-22, 28), (-8, 34), (8, 33), (16, 30), (26, 33), (36, 28), (37, 22), (28, 18), (14, 15), (-10, 14)), "low broad body", (29, 26), 3.4, 3.2)
    for i in range(12):
        t = i / 11
        x = -24 + 55 * t
        y = 30 + 5 * math.sin(math.pi * min(1.0, t * 1.4)) - 1.5 * t
        chain(f, ((ox + x, oy + y, 0), (ox + x - 3, oy + y + 12, 0)), 4.4, 1.6, "thorn along the back", 3.0, step=4.0)
        if i % 2 == 0 and i < 9:
            chain(f, ((ox + x + 3, oy + 26, 6), (ox + x, oy + 33, 12)), 3.4, 1.6, "thorn on the side", 2.6, step=3.6)
    chain(f, ((ox - 24, oy + 21, 0), (ox - 38, oy + 23, 0), (ox - 48, oy + 32, 0)), 6.0, 3.0, "tail", 4.4, step=4.6)
    for i in range(4):
        x, y = ox - 28 - 5 * i, oy + 24 + (i * i) * 0.8
        chain(f, ((x, y, 0), (x + 1, y + 9, 0)), 3.0, 1.4, "thorn on the tail", 2.6, step=4.0)
    # Komodo dragon
    ox, oy = 52.0, -72.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-22, 14), (-20, 26), (-6, 32), (10, 30), (20, 32), (32, 34), (44, 28), (46, 22), (34, 20), (22, 17), (8, 11), (-10, 10)), "heavy low body", (34, 28), 3.6, 3.4)
    chain(f, ((ox - 20, oy + 20, 0), (ox - 36, oy + 15, 0), (ox - 52, oy + 7, 0)), 9.0, 3.0, "heavy tail", 5.0, step=4.8)
    for x, z in ((-14, 6), (-6, -6), (14, 6), (22, -6)):
        chain(f, ((ox + x, oy + 15, z), (ox + x - 6, oy + 11, z), (ox + x - 2, oy + 4, z)), 6.0, 5.0, "bowed leg", 4.0, step=4.2)
    chain(f, ((ox + 46, oy + 24, 1), (ox + 54, oy + 24, 1)), 2.0, 2.0, "tongue", 2.0, step=4.0)
    for v in (-1, 1):
        chain(f, ((ox + 55, oy + 24, 1), (ox + 61, oy + 24 + 5 * v, 1)), 1.8, 1.4, "fork of the tongue", 2.0, step=3.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysToBeALizard": (four_ways_to_be_a_lizard, "Four lizards: a chameleon, a frilled lizard, a thorny devil and a Komodo dragon.", "One hides, one bluffs, one is not worth eating, and one is the reason. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
