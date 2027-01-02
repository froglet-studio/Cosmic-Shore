#!/usr/bin/env python3
"""Four things built on six sides: honeycomb, a snowflake, basalt columns and a ring of carbon."""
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



def six_is_enough(seed=0):
    """Four things nature builds on six sides, two over two: a piece of honeycomb with some cells capped; a snowflake;
    the tops of basalt columns standing at different heights; and a benzene ring with its six carbons and six hydrogens."""
    f = Figure()

    def hexagon(x, y, r, part, w=3.4, thick=6.0, z=0.0, a0=math.pi / 6, fill=False, k=1.0):
        P = [(x + r * math.cos(a0 + TAU * i / 6), y + k * r * math.sin(a0 + TAU * i / 6)) for i in range(6)]
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, round(L / 7.0))
            for i in range(n):
                q = (i + 0.5) / n
                f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, z), NEAR, at(x1 - x0, y1 - y0), (w, thick, L / n * 0.95), part)
        if fill:
            m = int(r / 4.4)
            for i in range(-m, m + 1):
                for j in range(-m, m + 1):
                    px, py = 4.6 * i, 4.6 * j
                    if max(abs(px) * 1.155, abs(py) * 1.0 + abs(px) * 0.577) < r - 3.2:
                        f.plate(at(x + px, y + k * py, z + 1), NEAR, UP, (4.3, 4.0, 4.3 * k), part)
    # honeycomb
    ox, oy = -58.0, 56.0
    r = 12.4
    for q in range(-2, 3):
        for s in range(-2, 3):
            if abs(q + s) > 2:
                continue
            x, y = r * math.sqrt(3) * (q + 0.5 * s), 1.5 * r * s
            if (q, s) in ((2, -2), (-2, 2)):
                continue
            hexagon(ox + x, oy + y, r * 0.93, "cell of the comb", 3.0, 9.0, fill=(q, s) in ((0, 0), (1, 0), (0, 1), (-1, -1), (2, -1)))
    # snowflake
    ox, oy = 60.0, 56.0
    for i in range(6):
        a = math.pi / 2 + TAU * i / 6
        chain(f, ((ox + 6 * math.cos(a), oy + 6 * math.sin(a), 0), (ox + 46 * math.cos(a), oy + 46 * math.sin(a), 0)), 4.4, 3.4, "arm of the snowflake", 3.6, step=6.0)
        for t, L in ((20, 14), (32, 11)):
            for s in (-1.0, 1.0):
                x, y = ox + t * math.cos(a), oy + t * math.sin(a)
                b = a + s * math.pi / 3
                chain(f, ((x + 2 * math.cos(b), y + 2 * math.sin(b), 0), (x + L * math.cos(b), y + L * math.sin(b), 0)), 3.0, 2.4, "side branch", 3.0, step=5.6)
    f.plate(at(ox, oy, 2), NEAR, UP, (9.0, 3.6, 9.0), "heart of the snowflake")
    # basalt
    ox, oy = -58.0, -92.0
    r = 17.0
    for x, top, z in ((-15.5, 76, -12), (15.5, 62, -12), (-31, 48, 0), (0, 38, 0), (31, 24, 0)):
        P = [(r * math.cos(TAU * i / 6), 0.52 * r * math.sin(TAU * i / 6)) for i in range(6)]
        shape(f, P, ox + x, oy + top, 1.0, "six-sided top of a column", 2.0 + max(z, -4), 3.0)
        low = 0 if z == 0 else 40
        for x0, w, dz in ((-12.4, 6.4, 1), (0, 14.6, 4), (12.4, 6.4, 1)):
            y1 = top - (11.5 if x0 == 0 else 7.0)
            bar(f, at(ox + x + x0, oy + y1, z + dz), at(ox + x + x0, oy + low, z + dz), w, 5.0, "side of a column", 10.0)
    # benzene
    ox, oy = 60.0, -62.0
    for i in range(6):
        a = math.pi / 2 + TAU * i / 6
        b = a + TAU / 6
        A, B = np.array((ox + 24 * math.cos(a), oy + 24 * math.sin(a))), np.array((ox + 24 * math.cos(b), oy + 24 * math.sin(b)))
        orb(f, float(A[0]), float(A[1]), 0, 7.4, "carbon")
        d = (B - A) / float(np.linalg.norm(B - A)); e = np.array((-d[1], d[0]))
        for off in ((2.2, -2.2) if i % 2 else (0.0,)):
            p, q = A + d * 8.6 + e * off, B - d * 8.6 + e * off
            bar(f, at(float(p[0]), float(p[1])), at(float(q[0]), float(q[1])), 2.6, 2.6, "bond", 5.0)
        orb(f, ox + 43 * math.cos(a), oy + 43 * math.sin(a), 0, 5.0, "hydrogen")
        bar(f, at(ox + 32 * math.cos(a), oy + 32 * math.sin(a)), at(ox + 38 * math.cos(a), oy + 38 * math.sin(a)), 2.6, 2.6, "bond", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SixIsEnough": (six_is_enough, "Four things built on six sides: honeycomb, a snowflake, basalt columns and a ring of carbon.", "Five leaves gaps. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
