#!/usr/bin/env python3
"""An archerfish under water and a beetle on a twig: the light bends at the surface, so the beetle seems to sit higher than it does."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def aims_where_it_is_not():
    """Why an archerfish must not aim at what it sees: the water cut open, its top a line of waves; under it at the left the fish slanting up, side on, two dark bars, big eye near its mouth; above it at the upper right a twig with a beetle on it; from the beetle a line of light comes down to the water, bends there and goes on steeper to the fish's eye; carried straight on from the eye a dotted line leads up to a second beetle, drawn only in dots, where nothing sits."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * (-25) + UP * (25), *a, **k)
    chain(f, [(x, 0 + 2.0 * math.sin(x / 8.0), 0) for x in range(-72, 108, 5)], 3.4, 3.4, "top of the water", 14.0, step=5.6)
    # the fish, slanting up to the right
    g = 1.02
    c, s = math.cos(g), math.sin(g)
    def p(x, y):
        return (-29 + c * x - s * y, -54 + s * x + c * y)
    F = [(34, 2), (24, 10), (4, 17), (-14, 15), (-26, 6), (-40, 16), (-42, -14), (-28, -6), (-14, -13), (4, -14), (22, -8)]
    rim(f, [p(*q) for q in F], "archerfish", 4.2, 9.0, step=4.8)
    for x in (10, -8):
        a, b = p(x, 12), p(x - 2, 1)
        chain(f, ((a[0], a[1], 2), (b[0], b[1], 2)), 6.0, 4.0, "dark bar", 5.0, step=4.4)
    e = p(21, 2)
    ringof(f, e[0], e[1], 4.4, "eye", 2.6, 5.0, 3.6)
    a, b, d = p(-4, 17), p(-14, 26), p(-22, 16)
    chain(f, ((a[0], a[1], 0), (b[0], b[1], 0), (d[0], d[1], 0)), 3.0, 2.4, "back fin", 3.0, step=4.4)
    # beetle on its twig
    def beetle(x, y, dots):
        O = [(x + 11 * math.cos(TAU * q / 12), y + 7.4 * math.sin(TAU * q / 12)) for q in range(12)]
        if dots:
            for q in range(0, 12):
                f.plate(at(*O[q]), NEAR, UP, (3.0, 3.0, 3.0), "beetle that is not there")
            for q in (-1, 0, 1):
                f.plate(at(x + 6 * q, y - 13), NEAR, UP, (2.0, 2.0, 2.0), "beetle that is not there")
            f.plate(at(x - 16, y), NEAR, UP, (3.0, 2.4, 3.0), "beetle that is not there")
        else:
            rim(f, O, "beetle", 4.0, 8.0, step=4.4)
            chain(f, ((x - 9, y + 1, 4), (x + 9, y + 1, 4)), 3.0, 3.0, "wing case", 6.0, step=4.4)
            f.plate(at(x - 15, y), NEAR, UP, (6.4, 7.0, 6.4), "head")
            for q in (-1, 0, 1):
                chain(f, ((x + 6 * q, y - 8, 2), (x + 8 * q, y - 14, 2)), 2.0, 1.6, "leg", 2.6, step=4.0)
    beetle(74, 46, False)
    chain(f, ((54, 30, 0), (78, 29, 0), (112, 37, 0)), 4.6, 5.6, "twig", 5.6, step=5.6)
    for x, y, h in ((97, 40, 0.8),):
        chain(f, ((x, y, 0), (x + 6, y + 14 * h, 0), (x + 18, y + 20 * h, 0)), 5.4, 3.0, "leaf", 2.6, step=4.6)
    bx, by = 0.0, 0.0
    chain(f, ((e[0] + 3, e[1] + 6, 6), (bx, by, 6)), 2.4, 2.4, "light in the water", 3.0, step=5.0)
    chain(f, ((bx + 2, by + 1, 6), (54, 34, 6)), 2.4, 2.4, "light in the air", 3.0, step=5.0)
    dx, dy = bx - e[0], by - e[1]
    L = math.hypot(dx, dy)
    dx, dy = dx / L, dy / L
    for i in range(9):
        t = 12 + 9.0 * i
        f.plate(at(bx + dx * t, by + dy * t + 2, 0), NEAR, W.unit(RIGHT * dx + UP * dy), (2.8, 3.0, 4.6), "where it seems to be")
    beetle(bx + dx * 104, by + dy * 104, True)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AimsWhereItIsNot": (aims_where_it_is_not, "An archerfish under water and a beetle on a twig: the light bends at the surface, so the beetle seems to sit higher than it does.", "It has learned not to believe its eyes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
