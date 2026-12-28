#!/usr/bin/env python3
"""A tulip by day and night, a jumping spider's leap, and one whole giant kelp."""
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


def shuts_at_dusk():
    """A tulip by day and by night, side by side on one strip of ground: on the left under a sun with rays its petals stand wide open round their stamens, on the right under a thin moon the same flower is shut into a tight egg."""
    f = Figure()
    for i in range(15):
        f.plate(at(-84.0 + 12.0 * i, -98.0 - 1.4 * (i % 2)), UP, RIGHT, (46.0, 9.0, 11.4), "ground")
    def petal(x0, y0, a, bend, L, w, z, part="petal"):
        """A petal from (x0, y0), leaving at the angle a from straight up and turning by bend on its way out."""
        x, y, n = x0, y0, max(5, round(L / 5.6))
        for i in range(n):
            q = (i + 0.5) / n
            t = a + bend * q
            d = at(math.sin(t), math.cos(t))
            s = L / n
            c = at(x, y, z) + d * (s * 0.5)
            f.plate(c, NEAR, d, (max(4.0, w * math.sin(math.pi * min(0.97, 0.16 + 0.8 * q)) ** 0.8), 4.0, s * 0.93), part)
            x, y = x + s * math.sin(t), y + s * math.cos(t)
    for X, day in ((-46.0, True), (46.0, False)):
        chain(f, ((X, -94.0), (X + 1.0, -60.0), (X, -14.0)), 7.0, 6.0, "stem", 6.0)
        petal(X - 3.0, -92.0, -0.75, 0.75, 66.0, 15.0, 5.0, "leaf")
        petal(X + 3.0, -92.0, 0.7, -0.5, 54.0, 14.0, 5.0, "leaf")
        if day:
            for a, b, z in ((-1.0, 0.75, 3.0), (1.0, -0.75, 3.0), (-0.52, 0.2, -4.0), (0.52, -0.2, -4.0)):
                petal(X, -14.0, a, b, 52.0, 19.0, z)
            petal(X, -14.0, 0.0, 0.0, 30.0, 4.6, 7.0, "stamen")
            for g in (-1.0, 1.0):
                chain(f, ((X + 3.0 * g, -8.0), (X + 9.0 * g, 14.0)), 2.6, 2.6, "stamen", 3.0, z=7.0)
                f.plate(at(X + 9.6 * g, 18.0, 7.0), NEAR, UP, (4.6, 4.0, 7.0), "stamen")
        else:
            for a, b, z, w in ((-0.62, 1.24, -2.0, 19.0), (0.62, -1.24, -2.0, 19.0), (0.0, 0.0, 6.0, 23.0)):
                petal(X, -14.0, a, b, 56.0, w, z)
    orb(f, -46.0, 84.0, 0.0, 14.0, "sun", 3.0)
    for i in range(12):
        t = TAU * i / 12
        d = at(math.sin(t), math.cos(t))
        f.plate(at(-46.0, 84.0) + d * 25.0, NEAR, d, (4.0, 4.0, 11.0), "ray")
    for i in range(11):                                                  # a thin moon
        t = -1.35 + 2.7 * i / 10
        d = at(math.cos(t), math.sin(t))
        w = 3.0 + 9.0 * math.cos(t) ** 1.2
        f.plate(at(42.0, 84.0) + d * (21.0 - w * 0.5), NEAR, W.unit(np.cross(d, NEAR)), (w, 5.0, 5.6), "moon")
    for x, y in ((72.0, 62.0), (16.0, 98.0), (78.0, 100.0), (18.0, 60.0)):
        for d in (UP, RIGHT):
            f.plate(at(x, y), NEAR, d, (2.4, 3.0, 9.0), "star")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def ties_on_first():
    """A jumping spider in the middle of its leap, side on: a square head with one great round eye, a small egg of a body, front legs thrown forward and hind legs straight out behind, its safety line running back to the twig it left on the left, and a fly on a leaf ahead of it."""
    f = Figure()
    chain(f, ((-100.0, -84.0), (-88.0, -60.0), (-76.0, -26.0), (-72.0, 2.0)), 13.0, 7.0, "twig", 9.0, 8.0)   # the twig it left
    chain(f, ((-84.0, -60.0), (-64.0, -66.0), (-50.0, -80.0)), 6.0, 4.0, "twig", 5.0)
    E = W.unit(at(0.96, 0.2)); S = np.cross(E, NEAR)              # the way it flies, and its back
    C = at(8.0, 40.0)
    def p(u, v, z=0.0):
        return C + E * u + S * v + NEAR * z
    for i, (h, o) in enumerate(((24.0, 0.0), (27.0, 1.0), (28.0, 1.4), (27.0, 1.4), (25.0, 1.0))):   # the square head and chest
        f.plate(p(2.0 + 7.4 * i, o), NEAR, S, (6.9, 24.0, h), "head")
    for i in range(7):                                                   # the small soft body
        q = (i + 0.5) / 7
        h = 27.0 * math.sin(math.pi * (0.1 + 0.82 * q)) ** 0.7
        f.plate(p(-9.0 - 6.2 * i, 1.0 - 0.5 * i), NEAR, S, (5.7, h * 0.85, h), "body")
    for g in (-1.0, 1.0):
        f.plate(p(30.0, 5.0, 14.4 * g), NEAR * g, W.unit(E + S), (13.0, 5.0, 13.0), "eye")
        f.plate(p(18.0, 9.6, 13.4 * g), NEAR * g, E, (5.0, 3.4, 5.0), "eye")
        for (k0, k1, k2, k3) in (((30.0, -10.0), (48.0, 10.0), (64.0, 2.0), (74.0, -10.0)),      # two pairs reach
                                 ((24.0, -12.0), (42.0, -8.0), (56.0, -20.0), (62.0, -30.0)),
                                 ((10.0, -12.0), (-6.0, -26.0), (-28.0, -28.0), (-42.0, -24.0)),   # two pairs trail
                                 ((4.0, -11.0), (-16.0, -17.0), (-40.0, -17.0), (-60.0, -11.0))):
            z = 11.0 * g
            pts = [p(a, b, z + 2.4 * g * j) for j, (a, b) in enumerate((k0, k1, k2, k3))]
            for j, (a, b) in enumerate(zip(pts, pts[1:])):
                bar(f, a, b, (7.4, 6.0, 4.0)[j], 5.0, "leg", 7.0)
        f.plate(p(38.0, -9.0, 5.0 * g), NEAR, W.unit(E - S * 0.6), (5.4, 5.0, 11.0), "palp")
    a, b = p(-51.0, -2.0), at(-73.0, 1.0)                                 # the line it tied on first
    for i in range(9):
        q0, q1 = i / 9.0, (i + 1) / 9.0
        f1 = lambda q: a + (b - a) * q - UP * (9.0 * math.sin(math.pi * q))
        u, v = f1(q0), f1(q1)
        f.plate((u + v) * 0.5, NEAR, W.unit(v - u), (2.0, 2.0, float(np.linalg.norm(v - u)) * 0.95), "line")
    chain(f, ((104.0, -84.0), (92.0, -52.0), (78.0, -30.0)), 7.0, 5.0, "stem", 5.0)      # the leaf ahead
    for i in range(9):
        q = (i + 0.5) / 9
        f.plate(at(52.0 + 56.0 * q, -34.0 + 13.0 * q), W.unit(UP - RIGHT * 0.23), RIGHT + UP * 0.23, (40.0 * math.sin(math.pi * (0.08 + 0.86 * q)), 4.0, 6.2), "leaf")
    F = at(84.0, -13.0)                                                   # the fly on it, back turned
    for i, h in enumerate((9.0, 13.0, 15.0, 13.0, 10.0)):
        f.plate(F + RIGHT * (5.0 * (i - 2)), NEAR, UP, (4.6, 11.0, h), "fly")
    f.plate(F + at(-15.0, 2.0), NEAR, UP, (6.0, 12.0, 11.0), "fly")
    for g in (-1.0, 1.0):
        f.plate(F + at(9.0, 9.4, 5.0 * g), W.unit(UP + NEAR * 0.7 * g), W.unit(at(1.0, 0.28)), (8.0, 2.4, 24.0), "wing")
        for x in (-9.0, 0.0, 9.0):
            f.plate(F + at(x, -8.6, 6.0 * g), NEAR, W.unit(at(0.2, -1.0)), (2.4, 2.6, 7.0), "fly")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def holds_on_floats_up():
    """One giant kelp from rock to surface: a claw of roots gripping a boulder, two long stems leaning in the current, up each a row of round floats with a long blade streaming from every one, all one way, and two small fish among them."""
    f = Figure()
    for i, (x, y, w, h) in enumerate(((-34.0, -106.0, 20.0, 15.0), (-14.0, -102.0, 20.0, 23.0), (6.0, -101.0, 20.0, 25.0), (26.0, -104.0, 20.0, 19.0), (44.0, -108.0, 16.0, 11.0))):
        f.plate(at(x, y), NEAR, RIGHT, (h, 34.0, w - 0.8), "rock")
    for a in (-1.25, -0.8, -0.35, 0.2, 0.65, 1.1):                       # the holdfast: claws, not roots
        chain(f, ((0.0, -72.0), (17.0 * math.sin(a), -80.0), (30.0 * math.sin(a), -87.0 - 7.0 * abs(math.sin(a)))), 6.4, 4.0, "holdfast", 6.0, z=14.0 * math.cos(a * 1.6))
    for s, (x0, x1, top, z) in enumerate(((-4.0, -62.0, 98.0, -5.0), (5.0, 18.0, 84.0, 6.0))):
        def stem(q, x0=x0, x1=x1, top=top, z=z):
            return at(x0 + (x1 - x0) * math.sin(q * math.pi / 2) + 3.0 * math.sin(q * 9.0), -74.0 + (top + 74.0) * q, z)
        n = 30
        for i in range(n):
            a, b = stem(i / n), stem((i + 1) / n)
            f.plate((a + b) * 0.5, NEAR, W.unit(b - a), (5.6, 5.0, float(np.linalg.norm(b - a)) * 0.95), "stem")
        for i in range(8 - s):                                           # a float, then its blade, all streaming one way
            q = 0.19 + 0.112 * i
            a = stem(q)
            f.plate(a + at(7.0, 3.0), NEAR, W.unit(at(1.0, 0.45)), (9.0, 9.0, 10.0), "float")
            x, y = 12.6, 5.4
            for m, w in enumerate((8.0, 11.0, 12.0, 11.0, 8.6, 5.0)):
                e = 0.42 - 0.17 * m + 0.05 * (i % 3)
                x, y = x + 3.5 * math.cos(e), y + 3.5 * math.sin(e)
                f.plate(a + at(x, y), NEAR, at(math.cos(e), math.sin(e)), (w, 3.0, 6.6), "blade")
                x, y = x + 3.5 * math.cos(e), y + 3.5 * math.sin(e)
        a = stem(1.0)
        chain(f, ((x1 + 3.0, top + 2.0), (x1 + 22.0, top + 9.0), (x1 + 44.0, top + 4.0)), 9.0, 5.0, "blade", 3.0, z=z)
    for x, y, g, k in ((-62.0, -8.0, 1.0, 1.2), (76.0, -40.0, -1.0, 1.2)):
        for i, h in enumerate((7.0, 12.0, 14.0, 13.0, 9.0, 5.0)):
            f.plate(at(x + g * k * (12.0 - 4.8 * i), y, 12.0), NEAR, UP, (4.4 * k, 6.0, h * k), "fish")
        for v in (-1.0, 1.0):
            f.plate(at(x - g * k * 17.0, y + 3.6 * v * k, 12.0), NEAR, W.unit(at(-g, 0.9 * v)), (4.4, 3.4, 10.0 * k), "fish")
    lit(f, clear=16.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ShutsAtDusk": (shuts_at_dusk, "A tulip open in the sun and the same tulip shut under the moon.", "Open for business until the light goes. Each element is its own plant."),
    "TiesOnFirst": (ties_on_first, "A jumping spider in mid leap at a fly, its safety line running back to the twig it left.", "It never jumps without tying itself on. Each element is its own plant."),
    "HoldsOnFloatsUp": (holds_on_floats_up, "One giant kelp from its grip on a rock to the surface, every blade held up by its own float.", "It has no wood and no need of any. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
