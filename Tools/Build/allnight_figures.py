#!/usr/bin/env python3
"""A night of stars turning, and a hornbill's walled nest."""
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


def one_stands_still():
    """The sky photographed all night: one star that does not move, and round it ring outside ring of long arcs where the others have wheeled, over a low line of firs."""
    f = Figure()
    P = at(0.0, 26.0)
    for a in range(4):                                                   # the star that stays: four long rays, four short
        for g in (1.0, -1.0):
            d = at(math.sin(a * math.pi / 4) * g, math.cos(a * math.pi / 4) * g)
            f.plate(P + d * (9.0 if a % 2 == 0 else 7.0), NEAR, d, (4.0, 5.0, 13.0 if a % 2 == 0 else 8.0), "pole")
    for r, arcs in ((24.0, ((0.2, 1.5), (2.4, 1.3), (4.4, 1.2))), (36.0, ((0.9, 1.3), (3.0, 1.4), (5.1, 1.2))), (48.0, ((0.0, 1.2), (1.9, 1.3), (3.9, 1.1), (5.2, 0.8))), (60.0, ((0.7, 1.2), (2.7, 0.9), (4.4, 1.1), (5.9, 0.8))), (72.0, ((0.1, 0.9), (1.4, 0.9), (4.2, 0.8), (5.2, 0.9))), (84.0, ((0.6, 0.8), (1.6, 0.4), (4.5, 0.5), (5.3, 0.8)))):
        for a0, span in arcs:                                            # each star's path, brightest at its leading end
            n = max(3, round(r * span / 7.0))
            for i in range(n):
                a = a0 + span * (i + 0.5) / n
                d = at(math.sin(a), math.cos(a))
                c = P + d * r
                if float(c @ UP) < -46.0:
                    continue
                f.plate(c, NEAR, W.unit(np.cross(d, NEAR)), (3.0 + 2.6 * i / n, 4.0, r * span / n * 0.94), "trail")
    for i in range(15):                                                  # the land, and its firs
        f.plate(at(-91.0 + 13.0 * i, -92.0 + 4.0 * math.sin(0.7 * i)), NEAR, UP, (12.4, 34.0, 24.0), "land")
    for x, h, w in ((-78.0, 46.0, 24.0), (-52.0, 34.0, 19.0), (-26.0, 26.0, 16.0), (30.0, 28.0, 17.0), (54.0, 38.0, 21.0), (80.0, 48.0, 25.0)):
        n = round(h / 6.0)
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x, -80.0 + h * q, 4.0), NEAR, RIGHT, (h / n * 0.92, 10.0, w * (1.06 - q) * (1.0 - 0.2 * (i % 2))), "fir")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def shut_in_until_spring():
    """How hornbills nest, the trunk cut open: inside the hollow sits the hen with a chick, the doorway in front of her walled up with mud but for one narrow slit with her great bill poking out of it; outside on a branch the cock, a tall casque on his long down-curved bill, brings a berry to the slit."""
    f = Figure()
    Y = 22.0                                                             # the height of the slit
    def slabs(x, w, y0, y1, part, step, z=-4.0, deep=40.0, off=0.0):
        n = max(1, round((y1 - y0) / step))
        for m in range(n):
            f.plate(at(x, y0 + (y1 - y0) * (m + 0.5) / n, z), NEAR, UP, (w, deep - 3.0 * (m % 2), (y1 - y0) / n * 0.97), part)
    slabs(92.0, 12.0, -108.0, 108.0, "bark", 34.0)                          # the far wall, whole
    for m, x in enumerate((79.0, 66.0, 53.0, 40.0, 27.0)):                    # solid wood above and below the hollow
        slabs(x, 12.0, -108.0 + 3.0 * (m % 2), -32.0 - 4.0 * math.sin(m * 0.8), "wood", 38.0 - 6.0 * (m % 2))
        slabs(x, 12.0, 74.0 + 5.0 * math.sin(m * 0.8), 108.0 - 3.0 * (m % 2), "wood", 34.0)
    slabs(27.0, 9.0, -31.0, 12.0, "mud", 8.8, deep=34.0)                   # the mud wall, and its slit
    slabs(27.0, 9.0, 35.0, 73.0, "mud", 9.4, deep=34.0)
    def hornbill(o, e, H, k, face, casque):
        """Body along e from o, head at H, looking to face (+1 right, -1 left)."""
        s = np.cross(e, NEAR)
        for x, h in ((-22.0, 15.0), (-16.0, 22.0), (-10.0, 26.0), (-4.0, 27.0), (2.0, 26.0), (8.0, 22.0), (14.0, 17.0)):
            f.plate(o + e * (x * k), NEAR, s, (5.7 * k, 20.0 * k, h * k), "bird")
        for m, h in enumerate((15.0, 20.0, 19.0)):
            f.plate(H + at(face * k * 5.8 * (m - 1), 0.0), NEAR, UP, (5.5 * k, 17.0 * k, h * k), "head")
        f.plate(H + at(1.0 * face * k, 3.0 * k, 10.4 * k), NEAR, UP, (4.6 * k, 3.4, 4.6 * k), "eye")
        x = 9.0
        for m, (w, y) in enumerate(((14.0, -1.0), (13.0, -1.6), (11.0, -3.0), (8.6, -5.4), (6.0, -8.6))):       # the bill, bowed down
            f.plate(H + at(face * k * (x + 6.6 * m + 3.3), y * k), NEAR, UP, (6.2 * k, 8.0 * k, w * k), "bill")
        n = o + e * (17.0 * k)
        bar(f, n, H - at(3.0 * face * k, 10.0 * k), 14.0 * k, 14.0 * k, "neck", 5.6 * k)
        if casque:
            for m, h in enumerate((9.0, 14.0, 13.0, 8.0)):
                f.plate(H + at(face * k * (3.0 + 6.4 * m), (6.6 + h / 2 + 3.0 * (m == 0)) * k), NEAR, UP, (6.0 * k, 9.0 * k, h * k), "casque")
    hornbill(at(66.0, -2.0), W.unit(at(-0.16, 1.0)), at(55.0, 26.0), 0.92, -1.0, False)
    for m, (w, h) in enumerate(((10.0, 7.0), (13.0, 7.0), (11.0, 6.0), (8.0, 5.0))):    # a chick
        f.plate(at(44.0, -26.0 + 6.4 * m, 4.0), NEAR, RIGHT, (6.0, 12.0, w), "chick")
    f.plate(at(39.0, 0.0, 4.0), NEAR, W.unit(at(-0.5, 1.0)), (4.0, 4.0, 9.0), "chick")
    hornbill(at(-70.0, 0.0), W.unit(at(0.2, 1.0)), at(-62.0, 36.0), 1.16, 1.0, True)
    f.plate(at(-1.0, 19.0), NEAR, UP, (6.0, 7.0, 6.0), "berry")
    for m in range(5):                                                   # his long tail, and wing
        f.plate(at(-77.0 - 1.6 * m, -32.0 - 7.8 * m, -4.0), NEAR, UP, (13.0, 5.0, 7.4), "tail")
    for m, w in enumerate((17.0, 16.0, 13.0, 9.0)):
        f.plate(at(-73.0 - 1.6 * m, 6.0 - 8.4 * m, 13.6), NEAR, UP, (w, 3.0, 8.0), "wing")
    chain(f, ((20.0, -44.0), (-20.0, -36.0), (-60.0, -38.0), (-108.0, -32.0)), 11.0, 7.0, "branch", 10.0, 7.0, z=10.0)
    for g in (-1.0, 1.0):
        f.plate(at(-62.0 + 7.0 * g, -29.0, 10.0), NEAR, UP, (4.6, 5.0, 8.0), "foot")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneStandsStill": (one_stands_still, "Star trails: a whole night of sky turning round the one star that keeps its place.", "Everybody else is late for something. Each element is its own plant."),
    "ShutInUntilSpring": (shut_in_until_spring, "A hornbill feeding his mate through the slit in the mud wall that shuts her in the tree.", "She built the wall herself. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
