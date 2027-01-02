#!/usr/bin/env python3
"""A sloth's weekly trip down its tree: hanging in the top, then sitting at the foot, moths leaving its fur."""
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


def once_a_week():
    """A sloth's weekly trip to the ground, in two pictures at one tree: a straight trunk in the middle left with leaves at the top; at the right of it, high up, a sloth hanging upside down under a bough by four long hooked claws, its round face with the dark eye stripes looking out; at the foot of the trunk the same sloth sitting upright with its long arms round the trunk, and a few small moths flying up from its fur; between them a dotted way down."""
    f = Figure()
    for i in range(32):
        f.plate(at(-90 + 5.9 * i, -80 + math.sin(i)), NEAR, RIGHT, (6.0, 16.0, 5.7), "ground")
    chain(f, ((-34, -76, 0), (-32, -20, 0), (-34, 40, 0), (-32, 92, 0)), 14.0, 9.0, "trunk", 12.0, step=5.4)
    chain(f, ((-30, 74, 0), (0, 80, 0), (40, 79, 0), (86, 84, 0)), 8.0, 4.0, "bough", 8.0, step=5.0)
    for x, y, a in ((-50, 96, 150), (-46, 80, 200), (-32, 106, 90), (-14, 100, 40), (66, 96, 80), (84, 96, 40), (92, 80, -10), (-54, 66, 190)):
        d = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
        c = np.cross(d, NEAR)
        for e in (-1, 1):
            f.plate(at(x, y) + c * 3.2 * e, NEAR, d, (5.6, 2.6, 15.0), "leaf")
    # hanging
    S = [(14, 40), (22, 32), (36, 28), (52, 29), (64, 35), (68, 45), (62, 53), (46, 56), (28, 55), (17, 50)]
    shape(f, S, 0, 0, 1.0, "sloth", 5.0, 4.0)
    for a, b, z in (((22, 50), (16, 76), 6), ((32, 54), (30, 77), -5), ((56, 53), (54, 77), 6), ((64, 48), (70, 78), -5)):
        chain(f, ((a[0], a[1], z), ((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2, z), (b[0], b[1], z)), 6.4, 4.4, "long arm", 5.0, step=4.4)
        for e in (-1, 1):
            chain(f, ((b[0] + 2 * e, b[1] + 1, z), (b[0] + 2 * e + 2, b[1] + 9, z), (b[0] + 2 * e + 6, b[1] + 8, z)), 1.8, 1.4, "claw", 2.4, step=3.6)

    def face(x, y, up):
        shape(f, [(x + 12.5 * math.cos(TAU * i / 14), y + 11.0 * math.sin(TAU * i / 14)) for i in range(14)], 0, 0, 1.0, "face", 1.0, 3.2, holes=((x - 5.6, y + 1.0 * up, 2.6), (x - 9.0, y - 1.4 * up, 2.4), (x + 5.6, y + 1.0 * up, 2.6), (x + 9.0, y - 1.4 * up, 2.4)))
    face(8, 30, 1)
    # at the foot
    S2 = [(-22, -72), (-24, -58), (-18, -42), (-6, -32), (8, -34), (18, -46), (20, -62), (14, -74), (-4, -77)]
    shape(f, S2, 0, 0, 1.0, "sloth", 5.0, 4.0)
    for y in (-44, -58):
        chain(f, ((-14, y, 9), (-30, y + 9, 10), (-44, y + 5, 7)), 6.4, 4.4, "long arm", 4.6, step=4.4)
        for e in (0, 1, 2):
            f.plate(at(-46, y + 1 + 3 * e, 8), NEAR, RIGHT, (1.6, 2.4, 7.0), "claw")
    face(4, -22, 1)
    for x, y in ((34, -44), (48, -30), (36, -18), (60, -48), (54, -10)):
        for e in (-1, 1):
            f.plate(at(x + 4.2 * e, y + 1.0), NEAR, W.unit(UP + RIGHT * 0.9 * e), (4.6, 2.0, 8.4), "moth")
    for i in range(5):
        f.plate(at(-58, 50 - 17 * i), NEAR, UP, (3.6, 3.4, 8.0), "way down")
    for e in (-1, 1):
        chain(f, ((-58, -40, 0), (-58 + 7 * e, -31, 0)), 3.6, 2.8, "way down", 3.4, step=4.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OnceAWeek": (once_a_week, "A sloth's weekly trip down its tree: hanging in the top, then sitting at the foot, moths leaving its fur.", "The moths have waited all week for this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
