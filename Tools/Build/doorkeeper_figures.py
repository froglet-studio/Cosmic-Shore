#!/usr/bin/env python3
"""A goby on guard for the pistol shrimp whose burrow it shares."""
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


def one_digs_one_watches():
    """A goby and a pistol shrimp at the door of the burrow they share: a floor of sand cut open, a tunnel going down in it at the left; the shrimp at the tunnel's mouth, one claw far bigger than the other, pushing a heap of sand out; its long feeler laid on the tail of the goby, which props itself up on its fins outside with a great eye; and over them both a hunting fish with its mouth open."""
    f = Figure()
    # the hunter
    shape(f, ((52, 46), (44, 58), (22, 70), (-6, 74), (-34, 66), (-54, 56), (-76, 72), (-72, 50), (-78, 30), (-54, 44), (-32, 34), (-4, 28), (22, 30), (40, 34), (26, 43)), 14.0, 8.0, 1.0, "hunter", 9.0, 4.3, holes=((24.0 + 14.0, 57.0 + 8.0, 5.0),))
    for m in range(5):
        f.plate(at(16.0 - 8.0 * m, 87.0 - 0.6 * m * m), NEAR, UP, (4.6, 5.0, 12.0 - m), "hunter fin")
    # the goby
    shape(f, ((92, -34), (90, -24), (80, -16), (66, -16), (44, -22), (24, -27), (18, -20), (6, -20), (8, -32), (4, -42), (18, -39), (26, -36), (46, -40), (72, -44), (86, -42)), 0.0, 0.0, 1.0, "goby", 11.0, 3.9, holes=((78.0, -24.0, 4.4),))
    for x in (40.0, 47.0, 54.0, 61.0):
        f.plate(at(x, -14.0 + 0.2 * (x - 40.0)), NEAR, W.unit(at(-0.3, 1.0)), (4.4, 4.0, 12.0), "goby fin")
    for z in (-6.0, 6.0):
        chain(f, ((66.0, -40.0, z), (60.0, -53.0, z)), 7.0, 5.0, "goby prop", 4.0, step=5.0)
    # the shrimp: head to the right, the back in bands, a fan at the end
    shape(f, ((-34, -40), (-30, -34), (-36, -27), (-50, -23), (-66, -24), (-82, -30), (-94, -42), (-88, -49), (-74, -43), (-58, -41), (-44, -44)), 0.0, 0.0, 1.0, "shrimp", 13.0, 3.8)
    for g in (-1.0, 0.0, 1.0):
        d = W.unit(at(-0.9, -0.9 + 0.6 * g))
        f.plate(at(-93.0, -47.0) + d * 7.0, NEAR, d, (5.4, 4.0, 11.0), "shrimp tail")
    f.plate(at(-30.0, -30.0, 6.0), NEAR, UP, (5.4, 5.4, 5.4), "shrimp eye")
    for m, x in enumerate((-80.0, -72.0, -64.0, -56.0, -48.0)):
        chain(f, ((x, -44.0), (x + 5.0, -58.0 - 0.0 * m)), 3.8, 3.0, "shrimp leg", 4.0, step=5.0)
    chain(f, ((-36.0, -44.0, 7.0), (-30.0, -50.0, 9.0)), 8.0, 8.0, "shrimp arm", 8.0, step=5.0)
    shape(f, ((-30, -56), (-32, -46), (-24, -39), (-12, -38), (0, -44), (-8, -45), (-14, -48), (-4, -50), (2, -55), (-10, -59), (-22, -60)), 0.0, 0.0, 1.0, "great claw", 14.0, 3.6)
    chain(f, ((-30.0, -34.0), (-20.0, -24.0), (-6.0, -22.0), (5.0, -28.0)), 2.6, 2.0, "feeler", 3.0, step=5.0)
    # the sand and the tunnel
    for m in range(30):
        x = -102.0 + 204.0 * (m + 0.5) / 30
        if x > -38.0:
            top = -59.0 + (6.0 * math.exp(-((x - 8.0) / 9.0) ** 2))
            f.plate(at(x, 0.5 * (top - 98.0)), NEAR, UP, (6.2, 16.0, top + 98.0), "sand")
        else:
            f.plate(at(x, 0.5 * (-62.0 + 0.55 * (x + 38.0) - 14.0 - 98.0) + 7.0), NEAR, UP, (6.2, 16.0, max(5.0, 98.0 - 62.0 + 0.55 * (x + 38.0))), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneDigsOneWatches": (one_digs_one_watches, "A goby on guard for the pistol shrimp whose burrow it shares.", "One cannot dig. One cannot see. A feeler on a tail is the whole contract. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
