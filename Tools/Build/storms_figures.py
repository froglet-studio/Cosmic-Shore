#!/usr/bin/env python3
"""Four kinds of bad weather: a tornado, a thunderbolt, a snowfall and a gale that bends a palm."""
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




def bad_weather(seed=0):
    """Four kinds of bad weather, two above two: a tornado, wide at its cloud and a finger at the ground; a thundercloud
    with one jagged bolt; a snow cloud with six-pointed flakes; and a palm bent flat by the wind with the rain going
    sideways."""
    f = Figure()

    def cloud(ox, oy, k=1.0):
        for x, y, r in ((-34, 0, 9.0), (-20, 7, 12.0), (-2, 11, 14.0), (17, 7, 12.0), (33, 0, 9.5)):
            orb(f, ox + k * x, oy + k * y, 0.0, k * r, "cloud", 8.0)
        bar(f, at(ox - k * 38, oy - k * 8), at(ox + k * 38, oy - k * 8), 5.0, 9.0, "flat foot of the cloud", 6.0)
    # tornado
    ox, oy = -58.0, 50.0
    cloud(ox, oy + 32)
    for i in range(11):
        t = i / 10
        w = 27 * (1 - t) ** 1.25 + 3.5
        x = ox + 7 * math.sin(2.6 * t) - 3 * t
        y = oy + 19 - 52 * t
        bar(f, at(x - w, y - 1.5), at(x + w, y + 1.5), 3.6, 7.0, "turning wind", 5.4)
    for x, y in ((-16, -31), (-22, -24), (13, -31), (19, -25), (-9, -27), (9, -26)):
        f.plate(at(ox + x, oy + y), NEAR, at(0.6, 0.8), (3.6, 4.0, 4.6), "thrown up dust")
    bar(f, at(ox - 50, oy - 37), at(ox + 50, oy - 37), 3.4, 10.0, "ground", 7.0)
    # lightning
    ox, oy = 58.0, 50.0
    cloud(ox, oy + 32)
    chain(f, ((ox + 6, oy + 18, 3), (ox - 9, oy - 2, 3), (ox + 8, oy + 1, 3), (ox - 8, oy - 33, 3)), 6.4, 3.4, "bolt", 5.0, step=5.0)
    chain(f, ((ox + 8, oy + 1, 3), (ox + 22, oy - 13, 3), (ox + 20, oy - 22, 3)), 2.8, 2.0, "side bolt", 3.0, step=4.8)
    bar(f, at(ox - 50, oy - 37), at(ox + 50, oy - 37), 3.4, 10.0, "ground", 7.0)
    # snow
    ox, oy = -58.0, -78.0
    cloud(ox, oy + 38, 0.95)
    for x, y, k in ((-34, 10, 1.0), (-8, 13, 1.1), (20, 9, 1.0), (38, -4, 0.9), (-22, -13, 1.1), (8, -13, 1.0)):
        for i in range(3):
            a = math.pi * i / 3 + 0.5
            u = at(math.cos(a), math.sin(a))
            bar(f, at(ox + x, oy + y) - u * 9 * k, at(ox + x, oy + y) + u * 9 * k, 2.4, 2.8, "snowflake", 4.6)
    chain(f, ((ox - 50, oy - 34, 0), (ox - 26, oy - 28, 0), (ox + 2, oy - 34, 0), (ox + 26, oy - 29, 0), (ox + 50, oy - 34, 0)), 9.0, 9.0, "drift", 12.0, step=7.0)
    # wind and rain
    ox, oy = 58.0, -78.0
    chain(f, ((ox - 30, oy - 30, 0), (ox - 24, oy - 6, 0), (ox - 8, oy + 13, 0), (ox + 10, oy + 21, 0)), 6.4, 4.4, "bent trunk", 6.0, step=5.2)
    for pts in (((12, 23), (28, 33), (46, 34)), ((12, 22), (32, 25), (50, 21)), ((12, 20), (30, 15), (44, 5)), ((11, 18), (22, 8), (30, -5)), ((10, 24), (20, 38), (36, 45))):
        chain(f, [(ox + x, oy + y, 0) for x, y in pts], 6.4, 3.4, "frond blown out", 3.4, step=4.8)
    for i, (x, y) in enumerate(((-46, 38), (-26, 42), (-6, 36), (-50, 22), (-30, 24), (-48, 5), (-4, -4), (14, -14), (-6, -20), (34, -18), (48, -8), (-10, 50), (14, 54))):
        bar(f, at(ox + x - 6, oy + y + 1.6), at(ox + x + 6, oy + y - 1.6), 2.0, 2.6, "rain going sideways", 5.6)
    bar(f, at(ox - 50, oy - 33), at(ox + 50, oy - 33), 4.0, 12.0, "sand", 7.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BadWeather": (bad_weather, "Four kinds of bad weather: a tornado, a thunderbolt, a snowfall and a gale that bends a palm.", "It is lovely in here. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
