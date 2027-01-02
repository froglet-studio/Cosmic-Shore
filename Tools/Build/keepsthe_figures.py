#!/usr/bin/env python3
"""What one otter keeps standing."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def one_otter():
    """What one otter does for a whole forest, in two pictures side by side on the sea floor: left, tall kelp swaying up to the surface, an otter afloat on its back above it with an urchin on its belly; right, no otter, a crowd of spiny urchins and nothing left of the kelp but bitten stumps."""
    f = Figure()
    B = -84.0

    def urchin(x, y, z, r):
        orb(f, x, y, z, r, "urchin", 2.8)
        for i in range(15):
            a = TAU * i * 0.618
            b = 0.05 + 1.25 * ((i * 0.37) % 1.0)
            o = at(math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
            c = at(x, y, z)
            bar(f, c + o * (r + 1.5), c + o * (r + 11.0), 2.0, 2.0, "spine", 9.5)
    for i in range(30):
        x = -94.0 + 188.0 * (i + 0.5) / 30
        for g in range(4):
            f.plate(at(x, B - 3.0 + 1.6 * math.sin(0.9 * i + 1.7 * g), 24.0 - 16.0 * g), UP, RIGHT, (14.8, 4.2, 6.0), "floor")
    for s, n in ((-1.0, 13), (1.0, 13)):                                 # the top of the sea over both
        for i in range(n):
            x = s * (7.0 + 86.0 * (i + 0.5) / n)
            f.plate(at(x, 57.0 + 1.6 * math.sin(0.9 * i)), W.unit(UP + RIGHT * 0.25 * math.cos(0.9 * i)), RIGHT, (20.0, 2.8, 6.0), "surface")
    for k, (x, z) in enumerate(((-86.0, 0.0), (-62.0, -8.0), (-36.0, 4.0), (-13.0, -6.0))):   # kelp
        P = [(x + (4.0 if x < -50.0 else -4.0) * math.sin(0.05 * (y - B)), y, z) for y in np.linspace(B + 1.0, 50.0, 8)]
        if abs(x) < 1.0:
            P = [(p[0] - 14.0 * math.exp(-((p[1]) / 30.0) ** 2), p[1], p[2]) for p in P]
        chain(f, P, 3.6, 2.8, "kelp", 3.4, 8.0)
        for i in range(1, 8):
            q = P[i]
            for s in (-1.0, 1.0):
                u = W.unit(at(s, 0.75))
                f.plate(at(*q) + u * 8.0 - UP * 5.0 * (s > 0), W.unit(np.cross(u, NEAR) + NEAR * 0.7), u, (6.4, 2.6, 13.0), "blade")
    # the otter afloat on its back, an urchin on its belly
    Y = 66.0
    shape(f, ((-72, 4), (-66, -3), (-52, -7), (-34, -7), (-22, -3), (-14, 2), (-20, 7), (-34, 10), (-50, 11), (-62, 10)), 0.0, Y, 1.0, "otter", 18.0, 4.2, (), 1.0)
    orb(f, -76.0, Y + 11.0, 0.0, 9.0, "otter", 3.4)
    f.plate(at(-72.0, Y + 21.0), W.unit(at(0.35, 1.0)), RIGHT, (6.0, 3.4, 5.0), "nose")
    for g in (-1.0, 1.0):
        f.plate(at(-83.5, Y + 16.0, 6.0 * g), NEAR, W.unit(at(-1.0, 0.7)), (4.4, 3.4, 4.6), "ear")
        for k in (-0.35, 0.35):
            bar(f, at(-71.0, Y + 22.0, 5.0 * g), at(-60.0, Y + 27.0 + 14.0 * k, 9.0 * g), 1.6, 1.6, "whisker", 6.0)
        chain(f, ((-62.0, Y + 10.0, 9.0 * g), (-56.0, Y + 19.0, 10.0 * g), (-49.0, Y + 21.0, 7.0 * g)), 5.0, 4.4, "paw", 4.6, 5.0)
        u = W.unit(at(0.5, 0.86))
        for i in range(3):
            f.plate(at(-20.0, Y + 6.0, 9.0 * g) + u * (5.0 + 6.6 * i), W.unit(np.cross(NEAR, u) + NEAR * 0.5), u, (5.0 + 2.2 * i, 3.0, 6.2), "foot")
    chain(f, ((-15.0, Y + 1.0, 0.0), (-7.0, Y - 1.0, 0.0), (0.0, Y + 2.0, 0.0)), 6.0, 3.6, "tail", 4.6, 5.0)
    urchin(-42.0, Y + 23.0, 0.0, 5.4)
    urchin(-50.0, B + 6.0, 0.0, 6.0)
    shape(f, ((24, 0), (27, 12), (34, 21), (52, 23), (71, 21), (79, 10), (82, 0)), 0.0, B, 1.0, "rock", 12.0, 5.4, (), 1.0)   # the high ones sit on a rock
    for x, y, z, r in ((17.0, 7.0, 14.0, 7.0), (52.0, 7.0, 20.0, 7.4), (87.0, 7.0, 14.0, 7.0), (38.0, 30.0, 0.0, 7.0), (67.0, 30.0, 0.0, 7.2)):
        urchin(x, B + y, z, r)
    for x, l in ((9.0, 30.0), (95.0, 40.0)):              # bitten stumps
        chain(f, ((x, B, 0.0), (x + 2.0, B + l * 0.5, 0.0), (x - 1.0, B + l, 0.0)), 3.8, 3.4, "stump", 3.6, 6.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneOtter": (one_otter, "What one otter does for a forest, in two pictures: tall kelp and an otter afloat on its back with an urchin on its belly; and no otter, a crowd of urchins and only bitten stumps.", "Count the urchins. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
