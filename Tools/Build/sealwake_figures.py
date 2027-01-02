#!/usr/bin/env python3
"""A seal at night with its eyes shut and its whiskers held forward, following the trail of whirls a small fish left in the water."""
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


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def follows_the_swirl():
    """How a seal finds a fish in the dark: at the right the seal swimming to the left, side on, round head, big eye shut to a line, long body, hind flippers together, and from its lip a fan of long whiskers held forward; far ahead of it at the upper left a small fish hurrying away, and between them the fish's trail in the water, two rows of whirls turning opposite ways, growing larger and looser toward the seal, the last of them just touching the whiskers; a thin moon over a line of waves."""
    f = Figure()
    S = [(8, -22), (4, -34), (10, -46), (24, -48), (40, -46), (62, -46), (84, -56), (100, -72), (112, -70), (104, -54), (114, -46), (102, -42), (88, -34), (68, -20), (46, -10), (28, -8), (16, -12)]
    S = [(x - 14, y) for x, y in S]
    rim(f, S, "seal", 4.8, 10.0, step=5.2)
    chain(f, ((4, -24, 4), (10, -26, 4), (15, -24, 4)), 2.4, 2.4, "shut eye", 3.6, step=3.6)
    f.plate(at(-9, -31, 3), NEAR, UP, (5.4, 7.0, 4.4), "nose")
    rim(f, [(26, -46), (22, -62), (30, -72), (38, -64), (38, -47)], "fore flipper", 3.2, 5.0, z=5, step=4.6)
    for i in range(7):
        g = 2.55 + 0.24 * i
        chain(f, ((-8 + 3 * math.cos(g), -37 + 3 * math.sin(g), 5), (-8 + 15 * math.cos(g), -37 + 15 * math.sin(g) + 1, 8), (-8 + 27 * math.cos(g + 0.10), -37 + 27 * math.sin(g + 0.10), 9)), 1.7, 1.1, "whisker", 2.2, step=4.6)
    # the fish far ahead
    F = [(-14, 0), (-7, 5), (3, 5), (9, 1.4), (17, 7), (17, -7), (9, -1.4), (3, -5), (-7, -5)]
    rim(f, [(-88 + a, 34 + b) for a, b in F], "fish", 3.2, 5.0, step=4.2)
    f.plate(at(-96, 35.5, 2), NEAR, UP, (2.8, 3.0, 2.8), "eye")
    # whirls, two rows
    for i in range(6):
        u = i / 5
        s = 1 if i % 2 else -1
        x, y = -60 + 34 * u, 28 - 44 * u + s * (5 + 7 * u)
        if i == 5:
            x, y = -42, -30
        r = 5.0 + 6.0 * u
        P = [(x + r * (1 - 0.075 * q) * math.cos(0.72 * q * s + 1.0), y + r * (1 - 0.075 * q) * math.sin(0.72 * q * s + 1.0), 2) for q in range(11)]
        chain(f, P, 2.0, 1.6, "whirl", 2.6, step=3.8)
    chain(f, [(x, 66 + 3.4 * math.sin(x / 9.0), 0) for x in range(-104, 104, 5)], 3.4, 3.4, "top of the water", 11.0, step=5.6)
    for i in range(11):
        g = 1.9 + 3.4 * i / 10
        w = 7.0 * math.sin(math.pi * (i + 0.6) / 11.2) + 1.6
        d = RIGHT * math.cos(g) + UP * math.sin(g)
        f.plate(at(56, 96) + d * (17 - w / 2), NEAR, np.cross(d, NEAR), (w, 5.0, 5.6), "thin moon")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FollowsTheSwirl": (follows_the_swirl, "A seal at night with its eyes shut and its whiskers held forward, following the trail of whirls a small fish left in the water.", "The fish is gone; the water still remembers it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
