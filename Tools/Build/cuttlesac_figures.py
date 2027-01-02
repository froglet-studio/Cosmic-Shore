#!/usr/bin/env python3
"""A cuttlefish pale and dark, and beside each a colour sac of its skin: a small ball, or pulled out wide by its muscles."""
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


def ten_thousand_little_umbrellas():
    """How a cuttlefish changes colour, in two rows: at the left of each a cuttlefish side on, facing right, with a wavy fin all round its body, a head with a big w-shaped eye and a bunch of tapering arms, above empty and pale, below filled in dark; at the right of each one of the colour sacs in its skin very large, seen from above with the ring of muscles round it: above, the muscles slack and long and the sac a small tight ball in the middle; below, the muscles short and thick, all pulling outward, and the sac spread out wide like an open umbrella."""
    f = Figure()

    def cuttle(ox, oy, dark):
        B = [(-46, 0), (-42, 9), (-30, 16), (-8, 18), (8, 15), (13, 9), (13, -9), (8, -15), (-8, -18), (-30, -16), (-42, -9)]
        rim(f, [(ox + x, oy + y) for x, y in B], "cuttlefish", 3.8, 8.0, step=4.8)
        # the skirt: a wavy fin all round the body, held just off it
        for s in (-1, 1):
            chain(f, [(ox - 46 + 5.6 * i, oy + s * (9 + 15 * math.sin(math.pi * (i + 0.6) / 11.2) ** 0.6 + 1.8 * math.sin(2.2 * i)), -2) for i in range(11)], 2.6, 2.6, "wavy fin", 3.0, step=4.4)
        if dark:
            shape(f, [(-39, 0), (-35, 7), (-26, 12), (-8, 13), (4, 10), (8, 5), (8, -5), (4, -10), (-8, -13), (-26, -12), (-35, -7)], ox, oy, 1.0, "dark skin", 5.0, 3.9)
        # a head apart from the body, with one big eye and arms that spread and taper
        rim(f, [(ox + 25 + 11 * math.cos(TAU * i / 12), oy + 11 * math.sin(TAU * i / 12)) for i in range(12)], "head", 3.2, 7.0, step=4.4)
        chain(f, ((ox + 17.5, oy + 4, 5), (ox + 21, oy - 1.5, 5), (ox + 25, oy + 3, 5), (ox + 29, oy - 1.5, 5), (ox + 32.5, oy + 4, 5)), 2.8, 2.8, "w of the eye", 4.0, step=3.0)
        for q, top in ((9, 17), (5, 7), (-1, -3), (-5, -12), (-9, -20)):
            chain(f, ((ox + 35, oy + 0.8 * q, 0), (ox + 47, oy + 1.1 * q + 0.2 * top, 0), (ox + 56, oy + top, 0), (ox + 60, oy + top - 5, 0)), 3.6, 1.6, "arm", 4.0, step=4.0)

    def sac(cx, cy, wide):
        r = 21.0 if wide else 7.0
        k = 0
        q = r
        while q > 1.5:
            n = max(1, int(TAU * q / 4.4))
            for i in range(n):
                a = TAU * i / n + k
                f.plate(at(cx + q * math.cos(a), cy + q * math.sin(a), 3), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (4.0, 5.0, 4.0), "colour sac")
            q -= 4.5; k += 0.4
        for i in range(10):
            a = TAU * i / 10
            c, s = math.cos(a), math.sin(a)
            if wide:
                chain(f, ((cx + 25 * c, cy + 25 * s, 0), (cx + 38 * c, cy + 38 * s, 0)), 6.4, 5.0, "muscle pulling", 6.0, step=4.2)
            else:
                w = 3.0
                chain(f, [(cx + q * c - w * math.sin(0.9 * j) * s, cy + q * s + w * math.sin(0.9 * j) * c, 0) for j, q in enumerate(np.linspace(11, 38, 8))], 2.4, 2.4, "muscle slack", 3.0, step=3.9)
    cuttle(-44, 48, False); sac(74, 46, False)
    cuttle(-44, -48, True); sac(74, -46, True)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TenThousandLittleUmbrellas": (ten_thousand_little_umbrellas, "A cuttlefish pale and dark, and beside each a colour sac of its skin: a small ball, or pulled out wide by its muscles.", "Changed its mind, and its skin agreed. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
