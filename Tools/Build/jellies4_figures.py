#!/usr/bin/env python3
"""Four jellyfish: a moon jelly, a box jelly, a lion's mane and one that lives upside down on the sea floor."""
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



def mostly_water(seed=0):
    """Four jellyfish side on, two over two: a moon jelly, a flat bell with four rings inside and a short fringe; a box jelly, a
    square bell with four bunches of long threads; a lion's mane, a wide ragged bell with a thick mass of threads; and an
    upside-down jelly lying on its back on the sea floor with its frilled arms in the air."""
    f = Figure()

    def bell(ox, oy, a, b, part="bell", power=1.0, open_=True):
        P = [(ox + a * math.cos(t) * (abs(math.cos(t)) ** (power - 1) if power != 1 else 1), oy + b * math.sin(t) ** power if math.sin(t) > 0 else oy) for t in [math.pi * i / 18 for i in range(19)]]
        rim(f, P, part, 5.0, 7.0, step=5.4, closed=False)

    def ribs(ox, oy, a, b, n, part="stripe of the bell"):
        for i in range(n):
            u = -1 + 2 * (i + 1) / (n + 1)
            h = b * math.sqrt(1 - u * u)
            chain(f, ((ox + 0.55 * u * a, oy + h * 0.93 - 3, 5), (ox + 0.9 * u * a, oy + 0.45 * h, 7), (ox + u * a, oy + 2, 6)), 3.0, 3.0, part, 3.0, step=5.2)
    # moon jelly
    ox, oy = -56.0, 60.0
    bell(ox, oy, 42, 28)
    chain(f, ((ox - 40, oy, 0), (ox, oy - 3, 0), (ox + 40, oy, 0)), 4.0, 4.0, "rim of the bell", 5.0, step=5.6)
    for x in (-21, -7, 7, 21):
        for i in range(9):
            t = TAU * i / 9
            f.plate(at(ox + x + 5.4 * math.cos(t), oy + 12 + (3 if abs(x) < 10 else 0) + 6.0 * math.sin(t), 4), NEAR, at(-math.sin(t), math.cos(t)), (2.4, 4.0, 3.6), "one of four rings")
    for i in range(19):
        x = -39 + 78 * i / 18
        chain(f, ((ox + x, oy - 4, 0), (ox + 1.04 * x, oy - 15, 0)), 2.0, 1.4, "short fringe", 2.0, step=5.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 5, oy - 5, 2), (ox + s * 9, oy - 20, 3), (ox + s * 6, oy - 34, 3)), 6.4, 3.0, "mouth arm", 3.4, step=5.0)
    # box jelly
    ox, oy = 56.0, 62.0
    rim(f, [(ox + x, oy + y) for x, y in ((-21, -10), (-23, 8), (-21, 24), (-13, 31), (0, 33), (13, 31), (21, 24), (23, 8), (21, -10))], "square bell", 5.0, 7.0)
    for x in (-9, 9):
        chain(f, ((ox + x, oy + 29, 5), (ox + x, oy - 8, 6)), 3.0, 3.0, "corner of the box", 3.6, step=5.4)
    chain(f, ((ox, oy + 24, 2), (ox, oy + 8, 2)), 8.0, 5.0, "stomach", 5.0, step=5.0)
    for x, z in ((-21, 0), (-8, 6), (8, 6), (21, 0)):
        chain(f, ((ox + x, oy - 12, z), (ox + 1.05 * x, oy - 20, z)), 5.0, 6.0, "foot at the corner", 4.0, step=4.6)
        for k in (-1, 0, 1):
            P = [(ox + 1.05 * x + 3.4 * k + 2.4 * math.sin(0.09 * d + x + k), oy - 22 - d, z + k) for d in range(0, 42 + 5 * k, 8)]
            chain(f, P, 2.0, 1.3, "long thread", 2.0, step=5.2)
    # lion's mane
    ox, oy = -56.0, -46.0
    shape(f, [(44 * math.cos(q), 22 * math.sin(q)) for q in [math.pi * i / 16 for i in range(17)]], ox, oy, 1.0, "wide flat bell", 2.0, 3.8)
    for i in range(8):
        x = -38.5 + 11 * i
        orb(f, ox + x, oy - 3, 3, 5.0, "ragged lobe of the rim", 4.0)
    for i in range(26):
        x = -39 + 78 * i / 25
        L = 46 + 12 * math.sin(2.7 * i)
        P = [(ox + x * (1 - 0.002 * d) + 1.6 * math.sin(0.13 * d + 0.5 * i), oy - 7 - d, 6 * math.sin(2.1 * i)) for d in range(0, int(L), 7)]
        chain(f, P, 2.3, 1.6, "mane of threads", 2.6, step=5.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 8, oy - 6, 8), (ox + s * 12, oy - 22, 9), (ox + s * 6, oy - 36, 9)), 8.0, 4.0, "folded curtain", 4.0, step=4.8)
    # upside down
    ox, oy = 56.0, -92.0
    chain(f, ((ox - 46, oy - 2, 0), (ox, oy, 0), (ox + 46, oy - 2, 0)), 5.0, 5.0, "sea floor", 10.0, step=7.0)
    rim(f, [(ox + 30 * math.cos(t), oy + 20 + 15 * math.sin(t)) for t in [math.pi + math.pi * i / 14 for i in range(15)]], "bell lying on its back", 5.0, 8.0, closed=False)
    chain(f, ((ox - 28, oy + 21, 0), (ox + 28, oy + 21, 0)), 4.0, 4.0, "rim of the bell", 6.0, step=5.6)
    for i in range(7):
        a = math.radians(30 + 20 * i)
        c, s = math.cos(a), math.sin(a)
        L = 34 - 2 * abs(i - 3) * 0
        chain(f, ((ox + 14 * c, oy + 24, 2), (ox + 6 * c + 0.6 * L * c, oy + 24 + 0.6 * L * s, 3), (ox + 6 * c + L * c, oy + 24 + L * s, 3)), 4.0, 3.0, "arm held up", 3.6, step=5.0)
        for q in (0.45, 0.7, 0.95):
            for v in (-1.0, 1.0):
                x, y = ox + 6 * c + q * L * c, oy + 24 + q * L * s
                b = a + v * 1.0
                f.plate(at(x + 5 * math.cos(b), y + 5 * math.sin(b), 4), NEAR, at(math.cos(b), math.sin(b)), (3.6, 3.0, 5.0), "frill")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MostlyWater": (mostly_water, "Four jellyfish: a moon jelly, a box jelly, a lion's mane and one that lives upside down on the sea floor.", "Nothing in there at all, and it stings. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
