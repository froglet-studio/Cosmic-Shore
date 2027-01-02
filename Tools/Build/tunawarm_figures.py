#!/usr/bin/env python3
"""A tuna and a slice across it: two patches of warm dark muscle by the backbone, each behind a net of fine vessels."""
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


def hotter_than_the_sea():
    """How a tuna keeps itself warm in a cold sea: above, the tuna side on, facing right, a spindle of a body, a stiff crescent tail, two sickle fins and a row of little finlets, with a slice marked across its middle; below, that slice very large, a tall round of flesh cut across: a thick outer edge, a backbone in the middle, on each side of it a patch of close dark muscle that does the work, and joined to each patch a net of fine vessels lying side by side like a comb, where warm blood going out hands its heat to cold blood coming in; short rays of warmth round the two dark patches, and flakes of cold outside."""
    f = Figure()
    ox, oy = 0, 74
    B = [(72, 0), (58, 9), (34, 16), (14, 18), (8, 30), (0, 34), (0, 18), (-12, 17), (-18, 32), (-26, 36), (-24, 14), (-50, 5), (-62, 3), (-78, 26), (-73, 2), (-78, -24), (-62, -3), (-50, -5), (-26, -12), (-28, -32), (-18, -28), (-14, -16), (10, -18), (36, -15), (60, -8)]
    rim(f, [(ox + x, oy + 0.8 * y) for x, y in B], "tuna", 4.0, 9.0, step=4.8)
    f.plate(at(ox + 58, oy + 2, 3), NEAR, UP, (4.0, 5.0, 4.0), "eye")
    chain(f, ((ox + 46, oy + 9, 3), (ox + 41, oy + 1, 3), (ox + 45, oy - 8, 3)), 2.4, 2.4, "gill cover", 4.0, step=4.0)
    for i in range(4):
        for s in (-1, 1):
            f.plate(at(ox - 32 - 6 * i, oy + s * (13 - 1.4 * i)), NEAR, W.unit(UP * s - RIGHT * 0.6), (2.6, 2.4, 4.4), "finlet")
    for x in (2, 12):
        chain(f, ((ox + x, oy + 12, 4), (ox + x, oy - 11, 4)), 2.6, 2.6, "where it is cut", 4.0, step=4.4)
    # the slice
    cy = -34
    P = [(46 * math.sin(TAU * i / 30) * (1 + 0.06 * math.cos(2 * TAU * i / 30)), cy + 56 * math.cos(TAU * i / 30)) for i in range(30)]
    for x0, x1 in ((3, -34), (12, 34)):
        chain(f, ((x0, oy - 18, 0), (x1, cy + 48, 0)), 2.0, 2.0, "line to the slice made large", 2.0, step=5.6)
    rim(f, P, "skin of the slice", 5.4, 12.0, step=5.4)
    rim(f, [(0.86 * x, cy + 0.88 * (y - cy)) for x, y in P], "pale flesh", 2.4, 6.0, step=7.6)
    for i in range(8):
        a = TAU * i / 8
        f.plate(at(6 * math.cos(a), cy + 6 * math.sin(a), 2), NEAR, UP, (4.0, 9.0, 4.0), "backbone")
    for s in (-1, 1):
        # dark muscle: a close patch
        for r in range(5):
            for c in range(3):
                f.plate(at(s * (14.5 + 4.6 * c), cy - 9.2 + 4.6 * r, 2), NEAR, UP, (4.3, 9.0, 4.3), "dark muscle, warm")
        # the net
        for r in range(6):
            chain(f, ((s * 27.5, cy - 11 + 4.4 * r, 0), (s * 38.5, cy - 11 + 4.4 * r, 0)), 1.7 if r % 2 else 2.8, 1.7 if r % 2 else 2.8, "net of vessels", 3.0, step=3.8)
        for a in (55, 90, 125):
            for q in (-1, 1):
                u = math.radians(a) * q
                f.plate(at(s * 18 + 20 * math.cos(u), cy + 21 * math.sin(u)), NEAR, RIGHT * math.cos(u) + UP * math.sin(u), (2.2, 3.0, 7.0), "warmth")
    for x, y in ((-72, -10), (-66, -50), (-82, -76), (72, -10), (66, -50), (82, -76)):
        for i in range(3):
            a = math.pi * i / 3
            f.plate(at(x, y, 1.6 * i - 1.6), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.8, 1.5, 9.0), "flake of cold")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HotterThanTheSea": (hotter_than_the_sea, "A tuna and a slice across it: two patches of warm dark muscle by the backbone, each behind a net of fine vessels.", "It never heats the water. It only minds the door. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
