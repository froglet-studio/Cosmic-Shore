#!/usr/bin/env python3
"""Two rams meeting, and where a woodpecker keeps its tongue."""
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


def heard_across_the_valley():
    """Two bighorn rams at the moment they meet, side on, each reared off its fore feet and thrown forward: thick bodies, bent hind legs driving, fore legs folded, heads down, and the great curled horns struck together in the middle with a burst of short lines round the blow; rock under them both."""
    f = Figure()
    for g in (-1.0, 1.0):                                                # the same ram twice, mirrored
        def q(x, y, z=0.0):
            return at(g * x, y, z)
        # its trunk in strips, rump far out and low, shoulders in and high
        for x, y, w in ((-84.0, -17.0, 22.0), (-78.0, -13.0, 33.0), (-72.0, -10.0, 38.0), (-66.0, -7.0, 39.0), (-60.0, -4.0, 38.0), (-54.0, -1.0, 38.0), (-48.0, 2.0, 40.0), (-42.0, 5.0, 40.0), (-36.0, 9.0, 34.0), (-30.0, 13.0, 27.0)):
            f.plate(q(x, y), NEAR, W.unit(at(g * -0.36, 1.0)), (5.4, 0.62 * w, w), "body")
        f.plate(q(-90.0, -10.0), NEAR, W.unit(at(g * -1.0, 0.2)), (5.0, 5.0, 9.0), "tail")
        for z in (-1.0, 1.0):                                            # hind legs, driving; fore legs, tucked
            o = 6.0 * z
            bar(f, q(-76.0, -26.0, o), q(-66.0 + 4.0 * z, -44.0, o), 13.0, 8.0, "leg", 7.0)
            bar(f, q(-66.0 + 4.0 * z, -44.0, o), q(-80.0 + 4.0 * z, -60.0, o), 7.4, 6.0, "leg", 7.0)
            bar(f, q(-80.0 + 4.0 * z, -60.0, o), q(-76.0 + 4.0 * z, -80.0, o), 5.4, 5.4, "leg", 7.0)
            f.plate(q(-74.0 + 4.0 * z, -83.6, o), NEAR, RIGHT, (4.0, 7.0, 9.0), "hoof")
            bar(f, q(-40.0, -10.0, o), q(-26.0 + 3.0 * z, -23.0, o), 8.0, 6.0, "leg", 7.0)
            bar(f, q(-26.0 + 3.0 * z, -23.0, o), q(-40.0 + 3.0 * z, -36.0, o), 5.4, 5.0, "leg", 7.0)
            f.plate(q(-43.0 + 3.0 * z, -39.0, o), NEAR, W.unit(at(g * -1.0, -0.8)), (4.0, 6.0, 7.0), "hoof")
        # the head: a wedge, brow forward and muzzle tucked back
        ax = W.unit(at(g * -3.0, -44.0))
        for i, w in enumerate((21.0, 24.0, 25.0, 23.0, 20.0, 16.5, 14.0, 13.0, 11.0)):
            c = q(-15.0, 46.0) + ax * (5.6 * i)
            if i == 3:                                                   # the eye, cut through
                f.plate(c - q(1.0, 0.0) * 7.4, NEAR, ax, (8.0, 15.0, 5.2), "head"); f.plate(c + q(1.0, 0.0) * 8.0, NEAR, ax, (6.4, 15.0, 5.2), "head"); continue
            f.plate(c, NEAR, ax, (w, 16.0, 5.2), "head")
        # the horn: one great curl, thick at the brow, thin at the tip, standing out to the side
        cx, cy = -39.0, 42.0
        for i in range(16):
            a = 0.75 + 0.36 * i; R = 24.0 - 0.55 * i; w = 17.0 - 0.8 * i
            f.plate(q(cx + R * math.cos(a), cy + R * math.sin(a), 13.0 + 0.5 * i), NEAR, at(g * -math.sin(a), math.cos(a)), (w, 12.0 - 0.4 * i, 0.36 * R - 0.3), "horn")
    for i, a in enumerate((0.95, 1.25, 1.57, 1.89, 2.19)):               # the crack of it
        d = at(math.cos(a), math.sin(a))
        f.plate(at(0.0, 52.0) + d * (18.0 + 4.0 * (i % 2)), NEAR, d, (3.0, 4.0, 17.0), "blow"); f.plate(at(0.0, 52.0) + d * (35.0 + 4.0 * (i % 2)), NEAR, d, (2.6, 4.0, 9.0), "blow")
    for i in range(20):
        f.plate(at(-90.0 + 9.4 * i, -90.0 + 1.6 * ((i * 7) % 3)), UP, RIGHT, (46.0, 8.0, 8.8), "rock")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def packed_for_a_headache():
    """Why a woodpecker's tongue is so long: a woodpecker's head side on against a trunk, in outline, with a straight strong bill in a hole, and inside the outline only its skull with a great eye socket and its tongue, a cord that runs from the bill, under the jaw, round behind the skull and over the top to the root of the bill; the tongue's barbed tip sticks out into the wood where a grub lies in a tunnel."""
    f = Figure()
    skin = ((22, 24), (8, 44), (-18, 56), (-44, 54), (-72, 62), (-66, 42), (-76, 22), (-74, -6), (-82, -40), (-90, -84))
    front = ((22, 4), (8, -10), (-8, -24), (-14, -50), (-10, -84))
    for line in (skin, front):
        p = [at(x, y) for x, y in line]
        for a, b in zip(p, p[1:]):
            bar(f, a, b, 5.0, 9.0, "skin", 7.4)
    for i in range(5):                                                   # its crest
        f.plate(at(-30.0 - 9.0 * i, 63.0 + 1.4 * i), NEAR, W.unit(at(-1.0, 0.55)), (5.4, 7.0, 17.0), "crest")
    for g in (-1.0, 1.0):                                                # the bill, two long wedges
        for i in range(7):
            f.plate(at(25.0 + 6.6 * i, 14.0 + g * (7.4 - 0.78 * i)), NEAR, W.unit(at(1.0, -0.11 * g)), (6.6 - 0.5 * i, 9.0 - 0.7 * i, 6.2), "bill")
    cx, cy = -28.0, 17.0                                                 # the skull: a ring, and the socket in it
    for i in range(22):
        a = 2 * math.pi * i / 22
        f.plate(at(cx + 27.0 * math.cos(a), cy + 22.0 * math.sin(a), -1.0), NEAR, W.unit(at(-27.0 * math.sin(a), 22.0 * math.cos(a))), (5.4, 9.0, 6.6), "skull")
    for i in range(12):
        a = 2 * math.pi * i / 12
        f.plate(at(cx + 6.0 + 10.4 * math.cos(a), cy + 2.0 + 10.4 * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (3.0, 7.0, 5.0), "socket")
    f.plate(at(cx + 6.0, cy + 2.0), NEAR, W.unit(at(1.0, 1.0)), (6.4, 6.0, 6.4), "eye")
    pts = [(84.0, 14.0), (60.0, 14.0), (36.0, 14.0), (20.0, 13.0), (6.0, 2.0), (-8.0, -9.0)]
    for i in range(12):                                                  # round the back and over the top
        a = -1.25 - 0.335 * i
        pts.append((cx + 34.0 * math.cos(a), cy + 29.0 * math.sin(a)))
    pts.append((14.0, 27.0))
    chain(f, tuple((x, y, 6.0) for x, y in pts), 3.4, 3.4, "tongue", 5.0, 6.0)
    for g in (-1.0, 1.0):                                                # barbs
        for i in range(2):
            f.plate(at(82.0 - 6.0 * i, 14.0 + 3.6 * g, 6.0), NEAR, W.unit(at(-1.0, 0.8 * g)), (2.0, 3.0, 6.0), "tongue")
    for y in range(-96, 100, 9):                                         # the trunk, cut to show the hole
        for x in ((72.0, 81.0, 90.0) if not -2 < y < 30 else ()):
            f.plate(at(x, float(y), -2.0), NEAR, UP, (8.2, 12.0, 8.3), "wood")
    for i in range(4):                                                   # the grub, curled at the end
        a = -0.9 + 0.6 * i
        f.plate(at(86.0 + 6.0 * math.cos(a), 14.0 + 8.0 * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (7.0, 9.0, 4.6), "grub")
    lit(f, clear=17.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HeardAcrossTheValley": (heard_across_the_valley, "Two bighorn rams at the moment their horns meet.", "They will do it again in a minute. Each element is its own plant."),
    "PackedForAHeadache": (packed_for_a_headache, "A woodpecker's head with its skull and its tongue drawn in, round the back and over the top.", "It has nowhere else to keep it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
