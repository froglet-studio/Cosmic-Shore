#!/usr/bin/env python3
"""A sea cucumber's last defence and a spider's first flight."""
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


def the_last_one_out():
    """How a sea cucumber saves itself: the sea cucumber side on along the sand, a fat warty sausage with a ring of branched feelers at one end, and from the other end a spray of long sticky threads thrown out over a crab, which is caught in them with its claws up."""
    f = Figure()
    for i in range(20):
        f.plate(at(-90.0 + 9.4 * i, -62.0), UP, RIGHT, (50.0, 6.0, 8.8), "sand")
    n = 17
    def spine(u):
        return -80.0 + 92.0 * u, -34.0 + 8.0 * math.sin(math.pi * u * 0.9)
    for i in range(n):
        u = (i + 0.5) / n; x, y = spine(u); x1, y1 = spine(u + 0.02)
        w = 40.0 * (math.sin(math.pi * (0.10 + 0.84 * u))) ** 0.55
        d = W.unit(at(x1 - x, y1 - y)); s = np.cross(d, NEAR)
        f.plate(at(x, y), NEAR, d, (w, 0.8 * w, 5.0), "body")
        if i % 2:                                                        # warts
            f.plate(at(x, y) + s * (0.5 * w + 2.6), NEAR, s, (4.4, 6.0, 7.0), "wart")
            f.plate(at(x, y - 0.1 * w, 0.42 * w + 1.0), W.unit(at(0.3, 0.3, 1.0)), W.unit(at(1.0, 1.0)), (4.4, 4.0, 4.4), "wart")
        if i % 2 == 0:                                                   # small tube feet
            f.plate(at(x, y) - s * (0.5 * w + 2.0), NEAR, s, (2.6, 4.0, 5.0), "foot")
    for k in range(6):                                                   # the feelers, each with a tuft
        a = 2.05 + 0.44 * k; d = at(math.cos(a), math.sin(a)); c = at(-82.0, -31.0)
        f.plate(c + d * 9.0, NEAR, d, (2.6, 3.0, 9.0), "feeler")
        for g in (-0.6, 0.0, 0.6):
            e = at(math.cos(a + g), math.sin(a + g)); f.plate(c + d * 14.0 + e * 3.4, NEAR, e, (2.0, 2.4, 6.0), "feeler")
    # the crab, face on, in the thick of it
    X, Y = 66.0, -22.0
    for y, w in ((-7.0, 26.0), (-1.4, 34.0), (4.2, 32.0), (9.6, 22.0)):
        f.plate(at(X, Y + y, 16.0), NEAR, RIGHT, (5.2, 10.0, w), "crab")
    for g in (-1.0, 1.0):
        f.plate(at(X + 6.0 * g, Y + 15.4, 16.0), NEAR, UP, (2.6, 3.0, 6.0), "crab"); f.plate(at(X + 6.0 * g, Y + 20.6, 16.0), NEAR, UP, (4.6, 4.6, 4.6), "eye")
        bar(f, at(X + 17.0 * g, Y + 2.0, 16.0), at(X + 25.0 * g, Y + 12.0, 18.0), 5.0, 5.0, "claw", 7.0)
        for q in (-1.0, 1.0):
            f.plate(at(X + 25.0 * g + 3.0 * q, Y + 20.0, 18.0), NEAR, W.unit(at(0.24 * q, 1.0)), (4.4, 6.0, 13.0), "claw")
        for k in range(3):
            a, b, c = at(X + 15.0 * g, Y - 4.0, 14.0 - 4.0 * k), at(X + (24.0 + 3.0 * k) * g, Y - 7.0 + 5.0 * k, 12.0 - 6.0 * k), at(X + (29.0 + 4.0 * k) * g, Y - 34.0, 12.0 - 8.0 * k)
            bar(f, a, b, 3.0, 3.0, "limb", 7.0); bar(f, b, c, 2.6, 2.6, "limb", 7.0)
    ox, oy = 16.0, -31.0                                                 # the threads
    for ex, ey, h, z in ((92.0, -14.0, 70.0, 20.0), (94.0, 16.0, 76.0, -4.0), (90.0, 50.0, 64.0, 6.0), (92.0, -46.0, 74.0, 24.0), (60.0, 74.0, 20.0, -8.0), (88.0, -56.0, 26.0, 8.0)):
        pts = []
        for j in range(7):
            u = j / 6.0
            pts.append((ox + (ex - ox) * u, oy + (ey - oy) * u + h * math.sin(math.pi * u) * 0.6 + 2.6 * math.sin(3.0 * math.pi * u), z * u))
        chain(f, tuple(pts), 4.4, 3.0, "thread", 3.8, 7.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def gone_with_the_wind():
    """How a small spider travels: a tuft of grass with a spiderling on its tallest tip, up on tiptoe with its head low and its tail in the air and a long thread drawn out of it by the wind; and higher up, another already flying, legs folded, under a sail of many fine threads."""
    f = Figure()
    def spider(X, Y, k, tip, legs):
        c, s = math.cos(tip), math.sin(tip)
        def q(x, y, z=0.0):
            return at(X + (x * c - y * s) * k, Y + (x * s + y * c) * k, z)
        d = at(c, s)
        for x, w in ((-21.0, 9.0), (-16.6, 16.0), (-12.0, 19.0), (-7.4, 17.0), (-3.2, 11.0)):
            f.plate(q(x, 0.0), NEAR, d, (w * k, 14.0 * k, 4.3 * k), "belly")
        for x, w in ((3.0, 11.0), (7.6, 13.0), (12.0, 10.0)):
            f.plate(q(x, -0.6), NEAR, d, (w * k, 11.0 * k, 4.2 * k), "chest")
        f.plate(q(13.0, 2.6, 6.0 * k), NEAR, d, (3.0 * k, 3.0, 3.0 * k), "eye")
        for a, b, e in legs:
            for z in (-1.0, 1.0):
                p, m, n = q(*a, 3.0 * z), q(*b, 11.0 * z), q(*e, 12.0 * z)
                bar(f, p, m, 2.8 * k, 2.8, "leg", 7.0); bar(f, m, n, 2.4 * k, 2.4, "leg", 7.0)
    for (x0, x1, bow, top), w in (((-34.0, -58.0, 8.0, -6.0), 11.0), ((-46.0, -88.0, 16.0, -40.0), 9.0), ((-22.0, 0.0, -12.0, -46.0), 9.0), ((-28.0, -18.0, -3.0, -64.0), 8.0)):
        pts = tuple((x0 + (x1 - x0) * u * u + bow * math.sin(math.pi * u) * 0.5, -106.0 + (top + 106.0) * u, 0.0) for u in (0.0, 0.25, 0.5, 0.75, 1.0))
        chain(f, pts, w, 3.4, "grass", 5.0, 9.0)                         # a tuft of grass
    spider(-54.0, 40.0, 1.3, math.pi + 0.62, ())                         # head low at the left, tail high
    for x0, y0, x1, y1, x2 in ((-70.0, 27.0, -92.0, 33.0, -66.0), (-68.0, 24.0, -82.0, 15.0, -62.0), (-62.0, 24.0, -48.0, 12.0, -55.0), (-57.0, 28.0, -32.0, 20.0, -51.0)):
        for z in (-1.0, 1.0):                                            # on tiptoe, all eight on the tip
            bar(f, at(x0, y0, 4.0 * z), at(x1, y1, 10.0 * z), 3.6, 3.2, "leg", 7.0); bar(f, at(x1, y1, 10.0 * z), at(x2, -2.0, 4.0 * z), 3.0, 2.8, "leg", 7.0)
    chain(f, tuple((-28.0 + 122.0 * u, 58.0 + 26.0 * u + 5.0 * math.sin(2.6 * math.pi * u), 0.0) for u in [q / 12.0 for q in range(13)]), 2.4, 1.8, "silk", 2.4, 9.0)
    # the one that flies
    fold = (((6.0, -4.0), (15.0, -10.0), (8.0, -17.0)), ((2.0, -5.0), (3.0, -14.0), (12.0, -19.0)), ((-1.0, -5.0), (-8.0, -14.0), (0.0, -20.0)))
    spider(46.0, -36.0, 1.15, -0.5, fold)
    for m, (ex, ey) in enumerate(((94.0, 14.0), (88.0, 30.0), (74.0, 40.0), (56.0, 44.0))):
        o = W.unit(at(-(ey + 22.0), ex - 28.0))
        chain(f, tuple(tuple(at(28.0 + (ex - 28.0) * u, -22.0 + (ey + 22.0) * u) + o * (4.0 * math.sin(2.0 * math.pi * u))) for u in [q / 8.0 for q in range(9)]), 2.2, 1.8, "silk", 2.4, 9.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThrowsItsInsides": (the_last_one_out, "A sea cucumber throwing sticky threads over a crab.", "It will grow another set by spring. Each element is its own plant."),
    "GoneWithTheWind": (gone_with_the_wind, "A spiderling on tiptoe letting out its thread, and another already flying on hers.", "She does not steer, and she has crossed oceans. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
