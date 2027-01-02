#!/usr/bin/env python3
"""A scallop's escape, a cone snail's harpoon and a tree frog's eggs over the water."""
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


def claps_and_leaves():
    """How a scallop gets away, in two pictures: below, a scallop lying shut on the sand with a starfish's arm reaching for it; above, the same scallop off the floor, its two ribbed shells gaping, a row of small eyes along the edge, and two jets of water shooting out behind by the hinge."""
    f = Figure()
    for i in range(20):                                                  # sand
        f.plate(at(-90.0 + 9.4 * i, -86.0), UP, RIGHT, (40.0, 6.0, 8.8), "sand")
    def star(X, Y, R, turn):
        for k in range(5):
            a = turn + 2 * math.pi * k / 5
            for j in range(5):
                q = 6.0 + (R - 6.0) * (j + 0.5) / 5
                f.plate(at(X + q * math.cos(a), Y + q * math.sin(a), 6.0), NEAR, at(math.cos(a), math.sin(a)), (14.6 - 2.2 * j, 7.0, (R - 6.0) / 5 + 0.6), "star")
        f.plate(at(X, Y, 6.0), NEAR, UP, (18.0, 8.0, 18.0), "star")
    star(-56.0, -46.0, 40.0, 0.12)
    def fan(X, Y, k, a0, part):                                          # one ribbed shell seen flat, hinge at X, Y
        for i in range(9):
            a = a0 + (i - 4) * 0.27
            q = (31.0, 36.0, 39.0, 41.0, 42.0, 41.0, 39.0, 36.0, 31.0)[i] * k
            d = at(math.cos(a), math.sin(a))
            for j in range(3):
                s = 4.0 * k + (q - 4.0 * k) * (j + 0.5) / 3
                f.plate(at(X, Y, 1.6 * (-1) ** i) + d * s, NEAR, d, (2.0 * (s + 2.0) * math.tan(0.13), 5.0, (q - 4.0 * k) / 3 + 1.6), part)
        d = at(math.cos(a0), math.sin(a0)); s = np.cross(d, NEAR)
        for g in (-1.0, 1.0):                                            # its two ears
            f.plate(at(X, Y) + s * (6.4 * g * k) - d * 1.0, NEAR, s, (8.0 * k, 5.0, 10.0 * k), part)
    fan(38.0, -75.0, 1.22, math.pi / 2, "shell")
    # the one that swims, side on: two bowed shells, open to the left
    H = (44.0, 46.0)
    for g in (-1.0, 1.0):
        for i in range(9):
            u = (i + 0.5) / 9
            x = H[0] - 78.0 * u; y = H[1] + g * (30.0 * math.sin(math.pi * min(1.0, u * 0.62)) + 3.0)
            dy = g * 30.0 * math.cos(math.pi * u * 0.62) * math.pi * 0.62
            f.plate(at(x, y), W.unit(at(dy, 78.0)), W.unit(at(-78.0, dy)), (52.0 * math.sin(0.35 + 2.3 * u) + 8.0, 5.4, 10.4), "shell")
        for i in range(7):                                               # its eyes, on short stalks along the lip
            z = -21.0 + 7.0 * i
            f.plate(at(H[0] - 80.0 - 1.0, H[1] + g * 23.0, z), W.unit(at(-1.0, 0.0, 0.4)), W.unit(at(0.0, 1.0, 1.0)), (4.0, 4.0, 4.0), "eye")
        for j in range(3):                                               # the jets
            for i in range(4):
                f.plate(at(H[0] + 12.0 + 9.4 * i, H[1] + g * (6.0 + 4.0 * i + (j - 1) * (2.0 + 2.2 * i))), NEAR, W.unit(at(1.0, g * (0.42 + 0.24 * (j - 1) * g))), (3.0, 3.6, 7.0), "jet")
    for i in range(3):                                                   # where it was
        f.plate(at(37.0 - 5.0 * i, -14.0 + 9.0 * i), NEAR, W.unit(at(-0.5, 1.0)), (3.0, 3.6, 7.0), "wake")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def drops_in_when_ready():
    """How a tree frog keeps its eggs from fish, read from the top down: a frog sitting on a great leaf that hangs over a pond, face on, with goggling eyes, a wide mouth and splayed toes; under the leaf a hanging drop of jelly with a small curled tadpole in each egg; two tadpoles with long tails falling, head first; and rings on the water where one has gone in."""
    f = Figure()
    chain(f, ((-94.0, 72.0, -4.0), (-72.0, 62.0, -4.0), (-54.0, 50.0, -4.0)), 6.0, 5.0, "twig", 8.0, 7.0)
    for i in range(15):                                                  # the leaf, seen from a little above
        u = (i + 0.5) / 15
        w = 54.0 * math.sin(math.pi * (0.06 + 0.92 * u)) ** 0.8 + 3.0
        x = -56.0 + 118.0 * u; y = 48.0 + 6.0 * math.sin(math.pi * u) - 18.0 * u * u
        d = W.unit(at(118.0, 6.0 * math.pi * math.cos(math.pi * u) - 36.0 * u))
        f.plate(at(x, y), np.cross(at(0.0, 0.0, 1.0), d), d, (w, 3.4, 7.7), "leaf")
    X, Y = -30.0, 57.0                                                    # the frog, face on
    for y, w in ((2.0, 24.0), (7.4, 31.0), (12.8, 34.0), (18.2, 33.0)):      # belly and chest
        f.plate(at(X, Y + y, 3.0), NEAR, RIGHT, (5.2, 14.0, w), "frog")
    for y, w in ((24.4, 44.0), (32.0, 46.0), (37.2, 38.0)):              # the head, wide, a dark line for its mouth
        f.plate(at(X, Y + y, 7.0), NEAR, RIGHT, (4.9, 16.0, w), "frog")
    for g in (-1.0, 1.0):
        for k in range(6):                                               # an eye: a ring with a slit in it
            a = math.pi * k / 3
            f.plate(at(X + 15.0 * g + 6.4 * math.cos(a), Y + 45.0 + 6.4 * math.sin(a), 8.0), NEAR, at(-math.sin(a), math.cos(a)), (3.0, 12.0, 6.6), "eye")
        f.plate(at(X + 15.0 * g, Y + 45.0, 12.0), NEAR, UP, (2.6, 6.0, 7.4), "eye")
        chain(f, ((X + 18.0 * g, Y + 14.0, 8.0), (X + 27.0 * g, Y + 6.0, 12.0), (X + 21.0 * g, Y - 3.0, 14.0)), 6.0, 4.6, "arm", 6.0, 6.0)
        for a in (-0.7, 0.0, 0.7):                                       # toes with round ends
            c = at(X + 21.0 * g, Y - 5.0, 14.0) ; d = at(math.sin(a), -math.cos(a))
            f.plate(c + d * 4.4, NEAR, d, (2.2, 3.0, 6.4), "toe"); f.plate(c + d * 9.4, NEAR, d, (4.6, 3.4, 4.0), "toe")
        chain(f, ((X + 20.0 * g, Y + 4.0, 0.0), (X + 40.0 * g, Y + 14.0, 0.0), (X + 34.0 * g, Y - 1.0, 4.0)), 8.0, 6.0, "arm", 7.0, 7.0)
    def tad(x, y, a, k, part="tadpole", bend=1.0):
        d = at(math.cos(a), math.sin(a)); s = np.cross(d, NEAR)
        for u, w, q in ((-6.4, 7.0, 3.6), (-2.4, 11.4, 4.4), (2.0, 12.4, 4.4), (6.0, 9.6, 3.6), (9.0, 5.6, 2.6)):
            f.plate(at(x, y) + d * (u * k), NEAR, d, (w * k, 8.0 * k, q * k), part)
        for i in range(7):
            w = (3.4, 7.0, 9.0, 9.0, 7.4, 5.0, 2.8)[i]
            f.plate(at(x, y) - d * ((10.6 + 4.7 * i) * k) + s * (2.6 * bend * k * math.sin(0.95 * i)), NEAR, W.unit(d - s * (0.45 * bend * math.cos(0.95 * i))), (w * k, 3.0, 5.0 * k), part)
    for x, y, r in ((7.0, 34.0, 0.4), (25.0, 32.0, 1.6), (43.0, 27.0, 0.0), (18.0, 16.6, 2.2), (36.0, 14.0, 2.8), (54.0, 11.0, 0.6), (28.0, -1.0, 1.0), (46.0, -4.0, 3.4)):
        for i in range(8):                                               # an egg, and who is in it
            a = 2 * math.pi * i / 8
            f.plate(at(x + 8.0 * math.cos(a), y + 8.0 * math.sin(a), -2.0), NEAR, at(-math.sin(a), math.cos(a)), (1.8, 4.0, 6.0), "jelly")
        c = at(x + 2.4 * math.cos(r), y + 2.4 * math.sin(r), 2.0)
        f.plate(c, NEAR, at(math.cos(r), math.sin(r)), (4.6, 4.0, 5.0), "tadpole")
        for m in range(3):
            q = r + 1.5 + 0.75 * m
            f.plate(at(x + 4.2 * math.cos(q), y + 4.2 * math.sin(q), 2.0), NEAR, at(-math.sin(q), math.cos(q)), (2.4 - 0.5 * m, 3.0, 3.2), "tadpole")
    tad(70.0, -28.0, -1.15, 1.2); tad(10.0, -48.0, -1.95, 1.4, "tadpole", -1.0)
    for R, n in ((20.0, 16), (48.0, 30), (76.0, 42)):                    # rings on the water
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            f.plate(at(20.0 + R * 0.94 * math.cos(a), -88.0 + 0.30 * R * math.sin(a), 0.95 * R * math.sin(a)), UP, W.unit(at(-0.94 * math.sin(a), 0.0, 0.95 * math.cos(a))), (5.4, 3.0, 2 * math.pi * R * 0.95 / n * 0.92), "ring")
    for i in range(4):                                                   # and only a tail still showing
        f.plate(at(40.0 + 2.4 * math.sin(1.1 * i), -82.0 + 6.4 * i), NEAR, W.unit(at(0.5 * math.cos(1.1 * i), 1.0)), ((6.0, 9.0, 7.6, 4.0)[i], 3.4, 6.6), "tail")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_dart_a_day():
    """A cone snail taking a fish: the snail side on along the sea floor, its shell a long cone marked with a net and stepped at the blunt end, a frill of foot below, a breathing pipe held up in front; from its snout a thin line runs out to a barbed dart stuck in the side of a small striped fish that has tipped over."""
    f = Figure()
    A = at(-86.0, -26.0); d = W.unit(at(1.0, -0.16)); s = np.cross(d, NEAR)      # from spire to mouth
    for i, r in enumerate((3.0, 8.0, 14.0, 20.0)):                       # the stepped spire
        f.plate(A + d * (3.4 * i), NEAR, s, (3.6, 2.0 * r, 2.0 * r), "spire")
    for i in range(12):                                                  # the cone, in strips across it, a net of dark marks
        r = 25.0 - 1.62 * i; c = A + d * (17.6 + 7.0 * i)
        cuts = ((-1.0, 1.0),) if i in (0, 11) else ((-1.0, -0.42), (-0.24, 1.0)) if i % 2 else ((-1.0, 0.24), (0.42, 1.0))
        for a, b in cuts:
            f.plate(c + s * (0.5 * (a + b) * r), NEAR, s, (6.6, 1.5 * r, (b - a) * r), "shell")
    for i in range(15):                                                  # its foot
        f.plate(at(-74.0 + 8.4 * i, -66.0 + 1.6 * (i % 2), 6.0), W.unit(at(0.0, 1.0, 0.3)), RIGHT, (26.0, 6.0, 7.6), "foot")
    chain(f, ((14.0, -40.0, 0.0), (24.0, -26.0, 0.0), (26.0, -8.0, 0.0), (21.0, 8.0, 0.0)), 8.0, 6.0, "pipe", 9.0, 7.0)
    for i, w in enumerate((15.0, 13.0, 10.0, 8.0)):                      # the snout
        f.plate(at(14.0 + 7.4 * i, -52.0 + 2.4 * i), NEAR, W.unit(at(1.0, 0.3)), (w, w, 7.0), "snout")
    for g in (-1.0, 1.0):                                                # eyes on stalks
        chain(f, ((18.0, -44.0, 7.0 * g), (30.0, -34.0, 11.0 * g)), 2.6, 2.6, "stalk", 3.0, 6.0)
        f.plate(at(32.0, -32.0, 11.0 * g), NEAR, UP, (4.6, 4.6, 4.6), "stalk")
    chain(f, ((42.0, -42.0, 4.0), (52.0, -26.0, 6.0), (50.0, -8.0, 6.0), (52.0, 18.0, 6.0)), 2.0, 2.0, "line", 3.0, 6.0)
    dd = W.unit(at(0.25, 1.0)); ss = np.cross(dd, NEAR)
    for k in range(3):                                                   # the dart
        f.plate(at(53.0, 22.0, 6.0) + dd * (6.4 * k), NEAR, dd, (3.4, 3.4, 6.0), "dart")
    for k in range(2):
        for g in (-1.0, 1.0):
            f.plate(at(53.0, 29.0, 6.0) + dd * (6.0 * k) + ss * (4.0 * g), NEAR, W.unit(ss * g - dd * 1.1), (2.4, 3.0, 7.0), "dart")
    F = at(52.0, 58.0); u = W.unit(at(1.0, 0.22)); o = np.cross(u, NEAR)  # the fish, tipped over the dart
    hs = (5.0, 12.0, 18.0, 23.0, 27.0, 29.0, 29.0, 27.0, 23.0, 17.0, 11.0)
    for i, w in enumerate(hs):                                           # strips; the dark ones are left out
        if i in (3, 6):
            f.plate(F + u * (6.2 * (i - 5)) + o * (0.36 * w), NEAR, u, (0.24 * w, 9.0, 6.4), "fish"); continue
        f.plate(F + u * (6.2 * (i - 5)), NEAR, u, (w, 11.0, 5.6), "fish")
    f.plate(F + u * 24.0 + o * 3.6 + NEAR * 6.6, NEAR, W.unit(u + o), (5.0, 3.0, 5.0), "eye")
    for g in (-1.0, 1.0):                                                # tail and fins
        for k in range(3):
            f.plate(F - u * (36.0 + 5.4 * k) + o * (g * (3.6 + 5.4 * k)), NEAR, W.unit(-u + o * g), (6.0, 4.0, 9.0), "fin")
    for i in range(6):
        f.plate(F + u * (-20.0 + 7.0 * i) + o * (20.0 - 0.35 * (i - 3) ** 2), NEAR, W.unit(o - u * 0.5), (4.4, 4.0, 11.0), "fin")
    for i in range(20):                                                  # sea floor
        f.plate(at(-90.0 + 9.4 * i, -84.0), UP, RIGHT, (40.0, 6.0, 8.8), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ClapsAndLeaves": (claps_and_leaves, "A scallop with a starfish after it, and the same scallop swimming off on two jets of water.", "It has two hundred eyes and saw it coming. Each element is its own plant."),
    "OneDartADay": (one_dart_a_day, "A cone snail with a small fish on the end of its harpoon.", "It is much slower than anything it eats. Each element is its own plant."),
    "DropsInWhenReady": (drops_in_when_ready, "Tree frog's eggs under a leaf over a pond, the tadpoles falling in one by one.", "The fish have been waiting for days. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
