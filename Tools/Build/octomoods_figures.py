#!/usr/bin/env python3
"""One octopus, four ways: walking on two arms, spread like a parachute over a crab, at home in its rocks and away by jet behind its ink."""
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




def octopus_says(seed=0):
    """One octopus, four things to do, two above two: walking upright on two arms with the other six in the air; spread
    wide like a parachute coming down over a crab; at home under an arch of rocks with its arms out of the door; and
    shooting away by jet, arms trailing, behind a cloud of ink."""
    f = Figure()

    def head(ox, oy, k=1.0, z=8.0):
        shape(f, ((-13, -8), (-17, 8), (-14, 24), (-4, 32), (8, 30), (16, 18), (15, 2), (11, -8)), ox, oy, k, "octopus's head", z, 3.6, holes=((-6, 0, 2.7), (7, 0, 2.7)))
        for x in (-6, 7):
            f.plate(at(ox + k * x, oy, z + 1), NEAR, UP, (2.4, 3.0, 2.4), "eye")
    # tiptoe
    ox, oy = -58.0, 56.0
    head(ox, oy + 12)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 5, oy + 3, 0), (ox + s * 14, oy - 14, 0), (ox + s * 9 + 4, oy - 30, 0), (ox + s * 15 + 6, oy - 38, 0)), 5.4, 3.4, "arm it walks on", 5.0, step=5.0)
    for s in (-1.0, 1.0):
        for a, r in ((0.35, 34), (-0.1, 30), (0.8, 30)):
            pts = [(ox + s * (10 + r * t * math.cos(a)), oy + 6 + r * t * math.sin(a) + 9 * math.sin(3.0 * t), 4 * math.cos(5 * a)) for t in (0.0, 0.33, 0.66, 1.0)]
            pts.append((pts[-1][0] - s * 4, pts[-1][1] + 7, pts[-1][2]))
            chain(f, pts, 4.0, 2.0, "arm in the air", 3.4, step=4.8)
    bar(f, at(ox - 48, oy - 43), at(ox + 48, oy - 43), 3.4, 10.0, "sea floor", 7.0)
    # parachute
    ox, oy = 60.0, 58.0
    head(ox, oy + 8)
    n = 8
    ends = []
    for k in range(n):
        x = -44 + 88.0 * k / (n - 1)
        h = 6 * abs(x) / 44
        pts = [(ox + 0.22 * x, oy + 0, 0), (ox + 0.62 * x, oy - 6 - 2, 0), (ox + 0.92 * x, oy - 20, 0), (ox + x, oy - 34 + h, 0)]
        chain(f, pts, 4.4, 2.4, "arm spread", 4.0, step=5.0)
        ends.append(pts)
    for k in range(n - 1):                                                # the web between the arms
        for j, m in ((1, 3), (2, 4)):
            a, b = ends[k][j], ends[k + 1][j]
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + (2 if j == 2 else 0))
            f.plate(at(*c), NEAR, at(b[0] - a[0], b[1] - a[1]), (5.0, 2.6, max(3.0, abs(b[0] - a[0]) - 5.0)), "web")
    n = 10
    shape(f, [(10 * math.cos(TAU * i / n), 5.4 * math.sin(TAU * i / n)) for i in range(n)], ox, oy - 40, 1.0, "crab", 6.0, 2.9)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 9, oy - 38, 0), (ox + s * 17, oy - 33, 0), (ox + s * 14, oy - 27, 0)), 3.4, 4.0, "claw", 3.4, step=4.4)
        for d in (-0.3, -0.8):
            bar(f, at(ox + s * 10, oy - 42), at(ox + s * (10 + 11 * math.cos(d)), oy - 42 + 11 * math.sin(d)), 2.0, 2.2, "crab's leg", 4.6)
    # den
    ox, oy = -58.0, -78.0
    rng = np.random.default_rng(8)
    for i in range(26):
        a = -0.35 + (math.pi + 0.7) * i / 25
        r = 34 if i % 2 else 41
        f.plate(at(ox + r * math.cos(a), oy - 6 + 0.92 * r * math.sin(a), rng.uniform(-4, 6)), NEAR, at(math.cos(a + 1.3), math.sin(a + 1.3)), (9.0, 10.0, 9.4), "rock")
    shape(f, ((-22, -14), (-20, 2), (-10, 10), (10, 10), (20, 2), (22, -14)), ox, oy - 4, 1.0, "octopus in its den", 6.0, 3.6, holes=((-9, 1, 3.4), (9, 1, 3.4)))
    for x in (-9, 9):
        f.plate(at(ox + x, oy - 3, 7), NEAR, UP, (3.0, 3.0, 3.0), "eye")
    for x0, x1, y in ((-16, -40, -27), (-6, -18, -34), (6, 20, -33), (16, 42, -26)):
        chain(f, ((ox + x0, oy - 18, 9), (ox + 0.5 * (x0 + x1), oy + y + 3, 10), (ox + x1, oy + y, 9), (ox + x1 + (4 if x1 > 0 else -4), oy + y + 7, 9)), 4.6, 2.6, "arm out of the door", 4.0, step=4.8)
    # jet
    ox, oy = 62.0, -74.0
    shape(f, ((-6, -12), (-6, 12), (8, 18), (24, 16), (34, 7), (36, 0), (34, -7), (24, -16), (8, -18)), ox + 4, oy, 1.0, "octopus", 9.0, 3.7, holes=((2, 7, 2.8), (2, -7, 2.8)))
    for k in range(7):
        y = -10 + 20.0 * k / 6
        pts = [(ox - 3 - 9.4 * i, oy + y * (1 - 0.1 * i) + 2.4 * math.sin(1.1 * i + k), 6.0 * math.cos(k * 2.4)) for i in range(6)]
        chain(f, pts, 3.4, 1.9, "trailing arm", 3.4, step=5.0)
    rng = np.random.default_rng(3)
    for i in range(34):                                                   # ink: a thick cloud, thinner at its edge
        r, a = 21 * math.sqrt(rng.uniform(0, 1)), rng.uniform(0, TAU)
        s = 7.6 - 0.16 * r
        f.plate(at(ox - 42 + 1.15 * r * math.cos(a), oy + 34 + r * math.sin(a), rng.uniform(-9, 9)), NEAR, at(math.cos(3 * a), math.sin(3 * a)), (s, 6.0, s), "ink")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OctopusSays": (octopus_says, "One octopus, four ways: walking on two arms, spread like a parachute over a crab, at home in its rocks and away by jet behind its ink.", "Eight arms and no bones: it can be anything but still. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
