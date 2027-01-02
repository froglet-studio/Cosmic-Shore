#!/usr/bin/env python3
"""The same flower as we see it, plain, and as a bee sees it, with dark lines that point the way in."""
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

def signs_you_cannot_read():
    """How the same flower looks to us and to a bee: at the left, above a big human eye, a plain flower of five wide petals, all one bright colour; at the right, above the many-sided eye of a bee, the same flower with a dark ring in its middle and dark lines
    on every petal that all point in to the sweet part, and a bee flying in to it."""
    f = Figure()
    def flower(ox, oy, marked):
        for k in range(5):
            a = math.radians(90 + 72 * k)
            c, s = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)
            O = [(-4, 9), (-11, 18), (-16, 29), (-13, 39), (-5, 43), (0, 40), (5, 43), (13, 39), (16, 29), (11, 18), (4, 9)]
            Q = [(x * c - y * s, x * s + y * c) for x, y in O]
            if not marked:
                shape(f, Q, ox, oy, 1.0, "petal", 1.0, 3.1)
                continue
            rim(f, [(ox + x, oy + y) for x, y in Q], "edge of the petal", 2.6, 6.0, step=4.8)
            for b in (-1.5, -0.5, 0.5, 1.5):
                e = a + 0.17 * b
                d = RIGHT * math.cos(e) + UP * math.sin(e)
                m = 5 if abs(b) < 1 else 4
                for q in range(m):
                    r = 17.0 + 4.9 * q
                    f.plate(at(ox, oy) + d * r, NEAR, d, (r * 0.122, 3.0, 4.7), "petal between the dark lines")
        if marked:
            rim(f, [(ox + 7.5 * math.cos(TAU * i / 14), oy + 7.5 * math.sin(TAU * i / 14)) for i in range(14)], "ring round the sweet part", 2.0, 4.0, z=2, step=3.6)
            orb(f, ox, oy, 2, 3.0, "sweet part", 3.0)
        else:
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if i * i + j * j < 7:
                        f.plate(at(ox + 3.4 * i, oy + 3.4 * j, 2), NEAR, UP, (3.1, 3.0, 3.1), "middle of the flower")
    flower(-50.0, 34.0, False)
    flower(48.0, 34.0, True)
    # human eye
    ox, oy = -50.0, -58.0
    U = [(ox - 32 + 64 * i / 14, oy + 18 * math.sin(math.pi * i / 14) ** 0.8) for i in range(15)]
    D = [(ox - 32 + 64 * i / 14, oy - 15 * math.sin(math.pi * i / 14) ** 0.8) for i in range(15)]
    rim(f, U, "upper lid", 4.0, 6.0, step=5.0, closed=False)
    rim(f, D, "lower lid", 3.4, 6.0, step=5.0, closed=False)
    rim(f, [(ox + 12.5 * math.cos(TAU * i / 18), oy + 1 + 12.5 * math.sin(TAU * i / 18)) for i in range(18)], "iris", 3.0, 5.0, step=4.4)
    orb(f, ox, oy + 1, 2, 5.0, "pupil", 4.0)
    for i in range(2, 13):
        x, y = U[i]
        a = math.radians(90 - 7.5 * (i - 7))
        f.plate(at(x + 7 * math.cos(a), y + 7 * math.sin(a)), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.5, 2.4, 8.0), "lash")
    # bee's eye
    ox, oy = 48.0, -58.0
    P = [(ox + 19 * math.cos(TAU * i / 30), oy + 27 * math.sin(TAU * i / 30)) for i in range(30)]
    rim(f, P, "edge of the bee's eye", 3.4, 6.0, step=4.8)
    for j in range(-5, 6):
        for i in range(-4, 5):
            x, y = 5.2 * (i + 0.5 * (j % 2)), 4.6 * j
            if (x / 16.5) ** 2 + (y / 24.0) ** 2 < 1:
                f.plate(at(ox + x, oy + y, 3), NEAR, UP, (4.0, 3.0, 3.6), "facet")
    # bee
    ox, oy = 98.0, 74.0
    d = W.unit(-RIGHT + UP * -0.55); n = np.cross(d, NEAR)
    for s, w in ((-13, 5), (-9, 8), (-5, 8.6), (1, 9), (6, 8.4), (11, 6.4)):
        f.plate(at(ox, oy, 6) + d * s, NEAR, d, (w, 6.0, 3.2 if s < 0 else 4.4), "bee")
    for sg in (-1, 1):
        for j, w in enumerate((3.4, 5.6, 6.0, 4.0)):
            e = W.unit(n * sg - d * 0.45)
            f.plate(at(ox, oy, 7) + d * 3 + e * (6 + 4.0 * j), NEAR, e, (w, 2.0, 3.8), "wing of the bee")
        f.plate(at(ox, oy, 6) + d * 16 + n * sg * 3, NEAR, W.unit(d + n * sg * 0.6), (1.4, 2.0, 5.6), "feeler of the bee")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SignsYouCannotRead": (signs_you_cannot_read, "The same flower as we see it, plain, and as a bee sees it, with dark lines that point the way in.", "They were never meant for us. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
