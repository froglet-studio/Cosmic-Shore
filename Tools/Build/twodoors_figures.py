#!/usr/bin/env python3
"""A badger digging at one end of a burrow while a coyote waits at the other."""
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


def front_door_back_door():
    """A coyote and a badger hunting ground squirrels together, the ground cut open: a tunnel runs under the grass with a door at each end; a badger, striped face down and great claws out, is digging in at the left door; in the tunnel a ground squirrel with its tail out behind it is running for the other door; and above that door a lean coyote with big ears and a brush of a tail stands waiting with its nose over the hole."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 4.0, n, a, tuple(0.88 * v for v in s), part)
    shape(f, ((16, 26), (24, 32), (30, 36), (32, 50), (38, 40), (44, 48), (46, 36), (56, 32), (76, 32), (88, 28), (100, 12), (108, -4), (100, -8), (92, 4), (88, 10), (88, -4), (90, -18), (83, -18), (80, -2), (74, 8), (56, 8), (52, -4), (52, -18), (45, -18), (45, 0), (42, 14), (34, 20), (20, 20)), 2.0, 5.0, 0.82, "coyote", 11.0, 4.2, holes=((31.0, 30.0, 2.7),))
    # the badger, low and flat, nose down at the other door
    shape(f, ((-30, -8), (-38, 4), (-46, 14), (-56, 20), (-72, 24), (-86, 20), (-93, 8), (-100, 0), (-93, -2), (-90, -10), (-80, -10), (-78, -1), (-60, -1), (-56, -10), (-48, -10), (-46, -3), (-36, -9)), 0.0, 0.0, 1.0, "badger", 13.0, 4.0, holes=tuple((-36.0 - 3.6 * q, -2.5 + 3.6 * q, 1.9) for q in range(5)))
    for z in (-6.0, 6.0):
        chain(f, ((-50.0, -4.0, z), (-40.0, -14.0, z), (-32.0, -20.0, z)), 6.0, 4.6, "badger arm", 5.0, step=4.6)
        for j in range(3):
            f.plate(at(-27.0 - 1.5 * j, -20.0 - 3.6 * j, z), NEAR, W.unit(at(1.0, -0.6)), (2.2, 3.0, 8.0), "claw")
    # the ground, cut open: everything but the tunnel
    shape(f, ((-92, -12), (-39, -12), (-38, -32), (-28, -50), (-8, -60), (10, -60), (30, -51), (40, -34), (41, -12), (94, -12), (88, -52), (56, -76), (0, -86), (-56, -76), (-86, -52)), 0.0, 0.0, 1.0, "ground", 13.0, 7.0)
    shape(f, ((-22, -12), (24, -12), (22, -26), (12, -35), (-10, -35), (-20, -26)), 0.0, 0.0, 1.0, "roof", 13.0, 5.4)
    # the ground squirrel, running for the far door
    for m, h in enumerate((6.0, 9.0, 10.0, 9.0, 7.0)):
        f.plate(at(-8.0 + 4.6 * m, -47.5 + 0.5 * m * m * 0.4), NEAR, UP, (4.2, 9.0, h), "squirrel")
    chain(f, ((-12.0, -47.0), (-27.0, -38.0)), 5.0, 6.4, "squirrel tail", 5.0, step=4.4)
    for m, h in enumerate((8.0, 9.0, 5.0)):                              # its head, nose to the far door
        f.plate(at(17.0 + 3.8 * m, -41.0 + 1.2 * m), NEAR, UP, (3.5, 9.0, h), "squirrel head")
    f.plate(at(17.5, -34.6), NEAR, UP, (3.0, 5.0, 4.0), "squirrel ear")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FrontDoorBackDoor": (front_door_back_door, "A badger digging at one end of a burrow while a coyote waits at the other.", "One of us digs. One of us waits. We have never once discussed it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
