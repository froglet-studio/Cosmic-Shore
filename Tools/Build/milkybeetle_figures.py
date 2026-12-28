#!/usr/bin/env python3
"""A dung beetle rolling its ball straight by the light of the Milky Way."""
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


def map_overhead():
    """A dung beetle finding its way by the Milky Way: at the bottom, on a low rise of sand, a round-backed beetle with a horned rake of a head stands on its front legs, head down, its long hind legs on a ball of dung twice its height, rolling it backwards; straight above, right across the sky from lower left to upper right, a broad ragged band of stars, thick with little lights along the middle and thinning out to both sides."""
    f = Figure()
    rng = np.random.default_rng(7)
    u = W.unit(at(1.0, 0.42)); s = W.unit(np.cross(NEAR, u))
    c = at(0.0, 64.0)
    for m in range(26):                                                  # the bright river itself, in ragged patches
        x = -96.0 + 192.0 * (m + 0.5) / 26
        for j in (-1.0, 0.0, 1.0):
            if (m * 7 + int(j) * 3) % 5 == 0:
                continue
            h = 9.0 - 2.0 * abs(j) + 2.0 * math.sin(m * 1.7 + j)
            f.plate(c + u * x + s * (9.6 * j + 2.0 * math.sin(m * 0.9)), NEAR, u, (h, 3.0, 6.8), "star cloud")
    for m in range(44):                                                  # single stars, thinning out
        x = -92.0 + 184.0 * float(rng.random())
        y = (20.0 + 16.0 * float(rng.random())) * (1.0 if m % 2 else -1.0)
        k = 2.6 + 2.4 * float(rng.random())
        p = c + u * x + s * y
        if abs(float(np.dot(p, UP))) < 20.0 and abs(float(np.dot(p, RIGHT))) < 30.0:
            continue
        f.plate(p, NEAR, W.unit(at(1.0, 1.0)), (k, k, k), "star")
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p + UP * 18.0 - RIGHT * 4.0, n, a, s, part)
    # the ball
    bx, by, r = 30.0, -46.0, 25.0
    for m in range(9):
        q = (m - 4) / 4.6
        f.plate(at(bx + r * q, by), NEAR, UP, (2 * r / 9.2 * 0.92, 34.0 * math.sqrt(1 - q * q), 2 * r * math.sqrt(1 - q * q)), "ball")
    # the beetle, head down at the left, hind legs up on the ball
    v = W.unit(at(-1.0, -0.62)); n = W.unit(at(-0.62, 1.0))
    p = at(-22.0, -46.0)
    for m, h in enumerate((9.0, 15.0, 19.0, 21.0, 21.0, 20.0, 18.0)):
        f.plate(p + v * (-14.0 + 4.8 * m), NEAR, n, (4.4, 20.0, h), "beetle")
    for m, h in enumerate((12.0, 8.0)):
        f.plate(p + v * (21.0 + 5.0 * m) - n * 2.0, NEAR, n, (4.6, 14.0 - 2.0 * m, h), "beetle head")
    for g in (-1.0, 1.0):
        f.plate(p + v * 32.0 + n * 0.0 + NEAR * (4.0 * g), NEAR, v, (3.6, 3.0, 6.0), "rake")
        chain(f, ((-12.0, -44.0, 8.0 * g), (-6.0, -24.0, 10.0 * g), (8.0, -30.0, 10.0 * g)), 4.4, 3.4, "hind leg", 4.0, step=5.4)
        chain(f, ((-24.0, -52.0, 9.0 * g), (-20.0, -60.0, 12.0 * g), (-22.0, -72.0, 12.0 * g)), 4.4, 3.4, "leg", 4.0, step=5.0)
        chain(f, ((-36.0, -58.0, 8.0 * g), (-46.0, -60.0, 11.0 * g), (-46.0, -73.0, 11.0 * g)), 5.0, 3.6, "foreleg", 4.4, step=5.0)
    for m in range(24):
        x = -98.0 + 196.0 * (m + 0.5) / 24
        f.plate(at(x, -78.0 + 3.0 * math.cos(x / 34.0)), UP, RIGHT, (40.0, 6.0, 7.6), "sand")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MapOverhead": (map_overhead, "A dung beetle rolling its ball straight by the light of the Milky Way.", "It has never looked at a star. It only knows that if the river bends, it is going the wrong way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
