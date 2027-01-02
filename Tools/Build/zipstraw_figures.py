#!/usr/bin/env python3
"""A butterfly's head with its straw rolled up, and the straw cut across very large: two half pipes zipped side by side."""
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



def zipped_together():
    """How a butterfly's drinking straw is made: above, the butterfly's head side on, facing left, a round eye, two clubbed feelers, a round hairy chest behind it with the root of a wing, and the straw rolled up under its chin like a watch spring; below, in a round frame, a length of the straw very large with its end cut across: two long half pipes lying side by side, each hollow, held together along top and bottom by a row of small teeth like a zip, and between them the round channel the nectar comes up; two thin lines lead from the coil to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 8, *a, **k)
    hx, hy = 6, 66
    ringof(f, hx, hy, 17, "head", 5.0, 12.0, 5.4)
    ringof(f, hx - 3, hy + 3, 7.6, "eye", 4.0, 8.0, 4.4)
    f.plate(at(hx - 3, hy + 3, 3), NEAR, UP, (4.4, 5.0, 4.4), "pupil")
    for k, (a, b) in enumerate((((-14, 24), (-32, 44)), ((2, 27), (-6, 50)))):
        chain(f, ((hx + a[0] * 0.6, hy + 19, 0), (hx + a[0], hy + a[1] + 3, 0), (hx + b[0], hy + b[1], 0)), 2.8, 2.4, "feeler", 3.0, step=4.8)
        f.plate(at(hx + b[0] * 1.08, hy + b[1] * 1.08, 0), NEAR, W.unit(RIGHT * b[0] + UP * b[1]), (6.4, 6.4, 9.0), "club of the feeler")
    rim(f, [(hx + 38 + 16 * math.cos(TAU * q / 14), hy - 9 + 21 * math.sin(TAU * q / 14)) for q in range(14)], "chest", 5.0, 11.0, step=5.2)
    for i in range(9):
        a = 1.9 + 0.44 * i
        c, s = math.cos(a), math.sin(a)
        f.plate(at(hx + 38 + 22 * c, hy - 9 + 27 * s, 2), NEAR, W.unit(RIGHT * c + UP * s), (2.6, 3.0, 7.0), "hair of the chest")
    chain(f, ((hx + 40, hy + 18, 0), (hx + 52, hy + 40, 0), (hx + 72, hy + 52, 0)), 5.0, 3.4, "front edge of a wing", 4.0, step=5.2)
    chain(f, ((hx + 48, hy + 14, 0), (hx + 62, hy + 22, 0), (hx + 78, hy + 26, 0)), 3.4, 2.4, "vein of a wing", 3.0, step=5.2)
    chain(f, ((hx + 52, hy + 4, 0), (hx + 66, hy + 4, 0), (hx + 80, hy + 0, 0)), 3.4, 2.4, "vein of a wing", 3.0, step=5.2)
    C = []
    for q in range(34):
        a = 0.9 + q * 0.36
        r = 21 - 0.52 * q
        C.append((hx - 27 + r * math.cos(a), hy - 22 + r * math.sin(a), 0))
    chain(f, C, 4.0, 2.6, "coiled straw", 6.0, step=4.8)
    cx, cy, R = 0, -64, 54
    ringof(f, cx, cy, R, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((hx - 46, hy - 34, 2), (cx - 40, cy + 42, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((hx - 6, hy - 36, 2), (cx + 14, cy + 57, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    # the cut end: two C-shaped half pipes, back to back round a middle channel
    ex, ey = cx - 4, cy - 15
    for s in (-1, 1):
        O = [(ex + s * x, ey + y) for x, y in ((4, 19), (13, 25), (25, 23), (34, 13), (37, 0), (34, -13), (25, -23), (13, -25), (4, -19), (12, -11), (15, 0), (12, 11))]
        rim(f, O, "half of the straw", 5.4, 9.0, z=6, step=4.8)
    # its length going back, up and to the right
    for x, y in ((-27, 25), (27, 25), (38, 9)):
        chain(f, ((ex + x + 3, ey + y + 2, 2), (ex + x * 0.8 + 20, ey + y * 0.8 + 30, -10)), 4.4, 3.0, "wall of the straw", 5.0, step=5.0)
    for i in range(6):
        u = i / 5
        for s in (-1, 1):
            f.plate(at(ex + 1 + 18 * u + 4.4 * s, ey + 29 + 22 * u + 1.6 * (-1) ** i, 4 - 12 * u), NEAR, W.unit(RIGHT * s + UP * 0.2), (4.0, 4.6, 7.0), "tooth of the zip")
    del f.plate
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ZippedTogether": (zipped_together, "A butterfly's head with its straw rolled up, and the straw cut across very large: two half pipes zipped side by side.", "The first job of its life is to zip up its own mouth. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
