#!/usr/bin/env python3
"""Four heads with tusks: an elephant, a walrus, a warthog and a narwhal."""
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



def teeth_that_got_away(seed=0):
    """Four animals' heads with teeth that grew out of the mouth, two over two: an elephant from in front with wide ears, a
    trunk and two long tusks; a walrus from in front with whiskers and two tusks straight down; a warthog from in front with
    warts, small ears and tusks curling up; and a narwhal side on with one long twisted tooth."""
    f = Figure()

    def eye(x, y, r=4.0):
        f.plate(at(x, y, 3), NEAR, UP, (r, 4.0, r), "eye")
    # elephant
    ox, oy = -58.0, 60.0
    shape(f, ((-14, -20), (-18, 0), (-16, 20), (-8, 28), (8, 28), (16, 20), (18, 0), (14, -20)), ox, oy, 1.0, "broad brow", 1.0, 3.7, holes=((-9, 4, 5.4), (9, 4, 5.4)))
    for s in (-1.0, 1.0):
        eye(ox + s * 9, oy + 4)
        P = ((20, 22), (34, 30), (47, 22), (50, 4), (42, -14), (31, -24), (22, -10))
        shape(f, [(s * x, y) for x, y in P], ox, oy, 1.0, "ear like a sail", 6.0, 4.0)
        chain(f, ((ox + s * 13, oy - 20, 3), (ox + s * 18, oy - 38, 8), (ox + s * 28, oy - 50, 12)), 6.4, 2.8, "tusk", 5.4, step=5.0)
    chain(f, ((ox, oy - 19, 4), (ox, oy - 38, 5), (ox + 2, oy - 55, 5), (ox - 6, oy - 62, 5)), 11.0, 6.0, "trunk", 8.0, step=5.0)
    # walrus
    ox, oy = 58.0, 66.0
    shape(f, ((-24, -34), (-25, -10), (-18, 12), (-8, 21), (8, 21), (18, 12), (25, -10), (24, -34)), ox, oy, 1.0, "thick neck and small round head", 1.0, 3.8, holes=((-9, 7, 5.4), (9, 7, 5.4)))
    for s in (-1.0, 1.0):
        eye(ox + s * 9, oy + 7)
        shape(f, [(s * x, y) for x, y in ((-6, -5), (-6, 3), (-1, 7), (6, 6), (9, 0), (6, -7), (-1, -9))], ox + s * 8, oy - 9, 1.0, "whiskered lip", 7.0, 3.0)
        for k in range(4):
            chain(f, ((ox + s * 19, oy - 5 - 3.4 * k, 11), (ox + s * 34, oy - 4 - 6.4 * k, 13)), 2.0, 1.4, "whisker", 2.0, step=5.0)
        chain(f, ((ox + s * 8, oy - 18, 10), (ox + s * 9, oy - 36, 11), (ox + s * 7, oy - 56, 11)), 6.0, 2.8, "tusk", 5.0, step=5.0)
    f.plate(at(ox, oy - 1, 13), NEAR, UP, (6.0, 4.0, 4.0), "nose")
    # warthog
    ox, oy = -58.0, -60.0
    shape(f, ((-13, -38), (-12, -22), (-20, -2), (-19, 16), (-9, 25), (9, 25), (19, 16), (20, -2), (12, -22), (13, -38)), ox, oy, 1.0, "long flat face", 1.0, 3.7, holes=((-10, 12, 5.2), (10, 12, 5.2)))
    for s in (-1.0, 1.0):
        eye(ox + s * 10, oy + 12)
        shape(f, [(s * x, y) for x, y in ((0, 0), (5, 13), (14, 17), (14, 5), (6, -4))], ox + s * 16, oy + 21, 1.0, "ear", 2.0, 2.9)
        orb(f, ox + s * 21, oy - 2, 4, 5.0, "wart")
        chain(f, ((ox + s * 13, oy - 30, 6), (ox + s * 24, oy - 31, 10), (ox + s * 32, oy - 22, 12), (ox + s * 31, oy - 10, 11)), 6.4, 2.6, "curled tusk", 5.2, step=4.8)
        f.plate(at(ox + s * 5, oy - 33, 6), NEAR, UP, (4.0, 3.0, 5.0), "nostril")
    for i in range(6):
        chain(f, ((ox - 10 + 4 * i, oy + 25, 0), (ox - 14 + 5.6 * i, oy + 37, 0)), 2.6, 1.8, "mane", 2.4, step=5.0)
    # narwhal, head up to the right
    ox, oy = 34.0, -70.0
    shape(f, ((-28, -14), (-28, 14), (-6, 19), (10, 18), (20, 10), (22, 2), (17, -6), (6, -13), (-10, -17)), ox, oy, 1.0, "round head and mottled back", 1.0, 3.7, holes=((9, 2, 5.0),))
    eye(ox + 9, oy + 2, 3.6)
    shape(f, ((-6, 0), (-13, -12), (-9, -20), (0, -14), (5, 0)), ox - 10, oy - 16, 1.0, "flipper", 3.0, 3.0)
    d = np.array((math.cos(0.42), math.sin(0.42)))
    for i in range(15):
        p = np.array((ox + 22, oy + 4)) + d * (4.6 * i)
        a = 0.42 + math.pi / 2 - 0.5
        f.plate(at(float(p[0]), float(p[1])), NEAR, at(math.cos(a), math.sin(a)), (3.6, 4.4, 8.6 - 0.36 * i), "twist of the long tooth")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TeethThatGotAway": (teeth_that_got_away, "Four heads with tusks: an elephant, a walrus, a warthog and a narwhal.", "Brushing takes all morning. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
