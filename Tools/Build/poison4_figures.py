#!/usr/bin/env python3
"""Four that are poisonous: a spotted poison frog, a lionfish, a cobra with its hood spread and a fly agaric."""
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

def look_but_do_not():
    """Four that are poisonous, two over two: a small poison frog from above with spots down its back; a lionfish with fans of long spines; a cobra reared up with
    its hood spread; and a fly agaric toadstool with warts on its cap and a skirt round its stem."""
    f = Figure()
    # frog, from above
    ox, oy = -54.0, 56.0
    shape(f, ((-8, -24), (-15, -8), (-14, 8), (-13, 20), (-7, 30), (0, 33), (7, 30), (13, 20), (14, 8), (15, -8), (8, -24)), ox, oy, 1.0, "smooth back", 5.0, 3.3, holes=((-5, 10, 4.0), (6, 2, 4.0), (-5, -8, 4.0), (5, -15, 3.4)))
    for s in (-1, 1):
        orb(f, ox + s * 11, oy + 23, 5, 4.6, "bulging eye", 3.0)
        chain(f, ((ox + s * 13, oy + 12, 0), (ox + s * 25, oy + 6, 3), (ox + s * 27, oy + 20, 3)), 6.0, 4.4, "front leg", 4.4, step=4.8)
        chain(f, ((ox + s * 9, oy - 21, 0), (ox + s * 29, oy - 9, 4), (ox + s * 22, oy - 28, 4), (ox + s * 35, oy - 35, 3)), 8.0, 4.6, "folded hind leg", 5.0, step=5.0)
        for x, y, a0 in ((27, 21, 90), (35, -35, 330)):
            for d in (-32, 0, 32):
                q = math.radians(a0 + d)
                f.plate(at(ox + s * (x + 6 * math.cos(q)), oy + y + 6 * math.sin(q), 3), NEAR, W.unit(RIGHT * s * math.cos(q) + UP * math.sin(q)), (2.4, 2.4, 6.6), "toe")
    # lionfish
    ox, oy = 50.0, 48.0
    beast(f, ox, oy, ((-20, 4), (-8, 13), (10, 14), (24, 8), (31, 0), (24, -9), (10, -13), (-8, -10), (-20, -4)), "striped body", (22, 2), 3.6, 3.3, 3.0)
    for k in range(9):
        q = math.radians(62 + 9.5 * k)
        b = (18 - 4.2 * k, 13)
        L = 30 - 1.0 * abs(k - 3)
        chain(f, ((ox + b[0], oy + b[1], 0), (ox + b[0] + L * math.cos(q), oy + b[1] + L * math.sin(q), 0)), 3.6, 1.4, "poison spine", 2.4, step=5.0)
    for k in range(7):
        q = math.radians(200 + 21 * k)
        L = 40 - 2.0 * abs(k - 2)
        a = (6, -4)
        chain(f, ((ox + a[0] + 8 * math.cos(q), oy + a[1] + 8 * math.sin(q), 9), (ox + a[0] + L * math.cos(q), oy + a[1] + L * math.sin(q), 13)), 3.0, 5.4, "fan of the breast fin", 2.4, step=5.0)
    for v in (-1, 0, 1):
        chain(f, ((ox - 21, oy + 2 * v, 0), (ox - 38, oy + 12 * v, 0)), 4.6, 6.4, "tail fin", 2.4, step=5.0)
    # cobra
    ox, oy = -52.0, -90.0
    for r, y, n in ((30, 4, 24), (22, 13, 18)):
        for i in range(n):
            q = TAU * i / n
            c = at(ox + r * math.cos(q), oy + y, 0.75 * r * math.sin(q))
            f.plate(c, UP, W.unit(-RIGHT * math.sin(q) + NEAR * 0.75 * math.cos(q)), (8.0, 8.0, TAU * r * 0.88 / n * 0.92), "coil")
    chain(f, ((ox + 14, oy + 21, 4), (ox + 3, oy + 26, 6), (ox, oy + 34, 5)), 10.0, 10.0, "neck", 8.0, step=5.0)
    shape(f, ((-5, 34), (-15, 46), (-19, 60), (-14, 72), (-6, 78), (6, 78), (14, 72), (19, 60), (15, 46), (5, 34)), ox, oy, 1.0, "spread hood", 2.0, 3.4, holes=((-9, 62, 3.6), (9, 62, 3.6)))
    beast(f, ox, oy, ((-11, 74), (-13, 84), (-8, 93), (0, 95), (8, 93), (13, 84), (11, 74), (5, 67), (-5, 67)), "head", None, 4.0, 3.0, 12.0)
    for x in (-8, 8):
        orb(f, ox + x, oy + 83, 16, 3.2, "eye", 2.4)
    for x in (-1, 1):
        chain(f, ((ox + 1.2 * x, oy + 66, 17), (ox + 5 * x, oy + 55, 19)), 1.8, 1.2, "forked tongue", 1.8, step=5.0)
    # toadstool
    ox, oy = 52.0, -84.0
    strip(f, ox, oy, w=34.0)
    chain(f, ((ox, oy + 4, 0), (ox, oy + 24, 0), (ox - 1, oy + 48, 0)), 14.0, 10.0, "stem", 11.0, step=5.6)
    orb(f, ox, oy + 9, 0, 10.0, "bulb", 3.4)
    for i in range(12):
        q = TAU * i / 12
        o = RIGHT * math.cos(q) + NEAR * math.sin(q)
        f.plate(at(ox, oy + 37) + o * 11.5, W.unit(o + UP * 0.8), W.unit(UP - o * 0.8), (5.4, 2.4, 9.0), "skirt")
    for j, (h, r) in enumerate(((48, 34), (55, 32), (62, 27), (68, 20), (73, 11))):
        n = max(5, round(TAU * r / 7.6))
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            nrm = W.unit(o * (1.1 - 0.2 * j) + UP * (0.25 + 0.34 * j))
            f.plate(at(ox, oy + h) + o * r, nrm, W.unit(np.cross(UP, o)), (7.0, 3.4, TAU * r / n * 0.92), "red cap")
    f.plate(at(ox, oy + 76), UP, RIGHT, (9.0, 3.0, 9.0), "red cap")
    for q, h, r in ((62, 55, 35), (105, 54, 35), (84, 67, 26), (130, 65, 27), (38, 66, 26), (148, 54, 35), (20, 54, 35)):
        a = math.radians(q)
        o = RIGHT * math.cos(a) + NEAR * math.sin(a)
        c = at(ox, oy + h) + o * r
        orb(f, float(c @ RIGHT), float(c @ UP), float(c @ NEAR), 5.4, "white wart", 3.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LookButDoNot": (look_but_do_not, "Four that are poisonous: a spotted poison frog, a lionfish, a cobra with its hood spread and a fly agaric.", "Dressed to be noticed, all of them, and that is the kind part. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
