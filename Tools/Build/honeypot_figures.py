#!/usr/bin/env python3
"""Honeypot ants hanging from the roof of their nest, bellies round with honey."""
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


def larder_has_legs(seed=0):
    """Honeypot ants, their room cut open: a round-roofed hollow in a thick block of ground with a shaft going up to
    the air; from the roof hang five ants by their feet, each with an ordinary small head and chest and a belly
    swollen to a great round ball; on the floor a slim worker reaches up to one of them, mouth to mouth."""
    f = Figure()
    room = tuple((66.0 * math.cos(TAU * i / 22), -8.0 + 58.0 * math.sin(TAU * i / 22) if math.sin(TAU * i / 22) > 0 else -8.0 + 50.0 * math.sin(TAU * i / 22)) for i in range(22))
    for i in range(40):                                                   # the ground, cut: thick ring round the room
        a, b = TAU * i / 40, TAU * (i + 1) / 40
        m = 0.5 * (a + b)
        if abs(math.cos(m)) < 0.13 and math.sin(m) > 0:
            continue
        for j in range(3):
            rx, ry = 74.0 + 9.4 * j, (62.0 if math.sin(m) > 0 else 54.0) + 9.4 * j
            p = at(rx * math.cos(m), -6.0 + ry * math.sin(m))
            t = W.unit(at(-rx * math.sin(m), ry * math.cos(m)))
            f.plate(p, NEAR, t, (8.4, 20.0, TAU / 40 * math.hypot(rx * math.sin(m), ry * math.cos(m)) * 0.92), "ground")
    for g in (-1.0, 1.0):
        for y in (76.0, 85.0):
            f.plate(at(12.0 * g, y), NEAR, UP, (7.0, 20.0, 8.0), "shaft")
        f.plate(at(20.0 * g, 86.0), NEAR, UP, (9.0, 20.0, 5.0), "shaft")
    def pot(x, y, r, z=0.0, g=1.0):
        n = 9                                                             # the ball, solid all round
        for i in range(n):
            b = math.pi * ((i + 0.5) / n - 0.5)
            m = max(3, round(TAU * r * math.cos(b) / 6.2))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                o = at(math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
                f.plate(at(x, y - r, z) + o * r, o, W.unit(np.cross(o, at(-math.sin(a), 0.0, math.cos(a)))), (TAU * r * math.cos(b) / m * 0.86, 2.4, math.pi * r / n * 0.84), "honey ball")
        orb(f, x + 0.0, y + 4.0, z, 4.4, "chest", 2.6)
        orb(f, x + 8.4 * g, y + 5.0, z, 5.0, "head", 2.8)
        for h in (-1.0, 0.0, 1.0):
            chain(f, ((x + 2.5 * h, y + 6, z + 4), (x + 8.0 * h, y + 11, z + 5), (x + 6.0 * h, y + 18, z + 3)), 2.4, 2.0, "leg", 2.4, step=5.0)
        chain(f, ((x + 12 * g, y + 7, z), (x + 17 * g, y + 11, z), (x + 20 * g, y + 6, z)), 2.0, 1.8, "feeler", 2.0, step=4.4)
    pot(-44.0, 14.0, 13.5, 0.0, -1.0)
    pot(-17.0, 30.0, 14.5, 0.0, -1.0)
    pot(17.0, 30.0, 14.5, 0.0, 1.0)
    pot(45.0, 14.0, 13.5, 0.0, 1.0)
    # the worker on the floor, ordinary size, reaching up
    for x, y, r in ((-22.0, -45.0, 7.4), (-9.0, -41.0, 4.6), (1.0, -35.0, 5.6)):
        orb(f, x, y, 0.0, r, "worker", 3.2)
    for h in (-1.0, 0.0, 1.0):
        chain(f, ((-9 + 2 * h, -44, 4), (-9 + 9 * h, -46, 6), (-9 + 13 * h, -56, 6)), 2.6, 2.2, "leg", 2.6, step=5.0)
    for d in (0.0, 5.0):
        chain(f, ((4 + d, -30, 2), (8 + d, -22, 2), (13 + d, -21, 2)), 2.0, 1.8, "feeler", 2.0, step=4.6)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheLarderHasLegs": (larder_has_legs, "Honeypot ants hanging from the roof of their nest, bellies round with honey.", "They have not walked since spring. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
