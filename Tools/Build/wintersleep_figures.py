#!/usr/bin/env python3
"""Four asleep under the winter ground: a hedgehog in leaves, a queen bumblebee, three snakes in one hole and a frog in the mud."""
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

def not_before_april():
    """Four that sleep the winter through under the snow, the ground cut open below a bare hedge: a hedgehog curled in a ball of dry leaves, a frog flat in the mud at the bottom, a queen bumblebee in a small
    round room of her own, and three snakes coiled up together. Snow lies on the top and flakes come down."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 4, *a, **k)
    # snow and ground line
    for i in range(27):
        x = -98 + 7.5 * i
        h = 7 + 3 * math.sin(0.09 * x) + 2 * math.sin(0.21 * x)
        f.plate(at(x, 40 + h / 2, 2), NEAR, UP, (6.9, 18.0, h), "snow")
        f.plate(at(x, 36), UP, RIGHT, (18.0, 4.0, 6.8), "ground")
    # bare bushes
    for ox, k in ((-62, 1.0), (4, 1.15), (66, 0.95)):
        for a, L in ((118, 40), (100, 50), (80, 52), (60, 42)):
            q = math.radians(a)
            P = [(ox + k * L * t * math.cos(q), 46 + k * L * t * math.sin(q), 0) for t in (0, 0.5, 1.0)]
            chain(f, P, 3.4, 1.8, "bare twig", 3.0, step=5.4)
            for t, s in ((0.45, 1), (0.7, -1)):
                e = W.unit(RIGHT * math.cos(q + 0.7 * s) + UP * math.sin(q + 0.7 * s))
                f.plate(at(ox + k * L * t * math.cos(q), 46 + k * L * t * math.sin(q)) + e * 6, NEAR, e, (1.8, 1.8, 10.0), "bare twig")
    for i, (x, y) in enumerate(((-92, 78), (-34, 92), (-26, 66), (34, 80), (40, 102), (92, 70), (96, 98), (-88, 104))):
        for a in range(0, 360, 60):
            e = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
            f.plate(at(x, y, 3 * (i % 2)) + e * 3.6, NEAR, e, (1.6, 1.6, 5.0), "snowflake")
    def room(cx, cy, rx, ry, part):
        rim(f, [(cx + rx * math.cos(TAU * i / 26), cy + ry * math.sin(TAU * i / 26)) for i in range(26)], part, 4.0, 13.0, -2.0, 5.6)
    # hedgehog
    cx, cy = -60.0, 0.0
    for i in range(34):
        q = TAU * i / 34
        r = 33 + 2.6 * (i % 2)
        f.plate(at(cx + r * math.cos(q), cy + 0.88 * r * math.sin(q), 5 * (-1) ** i), W.unit(RIGHT * math.cos(q) + UP * math.sin(q) + NEAR * 0.3 * (-1) ** i), W.unit(UP * math.cos(q + 0.35 * (-1) ** i) - RIGHT * math.sin(q + 0.35 * (-1) ** i)), (9.0, 2.0, 8.6), "dry leaf")
    beast(f, cx, cy - 6, ((-17, -9), (-16, 2), (-8, 10), (3, 11), (12, 5), (15, -3), (8, -8), (0, -12)), "round back", None, 2.0, 3.4, 6.0)
    for r, n, z in ((14.5, 13, 5), (19.0, 17, 0)):
        for i in range(n):
            q = math.radians(-6 + 212 * (i + 0.5) / n)
            e = RIGHT * math.cos(q) + UP * math.sin(q)
            f.plate(at(cx - 1, cy - 6, z) + e * r, NEAR, e, (2.2, 2.2, 8.0), "spine")
    beast(f, cx, cy - 6, ((8, -8), (14, -3), (20, -7), (26, -13), (20, -15), (8, -14)), "sleeping face", None, 2.0, 2.4, 1.0)
    f.plate(at(cx + 26, cy - 18), NEAR, UP, (3.4, 3.4, 3.4), "nose")
    # bumblebee queen
    cx, cy = 14.0, -34.0
    room(cx, cy, 24, 19, "wall of the little room")
    for i, (r, x) in enumerate(((6.0, -13), (9.0, -7.5), (10.0, -2), (9.0, 3.5))):
        n = 8
        for k in range(n):
            q = TAU * k / n
            o = UP * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(cx + x, cy - 2) + o * r, o, RIGHT, (TAU * r / n * 0.9, 3.4, 4.6), "furry band")
    orb(f, cx + 12, cy - 3, 0, 5.6, "head", 3.0)
    for s in (0, 1):
        f.plate(at(cx - 5 - 3 * s, cy + 10.0 + s, 3), W.unit(NEAR + UP), W.unit(-RIGHT + UP * 0.2), (5.0, 1.6, 14.0), "folded wing")
    for x in (-6, 0, 6):
        chain(f, ((cx + x, cy - 11, 3), (cx + x + 3, cy - 16, 3)), 1.8, 1.6, "leg", 1.8, step=4.0)
    chain(f, ((cx + 16, cy + 0, 0), (cx + 20, cy + 6, 0)), 1.6, 1.4, "feeler", 1.6, step=4.0)
    # snakes
    for cx, cy, k, flip in ((62, 14, 1.0, 1), (86, -4, 0.92, -1), (58, -15, 0.9, 1)):
        P = []
        for i in range(44):
            q = flip * (math.radians(-70) + TAU * 1.8 * i / 43)
            r = k * (14.0 * (1 - i / 43) ** 0.85 + 1.2)
            P.append((cx + r * math.cos(q), cy + r * math.sin(q), 0))
        chain(f, P, 5.6 * k, 2.4, "coil of a snake", 8.0, step=5.0)
        x, y, _ = P[0]
        for u, w in ((-3.5, 6.0), (-8.0, 8.4), (-12.5, 5.6)):
            f.plate(at(x + u * flip, y + 0.5, 4), NEAR, RIGHT, (w, 6.0, 4.2), "snake's head")
        for v in (-1, 1):
            e = W.unit(RIGHT * -flip + UP * 0.5 * v)
            f.plate(at(x - 17.5 * flip, y + 0.5, 4) + e * 2, NEAR, e, (1.2, 1.2, 5.4), "forked tongue")
    room(69, -2, 38, 33, "wall of the crack")
    # frog in the mud
    for i in range(26):
        x = -96 + 7.6 * i
        for j in range(2):
            if j == 0 and -84 < x < -20:
                continue
            f.plate(at(x + 3 * j, -78 - 9 * j - 1.5 * math.sin(i)), NEAR, RIGHT, (7.6, 16.0, 6.6), "mud")
    ox, oy = -54.0, -73.0
    beast(f, ox, oy, ((-12, -6), (-16, 3), (-4, 11), (10, 13), (22, 9), (28, 2), (24, -5), (6, -8)), "frog's body", None, 2.0, 3.6, 5.0)
    for x, y in ((15, 17), (5, 16)):
        orb(f, ox + x, oy + y, 3, 4.4, "bulging eye", 3.0)
    chain(f, ((ox - 10, oy - 4, 3), (ox - 22, oy + 12, 3), (ox - 29, oy + 14, 3)), 7.0, 6.0, "folded thigh", 6.0, step=5.0)
    chain(f, ((ox - 29, oy + 12, 3), (ox - 27, oy - 5, 3)), 4.6, 4.0, "shin", 4.0, step=4.8)
    chain(f, ((ox - 28, oy - 7, 3), (ox - 14, oy - 9, 3)), 3.4, 4.6, "long foot", 5.0, step=4.8)
    chain(f, ((ox + 16, oy - 7, 5), (ox + 19, oy - 12, 5), (ox + 26, oy - 12, 5)), 3.6, 4.0, "front foot", 4.0, step=4.4)
    rim(f, [(-94, -76), (-92, -58), (-74, -46), (-48, -42), (-24, -48), (-14, -62), (-14, -76)], "roof of the hollow", 4.0, 13.0, -2.0, 5.6, closed=False)
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotBeforeApril": (not_before_april, "Four asleep under the winter ground: a hedgehog in leaves, a queen bumblebee, three snakes in one hole and a frog in the mud.", "Whatever it is, it can wait until April. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
