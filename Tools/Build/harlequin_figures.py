#!/usr/bin/env python3
"""A harlequin shrimp tipping over a sea star to eat it from the feet up."""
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


def starts_at_the_toes():
    """A harlequin shrimp at its supper: a sea star with five fat knobbled arms seen from above, one arm bent up off the ground at the tip; and on that arm a little shrimp side on, with a pair of great flat paddles for claws, leaf-shaped feelers on its nose, big round spots on a humped body and thin legs, tipping the star over to get at its feet."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p + RIGHT * 15.0 - UP * 17.0, n, a, tuple(0.9 * v for v in s), part)
    cx, cy = -30.0, -30.0
    def arm(a, long, bend):
        pts = [(cx + 10.0 * math.cos(a), cy + 10.0 * math.sin(a))]
        for m in range(1, 15):
            q = m / 14.0
            b = a + bend * q * q
            x, y = pts[-1]
            pts.append((x + long / 14.0 * math.cos(b), y + long / 14.0 * math.sin(b)))
        for m in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[m], pts[m + 1]
            d = W.unit(at(x1 - x0, y1 - y0))
            s = W.unit(np.cross(d, NEAR))
            w = 25.0 - 14.0 * (m / 13.0) ** 1.3
            p = at(0.5 * (x0 + x1), 0.5 * (y0 + y1))
            for g in (-1.0, 1.0):
                f.plate(p + s * (g * 0.27 * w), NEAR, d, (0.46 * w, 10.0, long / 14.0 - 0.3), "sea star")
            if m % 2 == 0:
                for g in (-0.5, 0.0, 0.5):
                    f.plate(p + s * (g * w * 0.7) + NEAR * 7.0, NEAR, d, (3.2, 5.0, 3.2), "knob")
    for q in range(6):                                                    # the middle of the star
        for r in range(-1, 2):
            f.plate(at(cx - 11.0 + 4.4 * q, cy + 7.0 * r), NEAR, UP, (4.2, 11.0, 6.6), "sea star")
    base = 0.62
    for m in range(5):
        a = base + TAU * m / 5.0
        arm(a, 62.0 if m else 74.0, (0.55 if m == 0 else (0.25 if m % 2 else -0.25)))
    # the shrimp, on the lifted arm, facing left
    shape(f, ((30, 48), (22, 54), (24, 62), (34, 68), (48, 72), (62, 70), (76, 62), (86, 48), (90, 34), (82, 34), (76, 44), (64, 50), (48, 50)), 0.0, 0.0, 1.0, "shrimp", 9.0, 3.8, holes=((44.0, 62.0, 4.4), (60.0, 60.0, 4.6), (75.0, 53.0, 3.8)))
    for g in (-1.0, 0.0, 1.0):
        d = W.unit(at(0.25 + 0.5 * g, -1.0))
        f.plate(at(86.0, 33.0) + d * 6.0, NEAR, d, (5.6, 4.0, 11.0), "tail fan")
    f.plate(at(21.0, 63.0), NEAR, W.unit(at(-0.7, 1.0)), (4.4, 5.0, 9.0), "shrimp eye")
    for a in (2.1, 2.75):                                                 # leaf-shaped feelers
        d = at(math.cos(a), math.sin(a))
        for m, w in enumerate((3.0, 7.0, 9.0, 6.0)):
            f.plate(at(22.0, 60.0) + d * (6.0 + 4.6 * m), NEAR, d, (w, 3.0, 4.4), "feeler")
    for x, y, a, z in ((22.0, 50.0, 3.75, 6.0), (31.0, 47.0, 4.3, -4.0)):    # the paddles
        d = at(math.cos(a), math.sin(a))
        for m, w in enumerate((4.0, 5.0, 13.0, 19.0, 21.0, 18.0, 11.0)):
            f.plate(at(x, y, z) + d * (2.0 + 4.6 * m), NEAR, d, (w, 5.0, 4.4), "paddle")
    for x in (44.0, 53.0, 62.0):
        chain(f, ((x, 50.0, 4.0), (x + 7.0, 38.0, 6.0), (x + 1.0, 22.0, 6.0)), 3.4, 2.8, "shrimp leg", 3.6, step=4.4)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StartsAtTheToes": (starts_at_the_toes, "A harlequin shrimp tipping over a sea star to eat it from the feet up.", "It is no bigger than your thumb and it has all week. It starts at the toes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
