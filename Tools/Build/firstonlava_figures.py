#!/usr/bin/env python3
"""The first plants on a new lava flow: a fern and a small tree with a red brush of a flower, out of one crack."""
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


def somebody_has_to_be_first():
    """The first plants on a new lava flow: ropes of cooled lava folded one in another like cloth across the foot, split by a crack; out of the crack a young fern, two fronds open and one still rolled, and a small tree with round leaves and a red brush of a flower; behind them at the upper left the volcano, still smoking."""
    f = Figure()
    # ropes of lava
    for k in range(6):
        for s in (-1, 1):
            cx, r = (-52.0 if s < 0 else 50.0), 12.0 + 8.4 * k
            P = []
            for i in range(19):
                a = math.radians(-8 + 196 * i / 18)
                x, y = cx + r * 1.02 * math.cos(a), -88 + (0.62 * r + 4.0 * math.sin(3 * a + k * 0.5)) * math.sin(a)
                P.append((max(-104.0, min(104.0, x)), y, 1.5 * (6 - k)))
            P = [p for p in P if (p[0] < -3.5 if s < 0 else p[0] > 3.5)]
            if len(P) > 2:
                chain(f, P, 6.4, 6.4, "rope of lava", 12.0, step=6.0)
    # the fern
    def frond(pts, n, L):
        chain(f, [(x, y, 2) for x, y in pts], 3.0, 1.6, "fern stalk", 3.4, step=5.0)
        A = [np.array(p, float) for p in pts]
        S = [np.linalg.norm(b - a) for a, b in zip(A, A[1:])]
        T = sum(S)
        for i in range(n):
            s, k = T * (0.24 + 0.76 * i / (n - 1)), 0
            while k < len(S) - 1 and s > S[k]:
                s -= S[k]
                k += 1
            d = (A[k + 1] - A[k]) / S[k]
            c = A[k] + d * s
            for e in (-1, 1):
                m = d * 0.45 + np.array([-d[1], d[0]]) * e
                v = W.unit(RIGHT * float(m[0]) + UP * float(m[1]))
                q = L * (1 - 0.8 * i / (n - 1))
                f.plate(at(c[0], c[1], 2) + v * (0.5 * q + 1.0), NEAR, v, (4.2, 2.4, q), "leaflet of the fern")
    frond([(-3, -56), (-18, -18), (-40, 6), (-66, 12)], 13, 17)
    frond([(-2, -52), (-6, -16), (-11, 18), (-21, 42)], 12, 15)
    C = [(-3, -54), (-16, -44), (-28, -36)] + [(-39 + (12 - 0.75 * i) * math.cos(0.5 * i), -36 + (12 - 0.75 * i) * math.sin(0.5 * i)) for i in range(14)]
    chain(f, [(x, y, 3) for x, y in C], 5.0, 3.0, "frond still rolled", 5.0, step=4.0)
    # the tree
    chain(f, ((3, -58, -2), (16, -30, -2), (30, -10, -2), (36, 16, -2)), 7.0, 5.0, "stem of the tree", 7.0)
    for pts in (((30, -10), (52, 4), (66, 6)), ((36, 16), (30, 36), (32, 50)), ((36, 16), (54, 34), (60, 46))):
        chain(f, [(x, y, -1) for x, y in pts], 4.4, 3.0, "twig", 4.4, step=5.0)
    for x, y in ((60, 14), (74, 10), (68, -4), (52, -6), (22, 44), (24, 58), (40, 60), (42, 44), (46, 24), (68, 32), (72, 44)):
        for u, w in ((-4.2, 5.6), (0, 9.0), (4.2, 5.6)):
            f.plate(at(x + u, y), NEAR, UP, (3.9, 3.0, w), "round leaf")
    for i in range(17):
        a = math.radians(-14 + 11.6 * i)
        L = 19 + 3 * (i % 2)
        chain(f, ((60 + 5 * math.cos(a), 50 + 5 * math.sin(a), 5), (60 + L * math.cos(a), 52 + L * math.sin(a), 5)), 1.8, 1.4, "brush of the flower", 2.4, step=5.0)
        f.plate(at(60 + (L + 2.4) * math.cos(a), 52 + (L + 2.4) * math.sin(a), 5), NEAR, UP, (3.0, 3.0, 3.0), "tip of the brush")
    # the volcano
    V = [(-104, 34), (-92, 48), (-82, 66), (-75, 71), (-68, 69), (-62, 71), (-56, 64), (-46, 50), (-34, 40), (-52, 32), (-80, 30)]
    shape(f, V, 0, 0, 1.0, "volcano", 1.0, 4.6)
    for x, y, r in ((-68, 82, 6), (-62, 95, 8), (-74, 98, 6)):
        puffs(f, x, y, -3, r, "smoke", 6.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SomebodyHasToBeFirst": (somebody_has_to_be_first, "The first plants on a new lava flow: a fern and a small tree with a red brush of a flower, out of one crack.", "No soil, no shade, no neighbours. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
