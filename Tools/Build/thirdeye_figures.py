#!/usr/bin/env python3
"""A lizard from above with a third eye in the middle of its head, and that eye cut open: a clear scale, a lens, a cup of rods and a nerve."""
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



def watches_the_sky():
    """A lizard's third eye: above, a lizard seen from straight over it, head to the left, an eye bulging at each side of its head and one small round scale in the middle between them, four splayed legs and a long tail; below, in a round frame, that scale cut through and very large: a row of thick scales with one thin clear one arched in the middle, under it a lens, under that a cup lined with little rods, and a nerve going down out of the cup."""
    f = Figure()
    top = [(-98, 0), (-90, 9), (-74, 15), (-58, 13), (-50, 8), (-34, 13), (-8, 14), (16, 10), (40, 5), (72, 2.6)]
    oy = 60
    rim(f, [(x, oy + y) for x, y in top] + [(x, oy - y) for x, y in reversed(top[1:])], "lizard from above", 4.4, 8.0, step=5.2)
    chain(f, ((76, oy, 0), (92, oy + 3, 0), (106, oy + 11, 0), (112, oy + 22, 0)), 4.4, 2.2, "tail", 5.0, step=5.2)
    ringof(f, -72, oy, 4.4, "third eye", 3.2, 7.0, 3.6)
    for s in (-1, 1):
        chain(f, ((-80, oy + s * 17, 1), (-72, oy + s * 20, 1), (-64, oy + s * 17, 1)), 5.0, 5.0, "eye at the side", 6.0, step=4.6)
        for x0, x1, x2, d in ((-36, -42, -58, -1), (12, 26, 14, 1)):
            chain(f, ((x0, oy + s * 16, 0), (x1, oy + s * 25, 0), (x2, oy + s * 34, 0)), 5.0, 4.0, "leg", 5.0, step=5.0)
            for t in (-0.5, 0.1, 0.7):
                a = math.pi - t
                chain(f, ((x2 - 2, oy + s * 35, 0), (x2 - 2 + 9 * math.cos(a), oy + s * (35 + 9 * math.sin(a)), 0)), 2.6, 2.0, "toe", 3.0, step=4.4)
        for i in range(4):
            f.plate(at(-30 + 13 * i, oy + s * 5, 2), NEAR, RIGHT, (3.4, 4.0, 5.0), "scale on the back")
    cy, R = -62, 53
    ringof(f, 0, cy, R, "round frame", 4.4, 12.0, 6.2)
    chain(f, ((-76, oy - 9, 0), (-47, -36, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    chain(f, ((-66, oy - 9, 0), (-18, -11, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    for s in (-1, 1):
        chain(f, ((s * 45, -48, 0), (s * 27, -44, 0)), 8.0, 8.0, "thick scale", 10.0, step=6.0)
        chain(f, ((s * 24, -40, 0), (s * 13, -31, 0), (s * 1.4, -28, 0)), 2.6, 2.6, "clear scale", 8.0, step=4.6)
    ringof(f, 0, -47, 8.0, "lens", 4.0, 9.0, 4.2)
    f.plate(at(0, -47, 0), NEAR, UP, (6.0, 9.0, 6.0), "lens")
    n = 11
    for i in range(n):
        a = math.pi + math.pi * (i + 0.5) / n
        d = np.array((math.cos(a), math.sin(a)))
        p, q = np.array((0, -54)) + d * 19, np.array((0, -54)) + d * 27
        chain(f, ((p[0], p[1], 0), (q[0], q[1], 0)), 2.8, 2.8, "rod that feels light", 6.0, step=4.4)
    chain(f, [(31 * math.cos(a), -54 + 31 * math.sin(a), 0) for a in np.linspace(math.pi, math.pi * 1.46, 6)], 3.4, 3.4, "cup of the eye", 10.0, step=4.8)
    chain(f, [(31 * math.cos(a), -54 + 31 * math.sin(a), 0) for a in np.linspace(math.pi * 1.54, TAU, 6)], 3.4, 3.4, "cup of the eye", 10.0, step=4.8)
    for x in (-3, 3):
        chain(f, ((x, -86, 0), (x + 1, -98, 0), (x + 4, -110, 0)), 3.0, 3.0, "nerve", 8.0, step=4.8)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WatchesTheSky": (watches_the_sky, "A lizard from above with a third eye in the middle of its head, and that eye cut open: a clear scale, a lens, a cup of rods and a nerve.", "Two for the ground in front, one for the hawk. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
