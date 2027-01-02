#!/usr/bin/env python3
"""An octopus, and one of its suckers cut in half twice on a rock: slack, and with the roof of its room pulled up by muscle."""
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



def no_glue_just_sea():
    """How an octopus's sucker holds, in two parts: above, an octopus, round head, two eyes and eight curling arms with a row of suckers down each; below, one sucker cut in half very large and pressed to a rock: the wide soft rim flat on the stone, a narrow neck, and above the neck a round hollow room; at the left the room lies slack and low, at the right its roof is pulled up by thick muscle, an arrow showing the way it is pulled."""
    f = Figure()
    X, Y = 0, 60
    rim(f, [(X - 12, Y - 6), (X - 19, Y + 12), (X - 15, Y + 30), (X, Y + 37), (X + 15, Y + 30), (X + 19, Y + 12), (X + 12, Y - 6)], "head", 4.6, 9.0, step=5.0)
    for s in (-1, 1):
        f.plate(at(X + 8 * s, Y + 4, 4), NEAR, UP, (4.4, 4.0, 4.4), "eye")
        for k, (dx, dy, cu) in enumerate(((22, -26, 10), (42, -22, 12), (60, -8, 12), (62, 12, 10))):
            P = [(X + s * 6, Y - 8, 0), (X + s * (6 + 0.4 * dx), Y - 8 + 0.65 * dy - 4, 0), (X + s * (6 + 0.8 * dx), Y - 8 + dy, 0), (X + s * (8 + dx), Y - 8 + dy + 0.6 * cu, 0), (X + s * (4 + 0.92 * dx), Y - 8 + dy + 1.3 * cu, 0)]
            chain(f, P, 5.0, 2.4, "arm", 5.0, step=4.8)
    # two cuts
    chain(f, ((-92, -92, 0), (0, -92, 0), (92, -92, 0)), 9.0, 9.0, "rock", 16.0, step=6.4)
    for s, up in ((-1, False), (1, True)):
        cx = 48 * s
        top = -22 if up else -44
        for q in (-1, 1):
            chain(f, ((cx + 38 * q, -84, 0), (cx + 24 * q, -76, 0), (cx + 9 * q, -67, 0), (cx + 8 * q, -60, 0)), 5.4, 5.0, "soft rim", 13.0, step=5.0)
            H = [(cx + 8 * q, -60, 0), (cx + 22 * q, -56, 0), (cx + 25 * q, 0.5 * (top - 56), 0), (cx + 16 * q, top, 0), (cx, top + 5, 0)]
            chain(f, H, 4.6, 4.6, "wall of the room", 13.0, step=5.0)
            chain(f, ((cx + 40 * q, -76, 0), (cx + 38 * q, -50, 0), (cx + 36 * q, -8, 0)), 3.6, 3.6, "outside of the sucker", 12.0, step=5.4)
        for x in (-20, -10, 10, 20):
            y0 = top + (6 if abs(x) < 15 else 1)
            chain(f, ((cx + x, y0 + 4, 0), (cx + 1.15 * x, -4, 0)), 3.0 if up else 2.0, 3.0 if up else 2.0, "muscle", 7.0, step=5.0) if y0 < -12 else None
        chain(f, ((cx - 38, -2, 0), (cx + 38, -2, 0)), 4.4, 4.4, "arm it hangs from", 13.0, step=5.8)
    arrow(f, (48, -54, 4), (48, -30, 4), 3.6, "pull")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoGlueJustSea": (no_glue_just_sea, "An octopus, and one of its suckers cut in half twice on a rock: slack, and with the roof of its room pulled up by muscle.", "Lift the roof and the whole sea presses down. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
