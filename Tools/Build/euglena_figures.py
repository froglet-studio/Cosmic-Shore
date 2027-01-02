#!/usr/bin/env python3
"""A euglena: one cell that swims with a whip like an animal and eats light like a plant."""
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


def cannot_decide_what_it_is():
    """A euglena very much enlarged: one long cell like a spindle lying aslant, drawn as a thick edge with slanting ridges along its skin, blunt at the front and drawn out to a point behind; a mouth-like pocket at its front with one long whip waving out of it, a small eye spot beside the pocket, a round nucleus with a dark middle, and green discs all along both sides, each a flat oval."""
    f = Figure()
    t = math.radians(28)
    R = lambda x, y: (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t) - 8)
    D = lambda x, y: W.unit(RIGHT * (x * math.cos(t) - y * math.sin(t)) + UP * (x * math.sin(t) + y * math.cos(t)))
    up = [(70, 7), (66, 17), (54, 26), (34, 33), (8, 36), (-20, 33), (-46, 24), (-68, 12), (-86, 4), (-97, 0)]
    lo = [(-97, 0), (-86, -5), (-68, -13), (-46, -24), (-20, -33), (8, -36), (34, -33), (54, -26), (67, -15), (70, -5)]
    rim(f, [R(x, y) for x, y in up], "skin", 5.4, 9.0, step=5.2, closed=False)
    rim(f, [R(x, y) for x, y in lo], "skin", 5.4, 9.0, step=5.2, closed=False)
    # the pocket and the whip
    P = [(70, 7), (60, 5), (52, 9), (44, 8), (39, 1), (44, -6), (52, -7), (60, -3), (70, -5)]
    rim(f, [R(x, y) for x, y in P], "pocket", 3.0, 6.0, step=3.6, closed=False)
    W1 = [(44, 1), (58, 1), (72, 2)] + [(72 + 2.6 * i, 2 + 2.3 * i + 7 * math.sin(i * 0.95)) for i in range(1, 17)]
    chain(f, [(*R(x, y), 3) for x, y in W1], 4.0, 2.0, "whip", 4.0, step=4.0)
    # the eye spot
    for u, w in ((-3.0, 5.0), (0, 8.0), (3.0, 5.0)):
        q = R(37 + u, 14)
        f.plate(at(q[0], q[1], 5), NEAR, D(0, 1), (2.9, 7.0, w), "eye spot")
    # the nucleus
    cx, cy = -30, -2
    rim(f, [R(cx + 13 * math.cos(TAU * i / 20), cy + 13 * math.sin(TAU * i / 20)) for i in range(20)], "nucleus", 3.8, 8.0, step=4.0)
    q = R(cx, cy)
    shape(f, [(q[0] + 5.6 * math.cos(TAU * i / 10), q[1] + 5.6 * math.sin(TAU * i / 10)) for i in range(10)], 0, 0, 1.0, "middle of the nucleus", 2.0, 2.8)
    # the green discs
    for x, y, a in ((52, 19, -30), (27, 26, -6), (10, 27, 4), (-10, 25, 12), (-32, 19, 24), (-52, 11, 28), (52, -18, 32), (32, -24, 12), (12, -27, -4), (-8, -25, -12), (-30, -21, -22), (-52, -12, -30), (20, 10, 60), (22, -9, -60), (2, 13, 30), (0, -13, -30), (-66, 0, 0)):
        q = R(x, y)
        t2 = t + math.radians(a)
        d, n = np.array([math.cos(t2), math.sin(t2)]), np.array([-math.sin(t2), math.cos(t2)])
        for u, w in ((-6.0, 4.2), (-2.0, 7.0), (2.0, 7.0), (6.0, 4.2)):
            p = np.array(q) + d * u
            f.plate(at(float(p[0]), float(p[1]), 2 - 0.0 * x), NEAR, RIGHT * float(n[0]) + UP * float(n[1]), (3.7, 5.0, w), "green disc")
    # the ridges of the skin
    for i in range(9):
        x = 52 - 15 * i
        w = float(np.interp(x, [-104, -68, -46, -20, 8, 34, 54, 70], [0, 12, 24, 33, 36, 33, 26, 7]))
        if w < 9:
            continue
        for s in (-1, 1):
            a, b = R(x + 3 * s, s * (w + 1)), R(x + 3 * s - 5, s * (w + 7.0))
            chain(f, ((a[0], a[1], 0), (b[0], b[1], 0)), 2.4, 1.8, "ridge", 4.0, step=4.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CannotDecideWhatItIs": (cannot_decide_what_it_is, "A euglena: one cell that swims with a whip like an animal and eats light like a plant.", "Ask it on a cloudy day. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
