#!/usr/bin/env python3
"""Four with their arms on their heads: a nautilus, a cuttlefish, a squid and an octopus."""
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


def feet_on_the_head(seed=0):
    """The four kinds of animal with feet on their heads, two over two: a nautilus in its coiled shell, a cuttlefish with a frill
    all round, a squid like an arrow with two long arms, and an octopus with eight curling ones."""
    f = Figure()
    # nautilus
    ox, oy = -52.0, 40.0
    pts = []
    for i in range(44):
        a = 0.235 * i
        r = 5.5 * math.exp(0.165 * a)
        pts.append((ox - 4 + r * math.cos(a + 2.1), oy + 4 + r * math.sin(a + 2.1), 0))
    chain(f, pts, 2.4, 6.0, "coil of the shell", 6.0, step=4.6)
    for i in range(11):
        a = 0.235 * (17 + 2.2 * i)
        r1 = 5.5 * math.exp(0.165 * a); r0 = 5.5 * math.exp(0.165 * (a - TAU))
        c, s = math.cos(a + 2.1), math.sin(a + 2.1)
        chain(f, ((ox - 4 + (r0 + 2) * c, oy + 4 + (r0 + 2) * s, 0), (ox - 4 + (r1 - 3) * c, oy + 4 + (r1 - 3) * s, 0)), 2.4, 2.4, "wall between rooms", 3.0, step=4.4)
    a = 0.235 * 43
    ex, ey = pts[-1][0], pts[-1][1]
    orb(f, ex - 2, ey - 9, 4, 6.0, "eye", 4.0)
    for i in range(7):
        b = math.radians(-60 + 17 * i)
        chain(f, ((ex + 4, ey - 6 - i * 0.6, 3), (ex + 4 + 13 * math.cos(b), ey - 6 + 13 * math.sin(b), 3), (ex + 4 + 21 * math.cos(b - 0.3), ey - 6 + 21 * math.sin(b - 0.3), 3)), 2.8, 1.8, "thin arm", 2.6, step=4.4)
    # cuttlefish
    ox, oy = 40.0, 38.0
    body = [(27 * math.cos(a) - 8, 12.5 * math.sin(a)) for a in [TAU * i / 26 for i in range(26)]]
    shape(f, body, ox, oy, 1.0, "broad body", 2.0, 3.4)
    for i in range(30):
        a = math.radians(38 + 284 * i / 29)
        w = 3.0 if i % 2 else -1.0
        chain(f, ((ox - 8 + 28 * math.cos(a), oy + 14 * math.sin(a), 0), (ox - 8 + 33 * math.cos(a), oy + 21 * math.sin(a), w)), 3.6, 3.0, "frill all round", 2.4, step=4.0)
    beast(f, ox, oy, ((17, -9), (17, 9), (28, 10), (32, 4), (32, -4), (28, -10)), "head", (25, 2), 4.4, 3.2, 3.0)
    for i in range(5):
        v = i - 2
        chain(f, ((ox + 32, oy + 2.6 * v, 2), (ox + 42, oy + 3.4 * v, 3), (ox + 51, oy + 2.4 * v - 3, 2)), 3.2, 1.8, "short arm", 2.8, step=4.4)
    # squid
    ox, oy = -40.0, -36.0
    beast(f, ox, oy, ((-46, 0), (-30, 9), (-8, 11), (10, 9), (18, 7), (26, 6), (26, -6), (18, -7), (10, -9), (-8, -11), (-30, -9)), "arrow of a body", (20, 1), 3.8, 3.4)
    for s in (-1, 1):
        shape(f, ((-46, 0), (-32, 21), (-22, 10), (-30, 6)), ox, oy, 1.0, "pointed fin", -2.0, 3.0) if s > 0 else shape(f, ((-46, 0), (-32, -21), (-22, -10), (-30, -6)), ox, oy, 1.0, "pointed fin", -2.0, 3.0)
    for i in range(5):
        v = i - 2
        chain(f, ((ox + 26, oy + 2.2 * v, 2), (ox + 38, oy + 3.6 * v, 3), (ox + 47, oy + 4.6 * v, 2)), 2.8, 1.6, "arm", 2.6, step=4.4)
    for s in (-1, 1):
        chain(f, ((ox + 27, oy + 6 * s, 0), (ox + 44, oy + 15 * s, 0), (ox + 62, oy + 13 * s, 0)), 2.2, 2.2, "long arm", 2.2, step=4.6)
        chain(f, ((ox + 62, oy + 13 * s, 0), (ox + 71, oy + 11 * s, 0)), 5.4, 4.0, "club at the end", 3.0, step=4.2)
    # octopus
    ox, oy = 60.0, -44.0
    beast(f, ox, oy, ((-13, 0), (-18, 14), (-14, 28), (0, 34), (14, 28), (18, 14), (13, 0), (0, -5)), "round bag of a head", (7, 7), 4.4, 3.4)
    for i in range(8):
        u = i - 3.5
        x1 = 9.0 * u
        curl = 1 if u > 0 else -1
        chain(f, ((ox + 3.0 * u, oy - 3, 3), (ox + 0.72 * x1, oy - 16, 6), (ox + x1, oy - 28 + 2.2 * abs(u), 4), (ox + x1 + 7 * curl, oy - 30 + 3.0 * abs(u), 3), (ox + x1 + 8 * curl, oy - 22 + 3.0 * abs(u), 3)), 5.4, 2.0, "curling arm", 3.6, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FeetOnTheHead": (feet_on_the_head, "Four with their arms on their heads: a nautilus, a cuttlefish, a squid and an octopus.", "Only one of them still carries the house. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
