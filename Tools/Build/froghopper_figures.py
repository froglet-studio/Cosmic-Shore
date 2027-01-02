#!/usr/bin/env python3
"""Cuckoo spit on a stem, the young froghopper inside it, and a grown one leaping."""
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


def lives_in_its_own_froth(seed=0):
    """Cuckoo spit: a grass stem with a big blob of bubbles where a leaf leaves it, the front of the blob open to show the
    small round-eyed froghopper bug inside, head down with its beak in the stem; higher up, the grown one leaping off."""
    f = Figure()
    chain(f, ((-10, -112), (-7, -60), (-4, -16)), 9.0, 8.0, "stem", 8.0, step=6.4)
    chain(f, ((3, 18), (5, 56), (10, 98)), 7.0, 5.0, "stem", 7.0, step=6.4)
    chain(f, ((-15, -16, 0), (-14, 0, 0), (-10, 16, 0), (2, 24, 0)), 7.0, 7.0, "stem", 7.0, step=5.6)
    def blade(P, w):                                                      # one flat blade, a channel down its middle, tapering
        n = 15
        L = [math.dist(a, b) for a, b in zip(P, P[1:])]
        for m in range(n):
            q = (m + 0.5) / n
            d, k = q * sum(L), 0
            while k < len(L) - 1 and d > L[k]:
                d -= L[k]
                k += 1
            u = W.unit(at(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]))
            s = W.unit(np.cross(u, NEAR))
            c = at(P[k][0], P[k][1]) + u * d
            b = w * (0.45 + 0.55 * math.sin(math.pi * min(1.0, 0.2 + 0.8 * q))) * (1.0 - 0.75 * max(0.0, q - 0.6) / 0.4)
            for g in (-1.0, 1.0):
                f.plate(c + s * (0.25 * b * g), W.unit(NEAR + s * (0.35 * g)), u, (0.5 * b - 0.2, 2.4, sum(L) / n * 0.94), "leaf")
    blade(((-6, -84), (-16, -66), (-30, -54), (-46, -50), (-64, -54), (-80, -66), (-92, -82)), 13.0)
    blade(((8, 58), (18, 76), (32, 87), (48, 90), (64, 85), (78, 74), (90, 58)), 12.0)
    # the froth: bubbles, each a small ring turned to you with a bright spot, thick at the edges and gone in the middle
    rng = np.random.default_rng(7)
    done = []
    for r0, tries in ((9.0, 260), (6.6, 520), (4.6, 1100)):
        for _ in range(tries):
            a, q = rng.uniform(0, TAU), math.sqrt(rng.uniform(0.0, 1.0))
            x, y = 14.0 + 58.0 * q * math.cos(a), 0.0 + 50.0 * q * math.sin(a)
            if math.hypot((x - 32.0) / 26.0, (y - 0.0) / 28.0) < 1.0:
                continue
            if any(math.hypot(x - u, y - v) < (r0 + w) * 0.98 for u, v, w in done):
                continue
            done.append((x, y, r0))
    for x, y, r in done:
        n = 9 if r > 8 else 7 if r > 6 else 6
        z = 13.0 * math.sqrt(max(0.0, 1.0 - ((x - 14) / 64.0) ** 2 - (y / 56.0) ** 2))
        for g in (1.0, -1.0):
            for k in range(n):
                a = TAU * (k + 0.5) / n
                o = at(math.cos(a), math.sin(a), 0.35 * g)
                f.plate(at(x, y, g * z) + o * (0.86 * r), W.unit(o + NEAR * (0.8 * g)), W.unit(at(-math.sin(a), math.cos(a))), (2.6, 2.2, TAU * 0.86 * r / n * 0.86), "bubble")
            if r > 6:
                f.plate(at(x - 0.3 * r, y + 0.34 * r, g * (z + 2.0)), NEAR * g, W.unit(at(1, 1)), (2.0, 1.6, 3.4), "shine")
    # the bug in its room, head down: a wide head with red round eyes, a ringed tail up
    c = at(33.0, 2.0, 2.0)
    for l, w in ((21.0, 4.0), (17.4, 8.0), (13.8, 11.6), (10.2, 14.4), (6.6, 16.0), (3.0, 16.4), (-0.6, 16.0), (-4.2, 15.0), (-7.8, 14.0), (-11.4, 13.4)):
        f.plate(c + UP * l, NEAR, RIGHT, (3.0, 9.0, w), "nymph")
    for g in (-1.0, 1.0):
        chain(f, ((33 + g * 8, 12, 8), (33 + g * 17, 6, 10), (33 + g * 13, -3, 12)), 2.4, 1.8, "nymph leg", 2.4, step=3.8)
        chain(f, ((33 + g * 7, -8, 8), (33 + g * 17, -8, 10), (33 + g * 15, -18, 12)), 2.4, 1.8, "nymph leg", 2.4, step=3.8)
    f.plate(at(33.0, -15.0, 6.0), NEAR, RIGHT, (6.6, 9.0, 15.0), "nymph head")
    for g in (-1.0, 1.0):
        f.plate(at(33.0 + 9.4 * g, -15.4, 7.0), NEAR, UP, (4.0, 6.0, 5.0), "nymph eye")
    # the grown one, jumping: a wedge with its roof of wings, back legs flung straight, a dotted path behind it
    bug = ((-27, 0), (-24, 7), (-16, 11), (-4, 14), (12, 12), (28, 4), (34, -3), (20, -6), (0, -8), (-16, -8), (-24, -6))
    c, s = math.cos(-0.62), math.sin(-0.62)
    shape(f, [(c * x - s * y, s * x + c * y) for x, y in bug], -60.0, 82.0, 1.2, "froghopper", 7.0, 3.8, holes=((c * -18 - s * 3, s * -18 + c * 3, 4.6),))
    for z in (5.0, -5.0):
        chain(f, ((-48, 68, z), (-32, 64, z), (-22, 48 if z > 0 else 52, z)), 4.4, 2.6, "jumping leg", 3.0, step=5.0)
        chain(f, ((-72, 78, z), (-82, 70, z), (-78, 58, z)), 2.6, 1.8, "leg", 2.4, step=4.0)
        chain(f, ((-62, 70, z), (-70, 58, z), (-62, 48, z)), 2.6, 1.8, "leg", 2.4, step=4.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LivesInItsOwnFroth": (lives_in_its_own_froth, "Cuckoo spit on a stem, the young froghopper inside it, and a grown one leaping.", "No cuckoo has been here. It drinks the stem upside down, blows bubbles out of what is left, and sits in them. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
