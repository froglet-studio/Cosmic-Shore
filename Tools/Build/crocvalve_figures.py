#!/usr/bin/env python3
"""A crocodile's head with a fish in its jaws: a flap shuts the throat while air goes round behind it."""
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



def swallows_nothing_but_dinner():
    """How a crocodile keeps the river out of its lungs: its head side on, very large, facing left under a line of water between a river bed and a few reeds, drawn as an edge with an eye and a nostril just above the surface, long jaws open round a fish and pointed teeth along both; from the nostril a pipe runs back above the roof of the mouth and down to the windpipe, and at the back of the tongue a thick flap stands shut across the throat."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(np.asarray(c, float) - RIGHT * 0.15 * float(np.dot(c, RIGHT)), *a, **k)
    up = [(-98, 24), (-100, 34), (-92, 43), (-82, 42), (-74, 34), (-44, 34), (-14, 38), (0, 50), (14, 54), (26, 46), (54, 40), (92, 36)]
    rim(f, up, "upper head", 5.0, 9.0, step=5.6, closed=False)
    roof = [(-98, 24), (-60, 18), (-24, 13), (8, 6)]
    rim(f, roof, "upper jaw", 4.6, 9.0, step=5.6, closed=False)
    low = [(8, -14), (-24, -26), (-60, -38), (-92, -44), (-96, -52), (-86, -57), (-50, -52), (-14, -46), (22, -42), (56, -42), (92, -42)]
    rim(f, low, "lower jaw", 5.0, 9.0, step=5.6, closed=False)
    for x in (-90, -76, -62, -48, -34, -20):
        y0 = float(np.interp(x, [-98, -60, -24, 8], [24, 18, 13, 6]))
        chain(f, ((x, y0 - 5, 0), (x, y0 - 14, 0)), 5.0, 2.4, "tooth", 6.0, step=4.6)
        y1 = float(np.interp(x, [-92, -60, -24, 8], [-44, -38, -26, -14]))
        chain(f, ((x + 6, y1 + 6, 0), (x + 6, y1 + 15, 0)), 5.0, 2.4, "tooth", 6.0, step=4.6)
    f.plate(at(8, 45, 0), NEAR, UP, (6.4, 9.0, 6.4), "eye")
    f.plate(at(-86, 49, 0), NEAR, UP, (5.0, 8.0, 5.0), "nostril")
    chain(f, ((-84, 32, 0), (-56, 26, 0), (-20, 24, 0), (14, 22, 0), (34, 12, 0), (44, -8, 0), (52, -28, 0), (90, -31, 0)), 2.6, 2.6, "air pipe", 6.0, step=5.2)
    chain(f, ((-76, 37, 0), (-60, 32, 0)), 2.0, 2.0, "air pipe", 5.0, step=5.0)
    chain(f, ((27, 24, 0), (46, 14, 0), (56, -6, 0), (62, -20, 0), (90, -22, 0)), 2.6, 2.6, "air pipe", 6.0, step=5.2)
    chain(f, ((15, 10, 0), (20, 0, 0), (20, -12, 0), (14, -22, 0)), 9.0, 9.0, "shut flap", 10.0, step=4.8)
    chain(f, ((8, -28, 0), (-20, -37, 0), (-50, -44, 0)), 4.0, 3.0, "tongue", 7.0, step=5.2)
    rim(f, [(-70, -10), (-60, -2), (-46, 0), (-32, -4), (-24, -9), (-14, -2), (-14, -18), (-24, -11), (-34, -16), (-48, -20), (-61, -17)], "fish", 3.6, 7.0, step=4.8)
    f.plate(at(-60, -9, 0), NEAR, UP, (3.4, 7.0, 3.4), "fish's eye")
    for x0, x1 in ((-122, -106), (-76, -6), (30, 104)):
        n = int((x1 - x0) / 5.6)
        for i in range(n):
            x = x0 + 5.6 * (i + 0.5)
            f.plate(at(x, 53 + 2.4 * math.sin(x / 6.5), -4), NEAR, RIGHT, (2.8, 8.0, 5.0), "water line")
    for i in range(-11, 12):
        f.plate(at(8.4 * i, -88 + 2.2 * math.sin(i * 0.9), 0), NEAR, RIGHT, (4.0, 14.0, 7.4), "river bed")
    for x in (56, 63, 70):
        chain(f, ((x, 58, 0), (x + 3, 72, 0), (x + 9 * (x - 62) / 7, 90, 0)), 3.0, 2.0, "reed", 4.0, step=5.2)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SwallowsNothingButDinner": (swallows_nothing_but_dinner, "A crocodile's head with a fish in its jaws: a flap shuts the throat while air goes round behind it.", "Mouth full, door shut, breathing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
