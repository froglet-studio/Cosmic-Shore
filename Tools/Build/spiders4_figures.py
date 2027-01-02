#!/usr/bin/env python3
"""Four spiders: a tarantula, a jumping spider, a garden spider in its web and a cellar spider."""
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


def spider(f, ox, oy, belly, front, spans, w, part_legs, knee=1.0, z=2):
    """A spider from above, head up: a back part, a front part and eight legs; spans gives each leg's reach as (x, y) pairs."""
    bx, by, bw, bh = belly
    shape(f, [(bx + bw * math.cos(a), by + bh * math.sin(a)) for a in [TAU * i / 20 for i in range(20)]], ox, oy, 1.0, "round back part", 4.0, 3.3)
    fx, fy, fw, fh = front
    shape(f, [(fx + fw * math.cos(a), fy + fh * math.sin(a)) for a in [TAU * i / 16 for i in range(16)]], ox, oy, 1.0, "front part", 4.0, 3.2)
    for s in (-1, 1):
        for i, (kx, ky, tx, ty) in enumerate(spans):
            y0 = fy + fh * (0.6 - 0.4 * i)
            chain(f, ((ox + s * fw * 0.8, oy + y0, 0), (ox + s * kx, oy + ky, z), (ox + s * tx, oy + ty, 0)), w, 0.55 * w, part_legs, 0.8 * w, step=4.6)


def eight_legs_four_trades(seed=0):
    """Four spiders seen from above, heads up, two over two: a tarantula with thick hairy legs; a jumping spider, square headed
    with big front eyes and short legs; a garden spider in the middle of a small round web; and a spitting thin cellar spider."""
    f = Figure()
    # tarantula
    ox, oy = -54.0, 44.0
    spider(f, ox, oy, (0, -16, 13, 16), (0, 9, 9, 10), ((18, 24, 16, 44), (27, 17, 36, 32), (27, 0, 38, -12), (20, -14, 28, -40)), 7.0, "thick leg")
    for s in (-1, 1):
        chain(f, ((ox + 4 * s, oy + 18, 4), (ox + 8 * s, oy + 27, 4), (ox + 7 * s, oy + 34, 4)), 4.4, 3.0, "feeler", 3.4, step=4.2)
        for u, v in ((11, -8), (14, -16), (12, -25), (6, -33)):
            chain(f, ((ox + u * s, oy + v, 4), (ox + (u + 6) * s, oy + v - 4, 4)), 1.8, 1.0, "hair", 2.0, step=3.6)
    # jumping spider
    ox, oy = 56.0, 44.0
    shape(f, ((-13, 6), (-15, 26), (-12, 32), (12, 32), (15, 26), (13, 6), (0, 2)), ox, oy, 1.0, "square front part", 4.0, 3.2, holes=((-6, 26, 5.0), (6, 26, 5.0)))
    shape(f, [(12 * math.cos(a), -14 + 15 * math.sin(a)) for a in [TAU * i / 20 for i in range(20)]], ox, oy, 1.0, "back part", 4.0, 3.3)
    for s in (-1, 1):
        f.plate(at(ox + 6 * s, oy + 26, 8), NEAR, UP, (4.4, 4.0, 4.4), "great front eye")
        for kx, ky, tx, ty, w in ((24, 34, 20, 46, 7.0), (28, 20, 34, 30, 4.4), (27, 8, 34, -4, 4.4), (22, -4, 28, -24, 5.0)):
            chain(f, ((ox + 13 * s, oy + 10 + 0.4 * ky, 2), (ox + kx * s, oy + ky, 4), (ox + tx * s, oy + ty, 1)), w, 0.6 * w, "short leg", 3.6, step=4.2)
    # garden spider in its web
    ox, oy = -54.0, -54.0
    for i in range(12):
        a = TAU * i / 12
        chain(f, ((ox + 20 * math.cos(a), oy + 20 * math.sin(a), -5), (ox + 46 * math.cos(a), oy + 46 * math.sin(a), -5)), 1.6, 1.6, "spoke of the web", 1.8, step=5.4)
    for r in (31.0, 38.5, 46.0):
        for i in range(12):
            a, b = TAU * i / 12, TAU * (i + 1) / 12
            chain(f, ((ox + r * math.cos(a), oy + r * math.sin(a), -5), (ox + 0.94 * r * math.cos(0.5 * (a + b)), oy + 0.94 * r * math.sin(0.5 * (a + b)), -5), (ox + r * math.cos(b), oy + r * math.sin(b), -5)), 1.6, 1.6, "ring of the web", 1.8, step=5.4)
    spider(f, ox, oy, (0, -8, 10, 12), (0, 8, 5.5, 6), ((12, 18, 8, 28), (17, 14, 22, 20), (15, 3, 20, -4), (13, -6, 15, -24)), 3.4, "leg", z=3)
    # cellar spider
    ox, oy = 56.0, -54.0
    spider(f, ox, oy, (0, -11, 5, 11), (0, 5, 4.4, 5), ((20, 34, 26, 48), (34, 20, 48, 30), (34, -4, 48, -22), (18, -22, 26, -48)), 2.6, "hair-thin leg")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EightLegsFourTrades": (eight_legs_four_trades, "Four spiders: a tarantula, a jumping spider, a garden spider in its web and a cellar spider.", "One waits, one leaps, one knits, and one has been in the corner since spring. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
