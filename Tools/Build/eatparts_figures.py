#!/usr/bin/env python3
"""Four plants and the part we eat: a carrot's root, asparagus stems, a cabbage's leaves and an artichoke's bud."""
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

def finish_your_plate():
    """Four plants and the part of each that we eat, two over two, a line of soil under them: a carrot, a root; asparagus, thick stems coming up like spears with scales at the tip; a cabbage, leaf wrapped over leaf round a
    heart; and a globe artichoke, a flower bud of pointed scales on a tall stem."""
    f = Figure()
    # carrot
    ox, oy = -54.0, 44.0
    for x0, x1 in ((-44, -13), (13, 44)):
        n = 5
        for i in range(n):
            f.plate(at(ox + x0 + (x1 - x0) * (i + 0.5) / n, oy + 12), UP, RIGHT, (16.0, 5.0, 5.8), "soil")
    for j in range(9):
        r = 11.5 * (1 - j / 10.5) ** 0.8
        n = max(4, round(TAU * r / 6.4))
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(ox, oy + 13 - 5.8 * j) + o * r, W.unit(o - UP * 0.15), UP, (TAU * r / n * 0.92, 3.0, 5.2), "carrot")
    chain(f, ((ox, oy - 38, 0), (ox + 1, oy - 52, 0)), 2.4, 1.4, "tip of the root", 2.4, step=5.0)
    for a, L in ((128, 40), (108, 48), (88, 52), (68, 48), (50, 40)):
        q = math.radians(a)
        P = [(ox + L * t * math.cos(q), oy + 17 + L * t * math.sin(q)) for t in (0, 0.33, 0.66, 1.0)]
        chain(f, [(x, y, 0) for x, y in P], 2.4, 1.8, "stalk of the leaf", 2.4, step=5.4)
        for t in (0.5, 0.68, 0.86, 1.0):
            for s in (-1, 1):
                e = W.unit(RIGHT * math.cos(q + 0.9 * s) + UP * math.sin(q + 0.9 * s))
                f.plate(at(ox + L * t * math.cos(q), oy + 17 + L * t * math.sin(q), 1) + e * 4.6, NEAR, e, (2.8, 2.0, 7.4), "feathery leaf")
    # asparagus
    ox, oy = 54.0, 44.0
    strip(f, ox, oy - 34, "soil", 74.0)
    for x, h, z in ((-27, 62, 3), (-9, 88, -3), (9, 74, 4), (26, 50, -3)):
        chain(f, ((ox + x, oy - 31, z), (ox + x + 1, oy - 31 + 0.5 * h, z), (ox + x, oy - 31 + h, z)), 7.4, 8.4, "thick stem", 7.0, step=5.6)
        for k, y in enumerate((0.22, 0.42, 0.6)):
            s = 1 if k % 2 else -1
            f.plate(at(ox + x + s * 2.4, oy - 31 + h * y, z + 5), W.unit(NEAR + RIGHT * s * 0.4), W.unit(UP + RIGHT * 0.25 * s), (4.4, 2.4, 8.0), "scale on the stem")
        for k, (w, yy) in enumerate(((11.0, 0), (11.6, 5), (9.6, 10), (6.6, 15))):
            for s in (-1, 1):
                f.plate(at(ox + x + s * w * 0.27, oy - 29 + h + yy, z + 1.5 * (k % 2)), W.unit(NEAR + RIGHT * s * 0.4), W.unit(UP - RIGHT * s * 0.22), (w * 0.5, 5.0, 6.6), "scale at the tip")
        f.plate(at(ox + x, oy - 9 + h, z), NEAR, UP, (3.4, 4.0, 5.6), "point of the spear")
    # cabbage
    ox, oy = -54.0, -54.0
    strip(f, ox, oy - 34, "soil", 92.0)
    chain(f, ((ox, oy - 31, 0), (ox, oy - 20, 0)), 9.0, 10.0, "stump", 8.0, step=5.0)
    for i in range(80):
        v = 1 - 2 * (i + 0.5) / 80
        q = i * 2.39996
        c = math.sqrt(1 - v * v)
        n = RIGHT * c * math.cos(q) + UP * v + NEAR * c * math.sin(q)
        f.plate(at(ox, oy + 5) + n * 21.0, W.unit(n + UP * 0.12), W.unit(np.cross(n, UP) + UP * 0.02), (8.4, 3.0, 8.4), "heart of the cabbage")
    for s in (-1, 1):
        for R, h, z in ((31, 25, 3), (41, 15, 7)):
            P = [(ox + s * 5, oy - 20, z), (ox + s * 0.72 * R, oy - 14, z), (ox + s * R, oy + 0.3 * h, z), (ox + s * (R + 3), oy + h, z), (ox + s * (R + 9), oy + h - 5, z)]
            chain(f, P, 15.0, 9.0, "open outer leaf", 3.4, step=5.6)
    # artichoke
    ox, oy = 54.0, -54.0
    strip(f, ox, oy - 34, "soil", 74.0)
    chain(f, ((ox, oy - 31, 0), (ox + 1, oy - 12, 0), (ox, oy + 2, 0)), 6.4, 6.4, "tall stem", 6.0, step=5.4)
    for s in (-1, 1):
        S = [(ox + s * 3, oy - 26), (ox + s * 18, oy - 14), (ox + s * 34, oy - 12), (ox + s * 42, oy - 18)]
        chain(f, [(x, y, 0) for x, y in S], 3.4, 2.4, "rib of the leaf", 3.0, step=5.4)
        for k, (x, y) in enumerate(S[1:]):
            for d in (-1, 1):
                e = W.unit(RIGHT * s * 0.6 + UP * d)
                f.plate(at(x, y) + e * 5.4, NEAR, e, (4.4, 2.0, 8.4), "jagged leaf")
    for j in range(6):
        r = (13, 18.5, 19.5, 17, 12, 6)[j]
        n = (7, 9, 9, 8, 6, 4)[j]
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n + 0.35
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            tilt = (0.9, 0.35, 0.0, -0.35, -0.6, -0.8)[j]
            e = W.unit(UP + o * tilt)
            c = at(ox, oy + 6 + 6.6 * j) + o * r
            f.plate(c, W.unit(o - UP * tilt), e, (TAU * r / n * 0.92, 3.4, 9.0), "fleshy scale")
            f.plate(c + e * 6.4 + o * 1.2, W.unit(o - UP * tilt), e, (TAU * r / n * 0.42, 3.0, 5.4), "point of the scale")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FinishYourPlate": (finish_your_plate, "Four plants and the part we eat: a carrot's root, asparagus stems, a cabbage's leaves and an artichoke's bud.", "The plant had other plans for all four. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
