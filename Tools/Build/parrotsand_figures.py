#!/usr/bin/env python3
"""How a parrotfish makes sand: it bites the reef, grinds the stone inside, and leaves a white beach behind."""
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

def where_beaches_come_from():
    """How a parrotfish makes sand: the fish side on, facing right, with a blunt head, a beak of fused teeth, big scales and a broad tail, biting a branching coral; inside it, in a window cut in its side, the plates that grind; and out behind it a cloud of
    grains sinking to the sea floor, where they lie heaped into a white beach."""
    f = Figure()
    ox, oy = -8.0, 30.0
    B = [(54, 2), (52, 14), (42, 25), (24, 31), (0, 30), (-24, 21), (-40, 10), (-54, 20), (-60, 26), (-55, 5), (-60, -18), (-54, -13), (-40, -5), (-24, -17), (0, -26), (24, -27), (42, -18), (50, -7)]
    H = [(39, 13, 4.0)]
    # scales: small gaps in rows
    for j in range(-4, 6):
        for i in range(7):
            x = -34 + 10 * i + (5 if j % 2 else 0); y = 6.4 * j
            if -34 < x < 24 and not (-6 < x < 20 and -18 < y < 6):
                H.append((x, y, 1.75))
    win = [(7 + 13 * math.cos(TAU * i / 18), -6 + 11.5 * math.sin(TAU * i / 18)) for i in range(18)]
    shape(f, B, ox, oy, 1.0, "parrotfish", 1.0, 3.3, holes=H + [(7, -6, 12.4), (3, -6, 11.4), (11, -6, 11.4)])
    rim(f, [(ox + x, oy + y) for x, y in win], "window in its side", 2.4, 5.0, z=2, step=4.2)
    for s in (-1, 1):
        for i in range(5):
            f.plate(at(ox - 1 + 4.0 * i, oy - 6 + 4.6 * s + (1.0 if i % 2 else -1.0), 2), NEAR, UP, (3.4, 4.0, 5.4), "plate that grinds")
    f.plate(at(ox + 39, oy + 13, 3), NEAR, UP, (2.6, 4.0, 2.6), "eye")
    for y, a in ((4.4, -0.35), (-1.6, 0.45)):
        f.plate(at(ox + 58, oy + y), NEAR, W.unit(RIGHT + UP * a), (4.6, 6.0, 8.0), "beak")
    for i in range(12):
        f.plate(at(ox + 30 - 5.0 * i, oy + 35.4 - 0.115 * (i - 1) ** 2 - 0.3 * i), NEAR, W.unit(UP - RIGHT * 0.45), (2.2, 2.4, 8.0), "back fin")
    for i in range(5):
        f.plate(at(ox - 6 - 5.0 * i, oy - 27 + 2.0 * i), NEAR, W.unit(-UP - RIGHT * 0.6), (2.2, 2.4, 7.0), "belly fin")
    for i in range(4):
        d = W.unit(-RIGHT - UP * (0.1 + 0.3 * i))
        f.plate(at(ox + 28, oy - 2 - 2.4 * i, 5) + d * 6, NEAR, d, (2.2, 2.0, 11.0), "breast fin")
    # coral
    cx, cy = 76.0, 0.0
    C = [(-12, -72), (-10, -46), (-24, -30), (-28, -12), (-19, -10), (-13, -22), (-7, -26), (-9, 6), (-16, 20), (-14, 36), (-4, 40), (2, 28), (6, 44), (17, 46), (18, 28), (12, 10), (12, -14), (20, -4), (26, -8), (22, -26), (11, -40), (13, -72)]
    shape(f, C, cx, cy, 1.0, "coral", 5.0, 4.2, holes=())
    # sea floor and sand
    for i in range(34):
        f.plate(at(-94 + 5.7 * i, -76), NEAR, RIGHT, (6.0, 12.0, 5.4), "sea floor")
    for i in range(17):
        x = -92 + 5.4 * i
        h = 20 * math.exp(-((x + 66) / 26) ** 2)
        for j in range(int(h / 4.6) + 1):
            f.plate(at(x, -70 + 4.6 * j, 0), NEAR, UP, (4.8, 8.0, 4.0), "heap of sand")
    k = 0
    for i in range(9):
        for j in range(-3, 4):
            q = i / 8
            w = 5 + 20 * q
            if (i * 3 + j * 5) % 4 == 0 or abs(j) > 1 + 2.4 * q:
                continue
            x = -44 - 26 * q + w * j / 3.2 + 1.6 * math.sin(i * 2.1 + j)
            y = 8 - 56 * q + 2.0 * math.sin(i + j * 1.7)
            f.plate(at(x, y, 2 * (j % 2)), NEAR, UP, (2.6, 2.6, 2.6), "grain of sand")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhereBeachesComeFrom": (where_beaches_come_from, "How a parrotfish makes sand: it bites the reef, grinds the stone inside, and leaves a white beach behind.", "Best not to ask too much about the beach. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
