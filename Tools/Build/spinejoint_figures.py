#!/usr/bin/env python3
"""A sea urchin, and the foot of one spine very large: a cup sits on a round ball, and muscles on either side tip it."""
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



def spine_on_a_ball():
    """How a sea urchin points its spines: above, the whole urchin, a round shell with rows of knobs and long spines standing out all round it; below, in a round frame, the foot of one spine very large, cut down the middle: a long ribbed spine leaning to the right, a hollow cup at its foot sitting on a round ball that grows out of the shell, and on each side of the joint a bundle of muscle from the collar of the spine down to the shell, the left one stretched long and thin, the right one short and bunched; two thin lines lead from the urchin to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 12, *a, **k)
    ox, oy = 0, 58
    rim(f, [(ox + 25 * math.cos(TAU * q / 22), oy + 21 * math.sin(TAU * q / 22)) for q in range(22)], "shell", 5.0, 12.0, step=5.2)
    for x in (-13, 0, 13):
        for y in (-11, -4, 4, 11):
            if abs(x) + abs(y) < 23:
                f.plate(at(ox + x, oy + y, 6 - abs(x) * 0.2), NEAR, UP, (4.6, 5.0, 4.6), "knob")
    n = 18
    for i in range(n):
        a = TAU * (i + 0.5) / n
        c, s = math.cos(a), math.sin(a)
        L = 25 if i % 2 else 33
        if s < -0.75:
            L = 15
        chain(f, ((ox + 29 * c, oy + 25 * s, 0), (ox + (29 + L) * c, oy + (25 + L * 0.9) * s, 0)), 4.0, 1.4, "spine", 4.0, step=5.0)
    cx, cy = 0, -68
    ringof(f, cx, cy, 57, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((-19, 29, 2), (-37, -14, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((19, 29, 2), (37, -14, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    B = -84
    chain(f, [(*p, 0) for p in ((-47, -106), (-26, -105), (-13, -100), (13, -100), (26, -105), (47, -106))], 6.4, 6.4, "shell", 11.0, step=5.4)
    ringof(f, 0, B, 10.5, "ball of the joint", 5.0, 10.0, 4.8)
    t = 0.42
    d = (math.sin(t), math.cos(t))
    m = (math.cos(t), -math.sin(t))
    p = lambda u, v, z=0: (d[0] * u + m[0] * v, B + d[1] * u + m[1] * v, z)
    chain(f, (p(6, -25), p(13, -18), p(19, -9), p(20, 0), p(19, 9), p(13, 18), p(6, 25)), 5.0, 5.0, "cup of the spine", 10.0, step=5.0)
    for v in (-8, 8):
        chain(f, (p(26, v), p(48, v * 0.86), p(70, v * 0.72)), 6.0, 5.0, "long spine", 9.0, step=5.4)
    for i in range(3):
        a = p(1 - 0.6 * i, -25 - 4.2 * i)
        chain(f, (a, (-27 - 4.6 * i, B - 6, 0), (-24 - 5 * i, -99, 0)), 2.4, 2.4, "stretched muscle", 6.0, step=4.6)
    for i in range(3):
        f.plate(at(24 + 5.4 * i, -97 - 0.4 * i, 0), NEAR, UP, (4.4, 9.0, 8.0), "bunched muscle")
    del f.plate
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SpineOnABall": (spine_on_a_ball, "A sea urchin, and the foot of one spine very large: a cup sits on a round ball, and muscles on either side tip it.", "Your shoulder is made the same way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
