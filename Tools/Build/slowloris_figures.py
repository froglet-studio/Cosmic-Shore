#!/usr/bin/env python3
"""A slow loris going along a bough, hand over hand, its enormous eyes turned to you."""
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

def in_no_hurry():
    """A slow loris going along a branch: side on, facing right, a round woolly body with no tail, all four hands gripping the bough, one arm reaching far forward for the next hold;
    a round head turned to you with two enormous eyes, each in a dark ring, and a pale stripe between them; small ears; a few leaves at the end of the bough."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 14 + UP * 22, *a, **k)
    chain(f, ((-88, -40, 0), (-40, -33, 0), (10, -34, 0), (56, -26, 0), (92, -12, 0)), 10.0, 6.0, "bough", 10.0, step=6.2)
    body = [(-56, -6), (-58, 14), (-46, 32), (-26, 40), (-4, 38), (14, 30), (20, 14), (16, -2), (-2, -10), (-30, -14), (-46, -14)]
    shape(f, body, 0, 0, 1.0, "woolly body", 6.0, 3.8)
    rim(f, body, "edge of the body", 4.4, 7.0)
    n = 30
    hx, hy, R = 38.0, 34.0, 27.0
    head = [(hx + R * 1.06 * math.cos(TAU * i / n), hy + R * math.sin(TAU * i / n)) for i in range(n)]
    pts = [(x - hx, y - hy) for x, y in head]
    shape(f, pts, hx, hy, 1.0, "round head", 1.0, 3.4, holes=((-11, 3, 9.0), (11, 3, 9.0), (0, -12, 2.4)))
    rim(f, head, "edge of the head", 4.0, 7.0)
    for s in (-1, 1):
        for i in range(12):
            q = TAU * i / 12
            e = RIGHT * math.cos(q) + UP * math.sin(q)
            f.plate(at(hx + s * 11, hy + 3, 4) + e * 8.6, NEAR, W.unit(np.cross(NEAR, e)), (2.4, 3.4, 4.2), "ring round the eye")
        orb(f, hx + s * 11, hy + 3, 0, 4.8, "enormous eye", 3.0)
        chain(f, ((hx + s * 20, hy + 20, 0), (hx + s * 25, hy + 28, 0)), 9.0, 7.0, "small ear", 4.0, step=4.6)
    chain(f, ((hx, hy + 24, 6), (hx, hy + 8, 7), (hx, hy - 7, 8)), 3.4, 4.4, "stripe between the eyes", 3.4, step=4.4)
    f.plate(at(hx, hy - 12, 7), NEAR, RIGHT, (4.4, 4.0, 6.4), "nose")
    def limb(P, w0, w1):
        chain(f, P, w0, w1, "arm" if P[0][0] > 0 else "leg", w1, step=5.4)
        x, y, z = P[-1]
        for k in (-1, 0, 1):
            chain(f, ((x + 4.6 * k, y + 1, z), (x + 5.4 * k, y - 6, z * 0.9), (x + 5.0 * k, y - 11, z * 0.4)), 3.4, 2.4, "gripping finger", 3.0, step=4.4)
    limb([(-46, 0, 7), (-58, -12, 8), (-52, -26, 9)], 12.0, 7.0)
    limb([(-34, -6, -7), (-26, -16, -8), (-28, -25, -9)], 11.0, 7.0)
    limb([(8, 0, 7), (4, -14, 8), (8, -26, 9)], 9.0, 6.4)
    limb([(18, 6, -7), (40, -2, -8), (62, -8, -9), (70, -14, -9)], 9.0, 6.0)
    for x, y, a, L in ((96, -8, 0.7, 22), (92, -10, 1.5, 20), (98, -14, -0.2, 18)):
        d = (math.cos(a), math.sin(a))
        p = (-d[1], d[0])
        beast(f, x, y, [(d[0] * L * t + p[0] * w, d[1] * L * t + p[1] * w) for t, w in ((0.1, 0), (0.4, 6), (0.75, 5), (1.1, 0), (0.75, -5), (0.4, -6))], "leaf", None, 2.0, 3.4, 2.0)
    lit(f, clear=7.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "InNoHurry": (in_no_hurry, "A slow loris going along a bough, hand over hand, its enormous eyes turned to you.", "It never lets go of one thing before it has hold of the next. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
