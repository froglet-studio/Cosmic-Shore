#!/usr/bin/env python3
"""A decorator crab, bare and then dressed."""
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


CRAB = ((0, 34), (5, 28), (9, 34), (12, 24), (20, 14), (27, 0), (28, -14), (20, -26), (8, -31), (-8, -31), (-20, -26), (-28, -14), (-27, 0), (-20, 14), (-12, 24), (-9, 34), (-5, 28))


def dresses_up(seed=0):
    """A decorator crab before and after: above, a bare spider crab, a pear of a shell with long thin legs; below, the same
    crab with weed, sponges and anemones hooked all over it, and one claw putting a last sprig on its head."""
    f = Figure()
    def crab(cx, cy, k, lift):
        shape(f, CRAB, cx, cy, k, "crab", 9.0, 4.6, holes=((-7, 19, 3.2), (7, 19, 3.2)))
        for s in (-1.0, 1.0):
            for (x0, y0), (x1, y1), (x2, y2) in (((22, 8), (52, 32), (72, 6)), ((26, -4), (60, 10), (82, -20)), ((25, -14), (54, -10), (74, -40)), ((18, -23), (40, -28), (52, -50))):
                chain(f, ((cx + s * k * x0, cy + k * y0, 0.0), (cx + s * k * x1, cy + k * y1, 5.0), (cx + s * k * x2, cy + k * y2, 2.0)), 5.4, 3.0, "leg", 4.6, step=5.4)
            up = lift and s > 0
            arm = ((14, 22), (34, 40), (22, 58)) if up else ((14, 22), (30, 38), (20, 52))
            chain(f, [(cx + s * k * x, cy + k * y, 4.0) for x, y in arm], 5.4, 6.4, "arm", 5.0, step=5.0)
            hx, hy = cx + s * k * arm[-1][0], cy + k * arm[-1][1]
            for a, b in ((-0.75, 1.0), (0.1, 1.0)):
                f.plate(at(hx + s * a * 6.0, hy + 7.0, 4.0), NEAR, W.unit(at(s * a, b)), (3.4, 4.0, 13.0), "claw")
    crab(0.0, 62.0, 0.84, False)
    B = 0.0, -62.0
    k = 0.98
    crab(*B, k, True)
    def dress(x, y, turn, kind, big=1.0):
        """Something growing on the crab at (x, y), its top pointing turn degrees from straight up."""
        t = math.radians(turn)
        u, v = at(math.sin(t), math.cos(t)), at(math.cos(t), -math.sin(t))
        o = at(B[0] + k * x, B[1] + k * y, 11.0)
        if kind == "sponge":                                              # three open tubes
            for dx, l in ((-8.0, 17.0), (0.0, 25.0), (8.0, 14.0)):
                d = W.unit(u + v * (dx * 0.03))
                e = W.unit(np.cross(d, NEAR))
                for a in range(6):
                    w = W.unit(e * math.cos(TAU * a / 6) + NEAR * math.sin(TAU * a / 6))
                    f.plate(o + v * (dx * big) + d * (big * l / 2) + w * (3.4 * big), w, d, (3.7 * big, 2.2, big * l), "sponge")
        elif kind == "weed":                                              # three flat fronds
            for a, l in ((-0.5, 24.0), (0.0, 32.0), (0.5, 24.0)):
                for m in range(5):
                    q = (m + 0.5) / 5
                    d = W.unit(u * math.cos(a * q * 1.6) + v * math.sin(a * q * 1.6))
                    f.plate(o + (u * math.cos(a * 0.8 * (0.4 + q)) + v * math.sin(a * 0.8 * (0.4 + q))) * (big * l * q) + NEAR * 2.0, NEAR, d, (big * (7.0 - 3.4 * q), 2.4, big * l / 5 * 0.95), "weed")
        else:                                                             # an anemone: a stub and a crown
            f.plate(o + u * (4.0 * big), NEAR, u, (9.0 * big, 7.0, 9.0 * big), "anemone")
            for i in range(9):
                a = 1.75 * (i - 4) / 4.0
                d = W.unit(u * math.cos(a) + v * math.sin(a))
                f.plate(o + u * (9.0 * big) + d * (7.5 * big), NEAR, d, (2.8 * big, 2.6, 12.0 * big), "anemone")
    for x, y, a, what, big in ((-20, 12, -38, "weed", 1.1), (20, 12, 40, "sponge", 1.0), (-13, -28, 200, "sponge", 1.0), (14, -28, 162, "weed", 1.0),
                               (-52, 32, -8, "anemone", 1.15), (54, 32, 8, "weed", 0.9), (-60, 10, -60, "weed", 0.8), (61, 8, 70, "anemone", 1.0), (0, -6, 0, "anemone", 1.3)):
        dress(x, y, a, what, big)
    # the sprig in the raised claw
    hx, hy = B[0] + k * 22.0, B[1] + k * 58.0 + 12.0
    for a in (-1.1, -0.5, 0.1):
        chain(f, ((hx, hy, 6), (hx + 16 * math.sin(a) - 2, hy + 14 * math.cos(a), 8)), 4.6, 3.0, "sprig", 2.4, step=4.6)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DressesUp": (dresses_up, "A decorator crab, bare and then dressed.", "Hooks all over its shell, and it hangs the whole neighbourhood on them. When it moves house it changes clothes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
