#!/usr/bin/env python3
"""An island that sinks and a sea floor that rises."""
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


def palm(f, x, y, z, h, lean):
    """A small coconut palm: a leaning trunk and six drooping fronds."""
    chain(f, ((x, y), (x + 0.3 * lean, y + 0.55 * h), (x + lean, y + h)), 3.0, 2.2, "palm", 3.0, step=5.0, z=z)
    for m in range(6):
        a = TAU * m / 6 + 0.3
        u = W.unit(at(math.cos(a), 0.15, math.sin(a)))
        v = W.unit(at(math.cos(a), -0.75, math.sin(a)))
        p = at(x + lean, y + h, z)
        f.plate(p + u * 4.0, UP, u, (4.0, 1.8, 7.0), "palm")
        f.plate(p + u * 7.6 + v * 3.6, W.unit(np.cross(np.cross(v, UP), v)), v, (3.4, 1.8, 7.0), "palm")


def island_goes_reef_stays():
    """How a ring island is made, in three pictures one under the other, the sea cut through each time: a high smoking volcano with a reef close round its shore; the same mountain sunk to a small hump inside a wide ring of water, the reef grown up and standing off it; and no mountain at all, only the ring of reef with palms on it round a still lagoon."""
    f = Figure()
    for y0, stage in ((34.0, 0), (-32.0, 1), (-84.0, 2)):
        peak = (52.0, 12.0, -14.0)[stage]
        for i in range(27):                                              # the mountain and the sea floor, cut through the middle
            x = -84.5 + 6.5 * i
            c = peak - 1.25 * abs(x) * (1.0 if stage == 0 else 0.62 if stage == 1 else 0.12)
            if stage == 0 and abs(x) < 5.0:
                c -= 7.0
            c = max(c, -15.0)
            reef = (47.0 < abs(x) < 60.0) if stage == 0 else (55.0 < abs(x) < 74.0)
            t = 3.6 if reef else c
            lo = -20.0
            n = max(1, round((t - lo) / 24.0))
            for m in range(n):
                h = (t - lo) / n
                f.plate(at(x, y0 + lo + h * (m + 0.5), -4.0), NEAR, UP, (6.2, 34.0 if not reef else 26.0, max(3.4, h * 0.985)), "reef" if reef else "rock")
            if not reef and c < -3.0:                                    # the sea between
                f.plate(at(x, y0 + 0.6 * math.sin(0.9 * i), 0.0), UP, RIGHT, (30.0, 2.2, 6.2), "water")
        if stage == 0:
            for x, y, r in ((3.0, 60.0, 5.0), (10.0, 67.0, 6.6)):
                puffs(f, x, y0 + y, -4.0, r, "smoke", 4.6)
            palm(f, -38.0, y0 + 5.0, 6.0, 14.0, -5.0)
        elif stage == 1:
            palm(f, -4.0, y0 + 11.0, 4.0, 14.0, -5.0)
            palm(f, 6.0, y0 + 9.0, -6.0, 13.0, 6.0)
        else:
            for x, g in ((-66.0, -6.0), (-59.0, 5.0), (62.0, -5.0), (69.0, 6.0)):
                palm(f, x, y0 + 4.0, 7.0 * math.sin(x), 16.0, g)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def shells_on_the_summit():
    """How the highest mountains are made, in two pictures one under the other, two thick plates of layered rock cut open: far apart with a sea between them, a fish swimming in it and an arrow pushing in from each side; and jammed together, the sea gone and the layers folded up into tall peaks with the bones of that fish in the rock near the top."""
    f = Figure()
    def fish(x, y, z, k, bare):
        """A fish swimming to the right; bare = only its bones."""
        o = at(x, y, z)
        for m, h in enumerate((5.0, 8.0, 10.6, 12.0, 11.0)):
            c = o + RIGHT * k * (4.2 * m - 9.0)
            if bare:
                f.plate(c, NEAR, RIGHT, (2.2 * k, 3.4, 4.0 * k), "bone")
                for g in (-1.0, 1.0):
                    f.plate(c + UP * g * k * (1.4 + 0.27 * h) - RIGHT * 0.8 * k, NEAR, W.unit(at(-0.35, g)), (1.5 * k, 3.0, 0.5 * h * k), "bone")
            else:
                f.plate(c, NEAR, UP, (4.0 * k, 9.0, h * k), "fish")
        for m, h in enumerate((10.0, 6.4)):
            f.plate(o + RIGHT * k * (12.4 + 4.6 * m), NEAR, UP, (4.4 * k, 6.0 if bare else 9.0, h * k), "head")
        f.plate(o + at(13.0 * k, 1.8 * k, 6.0), NEAR, UP, (2.0 * k, 2.4, 2.0 * k), "eye")
        for g in (-1.0, 1.0):
            f.plate(o + at(-15.0 * k, 3.0 * g * k), NEAR, W.unit(at(-1.0, g)), (2.6 * k, 3.4, 9.0 * k), "tail")
    def bump(x, stage):
        if stage == 0:
            return -13.0 * max(0.0, 1.0 - (abs(x) / 34.0) ** 4)
        if stage == 1:
            return 13.0 * math.exp(-(x / 24.0) ** 2) * (0.7 + 0.3 * math.cos(x / 5.0))
        return max(50.0 - 1.45 * abs(x), 40.0 - 1.5 * abs(x + 34.0), 34.0 - 1.4 * abs(x - 37.0), 0.0)
    for y0, stage in ((48.0, 0), (-84.0, 2)):
        half = (86.0, 76.0, 72.0)[stage]
        n = 24
        w = 2 * half / n
        def rock(x, d, c, w, deep, z):
            """One upright tile of rock, broken away round the bones."""
            cut = (-1.0, 27.0) if stage == 2 and abs(x - 1.0) < 32.0 else (c, c)
            for lo, hi in ((d, min(c, cut[0])), (max(d, cut[1]), c)):
                if hi - lo > 3.0:
                    f.plate(at(x, y0 + (lo + hi) / 2, z), NEAR, UP, (w * 0.96, deep, hi - lo - 0.9), "rock")
        for i in range(n):
            x = -half + w * (i + 0.5)
            b = bump(x, stage)
            if stage == 0 and abs(x) < 34.0:                             # one thin floor under the sea
                f.plate(at(x, y0 - 16.0, -4.0), NEAR, UP, (w * 0.95, 34.0, 6.0), "floor")
                f.plate(at(x, y0 + 7.0, -2.0), UP, RIGHT, (32.0, 2.2, w * 0.95), "water")
                continue
            top = 10.0 + b                                               # three beds, folded together
            for m, k in enumerate((1.0, 0.76, 0.52)):
                c, d = 10.0 - 10.0 * m + b * k, 0.0 - 10.0 * m + b * (k - (0.24 if m < 2 else 0.0))
                rock(x, d, c, w, 36.0 - 5.0 * m, -4.0 - 1.5 * m)
            if stage == 2 and b * 0.52 > 5.0:                            # the root of the mountain
                rock(x, -20.0, -20.0 + b * 0.52, w, 28.0, -4.0)
        if stage < 2:
            for g in (-1.0, 1.0):
                arrow(f, (g * 76.0, y0 + 21.0), (g * 42.0, y0 + 21.0), 5.0, "push")
        if stage == 0:
            fish(-2.0, y0 - 3.0, 6.0, 1.15, False)
        else:
            fish(0.0, y0 + 13.0, 15.0, 1.75, True)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheReefStays": (island_goes_reef_stays, "A volcano island sinking in three pictures while its reef grows, until only a ring with palms is left.", "The mountain left, and the garden round it did not notice. Each element is its own plant."),
    "SeaOnTheSummit": (shells_on_the_summit, "Two continents pushed together until the bones of a sea fish stand high on a mountain.", "There are fish near the top of the highest mountain. Nobody carried them up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
