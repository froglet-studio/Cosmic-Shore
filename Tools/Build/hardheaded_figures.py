#!/usr/bin/env python3
"""Two rams, and a stag that calls."""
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


def argument():
    """Two bighorn rams crashing their heads together: both side on, up on their hind legs and falling forward, thick bodies, small lifted front hooves, and at the middle, brow against brow, two great horns that each curl right round in a full turn; a mountain ledge below."""
    f = Figure()
    put = f.plate                                                        # the whole fight stands lower, so that the crystal hangs over the two brows
    f.plate = lambda p, n, a, s, part: put(0.84 * p + RIGHT * 0.0 + UP * -27.0, n, a, tuple(0.84 * v for v in s), part)
    for i, h in enumerate((30.0, 24.0, 20.0, 15.0, 12.0, 9.0, 9.0, 12.0, 15.0, 20.0, 24.0, 30.0)):   # a saddle of rock
        f.plate(at(-88.0 + 16.0 * i, -104.0 + h / 2), NEAR, UP, (15.2, 56.0 - 4.0 * (i % 2), h + 8.0), "rock")
    for s in (-1.0, 1.0):
        d = W.unit(at(-s, 0.42))                                         # from rump to shoulder
        e = at(0.42 * s, 1.0) / math.hypot(1.0, 0.42)
        R = at(86.0 * s, -48.0)
        for m, (lo, hi) in enumerate(((-9.0, 10.0), (-14.0, 15.0), (-16.0, 17.0), (-16.0, 17.0), (-16.0, 17.0), (-18.0, 18.0), (-20.0, 20.0), (-20.0, 21.0))):
            f.plate(R + d * 6.4 * m + e * (lo + hi) / 2, NEAR, e, (6.2, 30.0, hi - lo), "ram")
        N = R + d * 50.5
        for m in range(2):                                               # a short thick neck
            f.plate(N + d * 5.6 * m + UP * 1.0 * m, NEAR, e, (5.6, 24.0, 27.0 - 2.0 * m), "ram")
        H = at(20.0 * s, 0.0) + UP * float((N + d * 17.0) @ UP)
        for m, (lo, hi) in enumerate(((-8.0, 13.0), (-12.0, 13.0), (-20.0, 12.0), (-25.0, 5.0))):   # the head, brow to the front, muzzle down
            f.plate(H + at(-s * (5.6 * m - 6.0), (lo + hi) / 2), NEAR, UP, (5.4, 19.0 - 1.4 * m, hi - lo), "head")
        f.plate(H + at(-s * 5.0, 2.0) + NEAR * 10.6, NEAR, UP, (4.4, 3.0, 4.4), "eye")
        C = H + at(14.0 * s, 3.0)                                        # the horn, a full turn, thick at the brow and thin at the tip
        for z in (17.0, -17.0):
            n = 15
            for m in range(n):
                q = m / (n - 1)
                a = 0.75 * math.pi - 1.95 * math.pi * q                  # up over the brow, back, down and round under the ear
                r = 20.0 - 5.5 * q
                o = at(-s * math.cos(a) * -1.0, math.sin(a))
                g = W.unit(np.cross(o, NEAR))
                f.plate(C + o * r + NEAR * (z + (5.0 * q if z > 0 else -5.0 * q)), NEAR, g, (12.0 - 7.5 * q, 9.0 - 4.0 * q, 8.0 - 2.4 * q), "horn")
        for z in (10.0, -10.0):                                          # hind legs, driving
            x0 = 84.0 * s
            chain(f, ((x0, -56.0), (x0 + 6.0 * s, -72.0), (x0 - (1.0 if z > 0 else -6.0) * s, -86.0)), 12.0, 6.0, "leg", 9.0, step=8.0, z=z)
            q = N - e * 17.0                                             # front legs, tucked
            a, b = float(q @ RIGHT), float(q @ UP)
            chain(f, ((a + 8.0 * s, b), (a - 9.0 * s, b - 12.0 - 0.3 * z), (a + 3.0 * s, b - 25.0)), 8.0, 5.0, "leg", 7.0, step=8.0, z=z)
        f.plate(at(94.0 * s, -36.0), NEAR, W.unit(at(s, 0.5)), (6.0, 7.0, 10.0), "tail")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def whole_valley_knows():
    """A stag elk calling in autumn: side on, neck stretched up and forward, mouth open, great antlers laid back along its shoulders with all their points, a shaggy dark throat, thin legs on a rise of grass, and its breath coming out in a cloud on the cold air."""
    f = Figure()
    put = f.plate                                                        # the whole stag stands lower and to the right, so that the crystal hangs between its back and its antlers
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 24.0 + UP * -28.0, n, a, tuple(0.88 * v for v in s), part)
    G = -98.0
    for i in range(13):
        f.plate(at(-86.0 + 14.0 * i, G - 6.0 + 4.0 * math.sin(0.3 * i)), NEAR, UP, (13.4, 46.0, 14.0), "ground")
    for x, lo, hi in ((-78.0, -40.0, -10.0), (-71.4, -47.0, -4.0), (-64.8, -48.0, -2.0), (-58.2, -47.0, -2.0), (-51.6, -47.0, -3.0), (-45.0, -47.0, -4.0), (-38.4, -48.0, -4.0), (-31.8, -50.0, -2.0), (-25.2, -51.0, 1.0), (-18.6, -48.0, 4.0), (-12.0, -40.0, 6.0)):
        f.plate(at(x, (lo + hi) / 2), NEAR, UP, (6.3, 30.0, hi - lo), "stag")
    lo0, hi0 = at(-14.0, -14.0), at(20.0, 36.0)                          # the neck, thick with mane
    d = W.unit(hi0 - lo0)
    e = W.unit(np.cross(d, NEAR))
    for m in range(9):
        w = 38.0 - 2.4 * m
        f.plate(lo0 + (hi0 - lo0) * m / 8.0 + e * 0.12 * w, NEAR, d, (w, 22.0 - 0.8 * m, 7.2), "mane")
    h = W.unit(at(1.0, 0.52))                                            # the head, nose up
    g = W.unit(np.cross(NEAR, h)) * -1.0
    H = at(20.0, 46.0)
    for m, w in enumerate((18.0, 19.0, 17.0, 13.0, 11.0, 10.0, 9.0)):
        f.plate(H + h * 5.6 * m - g * (0.0 if m < 3 else 3.0), NEAR, h, (w, 15.0 - m, 5.4), "head")
    j = W.unit(at(1.0, 0.05))
    for m in range(4):                                                   # the lower jaw, dropped
        f.plate(H + at(14.0, -5.0) + j * 5.6 * m, NEAR, j, (5.6, 8.0, 5.4), "jaw")
    f.plate(H + h * 9.0 + NEAR * 9.0 - g * 3.0, NEAR, h, (4.6, 3.0, 4.6), "eye")
    f.plate(H + at(-5.0, 8.0, 10.0), NEAR, W.unit(at(-1.0, 0.1)), (6.0, 3.0, 13.0), "ear")
    for z, k in ((9.0, 1.0), (-9.0, 0.9)):                               # antlers, swept back, every point upward
        P = [(20.0, 57.0), (2.0, 74.0), (-22.0, 80.0), (-48.0, 74.0), (-70.0, 60.0)]
        chain(f, P, 6.6, 3.6, "antler", 5.0, step=7.6, z=z)
        for x, y, a, L in ((16.0, 62.0, 0.75, 22.0), (4.0, 74.0, 0.35, 24.0), (-18.0, 81.0, 0.1, 27.0), (-38.0, 79.0, -0.25, 25.0), (-56.0, 71.0, -0.5, 20.0)):
            u = at(math.sin(a), math.cos(a))
            for m in range(3):
                f.plate(at(x, y, z) + u * k * L * (0.12 + (m + 0.5) / 3), NEAR, u, (4.4 - 0.9 * m, 4.0, k * L / 3 * 0.96), "antler")
    for x, z, a, b in ((-70.0, 10.0, -5.0, 2.0), (-62.0, -10.0, 5.0, -3.0), (-20.0, 10.0, 3.0, 1.0), (-12.0, -10.0, 7.0, 5.0)):
        chain(f, ((x, -48.0), (x + a, -70.0), (x + b, G + 3.0)), 9.0 if x < -40 else 8.0, 5.0, "leg", 7.0, step=9.0, z=z)
    f.plate(at(-82.0, -9.0), NEAR, W.unit(at(-0.5, -1.0)), (7.0, 8.0, 12.0), "tail")
    for x, y, r in ((60.0, 62.0, 5.6), (69.0, 73.0, 8.0), (81.0, 63.0, 7.0), (80.0, 84.0, 9.6)):   # its breath
        puffs(f, x, y, 0.0, r, "breath", 5.0)
    del f.plate
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HardHeaded": (argument, "Two bighorn rams up on their hind legs, crashing their curled horns together.", "Neither of them has a headache. Each element is its own plant."),
    "WholeValleyKnows": (whole_valley_knows, "A stag elk calling with its neck stretched out and its antlers laid back, breath clouding in the cold.", "He would like a word with everybody. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
