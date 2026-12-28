#!/usr/bin/env python3
"""Mothers on the move: an elephant with her calf, a cat with her kitten."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def ground(f, y, x0, x1, rows=3, part="ground"):
    n = int((x1 - x0) / 8.4)
    for i in range(n):
        for g in range(rows):
            f.plate(at(x0 + (x1 - x0) * (i + 0.5) / n, y + 0.9 * math.sin(1.1 * i + g), 14.0 - 14.0 * g), UP, RIGHT, (13.2, 3.4, (x1 - x0) / n * 0.95), part)


def holds_on_behind():
    """An elephant and her calf walking one behind the other: the mother in front at the left, domed head, a great ear, short tusks and the trunk hanging in a curl, and the calf behind her at the right, holding the end of her tail in its own small trunk."""
    f = Figure()
    G = -84.0
    ground(f, G, -96.0, 104.0)
    big = ((-52, 58), (-54, 70), (-50, 82), (-42, 91), (-30, 94), (-20, 89), (-8, 92), (10, 95), (28, 91), (40, 82), (46, 68), (46, 50), (40, 38), (22, 36), (0, 34), (-16, 36), (-24, 46), (-34, 52), (-42, 52))
    X = -28.0
    shape(f, big, X, G + 4.0, 1.0, "mother", 19.0, 6.0, ((-43.0, 74.0, 2.8),), 1.0)
    for g in (-1.0, 1.0):                                                # the ear: a great flap of its own
        for i in range(4):
            for j in range(5):
                w = (0.6, 1.0, 1.0, 0.8, 0.45)[j]
                if abs(i - 1.5) > 2.0 * w:
                    continue
                f.plate(at(X - 28.0 + 6.2 * i, G + 88.0 - 7.6 * j, (23.0 + 4.6 * i) * g), W.unit(NEAR * g + at(-0.72, 0.0)), UP, (6.4, 2.8, 7.0), "ear")
        bar(f, at(X - 50.0, G + 59.0, 7.0 * g), at(X - 67.0, G + 56.0, 9.0 * g), 4.0, 4.0, "tusk", 6.0)
    chain(f, ((X - 52.0, G + 66.0, 0.0), (X - 57.0, G + 48.0, 0.0), (X - 58.0, G + 30.0, 0.0), (X - 53.0, G + 16.0, 0.0), (X - 60.0, G + 9.0, 0.0), (X - 66.0, G + 14.0, 0.0)), 11.0, 4.6, "trunk", 9.0, 5.6)
    for x, z, d in ((-14.0, 11.0, -6.0), (-6.0, -11.0, 5.0), (30.0, 11.0, -5.0), (37.0, -11.0, 6.0)):
        chain(f, ((X + x, G + 44.0, z), (X + x + 0.4 * d, G + 22.0, z), (X + x + d, G + 3.0, z)), 13.0, 11.0, "leg", 11.0, 6.4)
    chain(f, ((X + 47.0, G + 78.0, 0.0), (X + 54.0, G + 64.0, 0.0), (X + 58.0, G + 47.0, 0.0)), 3.6, 3.6, "tail", 3.6, 6.0)
    k, C = 0.58, 70.0
    shape(f, tuple((a, b) for a, b in big), C, G + 4.0, k, "calf", 11.0, 5.0, ((-43.0, 74.0, 3.2),), 1.0)
    for g in (-1.0, 1.0):
        for a, b in ((-15.0, 48.0), (-9.0, 47.0), (-14.0, 41.5), (-8.0, 40.5), (-11.0, 35.0)):
            f.plate(at(C + a, G + b, (22.0 + 0.6 * a) * g), W.unit(NEAR * g + at(-0.6, 0.0)), UP, (5.6, 2.6, 6.0), "ear")
    chain(f, ((C - 30.0, G + 42.0, 0.0), (C - 37.0, G + 37.0, 0.0), (C - 41.0, G + 43.0, 0.0), (C - 38.0, G + 49.0, 0.0)), 6.0, 3.8, "trunk", 5.0, 4.6)
    for x, z, d in ((-8.0, 6.4, -4.0), (-3.0, -6.4, 4.0), (17.0, 6.4, -4.0), (21.0, -6.4, 4.0)):
        chain(f, ((C + x, G + 26.0, z), (C + x + 0.4 * d, G + 14.0, z), (C + x + d, G + 3.0, z)), 8.0, 7.0, "leg", 7.0, 5.6)
    chain(f, ((C + 27.0, G + 44.0, 0.0), (C + 32.0, G + 34.0, 0.0), (C + 32.0, G + 24.0, 0.0)), 2.8, 3.4, "tail", 2.8, 5.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def by_the_scruff():
    """A cat carrying her kitten by the scruff of its neck: the cat walking to the left side on, two pointed ears, whiskers, a long tail up behind her with a bend at its end, and from her mouth a kitten hanging limp, its paws drawn up and its little tail tucked."""
    f = Figure()
    G = -80.0
    ground(f, G, -92.0, 92.0)
    cat = ((-58, 74), (-55, 83), (-53, 97), (-46, 90), (-38, 91), (-32, 98), (-29, 86), (-26, 76), (-16, 70), (4, 68), (26, 70), (40, 67), (48, 58), (48, 44), (38, 38), (16, 40), (-6, 38), (-20, 40), (-28, 50), (-36, 61), (-46, 64), (-55, 67))
    X = 18.0
    shape(f, cat, X, G + 4.0, 1.0, "cat", 12.0, 4.8, ((-48.0, 80.0, 2.8),), 1.0)
    for g in (-1.0, 1.0):
        for a in (-0.25, 0.25):
            bar(f, at(X - 51.0, G + 75.0, 13.0 * g), at(X - 66.0, G + 75.0 + 15.0 * a, 22.0 * g), 1.8, 1.8, "whisker", 8.0)
    for x, z, a, b in ((-20.0, 8.0, -12.0, -20.0), (-14.0, -8.0, 4.0, 8.0), (38.0, 8.0, 8.0, 0.0), (42.0, -8.0, 14.0, 20.0)):
        chain(f, ((X + x, G + 46.0, z), (X + x + 0.6 * a, G + 25.0, z), (X + x + b, G + 6.0, z)), 8.4, 4.8, "leg", 7.0, 6.0)
        f.plate(at(X + x + b - 3.0, G + 5.0, z), UP, RIGHT, (6.4, 4.2, 9.0), "paw")
    chain(f, ((X + 47.0, G + 66.0, 0.0), (X + 60.0, G + 74.0, 0.0), (X + 66.0, G + 92.0, 0.0), (X + 62.0, G + 110.0, 0.0), (X + 68.0, G + 120.0, 0.0)), 5.4, 5.0, "tail", 5.0, 6.4)
    # the kitten: hung by the neck, belly to the front, all curled
    K = X - 62.0
    kit = ((0, 66), (-6, 72), (-9, 79), (-14, 72), (-20, 76), (-22, 66), (-25, 58), (-20, 51), (-14, 48), (-17, 40), (-18, 28), (-12, 19), (-2, 17), (7, 22), (11, 34), (10, 48), (6, 58))
    k = 0.84
    H = G + 4.0 + 12.0
    shape(f, kit, K, H, k, "kitten", 8.0, 4.2, ((-16.0, 61.0, 2.2),), 1.0)
    for x, y, u, v in ((-15.0, 42.0, -27.0, 37.0), (-15.0, 27.0, -28.0, 29.0)):
        for z in (-5.0, 5.0):
            bar(f, at(K + k * x, H + k * y, z), at(K + k * u, H + k * v, z), 5.0, 5.0, "paw", 5.0)
    chain(f, ((K, H + 13.0, 0.0), (K - 7.0, H + 7.0, 0.0), (K - 17.0, H + 9.0, 0.0), (K - 22.0, H + 15.0, 0.0)), 4.0, 3.4, "tail", 4.0, 4.6)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HoldsOnBehind": (holds_on_behind, "An elephant and her calf on the walk, the calf holding her tail in its trunk.", "It is a long way, but nobody has to know the way. Each element is its own plant."),
    "ByTheScruff": (by_the_scruff, "A cat carrying her kitten by the scruff of its neck.", "Moving house, one at a time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
