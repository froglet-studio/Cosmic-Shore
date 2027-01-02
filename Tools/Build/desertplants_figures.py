#!/usr/bin/env python3
"""Four plants of the desert, none of them a cactus: a Joshua tree, a welwitschia, an ocotillo and an agave in flower."""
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

def not_one_cactus():
    """Four plants of the desert, two above two, each on a strip of sand: none a cactus: a Joshua tree, shaggy forked limbs each ending in a burst of daggers; a welwitschia, a woody bowl
    with long torn straps of leaf trailing to both sides and cones on stalks; an ocotillo, a fan of thin whips each with a flame of flower at its tip; and an agave, a rosette of thick pointed leaves with one tall branched flower stalk."""
    f = Figure()
    # Joshua tree
    ox, oy = -56.0, 50.0
    strip(f, ox, oy - 40, "sand", 54.0)
    limbs = (((0, -37), (-1, -20), (1, -6)), ((1, -6), (-10, 4), (-13, 16)), ((-13, 16), (-25, 21), (-30, 30)), ((-13, 16), (-8, 28), (-9, 38)), ((1, -6), (14, 2), (18, 13)), ((18, 13), (32, 15), (37, 25)), ((18, 13), (15, 25), (18, 37)))
    for k, P in enumerate(limbs):
        chain(f, [(ox + x, oy + y, 0) for x, y in P], (11.0, 8.0, 6.4, 6.4, 8.0, 6.4, 6.4)[k], (9.0, 7.0, 5.4, 5.4, 7.0, 5.4, 5.4)[k], "shaggy limb", 7.0, step=5.6)
        if k in (2, 3, 5, 6):
            x, y = P[-1]
            for a in range(-40, 221, 26):
                q = math.radians(a)
                e = RIGHT * math.cos(q) + UP * math.sin(q)
                f.plate(at(ox + x, oy + y + 4) + e * 8.6, NEAR, e, (2.6, 2.6, 11.0), "dagger leaf")
    # welwitschia
    ox, oy = 56.0, 50.0
    strip(f, ox, oy - 40, "sand", 66.0)
    for j, r in enumerate((11, 13, 11)):
        for i in range(10):
            q = TAU * (i + 0.5 * (j % 2)) / 10
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(ox, oy - 34 + 6.4 * j) + o * r, o, UP, (6.6, 3.6, 5.8), "woody bowl")
    for s in (-1, 1):
        for k, (h, z, far) in enumerate(((14, 9, 1.0), (22, 0, 0.86), (8, -9, 1.08))):
            P = [(ox + s * 11, oy - 18, z * 0.6), (ox + s * 20, oy - 18 + h, z), (ox + s * 32 * far, oy - 18 + 0.75 * h, z), (ox + s * 40 * far, oy - 26, z), (ox + s * 46 * far, oy - 35, z), (ox + s * 53 * far, oy - 33, z)]
            chain(f, P, 9.0, 4.0, "long torn strap", 3.0, step=5.6)
    for x, h in ((-7, 17), (-2, 23), (4, 20), (9, 15)):
        chain(f, ((ox + x * 0.7, oy - 18, 0), (ox + x * 1.3, oy - 18 + h, 0)), 2.2, 2.0, "stalk", 2.2, step=5.0)
        f.plate(at(ox + x * 1.4, oy - 13 + h), NEAR, UP, (5.4, 5.4, 9.0), "cone")
    # ocotillo
    ox, oy = -56.0, -58.0
    strip(f, ox, oy - 38, "sand", 54.0)
    for a, L, z in ((-38, 74, 4), (-27, 82, -5), (-15, 86, 6), (-4, 90, -3), (8, 88, 5), (20, 82, -5), (31, 80, 3), (42, 70, -3)):
        q = math.radians(a)
        P = [(ox + 0.08 * a + L * t * math.sin(q) * (0.72 + 0.28 * t), oy - 35 + L * t * math.cos(q * 0.9), z * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        chain(f, P, 3.4, 2.2, "thorny whip", 3.0, step=6.0)
        x, y, zz = P[-1]
        for k in (-1, 0, 1):
            e = W.unit(RIGHT * math.sin(q + 0.45 * k) + UP * math.cos(q + 0.45 * k))
            f.plate(at(x, y, zz) + e * 5.0, NEAR, e, (3.2, 3.2, 8.4), "flame of flowers")
    # agave
    ox, oy = 56.0, -58.0
    strip(f, ox, oy - 38, "sand", 62.0)
    for a in range(8, 173, 15):
        q = math.radians(a)
        L = 34 - 8 * abs(math.sin(q)) if a not in (83, 98) else 24
        z = 7 if (a // 15) % 2 else -7
        chain(f, ((ox + 4 * math.cos(q), oy - 35 + 3 * math.sin(q), z), (ox + 0.55 * L * math.cos(q), oy - 35 + 0.6 * L * math.sin(q), z), (ox + L * math.cos(q), oy - 35 + 1.12 * L * math.sin(q), z)), 9.0, 2.0, "thick pointed leaf", 5.0, step=5.4)
    chain(f, ((ox, oy - 30, 0), (ox, oy + 10, 0), (ox + 1, oy + 50, 0)), 5.0, 3.0, "tall flower stalk", 4.4, step=6.0)
    for i, y in enumerate((8, 17, 26, 35, 43)):
        L = 22 - 3.4 * i
        for s in (-1, 1):
            chain(f, ((ox + s * 2, oy + y, 0), (ox + s * L, oy + y + 5, 0)), 2.2, 2.0, "side branch", 2.2, step=5.0)
            for k in (-1, 0, 1):
                f.plate(at(ox + s * (L + 1.5) + 4.0 * k, oy + y + 9.0), NEAR, UP, (3.2, 4.0, 5.0), "cluster of flowers")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotOneCactus": (not_one_cactus, "Four plants of the desert, none of them a cactus: a Joshua tree, a welwitschia, an ocotillo and an agave in flower.", "People keep calling them cactuses. Nobody has said sorry yet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
