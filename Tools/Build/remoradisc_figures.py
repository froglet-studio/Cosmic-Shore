#!/usr/bin/env python3
"""A shark with a remora under it, and the remora's head from above, very large: an oval sucker full of slats that was once a back fin."""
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



def hangs_on_by_the_head():
    """How a remora rides a shark: above, the shark side on, facing left, with a small slim fish pressed up under its belly by the top of its head; two lines run down from the small fish to its head very large, seen from above: a blunt snout with an eye on either side, and on top a long oval sucker with a thick soft lip round it and a dozen pairs of thin slats across it on either side of a middle line, all tipped back."""
    f = Figure()
    S = [(-92, 70), (-78, 80), (-50, 87), (-26, 88), (-10, 108), (2, 110), (2, 90), (32, 84), (58, 80), (70, 96), (86, 110), (82, 86), (78, 76), (84, 62), (70, 68), (58, 72), (34, 68), (12, 64), (-14, 62), (-14, 48), (-26, 44), (-34, 60), (-62, 62), (-82, 64)]
    rim(f, S, "shark", 4.0, 9.0, step=5.0)
    f.plate(at(-74, 74, 3), NEAR, UP, (3.6, 4.0, 3.6), "eye")
    for k in range(5):
        chain(f, ((-52 + 5.4 * k, 81, 2), (-50 + 5.4 * k, 69, 2)), 1.8, 1.8, "gill slit", 3.0, step=4.2)
    rim(f, [(6, 60), (30, 61), (48, 57), (58, 62), (58, 48), (48, 52), (30, 49), (12, 50)], "remora", 3.0, 5.0, step=4.6)
    f.plate(at(14, 55, 3), NEAR, UP, (2.8, 4.0, 2.8), "eye")
    # its head from above, snout to the left
    cx, cy = 4, -26
    for a, b in (((8, 48), (-66, 6)), ((22, 48), (72, 4))):
        chain(f, ((a[0], a[1], 0), (b[0], b[1], 0)), 1.6, 1.6, "line of the closer look", 2.0, step=6.4)
    P = [(94, 28), (60, 34), (10, 37), (-40, 33), (-66, 22), (-78, 8), (-80, -8), (-66, -22), (-40, -33), (10, -37), (60, -34), (94, -28)]
    rim(f, [(cx + a, cy + b) for a, b in P], "head from above", 4.6, 10.0, step=5.6, closed=False)
    for s in (-1, 1):
        for i in range(8):
            a = TAU * i / 8
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(cx - 46, cy + 39 * s, 2) + d * 5.0, NEAR, np.cross(d, NEAR), (2.8, 5.0, 3.6), "eye")
        rim(f, [(cx + 74, cy + 33 * s), (cx + 92, cy + 50 * s), (cx + 98, cy + 46 * s), (cx + 92, cy + 30 * s)], "side fin", 3.0, 4.0, step=4.6)
    O = [(cx + 4 + 64 * math.cos(TAU * q / 30), cy + 24 * math.sin(TAU * q / 30)) for q in range(30)]
    rim(f, O, "soft lip of the sucker", 5.0, 13.0, z=4, step=5.0)
    chain(f, ((cx - 54, cy, 4), (cx + 62, cy, 4)), 2.4, 2.4, "middle line", 8.0, step=5.6)
    for i in range(12):
        x = -50 + 9.6 * i
        h = 24 * math.sqrt(max(0.0, 1 - ((x - 4 + 2) / 64) ** 2)) - 6
        if h < 5:
            continue
        for s in (-1, 1):
            chain(f, ((cx + x, cy + 3 * s, 4), (cx + x + 4, cy + h * s, 4)), 2.6, 2.6, "slat", 9.0, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HangsOnByTheHead": (hangs_on_by_the_head, "A shark with a remora under it, and the remora's head from above, very large: an oval sucker full of slats that was once a back fin.", "The faster the shark goes, the tighter it holds. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
