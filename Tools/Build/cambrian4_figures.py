#!/usr/bin/env python3
"""Four from the Cambrian sea: an anomalocaris, an opabinia, a hallucigenia and a trilobite."""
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



def thought_it_would_catch_on(seed=0):
    """Four animals of the Cambrian sea, two over two: an anomalocaris from above, side flaps in a row, stalked eyes and two
    curled spiny arms at its mouth; an opabinia side on with five eyes and a clawed hose for a nose; a hallucigenia walking
    on thin legs with long spines along its back; and a trilobite from above with its three lobes."""
    f = Figure()
    # anomalocaris, head to the right
    ox, oy = -58.0, 58.0
    shape(f, ((-34, -5), (-34, 5), (-10, 10), (14, 11), (26, 7), (26, -7), (14, -11), (-10, -10)), ox, oy, 1.0, "long body", 5.0, 3.6)
    for i in range(9):
        x = -31 + 6.4 * i
        L = 13 + 9 * math.sin(math.pi * (i + 1) / 10)
        for s in (-1.0, 1.0):
            y = 6 + 4.5 * math.sin(math.pi * (i + 2) / 11)
            chain(f, ((ox + x, oy + s * y, 0), (ox + x - 5, oy + s * (y + L), -2)), 5.6, 3.6, "side flap", 2.6, step=5.2)
    for s in (-1.0, 1.0):
        chain(f, ((ox + 20, oy + s * 9, 3), (ox + 24, oy + s * 19, 3)), 3.0, 3.0, "eye stalk", 3.0, step=5.0)
        orb(f, ox + 25, oy + s * 24, 3, 5.0, "eye on its stalk")
        P = ((ox + 27, oy + s * 6, 4), (ox + 38, oy + s * 13, 4), (ox + 50, oy + s * 13, 4), (ox + 56, oy + s * 6, 4))
        chain(f, P, 5.4, 3.0, "curled arm", 4.6, step=4.8)
        for x, y in ((37, 6), (45, 6)):
            chain(f, ((ox + x, oy + s * (y + 3), 4), (ox + x + 1, oy + s * (y - 2), 4)), 2.2, 1.4, "spine of the arm", 2.0, step=4.4)
        for a in (2.75, 2.45):
            chain(f, ((ox - 34, oy + s * 3, 0), (ox - 34 + 19 * math.cos(a), oy + s * (3 + 19 * math.sin(a)), 0)), 5.0, 3.6, "tail fan", 2.6, step=5.2)
    # opabinia side on
    ox, oy = 56.0, 58.0
    shape(f, ((-36, 0), (-30, 7), (-8, 11), (12, 11), (23, 8), (26, 0), (18, -7), (-6, -8), (-28, -5)), ox, oy, 1.0, "body in rings", 6.0, 3.6)
    for i in range(8):
        x = -28 + 6.2 * i
        chain(f, ((ox + x, oy - 4, 6), (ox + x - 5, oy - 19, 8)), 5.2, 3.6, "side flap", 2.6, step=5.2)
    for a in (2.0, 2.4, 2.8):
        chain(f, ((ox - 34, oy + 3, 0), (ox - 34 + 19 * math.cos(a), oy + 3 + 19 * math.sin(a), 0)), 5.0, 4.0, "tail fan", 2.6, step=5.2)
    for x, y in ((-4, 24), (7, 29), (18, 32), (29, 29), (39, 23)):
        chain(f, ((ox + 0.4 * x + 9, oy + 10, 3), (ox + x, oy + y - 4, 3)), 2.4, 2.4, "eye stalk", 2.4, step=4.8)
        orb(f, ox + x, oy + y, 3, 3.6, "one of five eyes")
    chain(f, ((ox + 25, oy - 1, 0), (ox + 34, oy - 9, 0), (ox + 38, oy - 20, 0), (ox + 47, oy - 27, 0), (ox + 56, oy - 22, 0)), 4.8, 4.0, "hose for a nose", 4.0, step=4.8)
    for q in ((60, -11), (69, -20)):
        chain(f, ((ox + 57, oy - 21, 0), (ox + 0.5 * (57 + q[0]) + (0 if q[0] == 60 else 2), oy + 0.5 * (-21 + q[1]) - 0.5, 0), (ox + q[0], oy + q[1], 0)), 4.0, 2.2, "claw", 3.0, step=4.6)
    # hallucigenia
    ox, oy = -58.0, -78.0
    chain(f, ((ox - 52, oy - 3, 0), (ox, oy - 1, 0), (ox + 52, oy - 3, 0)), 5.0, 5.0, "sea floor", 9.0, step=7.0)
    chain(f, ((ox - 38, oy + 26, 0), (ox - 24, oy + 31, 0), (ox, oy + 32, 0), (ox + 24, oy + 31, 0), (ox + 36, oy + 37, 0), (ox + 46, oy + 34, 0)), 7.6, 5.6, "worm of a body", 7.0, step=4.8)
    f.plate(at(ox + 48, oy + 33, 0), NEAR, UP, (8.0, 7.0, 7.0), "small head")
    for i in range(7):
        x = -30 + 9.0 * i
        chain(f, ((ox + x, oy + 28, 5), (ox + x + 3, oy + 15, 6), (ox + x + 1, oy + 4, 6)), 3.0, 2.4, "thin leg", 2.8, step=5.0)
        chain(f, ((ox + x, oy + 35, 3), (ox + x - 3, oy + 50, 3), (ox + x - 9, oy + 66, 3)), 4.2, 1.8, "long spine", 3.2, step=5.0)
    # trilobite from above, head up
    ox, oy = 56.0, -52.0
    side = [(27 * math.cos(a), 34 * math.sin(a)) for a in [TAU * i / 26 for i in range(26)]]
    rim(f, [(ox + x * (1 if y > -4 else 1 - 0.012 * (-4 - y)), oy + y) for x, y in side], "edge of the shell", 4.0, 5.0)
    for i in range(9):
        y = 4 - 4.4 * i
        w = 24 * math.sqrt(max(0.05, 1 - (y / 35) ** 2))
        f.plate(at(ox, oy + y, 5), NEAR, RIGHT, (3.6, 5.0, 11.0), "middle lobe")
        for s in (-1.0, 1.0):
            chain(f, ((ox + s * 8.4, oy + y, 2), (ox + s * w, oy + y - 3, 0)), 3.5, 3.0, "side rib", 3.4, step=5.2)
    orb(f, ox, oy + 20, 4, 8.4, "bulge of the head")
    for s in (-1.0, 1.0):
        shape(f, ((-3.4, -5), (-4, 3), (0, 6), (4, 3), (3.4, -5)), ox + s * 15, oy + 18, 1.0, "curved eye", 4.0, 2.6)
        chain(f, ((ox + s * 24, oy + 12, 0), (ox + s * 31, oy - 4, 0), (ox + s * 30, oy - 20, 0)), 4.0, 2.2, "cheek spine", 3.2, step=5.0)
        chain(f, ((ox + s * 5, oy + 34, 0), (ox + s * 12, oy + 44, 0), (ox + s * 22, oy + 51, 0)), 2.4, 1.6, "feeler", 2.2, step=5.0)
        chain(f, ((ox + s * 9, oy + 11.5, 4), (ox + s * 25, oy + 8.5, 3)), 3.4, 3.4, "back edge of the head", 4.0, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThoughtItWouldCatchOn": (thought_it_would_catch_on, "Four from the Cambrian sea: an anomalocaris, an opabinia, a hallucigenia and a trilobite.", "Five eyes and a hose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
