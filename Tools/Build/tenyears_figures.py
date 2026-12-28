#!/usr/bin/env python3
"""A vulture on warm air, and a desert that waited for rain."""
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


def goes_up_for_nothing():
    """How a vulture travels without a wingbeat: the sun beats on bare rock at the foot, warm air climbs from it in a loose coil with an arrow at its top, the same bird is caught four times going round and up inside it, wings held flat with spread fingers, and a fifth time gliding off level to the right."""
    f = Figure()
    for i in range(15):
        f.plate(at(-88.0 + 12.6 * i, -106.0 + 2.0 * math.sin(1.1 * i)), UP, RIGHT, (46.0, 9.0, 11.8), "ground")
    for i, h in enumerate((9.0, 18.0, 25.0, 21.0, 12.0)):                    # the hot rock
        f.plate(at(-44.0 + 12.0 * i, -101.0 + h / 2, 0.0), NEAR, UP, (11.4, 34.0, h), "rock")
    def bird(c, k, bank, yaw=0.0):
        """A big soaring bird from a little below: flat wings with fingered ends, a wedge of a tail, a small head."""
        e = W.unit(at(math.sin(yaw), math.cos(yaw), 0.16))                    # the way it flies, wings spread to you
        w = W.unit(np.cross(NEAR, e) + NEAR * bank)
        n = W.unit(np.cross(e, w))
        for x, b in ((-8.0, 9.0), (-1.5, 11.0), (5.0, 9.0), (11.0, 5.6)):
            f.plate(c + e * (x * k), n, e, (b * k, 7.0 * k, 6.0 * k), "vulture")
        for g in (-1.0, 1.0):
            for m, b in enumerate((16.0, 18.0, 17.0, 15.0)):
                f.plate(c + w * (g * k * (9.0 + 7.0 * m)) + e * (1.0 * k), n, e, (6.5 * k, 3.0, b * k), "vulture")
            for q in (-0.75, -0.25, 0.25, 0.75):
                f.plate(c + w * (g * k * 39.0) + e * ((1.0 + 9.0 * q) * k), n, W.unit(w * g + e * q * 0.7), (3.0 * k, 2.6, 12.0 * k), "vulture")
        for q in (-0.4, 0.0, 0.4):
            f.plate(c - e * (17.0 * k) + w * (5.0 * q * k * 2.0), n, W.unit(-e + w * q), (5.0 * k, 2.8, 12.0 * k), "vulture")
    def coil(q):
        a = 0.6 + 2.4 * TAU * q
        r = 21.0 + 15.0 * q
        return at(-18.0 + r * math.cos(a), -78.0 + 168.0 * q, r * 0.75 * math.sin(a))
    n = 64
    birds = (0.24, 0.47, 0.71, 0.95)
    for i in range(n):                                                   # the warm air
        q = i / n
        if any(abs(q - b) < 0.045 for b in birds) or i % 4 == 3:
            continue
        a, b = coil(q), coil(q + 1.0 / n)
        d = W.unit(b - a)
        f.plate((a + b) * 0.5, W.unit(NEAR - d * float(NEAR @ d)), d, (3.6, 3.0, float(np.linalg.norm(b - a)) * 0.9), "air")
    for b, k in zip(birds, (0.62, 0.68, 0.74, 0.8)):
        p = coil(b)
        bird(p + NEAR * (12.0 - float(p @ NEAR)), k, 0.16, (0.9, -0.9, 0.9, -0.7)[birds.index(b)])
    bird(at(66.0, 58.0, 8.0), 0.85, 0.1, 1.75)
    for m in range(4):
        f.plate(at(28.0 + 6.0 * m, 82.0 - 5.0 * m, 4.0), NEAR, W.unit(at(1.0, -0.6)), (2.8, 3.0, 5.6), "air")
    orb(f, -76.0, 26.0, 0.0, 10.0, "sun", 3.0)
    for i in range(10):
        d = at(math.sin(TAU * i / 10), math.cos(TAU * i / 10))
        f.plate(at(-76.0, 26.0) + d * 19.0, NEAR, d, (3.6, 3.6, 9.0), "ray")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def once_in_ten_years():
    """A desert before and after rain, one picture over the other: below, cracked bare ground with round seeds asleep in it, a hard sun over it and a bleached branch; above, a rain cloud and the same ground crowded with open flowers."""
    f = Figure()
    def ground(y, cracked):
        for i in range(13):
            x = -84.0 + 14.0 * i
            f.plate(at(x, y - 11.0 + (1.6 * math.sin(2.7 * i) if cracked else 0.0)), NEAR, UP, (11.4 if cracked else 13.4, 42.0, 22.0), "ground")
    ground(-80.0, True)
    for i, x in enumerate((-77.0, -49.0, -21.0, 7.0, 35.0, 63.0)):            # seeds in the cracks
        f.plate(at(x, -86.0 - 6.0 * (i % 2), 22.0), NEAR, W.unit(at(0.5, 1.0)), (5.6, 5.0, 8.0), "seed")
    chain(f, ((-66.0, -80.0), (-58.0, -58.0), (-62.0, -38.0)), 5.0, 3.0, "dead", 4.6)
    chain(f, ((-59.0, -58.0), (-46.0, -46.0), (-42.0, -34.0)), 3.6, 2.6, "dead", 3.4)
    chain(f, ((-62.0, -48.0), (-74.0, -40.0)), 3.2, 2.4, "dead", 3.0)
    orb(f, 40.0, -36.0, 0.0, 12.0, "sun", 3.0)
    for i in range(12):
        d = at(math.sin(TAU * i / 12), math.cos(TAU * i / 12))
        f.plate(at(40.0, -36.0) + d * 22.0, NEAR, d, (3.8, 3.6, 10.0), "ray")
    ground(26.0, False)
    for i, (x, h, k) in enumerate(((-80.0, 16.0, 1.0), (-62.0, 27.0, 1.15), (-42.0, 17.0, 1.0), (-22.0, 30.0, 1.2), (-2.0, 18.0, 1.0), (18.0, 28.0, 1.15), (38.0, 16.0, 1.0), (58.0, 28.0, 1.2), (78.0, 18.0, 1.0))):
        z = 6.0 * (-1.0) ** i
        chain(f, ((x, 26.0), (x + 1.0, 26.0 + h)), 3.4, 3.0, "stalk", 3.6, z=z)
        c = at(x + 1.0, 32.0 + h, z)
        for m in range(6):
            d = at(math.sin(TAU * m / 6), math.cos(TAU * m / 6))
            f.plate(c + d * (7.0 * k), NEAR, d, (6.4 * k, 3.4, 8.4 * k), "petal")
        f.plate(c + NEAR * 3.0, NEAR, UP, (5.0 * k, 4.0, 5.0 * k), "middle")
    for x, y, r in ((-34.0, 104.0, 11.0), (-14.0, 109.0, 14.0), (8.0, 109.0, 13.0), (28.0, 104.0, 11.0)):      # the cloud
        puffs(f, x, y, 0.0, r, "cloud", 7.6)
    for i in range(12):                                                  # the rain
        x = -40.0 + 13.0 * (i % 6) + 6.0 * (i // 6)
        f.plate(at(x + 3.0 * (i // 6), 90.0 - 13.0 * (i // 6)), NEAR, W.unit(at(0.2, 1.0)), (2.6, 3.0, 8.0), "rain")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GoesUpForNothing": (goes_up_for_nothing, "A vulture circling up on warm air without a wingbeat, and gliding away from the top.", "It has not flapped since breakfast. Each element is its own plant."),
    "OnceInTenYears": (once_in_ten_years, "A desert, bare and cracked with its seeds asleep, and the same ground in flower after rain.", "They were there the whole time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
