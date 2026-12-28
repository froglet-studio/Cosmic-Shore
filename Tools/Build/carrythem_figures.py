#!/usr/bin/env python3
"""A father who gives birth and a mother whose jaws are a cradle."""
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


def his_turn():
    """A seahorse father giving birth: a big ringed seahorse side on, upright, a long snout and a crown, its tail curled, bent forward over a great round belly, and out of the pouch in front a stream of tiny seahorses, each the same shape as him, spreading away across the water."""
    f = Figure()
    def horse(o, k, pts, thick, part):
        """The one shape, big or small: a ringed body along a line, slab after slab."""
        P = [(o + k * at(x, y), k * w) for x, y, w in pts]
        s = 0
        for (p, w), (q, v) in zip(P, P[1:]):
            L = float(np.linalg.norm(q - p))
            d = (q - p) / L
            n = max(1, round(L / (6.6 if k > 0.5 else 5.0)))
            for m in range(n):
                u = (m + 0.5) / n
                ww = w + (v - w) * u + (3.4 * k if s % 2 == 0 else 0.0)
                f.plate(p + (q - p) * u, NEAR, d, (ww, max(3.0, thick * ww), L / n * 0.94), part)
                s += 1
    BODY = ((-20.0, 64.0, 15.0), (-33.0, 48.0, 22.0), (-40.0, 30.0, 28.0), (-38.0, 10.0, 38.0), (-34.0, -10.0, 44.0), (-33.0, -28.0, 34.0), (-36.0, -46.0, 19.0), (-42.0, -62.0, 14.0), (-46.0, -80.0, 11.0), (-41.0, -97.0, 9.4), (-27.0, -104.0, 8.4), (-15.0, -97.0, 7.4), (-15.0, -84.0, 6.4), (-25.0, -80.0, 5.4))
    horse(at(0.0, 0.0), 1.0, BODY, 0.7, "father")
    for x, lo, hi in ((-26.0, 66.0, 86.0), (-20.0, 64.0, 93.0), (-14.0, 63.0, 94.0), (-8.0, 62.0, 90.0), (-2.0, 62.0, 82.0)):
        f.plate(at(x, (lo + hi) / 2), NEAR, UP, (5.7, 20.0, hi - lo), "head")
    chain(f, ((1.0, 71.0), (32.0, 60.0)), 9.0, 7.0, "snout", 9.0, step=6.0)
    f.plate(at(35.0, 59.0), NEAR, W.unit(at(1.0, -0.35)), (12.0, 10.0, 4.0), "snout")
    f.plate(at(-9.0, 80.0, 11.6), NEAR, UP, (6.0, 4.0, 6.0), "eye")
    for a in (-0.7, -0.15, 0.4):
        f.plate(at(-17.0, 92.0) + at(math.sin(a), math.cos(a)) * 9.0, NEAR, at(math.sin(a), math.cos(a)), (4.4, 6.0, 11.0), "crown")
    for m in range(7):                                                   # the fin on its back
        a = -0.75 + 0.22 * m
        d = at(-math.cos(a), math.sin(a) + 0.1)
        f.plate(at(-56.0, 16.0) + d * 15.0, NEAR, W.unit(d), (4.8, 2.6, 18.0), "fin")
    small = tuple((x + 34.0, y + 6.0, w * (0.72 if 20.0 > y > -35.0 else 1.0)) for x, y, w in ((-20.0, 64.0, 20.0), (-36.0, 40.0, 25.0), (-36.0, 0.0, 34.0), (-34.0, -30.0, 24.0), (-44.0, -66.0, 14.0), (-40.0, -92.0, 13.0), (-18.0, -92.0, 12.0)))
    for x, y, k in ((22.0, 6.0, 0.26), (36.0, -36.0, 0.3), (50.0, 32.0, 0.32), (68.0, -10.0, 0.34), (74.0, -66.0, 0.36), (92.0, 44.0, 0.36)):
        o = at(x, y, 7.0 * math.sin(x))
        horse(o, k, small, 0.8, "young")
        f.plate(o + k * at(20.0, 84.0), NEAR, UP, (30.0 * k, 20.0 * k, 26.0 * k), "young")
        f.plate(o + k * at(52.0, 74.0), NEAR, W.unit(at(1.0, -0.3)), (12.0 * k, 12.0 * k, 38.0 * k), "young")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def softest_teeth():
    """A crocodile carrying her young: her great head side on along the water's edge, long jaws a little open, teeth along both, and between the teeth a row of tiny crocodiles riding on her lower jaw, looking out; one more small one waits in front on the mud."""
    f = Figure()
    for i in range(15):
        f.plate(at(-100.0 + 14.0 * i, -98.0 + 1.0 * math.sin(2.0 * i)), NEAR, UP, (13.4, 62.0, 10.0), "mud")
    def under(x):
        return -53.0 + 0.27 * (x + 28.0)                                 # the lower edge of the lifted upper jaw
    for m in range(16):
        x = -28.0 + 7.4 * m
        q = m / 15
        h = 17.0 - 8.0 * q
        f.plate(at(x, -61.0 - h / 2 - 2.0 * math.sin(math.pi * q)), NEAR, UP, (7.1, 42.0 - 20.0 * q, h), "jaw")
        h = 22.0 * (1.0 - q) ** 1.4 + 10.0 + (5.0 if m in (13, 14) else 0.0)
        f.plate(at(x, under(x) + h / 2), NEAR, UP, (7.1, 40.0 - 19.0 * q, h), "jaw")
    for m in range(7):
        x = -10.0 + 15.4 * m
        z = 18.0 - 0.09 * x
        f.plate(at(x, under(x) - 2.6, z), NEAR, UP, (5.0, 3.4, 6.0), "tooth")
    for m in range(9):                                                   # the back of the head, the neck and the start of the back
        x = -35.4 - 7.4 * m
        hi = (-19.0, -18.0, -22.0, -29.0, -32.0, -32.0, -30.0, -27.0, -24.0)[m]
        lo = (-78.0, -80.0, -80.0, -78.0, -77.0, -78.0, -80.0, -82.0, -84.0)[m]
        for k in range(2):
            g = (hi - lo) / 2
            f.plate(at(x, lo + g * (k + 0.5)), NEAR, UP, (7.1, 46.0, g * 0.985), "head")
        if m > 2:
            f.plate(at(x, hi + 4.0), NEAR, W.unit(at(-0.5, 1.0)), (5.0, 26.0, 9.0), "scute")
    f.plate(at(-40.0, -13.0, 8.0), NEAR, UP, (17.0, 16.0, 10.0), "brow")
    f.plate(at(-37.0, -13.0, 17.4), NEAR, UP, (5.0, 4.0, 7.0), "eye")
    chain(f, ((-88.0, -72.0), (-76.0, -88.0), (-64.0, -92.0)), 15.0, 10.0, "leg", 10.0, step=8.0, z=28.0)
    def young(x, y, z, k=1.0, s=1.0):
        """Her own shape made small: a long tail, a low back, four bent legs, an eye bump and long jaws a little open."""
        for a, lo, hi in ((-33.0, 1.0, 3.6), (-28.0, 0.6, 4.6), (-23.0, 0.4, 5.8), (-18.0, 0.0, 7.4), (-13.0, 0.0, 9.0), (-8.0, 0.0, 9.6), (-3.0, 0.0, 9.6), (2.0, 0.6, 9.4), (7.0, 2.0, 10.4), (12.0, 2.4, 12.0)):
            f.plate(at(x + s * k * a, y + k * (lo + hi) / 2, z), NEAR, UP, (4.7 * k, 9.0 * k, (hi - lo) * k), "young")
        f.plate(at(x + s * k * 11.0, y + k * 14.4, z), NEAR, UP, (5.4 * k, 7.0 * k, 4.0 * k), "young")
        for b, lift in ((9.6, 0.24), (3.6, -0.08)):
            u = at(s * math.cos(lift), math.sin(lift))
            for m in range(3):
                f.plate(at(x + s * k * 14.6, y + k * b, z) + u * k * (3.0 + 6.0 * m), NEAR, u, (3.6 * k, (6.6 - 1.2 * m) * k, 5.7 * k), "young")
        for a, g in ((-13.0, -1.0), (3.0, 1.0)):
            chain(f, ((x + s * k * a, y + 3.0 * k), (x + s * k * (a + 5.0 * g), y + 1.0 * k), (x + s * k * (a + 4.0 * g), y - 5.0 * k)), 3.0 * k, 2.4 * k, "young", 3.0 * k, step=5.0, z=z + 7.0 * k)
    young(47.0, -54.0, 3.0, 1.0)
    young(54.0, -88.0, 27.0, 1.25, -1.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HisTurn": (his_turn, "A seahorse father with a stream of tiny seahorses leaving the pouch on his belly.", "She laid them. He did the rest. Each element is its own plant."),
    "SoftestTeeth": (softest_teeth, "A crocodile with her young riding in her open jaws.", "She can feel an egg crack with these. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
