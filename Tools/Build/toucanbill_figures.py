#!/usr/bin/env python3
"""A toucan's bill cut open: a thin shell full of foam, with a blood vessel through it; below, the whole bird."""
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


def light_in_the_head():
    """Why a toucan can hold up such a bill: above, the head of a toucan very large, side on, facing right, with a round eye in a bare ring; its huge curved bill is cut open along its length, a thin hard shell all round, and inside it nothing but foam, many little empty cells; along the middle runs a blood vessel with branches; below at the left the whole bird, small, sitting on a bough, the bill as long as its body."""
    f = Figure()
    H = [(-52, 74), (-74, 72), (-90, 58), (-98, 36), (-98, 10), (-60, 8), (-52, 22), (-48, 36)]
    shape(f, H, 0, 0, 1.0, "head of the toucan", 1.0, 4.4, holes=((-68, 53, 8.4),))
    for r, n in ((8.6, 11), (3.0, 1)):
        for i in range(n):
            a = TAU * i / n
            c = at(-68, 53, 3) + (RIGHT * math.cos(a) + UP * math.sin(a)) * (r if n > 1 else 0)
            f.plate(c, NEAR, UP, (3.2 if n > 1 else 5.0,) + (4.0, 3.2 if n > 1 else 5.0), "ring of the eye")
    B = [(-46, 36), (-50, 72), (-28, 84), (4, 87), (36, 82), (64, 70), (84, 52), (94, 30), (90, 22), (80, 34), (60, 44), (30, 47), (-4, 42)]
    rim(f, B, "hard shell of the bill", 4.6, 12.0, step=5.2)
    L = [(-46, 28), (-4, 33), (30, 37), (58, 34), (76, 24), (54, 22), (24, 18), (-10, 14), (-44, 12)]
    rim(f, L, "hard shell of the bill", 4.0, 12.0, step=5.2)

    def inside(P, x, y):
        return sum(((a[1] > y) != (b[1] > y)) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(P, P[1:] + P[:1])) % 2
    s = 6.0
    vessel = lambda x: 64 - 0.0075 * (x - 0) ** 2 if x > 0 else 64
    for P in (B, L):
        for q in range(-20, 24):
            for r in range(-2, 13):
                x, y = s * math.sqrt(3) * (q + (r % 2) / 2), s * 1.5 * r + 4
                for k in range(3):
                    a = math.radians(60 * k)
                    m = (x + s * 0.866 * math.cos(a), y + s * 0.866 * math.sin(a))
                    if all(inside(P, m[0] + u, m[1] + v) for u, v in ((4, 0), (-4, 0), (0, 4), (0, -4))) and (P is L or abs(m[1] - vessel(m[0])) > 3.6):
                        f.plate(at(m[0], m[1]), NEAR, RIGHT * -math.sin(a) + UP * math.cos(a), (1.5, 5.0, s * 0.8), "foam")
    chain(f, [(x, vessel(x), 2) for x in range(-44, 76, 10)], 3.6, 2.2, "blood vessel", 4.0, step=5.0)
    # the whole bird
    chain(f, ((-98, -70, 0), (-50, -66, 0), (10, -69, 0), (80, -64, 0)), 7.0, 5.0, "bough", 8.0, step=5.4)
    T = [(-20, -62), (-34, -56), (-40, -40), (-36, -22), (-28, -10), (-16, -6), (-6, -12), (-6, -26), (-8, -44), (-12, -58)]
    beast(f, 0, 0, T, "toucan", (-16, -15), 2.6, 3.6, 1.0)
    BB = [(-5, -9), (10, -6), (28, -10), (40, -20), (42, -28), (34, -25), (18, -22), (-4, -24)]
    shape(f, BB, 0, 0, 1.0, "bill", 3.0, 3.6)
    for i in range(3):
        chain(f, ((-30 - 3 * i, -60, 0), (-40 - 4 * i, -78, 0), (-44 - 5 * i, -94, 0)), 4.0, 4.0, "tail", 3.4, step=4.8)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LightInTheHead": (light_in_the_head, "A toucan's bill cut open: a thin shell full of foam, with a blood vessel through it; below, the whole bird.", "Most of what it shows off is air. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
