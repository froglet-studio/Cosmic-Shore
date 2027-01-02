#!/usr/bin/env python3
"""The skeleton of a chameleon on its twig: a helmet, an eye as big as a room, tongs for feet and a rolled tail."""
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




def ribs(f, spine, first, n, long, wide, lean=2.0, z0=4.0, w=2.6, taper=0.8):
    """A cage of ribs hung from the points of a backbone, both sides, longest a third of the way back."""
    for i in range(n):
        x, y = spine[first + i]
        L = long * (1.0 - taper * ((i - 0.35 * n) / n) ** 2)
        for g in (-1.0, 1.0):
            chain(f, ((x, y - 4, z0), (x - lean, y - 0.4 * L, z0 + wide * g), (x + lean, y - 0.8 * L, z0 + 0.8 * wide * g), (x + 2.5 * lean, y - L, z0 + 0.3 * wide * g)), w, w * 0.8, "rib", 2.8, step=5.4)


def backbone(f, pts, w0, w1, step=6.4, spike=None, z=4.0):
    """Bead after bead along a line of points; spike(q) is how long the spine on top of each bead is. Gives the beads."""
    out, carry = [], 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        s = carry
        while s < L:
            out.append((a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L, (b[0] - a[0]) / L, (b[1] - a[1]) / L))
            s += step
        carry = s - L
    for i, (x, y, dx, dy) in enumerate(out):
        q = i / max(1.0, len(out) - 1.0)
        w = w0 + (w1 - w0) * q
        f.plate(at(x, y, z), NEAR, at(dx, dy), (w, w, step * 0.86), "backbone")
        L = spike(q) if spike else 0.0
        if L > 2.0:
            ox, oy = (-dy, dx) if dx > 0 else (dy, -dx)
            bar(f, at(x + ox * w / 2, y + oy * w / 2, z), at(x + ox * (w / 2 + L) + (-0.3 * L if dx > 0 else 0.3 * L) * -1.0, y + oy * (w / 2 + L), z), 2.6, 2.8, "spine", 5.2)
    return [(x, y) for x, y, _, _ in out]


def holds_on_five_ways(seed=0):
    """A chameleon's skeleton on a twig, from the side, facing right: a skull with a tall pointed helmet at the back and a
    great round eye hole, a high narrow back of long spines, thin ribs, four thin legs each ending in a pair of tongs
    that grips the twig, and a tail rolled into a flat spiral."""
    f = Figure()
    for i in range(27):
        x = -84.0 + 6.8 * i
        f.plate(at(x, -72.0 + 0.10 * x, 0.0), NEAR, W.unit(RIGHT + UP * 0.10), (8.0, 9.0, 6.3), "twig")
    skull = ((34, 24), (30, 44), (22, 74), (36, 68), (56, 56), (74, 40), (86, 24), (82, 18), (60, 18), (44, 16))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 2.0, 3.7, holes=((58, 37, 8.6),))
    f.plate(at(58.0, 37.0, 4.0), NEAR, UP, (4.0, 3.0, 4.0), "eye")
    chain(f, ((42, 10, 0), (60, 8, 0), (82, 12, 0)), 6.0, 4.0, "jaw", 5.0, step=4.8)
    S = backbone(f, ((32, 30), (18, 36), (0, 36), (-20, 28), (-38, 14), (-50, -2)), 6.6, 5.0, 6.2, lambda q: 13.0 * math.sin(math.pi * (0.15 + 0.7 * q)))
    ribs(f, S, 2, 10, 44.0, 9.0, 1.0, w=2.4, taper=0.9)
    n, a0 = 46, math.radians(150.0)                                       # the rolled tail
    cx, cy, R0 = -58.0, -34.0, 33.0
    chain(f, ((-50, -4, 4), (-46, -14, 4)), 5.0, 5.0, "tail", 5.0, step=5.0)
    t, prev = math.radians(38.0), None
    for i in range(n):
        R = R0 * (1.0 - 0.80 * i / n)
        p = np.array([cx + R * math.cos(t), cy + R * math.sin(t)])
        w = 5.4 - 2.8 * i / n
        f.plate(at(p[0], p[1], 4.0), NEAR, at(math.sin(t), -math.cos(t)), (w, w, 4.4), "tail")
        t -= 5.2 / R
        if R < 8.0:
            break
    for x0, y0, x1, y1, x2, z in ((22, 4, 34, -26, 24, 13.0), (18, 4, 48, -20, 54, -9.0), (-30, -8, -10, -30, -14, 13.0), (-34, -8, -2, -34, 8, -9.0)):
        yb = -72.0 + 0.10 * x2 + 13.0
        chain(f, ((x0, y0, z), (x1, y1, z)), 4.8, 4.4, "upper leg", 5.0, step=5.0)
        f.plate(at(x1, y1, z), NEAR, UP, (6.4, 6.4, 6.4), "joint")
        for g in (-1.8, 1.8):
            chain(f, ((x1 + g, y1 - 4, z), (x2 + g, yb, z)), 2.6, 2.6, "lower leg", 3.4, step=5.0)
        for g in (-1.0, 1.0):                                             # the tongs
            chain(f, ((x2 + 2 * g, yb - 2, z), (x2 + 9 * g, yb - 9, z), (x2 + 8 * g, yb - 20, z * 0.8)), 3.6, 2.6, "tongs", 4.0, step=4.8)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HoldsOnFiveWays": (holds_on_five_ways, "The skeleton of a chameleon on its twig: a helmet, an eye as big as a room, tongs for feet and a rolled tail.", "Four hands and a rope, and still it tests every step twice. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
