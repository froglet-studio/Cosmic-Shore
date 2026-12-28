#!/usr/bin/env python3
"""What is under a geyser, and a tree that throws darts."""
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


def every_ninety_minutes():
    """How a geyser works, the ground cut open in two pictures side by side: at the left the narrow pipe and the hollow under it filling with water over hot rock, a wisp of steam at the mouth; at the right the same pipe with bubbles in the hollow and a tall plume of water and steam thrown out of the top."""
    f = Figure()
    for g, C in ((0, -48.0), (1, 48.0)):
        def ground(x, u, v):
            n = max(1, math.ceil((v - u) / 36.0))
            for m in range(n):
                f.plate(at(x, u + (v - u) * (m + 0.5) / n, -4.0), NEAR, UP, (9.0, 38.0, (v - u) / n * 0.98), "ground")
        for i in range(9):
            dx = -38.4 + 9.6 * i
            r = 23.0 * math.sqrt(max(0.0, 1.0 - (dx / 26.0) ** 2))
            top = -14.0 + 11.0 * math.exp(-(dx / 15.0) ** 2)
            if abs(dx) < 4.0:                                            # the pipe
                ground(C + dx, -100.0, -66.0 - r * 0.8)
                continue
            if r > 0.0:
                ground(C + dx, -100.0, -66.0 - r * 0.8)
                ground(C + dx, -66.0 + r, top)
            else:
                ground(C + dx, -100.0, top)
        for k in range(5):                                               # the heat under it
            f.plate(at(C - 30.0 + 15.0 * k, -110.0, 0.0), NEAR, W.unit(at(0.5 * (-1.0) ** k, 1.0)), (4.6, 6.0, 14.0), "heat")
        if not g:                                                        # filling: still water, low in the hollow
            for m in range(3):
                y = -80.0 + 6.0 * m
                w = 2.0 * 24.0 * math.sqrt(1.0 - ((y + 66.0) / 24.0) ** 2) - 6.0
                f.plate(at(C, y, 2.0), NEAR, RIGHT, (5.6, 20.0, w), "water")
            chain(f, ((C, 6.0), (C - 6.0, 18.0), (C + 2.0, 30.0), (C - 3.0, 42.0)), 4.6, 3.0, "steam", 3.4)
        else:
            for x, y, r in ((-11.0, -72.0, 7.0), (2.0, -78.0, 8.0), (12.0, -68.0, 7.0), (-3.0, -61.0, 7.6), (5.0, -50.0, 6.0)):
                f.plate(at(C + x, y, 4.0), NEAR, W.unit(at(1.0, 1.0)), (r, r, r), "bubble")
            for y in (-38.0, -26.0, -14.0):                              # the pipe full to the top
                f.plate(at(C, y, 2.0), NEAR, UP, (6.4, 8.0, 11.0), "jet")
            for k in range(5):                                           # the jet, spreading as it climbs
                a = -0.17 + 0.085 * k
                d = at(math.sin(a), math.cos(a))
                L = (76.0, 96.0, 108.0, 98.0, 74.0)[k]
                n = round(L / 12.0)
                for m in range(n):
                    s = 9.0 + L * (m + 0.5) / n
                    if k in (1, 3) and s < 34.0 or k in (0, 4) and s < 56.0:
                        continue
                    f.plate(at(C, -8.0, 3.0 * (k % 2)) + d * s, NEAR, d, (6.4, 6.4, 11.4), "jet")
            for x, y in ((-24.0, 70.0), (25.0, 72.0), (-30.0, 48.0), (31.0, 46.0), (-27.0, 24.0), (28.0, 20.0)):
                f.plate(at(C + x, y, 0.0), NEAR, W.unit(at(0.3 * x / 25.0, -1.0)), (4.0, 4.0, 9.0), "drop")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def drops_its_own_darts():
    """How a mangrove sows itself, in two pictures side by side over one tide: at the left a mangrove standing on arched roots with long green spears hanging under its leaves, one of them falling; at the right the spear stood upright in the mud with two first leaves on it and small arched roots, and the next, taller, already on stilts."""
    f = Figure()
    for i in range(15):                                                  # the mud, and still water at its edge
        x = -91.0 + 13.0 * i
        f.plate(at(x, -97.0 + 1.4 * math.sin(1.9 * i)), NEAR, UP, (12.4, 50.0, 22.0), "mud")
    def leaf(x, y, a, L, z=0.0):
        d = at(math.sin(a), math.cos(a))
        f.plate(at(x, y, z) + d * L * 0.5, W.unit(NEAR + UP * 0.35), d, (L * 0.46, 3.0, L), "leaf")
    T = -50.0
    chain(f, ((T, -40.0), (T + 3.0, -6.0), (T - 1.0, 40.0)), 13.0, 9.0, "trunk", 12.0, step=9.0)
    for g, w, z in ((-1.0, 36.0, 6.0), (1.0, 32.0, 6.0), (-1.0, 19.0, 16.0), (1.0, 17.0, -10.0)):    # stilts
        chain(f, ((T + 4.0 * g, -30.0), (T + 0.62 * w * g, -42.0), (T + 0.95 * w * g, -62.0), (T + w * g, -86.0)), 6.4, 5.0, "stilt", 6.0, step=8.0, z=z)
    for pts in (((T, 26.0), (T - 22.0, 44.0), (T - 40.0, 50.0)), ((T, 30.0), (T + 22.0, 46.0), (T + 44.0, 50.0)), ((T, 40.0), (T - 8.0, 66.0), (T - 16.0, 84.0)), ((T, 40.0), (T + 12.0, 64.0), (T + 24.0, 80.0))):
        chain(f, pts, 6.0, 4.0, "bough", 5.6, step=8.0)
    for x, y in ((T - 40.0, 50.0), (T - 20.0, 60.0), (T - 16.0, 86.0), (T + 2.0, 76.0), (T + 24.0, 82.0), (T + 26.0, 58.0), (T + 44.0, 52.0)):
        for a in (-1.25, -0.6, 0.05, 0.7, 1.3):
            leaf(x + 3.0 * math.sin(a), y + 3.0 * math.cos(a), a, 17.0, 5.0 * math.sin(7.0 * a))
    def spear(x, y, z=6.0, tilt=0.0):                                    # y is its point
        d = at(math.sin(tilt), math.cos(tilt))
        for m, w in enumerate((3.4, 5.6, 6.4, 5.6, 4.4)):
            f.plate(at(x, y, z) + d * (4.0 + 7.4 * m), NEAR, d, (w, w, 7.2), "spear")
        f.plate(at(x, y, z) + d * 41.0, NEAR, d, (8.4, 8.0, 6.0), "cap")
    spear(T - 38.0, 2.0)
    spear(T + 40.0, 4.0)
    spear(T + 26.0, 12.0, 12.0)
    spear(T + 51.0, -46.0, 8.0, 0.12)
    def young(x, h, stilts):
        chain(f, ((x, -90.0), (x, -90.0 + h)), 6.0, 5.0, "spear", 6.0, step=7.6, z=4.0)
        for m in range(1 + stilts):
            y = -90.0 + h * (1.0 - 0.3 * m)
            for g in (-1.0, 1.0):
                leaf(x + 2.0 * g, y, 0.9 * g, 20.0 + 4.0 * stilts, 4.0)
        leaf(x, -90.0 + h, 0.0, 12.0, 4.0)
        for g in (-1.0, 1.0):
            w = 10.0 + 7.0 * stilts
            chain(f, ((x + 2.0 * g, -84.0 + 8.0 * stilts), (x + 0.7 * w * g, -80.0 + 7.0 * stilts), (x + w * g, -88.0)), 3.6, 3.2, "stilt", 3.4, step=5.4, z=8.0)
    young(33.0, 48.0, 0)
    young(76.0, 84.0, 1)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EveryNinetyMinutes": (every_ninety_minutes, "How a geyser works, the ground cut open: the hollow filling over hot rock, then boiling over into a tall plume.", "Set your watch by it. Each element is its own plant."),
    "DropsItsOwnDarts": (drops_its_own_darts, "How a mangrove sows itself: long spears hanging and falling from the tree, then stood in the mud with leaves and stilts of their own.", "It plants them before it lets go. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
