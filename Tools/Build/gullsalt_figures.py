#!/usr/bin/env python3
"""A gull's head over the waves: a gland above the eye takes the salt out of its blood, and it drips from the tip of the bill."""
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



def cries_salt():
    """How a gull drinks sea water, its head very large side on, facing left, drawn as an edge: round eye, long bill with a hooked tip and a bend below; over the eye lies a crescent gland packed with short tubes, a pipe runs from it down to the nostril and drops run along the bill and fall from its tip; below, waves."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 14, *a, **k)
    H = [(-96, 18), (-90, 26), (-62, 32), (-44, 36), (-30, 54), (-4, 66), (26, 62), (46, 44), (54, 18), (60, -14), (72, -44), (20, -52), (6, -28), (-10, -6), (-30, 4), (-54, 8), (-66, 2), (-84, 10)]
    rim(f, H, "gull's head", 4.6, 10.0, step=5.2)
    chain(f, ((-90, 18, 2), (-62, 18, 2), (-34, 20, 2)), 2.8, 2.8, "gape", 4.0, step=5.0)
    ringof(f, -6, 30, 9.0, "eye", 3.6, 7.0, 4.8)
    f.plate(at(-6, 30, 2), NEAR, UP, (7.0, 5.0, 7.0), "eye")
    # the gland over the eye
    G0 = [(-6 + 17 * math.cos(a), 32 + 16 * math.sin(a), 4) for a in np.linspace(2.75, 0.2, 10)]
    G1 = [(-6 + 27 * math.cos(a), 32 + 25 * math.sin(a), 4) for a in np.linspace(2.75, 0.2, 12)]
    chain(f, G0, 2.6, 2.6, "salt gland", 6.0, step=4.8)
    chain(f, G1, 2.6, 2.6, "salt gland", 6.0, step=4.8)
    for a in np.linspace(2.6, 0.35, 11):
        chain(f, ((-6 + 18.5 * math.cos(a), 32 + 17.5 * math.sin(a), 5), (-6 + 25 * math.cos(a), 32 + 23 * math.sin(a), 5)), 2.8, 2.8, "tube of the gland", 5.0, step=4.0)
    chain(f, ((-29, 40, 6), (-40, 32, 6), (-56, 28, 6)), 3.2, 3.0, "pipe to the nostril", 4.0, step=4.6)
    rim(f, [(-70, 26), (-60, 29), (-56, 25), (-66, 23)], "nostril", 2.4, 6.0, z=6, step=4.0)
    for x, y in ((-76, 32), (-88, 31), (-99, 24), (-101, 12), (-101, -4), (-101, -20)):
        f.plate(at(x, y, 5), NEAR, W.unit(UP + RIGHT * 0.2), (4.6, 4.6, 6.0), "salt drop")
    for k in range(3):
        chain(f, [(x, -68 - 13 * k + 4.0 * math.sin(x / 9.0 + 0.5 * k), 0) for x in range(-100, 78, 5)], 3.6, 3.6, "wave", 10.0, step=5.6)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CriesSalt": (cries_salt, "A gull's head over the waves: a gland above the eye takes the salt out of its blood, and it drips from the tip of the bill.", "It drinks the sea and gives back the salt. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
