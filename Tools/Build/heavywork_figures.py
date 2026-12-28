#!/usr/bin/env python3
"""Two who let a stone do the chewing."""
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


def crack_and_supper():
    """A chimpanzee cracking a nut: side on, sitting on the ground with its round back to the left and one long arm lifted with a stone in the fist, a round nut waiting on a flat stone in front of it, and halves of empty shell lying about."""
    f = Figure()
    put = f.plate                                                        # the whole scene stands to the left, so that the crystal hangs under the lifted arm
    f.plate = lambda p, n, u, s, part: put(0.84 * p - RIGHT * 12.0 + UP * 25.0, n, u, tuple(0.84 * v for v in s), part)
    for i in range(13):
        f.plate(at(-72.0 + 13.0 * i, -96.0 + 1.2 * math.sin(1.7 * i)), NEAR, UP, (12.4, 48.0, 13.0), "ground")
    for m in range(11):                                                  # the body: a round back, a round belly, a round rump
        x = -66.0 + 6.1 * m
        q = (x + 35.0) / 34.5
        lo = -56.0 - 31.0 * math.sqrt(max(0.0, 1.0 - q * q)) ** 0.6
        hi = -62.0 + (74.0 + 10.0 * q) * math.sqrt(max(0.0, 1.0 - q * q)) ** 0.9
        n = 3 if hi - lo > 80.0 else 2 if hi - lo > 40.0 else 1
        for k in range(n):
            h = (hi - lo) / n
            f.plate(at(x, lo + h * (k + 0.5)), NEAR, UP, (5.9, 44.0 * math.sqrt(max(0.1, 1.0 - 0.7 * q * q)), h * 0.985), "body")
    for x, lo, hi in ((-33.0, 20.0, 40.0), (-27.0, 11.0, 49.0), (-21.0, 6.0, 54.0), (-15.0, 4.0, 54.0), (-9.0, 2.0, 50.0), (-3.0, 1.0, 40.0), (3.0, 1.0, 26.0), (9.0, 2.0, 23.0), (15.0, 5.0, 19.0)):
        f.plate(at(x, (lo + hi) / 2 + 1.0), NEAR, UP, (5.9, 28.0 if x < -4 else 20.0, hi - lo), "head")   # brow, then a long lip pushed out
    f.plate(at(-6.0, 39.0, 15.6), NEAR, UP, (4.6, 3.0, 4.6), "eye")
    f.plate(at(-24.0, 33.0, 17.0), NEAR, UP, (11.0, 5.0, 14.0), "ear")
    f.plate(at(-2.0, 47.5, 6.0), NEAR, RIGHT, (4.0, 20.0, 9.0), "brow")
    chain(f, ((-32.0, -4.0), (4.0, -3.0), (36.0, 16.0)), 12.0, 9.0, "arm", 10.0, step=9.0, z=21.0)
    chain(f, ((36.0, 16.0), (42.0, 31.0)), 10.0, 9.0, "arm", 10.0, step=8.0, z=21.0)
    for k, w in enumerate((13.0, 19.0, 21.0, 15.0)):                     # the stone in its fist
        f.plate(at(32.0 + 7.0 * k, 42.0, 18.0), NEAR, UP, (6.6, 18.0, w), "stone")
    chain(f, ((-22.0, -8.0), (8.0, -46.0), (30.0, -58.0)), 11.0, 8.0, "arm", 9.0, step=9.0, z=-16.0)
    for z in (20.0, -20.0):                                              # knees up, feet flat
        chain(f, ((-30.0, -76.0), (2.0, -44.0)), 15.0, 12.0, "leg", 12.0, step=9.0, z=z)
        chain(f, ((5.0, -48.0), (8.0, -80.0)), 10.0, 8.0, "leg", 10.0, step=9.0, z=z)
        f.plate(at(16.0, -84.0, z), NEAR, RIGHT, (7.0, 11.0, 24.0), "foot")
    for k, h in enumerate((13.0, 17.0, 17.0, 16.0, 11.0)):               # the anvil
        f.plate(at(37.0 + 9.6 * k, -89.0 + h / 2, 4.0), NEAR, UP, (9.0, 34.0, h), "anvil")
    orb(f, 56.0, -61.0, 4.0, 9.5, "nut", 4.0)
    for x, a, z in ((30.0, 0.5, 24.0), (84.0, -0.4, 16.0), (72.0, 0.3, 28.0)):
        for b in (-0.9, 0.0, 0.9):                                       # an empty half shell
            d = at(math.sin(a + b), -math.cos(a + b))
            f.plate(at(x, -80.0, z) + d * 6.0, d, W.unit(np.cross(d, NEAR)), (9.0, 2.4, 5.6), "shell")
    del f.plate
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def let_gravity_do_it():
    """How a bearded vulture eats a bone, in two pictures one over the other: above, the great bird on spread wings high over the rocks with a long bone just let go and falling; below, the same bone in two pieces on a slab of rock, splinters flying up from it."""
    f = Figure()
    B = at(-14.0, 62.0)
    for x, lo, hi in ((-34.0, -4.0, 5.0), (-27.0, -7.0, 8.0), (-20.0, -9.0, 10.0), (-13.0, -10.0, 11.0), (-6.0, -10.0, 11.0), (1.0, -10.0, 11.0), (8.0, -8.0, 10.0), (15.0, -5.0, 10.0), (22.0, -1.0, 12.0), (29.0, 0.0, 14.0), (36.0, 1.0, 13.0)):
        f.plate(B + at(x, (lo + hi) / 2), NEAR, UP, (6.6, 16.0 if x < 20 else 12.0, hi - lo), "bird")
    chain(f, ((26.0, 71.0), (33.0, 69.0), (35.0, 62.0)), 6.0, 3.4, "beak", 5.0, step=5.0)
    f.plate(at(20.0, 58.0), NEAR, W.unit(at(0.2, -1.0)), (3.4, 4.0, 10.0), "beard")
    f.plate(at(17.0, 72.6, 7.4), NEAR, UP, (3.6, 2.6, 3.6), "eye")
    for g, L in ((-7.0, 26.0), (0.0, 34.0), (7.0, 26.0)):                # a long tail like a diamond
        for m in range(4):
            f.plate(B + at(-41.0 - L * (m + 0.5) / 4, g * (1.0 - 0.18 * m) * 0.9), NEAR, RIGHT, (6.4, 5.0, L / 4 * 0.97), "tail")
    for z, lean, Ls in ((9.0, -0.62, (30.0, 40.0, 48.0, 60.0, 76.0, 78.0, 70.0)), (-9.0, 0.42, (32.0, 44.0, 56.0, 72.0, 74.0, 66.0, 50.0))):
        d = W.unit(at(lean, 1.0, 0.0))                                   # both wings up and spread: long feathers side by side
        e = W.unit(np.cross(d, NEAR))
        for m, L in enumerate(Ls):
            root = B + at(-6.0, 12.0, z) + e * (7.4 * (m - 3)) + d * abs(m - 3) * 1.2
            n = 2 if L < 50.0 else 3
            for k in range(n):
                f.plate(root + d * L * (k + 0.5) / n, NEAR, d, (7.0, 3.0, L / n * 0.98), "wing")
    def bone(p, d, L, ends=(True, True)):
        d = W.unit(d)
        e = W.unit(np.cross(d, NEAR))
        n = max(2, round(L / 9.0))
        for m in range(n):
            f.plate(p + d * L * ((m + 0.5) / n - 0.5), NEAR, d, (7.6, 8.0, L / n * 0.97), "bone")
        for g, on in ((-1.0, ends[0]), (1.0, ends[1])):
            if on:
                for h in (-1.0, 1.0):
                    f.plate(p + d * g * (L / 2 + 3.4) + e * 4.6 * h, NEAR, d, (8.4, 9.0, 8.4), "knuckle")
    bone(at(24.0, 14.0), at(0.45, -1.0), 38.0)
    for x, y in ((8.0, 44.0), (24.0, 46.0)):                             # it is falling: short streaks above it
        f.plate(at(x + 4.0, y - 1.0), NEAR, UP, (2.4, 2.4, 13.0), "streak")
    hs = (30.0, 40.0, 34.0, 26.0, 24.0, 24.0, 24.0, 24.0, 26.0, 36.0, 48.0, 42.0)
    for i, h in enumerate(hs):                                           # the rocks, a flat slab in the middle
        f.plate(at(-82.0 + 15.0 * i, -110.0 + h / 2), NEAR, UP, (14.2, 46.0 - 5.0 * (i % 2), h), "rock")
    bone(at(-22.0, -72.0, 6.0), at(1.0, 0.22), 26.0, (True, False))
    bone(at(34.0, -70.0, 6.0), at(1.0, -0.34), 26.0, (False, True))
    for a, r in ((-0.95, 26.0), (-0.5, 31.0), (0.0, 26.0), (0.5, 31.0), (0.95, 26.0)):
        d = at(math.sin(a), math.cos(a))
        f.plate(at(6.0, -78.0, 6.0) + d * r, NEAR, d, (3.4, 3.4, 11.0), "splinter")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CrackAndSupper": (crack_and_supper, "A chimpanzee with a stone lifted over a nut on a flat rock, empty shells lying about.", "Her mother took seven years to teach her. Each element is its own plant."),
    "LetGravityDoIt": (let_gravity_do_it, "A bearded vulture dropping a bone from high up, and the same bone broken on the rocks below.", "It has no teeth, so it uses a mountain. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
