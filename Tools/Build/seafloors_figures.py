#!/usr/bin/env python3
"""The floors of the sea: a dolphin over the waves, a turtle in the sunlit water, a jellyfish and a squid, an anglerfish, and a sea cucumber on the mud."""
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

def no_stairs_after_three():
    """The sea from top to bottom, pulled apart into five floors: at the top small waves and a dolphin leaping; below it a sea turtle in the sunlit water;
    then a jellyfish and a small shoal; then an anglerfish with its lamp in the dark; and at the bottom a sea cucumber on the mud and tube worms."""
    f = Figure()
    def rule(y, waves=False):
        n = 23
        for i in range(n):
            x = -88 + 8.0 * i
            if waves:
                f.plate(at(x, y + 2.2 * math.sin(1.25 * i), 0), NEAR, W.unit(RIGHT + UP * 0.5 * math.cos(1.25 * i)), (4.4, 9.0, 7.6), "waves")
            elif i % 2 == 0:
                f.plate(at(x, y, 0), NEAR, RIGHT, (2.4, 4.0, 8.6), "floor line")
    # dolphin over the waves
    rule(74, True)
    ox, oy = -18.0, 100.0
    beast(f, ox, oy, ((-36, -12), (-22, 3), (-4, 10), (12, 8), (22, 2), (34, -6), (33, -10), (22, -9), (8, -7), (-10, -7), (-24, -12), (-34, -18)), "dolphin", (20, -2), 2.6, 3.0)
    chain(f, ((ox - 5, oy + 11, 0), (ox - 12, oy + 21, 0)), 8.0, 3.0, "back fin", 3.0, step=4.8)
    chain(f, ((ox + 7, oy - 8, 3), (ox + 1, oy - 18, 4)), 6.0, 3.0, "flipper", 2.8, step=4.6)
    for d in ((-13, 3), (-9, -13)):
        chain(f, ((ox - 36, oy - 15, 0), (ox - 36 + d[0], oy - 15 + d[1], 0)), 6.0, 3.0, "tail fluke", 2.8, step=4.8)
    # sunlit: turtle and fish
    ox, oy = 34.0, 50.0
    beast(f, ox, oy, ((-24, -5), (-14, 6), (2, 11), (17, 5), (22, -3), (10, -8), (-12, -9)), "turtle's shell", None, 4.0, 3.4, 4.0)
    beast(f, ox + 24, oy, ((-1, -4), (1, 6), (9, 8), (16, 2), (13, -4)), "turtle's head", (9, 3), 2.2, 2.8, 2.0)
    chain(f, ((ox + 12, oy - 6, 5), (ox + 7, oy - 18, 7), (ox - 5, oy - 25, 7)), 9.0, 3.6, "fore flipper", 3.0, step=5.0)
    chain(f, ((ox - 18, oy - 6, 4), (ox - 29, oy - 13, 5)), 6.0, 3.6, "hind flipper", 3.0, step=4.8)
    for x, y in ((-66, 54), (-48, 44), (-32, 57)):
        shape(f, ((-7, 0), (0, 5), (8, 0), (0, -5)), x, y, 1.0, "small fish", 0.0, 2.8)
        chain(f, ((x - 8, y, 0), (x - 14, y, 0)), 7.0, 7.0, "small fish's tail", 2.4, step=4.6)
    rule(18)
    # twilight: jellyfish and squid
    ox, oy = -46.0, -2.0
    beast(f, ox, oy, ((-16, 0), (-14, 9), (-7, 15), (7, 15), (14, 9), (16, 0)), "jellyfish's bell", None, 4.0, 3.2, 5.0)
    for k in range(5):
        x = -12 + 6 * k
        chain(f, ((ox + x, oy - 2, 0), (ox + x + 3, oy - 13, 0), (ox + x - 2, oy - 24, 0)), 2.2, 1.4, "tentacle", 2.0, step=4.8)
    ox, oy = 36.0, -8.0
    beast(f, ox, oy, ((-10, -7), (-12, 0), (-10, 7), (10, 6), (26, 0), (10, -6)), "squid's mantle", None, 4.0, 3.0, 4.0)
    for s in (-1, 1):
        chain(f, ((ox + 17, oy + 4 * s, 0), (ox + 23, oy + 12 * s, 0)), 9.0, 4.0, "squid's fin", 2.4, step=4.6)
    orb(f, ox - 14, oy, 0, 5.6, "squid's head", 3.0)
    for k in range(5):
        chain(f, ((ox - 17, oy - 5 + 2.5 * k, 0), (ox - 30, oy - 10 + 5 * k, 0), (ox - 42, oy - 9 + 4.5 * k, 0)), 2.6, 1.6, "squid's arm", 2.2, step=4.8)
    rule(-34)
    # midnight: anglerfish
    ox, oy = 8.0, -58.0
    beast(f, ox, oy, ((-24, 0), (-12, 14), (6, 17), (20, 9), (16, 2), (10, -1), (22, -10), (12, -17), (-8, -15)), "anglerfish", (7, 9), 3.0, 3.1, 5.0)
    for x, y, v in ((14, 0, -1), (19, 3, -1), (15, -6, 1), (20, -8, 1)):
        chain(f, ((ox + x, oy + y, 3), (ox + x + 1, oy + y + 5 * v, 3)), 1.8, 1.2, "tooth", 2.0, step=5.0)
    chain(f, ((ox + 3, oy + 18, 0), (ox + 11, oy + 27, 0), (ox + 24, oy + 25, 0), (ox + 31, oy + 17, 0)), 2.0, 1.6, "rod", 2.0, step=4.8)
    orb(f, ox + 33, oy + 12, 0, 3.8, "lamp", 2.4)
    shape(f, ((-24, 2), (-37, 11), (-35, 0), (-37, -11), (-24, -3)), ox, oy, 1.0, "tail", 0.0, 3.2)
    rule(-84)
    # bottom
    for i in range(23):
        x = -88 + 8 * i
        f.plate(at(x, -118 + 1.6 * math.sin(i * 1.9), 0), NEAR, RIGHT, (7.0, 14.0, 7.5), "mud")
    ox, oy = -24.0, -104.0
    for i in range(11):
        t = (i + 0.5) / 11
        w = 15 * math.sin(math.pi * (0.12 + 0.76 * t))
        f.plate(at(ox - 26 + 52 * t, oy - 1 + 0.12 * w), RIGHT, UP, (w, 4.2, w), "sea cucumber")
        if i % 2:
            chain(f, ((ox - 26 + 52 * t, oy + 0.5 * w + 1, 0), (ox - 27 + 52 * t, oy + 0.5 * w + 7, 0)), 2.6, 1.4, "wart", 2.4, step=4.6)
    for x, h in ((48, 17), (57, 23), (66, 15)):
        chain(f, ((x, -114, 0), (x + 1, -114 + h, 0)), 4.6, 4.6, "tube worm", 4.6, step=5.0)
        for k in (-1, 0, 1):
            chain(f, ((x + 1 + 1.5 * k, -112 + h, 0), (x + 1 + 5 * k, -103 + h, 0)), 2.6, 1.8, "red plume", 2.2, step=4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoStairsAfterThree": (no_stairs_after_three, "The floors of the sea: a dolphin over the waves, a turtle in the sunlit water, a jellyfish and a squid, an anglerfish, and a sea cucumber on the mud.", "The lights go off on the way down, and the residents bring their own. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
