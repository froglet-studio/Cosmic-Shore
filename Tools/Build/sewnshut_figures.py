#!/usr/bin/env python3
"""A hydra that makes another, and ants that sew."""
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


def one_makes_two():
    """How a hydra makes another, in three pictures side by side, all hanging head down from the under side of a floating leaf: a slim tube with a ring of long thin arms trailing; the same with a bump on its side; the same with a small whole hydra, arms and all, growing out of its side; and past them the young one hung up on its own."""
    f = Figure()
    for i in range(15):                                                  # the leaf, seen from the side, with its stalk
        x = -91.0 + 13.0 * i
        f.plate(at(x, 88.0 + 5.0 * abs(x / 91.0) ** 3), UP, RIGHT, (52.0 * math.sqrt(max(0.1, 1.0 - (x / 100.0) ** 2)), 5.0, 12.4), "leaf")
    def hydra(x, y, h, w, arms, L, lean=0.0, bend=0.0):
        """Hung from (x, y), its foot up: h long, w wide, its arms L long, leaning by lean from straight down."""
        n = max(3, round(h / 9.0))
        p = at(x, y)
        mid = None
        for m in range(n):
            q = (m + 0.5) / n
            a = lean + bend * q
            d = at(math.sin(a), -math.cos(a))
            r = w * (0.62 + 0.5 * math.sin(math.pi * min(1.0, 0.85 * q + 0.1)))
            f.plate(p + d * (h / n / 2), NEAR, d, (r, r, h / n * 0.96), "tube")
            p = p + d * (h / n)
            mid = p if mid is None and q > 0.45 else mid
        a = lean + bend
        for j in range(arms):
            q = (j - (arms - 1) / 2.0) / ((arms - 1) / 2.0)
            z = 7.0 * (-1.0) ** j
            pts = [(float(p @ RIGHT), float(p @ UP), 0.0)]
            for s in (0.25, 0.5, 0.75, 1.0):
                b = a + 0.62 * q + 0.42 * math.sin(6.0 * s + 1.9 * j)
                pts.append((pts[-1][0] + math.sin(b) * L / 4, pts[-1][1] - math.cos(b) * L / 4, z * s))
            chain(f, pts, 3.8, 2.4, "arm", 3.2, step=8.0)
        return mid
    hydra(-74.0, 85.0, 74.0, 13.0, 6, 78.0)
    B = hydra(-20.0, 85.0, 74.0, 13.0, 6, 78.0)
    f.plate(B + RIGHT * 12.5, NEAR, W.unit(at(1.0, -0.35)), (13.0, 13.0, 12.0), "bump")
    B = hydra(34.0, 85.0, 74.0, 13.0, 6, 78.0)
    hydra(float(B @ RIGHT) + 7.0, float(B @ UP) + 6.0, 30.0, 11.0, 4, 32.0, 1.0, -0.3)
    hydra(88.0, 87.0, 32.0, 11.0, 4, 36.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def sewn_shut():
    """Weaver ants building with leaves: two big leaves side by side hanging from one twig, a gap between them, a chain of ants stretched across the gap holding one edge in their jaws and gripping the other with their feet, pulling the two together, and higher up, where the edges already meet, one ant holding a grub that lays the thread that glues them."""
    f = Figure()
    chain(f, ((-100.0, 92.0), (-30.0, 98.0), (40.0, 94.0), (100.0, 100.0)), 8.0, 6.0, "twig", 8.0, step=9.0, z=-6.0)
    def edge(q):                                                         # how far the leaf's inner edge stands from the middle, top to foot
        return 3.0 + 31.0 * q ** 1.3
    for g in (-1.0, 1.0):
        n = 17
        for i in range(n):
            q = (i + 0.5) / n
            y = 84.0 - 184.0 * q
            inner = edge(q)
            outer = inner + 62.0 * math.sin(math.pi * min(1.0, 0.08 + 0.92 * q)) ** 0.7
            mid = (inner + outer) / 2
            f.plate(at(g * mid, y, 0.0), NEAR, UP, (4.4, 4.0, 10.4), "rib")
            for s in (-1.0, 1.0):                                        # the blade, its strips slanting down and away from the rib like veins
                L = (outer - inner) / 2 - 2.6
                if L > 3.0:
                    d = W.unit(at(s, -0.42))
                    f.plate(at(g * mid + s * (2.6 + L / 2), y - 0.21 * L, -4.0), NEAR, d, (8.8, 3.4, L * 1.05), "leaf")
        chain(f, ((g * 32.0, 92.0), (g * 36.0, 84.0)), 5.0, 5.0, "stalk", 5.0, z=-6.0)
    def ant(x, y, a, k, z=8.0):
        """Head along a, seen from above, legs out both sides."""
        d = at(math.sin(a), math.cos(a))
        e = W.unit(np.cross(d, NEAR))
        for s, w, L in ((-9.0, 7.0, 10.0), (-1.4, 3.6, 5.0), (3.4, 4.6, 5.0), (9.4, 6.6, 6.6)):
            f.plate(at(x, y, z) + d * s * k, NEAR, d, (w * k, w * k * 0.9, L * k), "ant")
        for s, lean in ((4.6, 0.7), (1.6, 0.0), (-1.4, -0.8)):
            for g in (-1.0, 1.0):
                u = W.unit(e * g + d * lean)
                f.plate(at(x, y, z - 1.0) + d * s * k + u * 7.0 * k, NEAR, u, (1.9 * k, 1.9, 10.0 * k), "antleg")
        for g in (-1.0, 1.0):
            u = W.unit(d + e * 0.7 * g)
            f.plate(at(x, y, z) + d * 13.0 * k + u * 4.4 * k, NEAR, u, (1.8 * k, 1.8, 8.0 * k), "antleg")
    for y, k in ((-24.0, 1.0), (-58.0, 1.0), (-88.0, 1.0)):              # the pullers, one or two to a gap
        q = (84.0 - y) / 184.0
        w = 2.0 * edge(q)
        m = 1 if w < 48.0 else 2                                         # a gap too wide for one ant is bridged by two, waist held in jaws
        for i in range(m):
            ant(-w / 2 + w * (i + 0.5) / m, y, math.pi / 2, w / m / 24.0)
    ant(-24.0, 40.0, 0.9, 1.5, 9.0)                                      # the one with the grub
    for i in range(4):
        f.plate(at(-1.0 + 5.2 * i, 58.0 + 2.0 * i, 10.0), NEAR, W.unit(at(1.0, 0.35)), (8.0 - 0.8 * i, 7.0, 5.0), "grub")
    for i in range(5):                                                   # the stitches
        f.plate(at(0.0, 80.0 - 11.0 * i, 4.0), NEAR, W.unit(at(1.0, 0.5 * (-1.0) ** i)), (2.2, 2.2, 15.0 + 1.6 * i), "thread")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneMakesTwo": (one_makes_two, "How a hydra buds: alone, with a bump, with a small one growing from its side, and the small one on its own foot.", "No second hydra was needed. Each element is its own plant."),
    "SewnShut": (sewn_shut, "Weaver ants pulling two leaves together across a gap while another sews the edges with a silk-spinning grub.", "The baby is the needle. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
