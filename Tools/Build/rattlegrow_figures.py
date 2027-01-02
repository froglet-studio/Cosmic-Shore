#!/usr/bin/env python3
"""How a rattle grows: a button, then ring under ring, and the rings cut open, hollow and hooked in one another."""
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


def ringcup(f, x, y, w, h, part):
    """One hollow ring of a rattle from the side: two lobes with a waist between, drawn as an edge."""
    P = [(-w / 2, 0), (-w / 2 - 1, h * 0.35), (-w / 2 + 3, h * 0.7), (-w / 4, h), (w / 4, h), (w / 2 - 3, h * 0.7), (w / 2 + 1, h * 0.35), (w / 2, 0), (w / 4, -h * 0.12), (-w / 4, -h * 0.12)]
    shape(f, [(x + a, y + b) for a, b in P], 0, 0, 1.0, part, 6.0, 3.4)


def one_ring_at_a_time():
    """How a rattlesnake's rattle grows, four tail tips standing side by side from left to right: a newborn's with one round button; one with the button and two rings under it; one with six rings; and at the right the end of a long rattle very large, cut open, its rings hollow cups each hooked loosely inside the next, with small bent lines of sound on both sides; at the bottom left the snake itself, coiled, its tail held up."""
    f = Figure()
    for x, n, y0 in ((-90, 0, 26), (-56, 2, 26), (-20, 6, 20)):
        chain(f, ((x, y0 - 26, 0), (x, y0 - 3, 0)), 17.0, 13.0, "tail", 11.0, step=4.8)
        for i in range(n):
            ringcup(f, x, y0 + 10.5 * i, 20 - 0.8 * i, 9.0, "ring")
        shape(f, [(x + 7.5 * math.cos(TAU * i / 11), y0 + 10.5 * n + 7 + 7.5 * math.sin(TAU * i / 11)) for i in range(11)], 0, 0, 1.0, "button", 5.0, 3.2)
    # cut open
    X = 56.0
    for i in range(5):
        y = -66 + 27.0 * i
        w = 27 - 1.6 * i
        for s in (-1, 1):
            chain(f, ((X + s * w * 0.62, y - 6, 0), (X + s * (w + 1), y + 2, 0), (X + s * (w + 1), y + 12, 0), (X + s * w * 0.66, y + 19, 0), (X + s * w * 0.62, y + 27, 0), (X + s * w * 0.72, y + 34, 0), (X + s * w * 0.40, y + 39, 0), (X, y + 40, 0)), 3.2, 3.2, "hollow cup cut open", 9.0, step=4.8)
    for s in (-1, 1):
        for r in (0, 11):
            Q = [(X + s * (37 + r + 7 * math.cos(math.radians(g))), 44 + (20 + r) * math.sin(math.radians(g)), 0) for g in range(-60, 61, 20)]
            chain(f, Q, 2.6, 2.6, "sound", 3.4, step=5.0)
    # the snake
    for rx, y in ((45, -86), (37, -74), (28, -62)):
        n = round(rx / 3.0)
        for i in range(n):
            u = -1 + 2 * (i + 0.5) / n
            f.plate(at(-52 + rx * u, y - 3.0 * math.sqrt(1 - u * u), 10 * math.sqrt(1 - u * u)), NEAR, UP, (2 * rx / n * 0.9, 8.0, 10.6 * (0.62 + 0.38 * math.sqrt(1 - u * u))), "coil")
    chain(f, ((-82, -62, 0), (-92, -57, 0), (-95, -48, 0)), 5.0, 4.0, "tail held up", 5.0, step=4.4)
    for i in range(4):
        f.plate(at(-95 - 0.4 * i, -43 + 4.6 * i), NEAR, UP, (8.0 - 0.8 * i, 6.0, 3.6), "its own rattle")
    shape(f, [(-50, -54), (-34, -53), (-14, -50), (-4, -45), (-12, -38), (-30, -37), (-46, -43)], 0, 0, 1.0, "head of the snake", 1.0, 3.2, holes=((-17, -43, 2.6),))
    chain(f, ((-3, -47, 0), (7, -48, 0)), 1.8, 1.4, "tongue", 2.2, step=4.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneRingAtATime": (one_ring_at_a_time, "How a rattle grows: a button, then ring under ring, and the rings cut open, hollow and hooked in one another.", "Each new coat leaves its cuff behind. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
