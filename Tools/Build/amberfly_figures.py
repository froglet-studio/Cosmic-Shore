#!/usr/bin/env python3
"""How a fly gets into amber: a drip of resin on a pine, the fly caught in it, and the lump found long after."""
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

def wrong_place_to_sit():
    """How a fly gets into amber, in two pictures: at the left a pine trunk with a wound in its bark, and resin that has run down from it and closed round a fly sitting there; at the right, long afterwards, a
    smooth lump of amber lying by itself, its edge bright, with the fly inside it, wings, six legs and all, and two small bubbles beside it."""
    f = Figure()
    def fly(cx, cy, k, up=1.0, z=9.0):
        for i, (y, w) in enumerate(((-9, 4), (-5.5, 6), (-2, 6.6), (2, 5.4), (5.5, 6.0))):
            f.plate(at(cx, cy + up * k * y, z), NEAR, UP, (w * k, 5.0, 3.3 * k), "body of the fly")
        f.plate(at(cx, cy + up * k * 9.6, z), NEAR, UP, (5.4 * k, 5.0, 3.2 * k), "head of the fly")
        for s in (-1, 1):
            f.plate(at(cx + 3.0 * k * s, cy + up * k * 11.4, z), NEAR, UP, (2.0 * k, 4.0, 2.0 * k), "eye of the fly")
            d = W.unit(RIGHT * s * 0.62 - UP * up)
            for j, w in enumerate((3.0, 5.0, 5.4, 3.4)):
                f.plate(at(cx + 3.0 * k * s, cy + up * k * 3, z + 1) + d * k * (3 + 4.4 * j), NEAR, d, (w * k, 1.8, 4.1 * k), "wing of the fly")
            for j, (y, a) in enumerate(((5, 38), (1, 2), (-3, -34))):
                a = math.radians(a) * up
                x0, y0 = cx + 3.4 * k * s, cy + up * k * y
                x1, y1 = x0 + 8 * k * s * math.cos(a), y0 + 8 * k * math.sin(a)
                chain(f, ((x0, y0, z), (x1, y1, z), (x1 + 4 * k * s, y1 - 5 * k * up, z)), 1.3 * k, 1.1 * k, "leg of the fly", 2.0, step=4.4 * k)
    ox = -50.0
    for s in (-1, 1):
        for i in range(25):
            f.plate(at(ox + 38 * s + 1.6 * math.sin(i * 1.7 + s), -68 + 6.0 * i, 0), NEAR, UP, (7.0, 9.0, 5.6), "edge of the trunk")
        for k, x in enumerate((29, 22)):
            for i in range(13):
                if (i + k) % 5 == 4 or (k == 1 and 1 < i < 8):
                    continue
                f.plate(at(ox + s * x + 1.5 * math.sin(i * 0.9), -64 + 11.2 * i, -2), NEAR, UP, (2.2, 3.0, 9.6), "furrow in the bark")
    rim(f, [(ox + 12 * math.cos(TAU * i / 16), 60 + 9 * math.sin(TAU * i / 16)) for i in range(16)], "lip of the wound", 4.0, 6.0, z=2, step=4.4)
    for s in (-1, 1):
        chain(f, ((ox + 5 * s, 51, 3), (ox + 5 * s, 26, 4), (ox + 7 * s, 10, 5), (ox + 17 * s, -4, 5), (ox + 21 * s, -22, 5), (ox + 17 * s, -40, 5), (ox + 5 * s, -51, 5), (ox, -52, 5)), 4.4, 4.4, "edge of the running resin", 7.0, step=4.8)
    for y in (42, 26):
        orb(f, ox, y, 4, 2.0, "bubble in the resin", 1.6)
    fly(ox, -26, 1.15)
    # amber
    ox, oy = 52.0, -4.0
    P = []
    for i in range(44):
        a = TAU * i / 44
        r = 1 + 0.08 * math.cos(3 * a + 0.6) + 0.06 * math.cos(5 * a + 1)
        P.append((ox + 39 * r * math.cos(a), oy + 38 * r * math.sin(a)))
    rim(f, P, "edge of the amber", 6.4, 12.0, step=5.6)
    fly(ox - 1, oy - 1, 1.3, z=2)
    for x, y, r in ((17, 25, 3.0), (-18, -26, 2.4)):
        rim(f, [(ox + x + r * math.cos(TAU * i / 8), oy + y + r * math.sin(TAU * i / 8)) for i in range(8)], "bubble", 1.4, 2.4, step=2.6)
    for i in range(5):
        a = math.radians(118 + 11 * i)
        f.plate(at(ox + 29 * math.cos(a), oy + 29 * math.sin(a), 3), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (2.0, 2.4, 6.4), "shine on the amber")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WrongPlaceToSit": (wrong_place_to_sit, "How a fly gets into amber: a drip of resin on a pine, the fly caught in it, and the lump found long after.", "It only stopped for a moment, and that was forty million years ago. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
