#!/usr/bin/env python3
"""Our eye and an octopus's cut open: ours with its nerves in front and a blind spot, the octopus's with them behind and none."""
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


def wired_the_right_way_round():
    """Our eye and an octopus's, both cut open side by side, looking up at one leaf-shaped fish each: two round balls with a clear window and a lens at the top and a lining of upright light-catching rods along the bottom; in the left one, ours, the nerves lie on top of the rods, inside the eye, and all leave together through a hole in the lining, the blind spot; in the right one, the octopus's, the nerves leave from behind the rods, outside, straight down in many threads, and the lining has no hole; under the left a small human face side on, under the right a small octopus."""
    f = Figure()
    for s, ours in ((-1, True), (1, False)):
        cx, cy, R = 54.0 * s, 16.0, 42.0
        # the ball, open at the top for the window and, in ours, at the bottom for the nerve
        G = [g for g in range(-228, 49, 8)]
        for g in G:
            u = math.radians(g)
            if ours and -106 < g < -74:
                continue
            d = RIGHT * -math.sin(u) + UP * math.cos(u)
            f.plate(at(cx + R * math.cos(u), cy + R * math.sin(u)), NEAR, d, (4.0, 10.0, 5.6), "wall of the eye")
        chain(f, [(cx + 33 * math.cos(math.radians(g)), cy + 20 + 28 * math.sin(math.radians(g)), 0) for g in range(20, 161, 20)], 3.0, 3.0, "clear window", 9.0, step=4.8)
        if ours:
            rim(f, [(cx + 13 * math.cos(TAU * i / 14), cy + 26 + 6.4 * math.sin(TAU * i / 14)) for i in range(14)], "lens", 3.4, 8.0, step=4.0)
        else:
            rim(f, [(cx + 11.5 * math.cos(TAU * i / 14), cy + 24 + 11.5 * math.sin(TAU * i / 14)) for i in range(14)], "lens", 3.4, 8.0, step=4.4)
        for q in (-1, 1):
            chain(f, ((cx + q * 27, cy + 28, 0), (cx + q * 15, cy + 27, 0)), 3.4, 3.0, "iris", 8.0, step=4.4)
        # rods all along the bottom
        for g in range(-160, -19, 10):
            if ours and -112 < g < -68:
                continue
            u = math.radians(g)
            d = RIGHT * math.cos(u) + UP * math.sin(u)
            f.plate(at(cx, cy) + d * 34.5, NEAR, d, (3.2, 6.0, 8.0), "rod")
            if ours:
                f.plate(at(cx, cy) + d * 27.0, NEAR, W.unit(np.cross(d, NEAR)), (1.7, 3.0, 4.6), "nerve on top")
            elif g % 20 == 0:
                e = at(cx, cy) + d * 45
                chain(f, [(cx + 46 * math.cos(u), cy + 46 * math.sin(u), 0), (cx + 0.5 * 50 * math.cos(u), cy - 56, 0), (cx + 0.3 * 40 * math.cos(u), cy - 66, 0)], 1.9, 1.9, "nerve behind", 2.4, step=4.8)
        if ours:
            for q in (-1, 1):
                chain(f, ((cx + q * 11, cy - 27, 0), (cx + q * 4.5, cy - 34, 0), (cx + q * 3.4, cy - 48, 0), (cx + q * 3, cy - 64, 0)), 3.0, 3.0, "nerve through the hole", 6.0, step=4.4)
        # what it looks at
        fy = 88
        rim(f, [(cx + x, fy + y) for x, y in ((-18, 0), (-8, 7), (6, 6), (12, 1), (21, 8), (19, 0), (21, -8), (12, -1), (6, -6), (-8, -7))], "fish", 2.8, 5.0, step=4.0)
        f.plate(at(cx - 10, fy + 1, 2), NEAR, UP, (2.6, 3.0, 2.6), "eye of the fish")
    # owners
    rim(f, [(-70 + 1.0 * x, -78 + 1.0 * y) for x, y in ((0, 16), (12, 14), (17, 5), (17, -1), (22, -6), (17, -8), (18, -13), (14, -18), (6, -19), (4, -27), (-10, -27), (-9, -15), (-14, -4), (-12, 9))], "person", 3.0, 6.0, step=4.2)
    f.plate(at(-59, -77, 2), NEAR, UP, (3.0, 3.0, 3.0), "eye of the person")
    rim(f, [(62 + 11 * math.cos(math.radians(g)), -74 + 13 * math.sin(math.radians(g))) for g in range(-30, 211, 24)], "octopus", 3.0, 7.0, step=4.2)
    for q in (-1, 1):
        f.plate(at(62 + 4.6 * q, -77, 3), NEAR, UP, (3.0, 3.0, 3.0), "eye of the octopus")
        for k, e in enumerate((5, 12, 20, 28)):
            chain(f, ((62 + q * (2.6 + 2.4 * k), -84, 0), (62 + q * (e * 0.8), -93 + 1.5 * k, 0), (62 + q * (e + 3), -98 + 5 * k, 0)), 2.8, 1.6, "arm", 3.0, step=4.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WiredTheRightWayRound": (wired_the_right_way_round, "Our eye and an octopus's cut open: ours with its nerves in front and a blind spot, the octopus's with them behind and none.", "One of these two has a hole in it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
