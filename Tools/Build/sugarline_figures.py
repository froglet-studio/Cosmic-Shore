#!/usr/bin/env python3
"""An ant with its aphids, and a spider that fishes for moths."""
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


def paid_by_the_drop():
    """An ant keeping aphids as we keep cows: a leaning green stem with two leaves, a row of small pear-shaped aphids with their beaks in it, each with two short pipes on its back; and one large ant among them, stroking an aphid with its bent feelers while a round sweet drop stands at the aphid's tail."""
    f = Figure()
    p0, p1 = at(-94.0, -80.0), at(94.0, 8.0)
    D = W.unit(p1 - p0); S = np.cross(D, NEAR); L = float(np.linalg.norm(p1 - p0))
    n = 22
    for i in range(n):                                                   # the stem
        f.plate(p0 + D * (L * (i + 0.5) / n) - S * 0.0, NEAR, D, (12.0, 13.0, L / n - 0.5), "stem")
    def on(u, h, z=0.0):                                                 # along the stem and up from it
        return p0 + D * u + S * h + NEAR * z
    def leaf(u, a, q):
        d = W.unit(D * math.cos(a) + S * math.sin(a)); o = np.cross(d, NEAR); c = on(u, -6.0 if a < 0 else 6.0)
        for i in range(7):
            w = (6.0, 15.0, 21.0, 22.0, 18.0, 11.0, 4.0)[i]
            f.plate(c + d * (4.0 + q * i), NEAR, d, (w, 3.4, q - 0.7), "leaf")
    leaf(150.0, -1.25, 7.6); leaf(188.0, 1.75, 9.0)
    def aphid(u, k, drop):
        for x, w, h in ((-9.0, 9.0, 9.0), (-4.0, 15.0, 10.0), (1.6, 16.0, 10.0), (6.8, 11.0, 9.0), (11.0, 6.6, 8.0)):
            f.plate(on(u + x * k, 7.0 + h * k * 0.98), NEAR, S, (5.2 * k, 11.0 * k, w * k), "aphid")
        for g in (-1.0, 1.0):                                            # the two pipes, and feelers
            f.plate(on(u - 5.0 * k, 7.0 + 19.6 * k, 5.0 * g * k), NEAR, W.unit(S - D * 0.7), (2.4 * k, 2.4, 8.0 * k), "pipe")
            f.plate(on(u + 14.0 * k, 7.0 + 14.0 * k, 4.0 * g * k), NEAR, W.unit(D * 0.5 + S), (1.8 * k, 1.8, 11.0 * k), "feeler")
            f.plate(on(u + 6.0 * k, 9.6, 6.0 * g * k), NEAR, W.unit(S + D * (0.5 * g)), (2.0 * k, 2.0, 9.0 * k), "leg")
        if drop:
            c = on(u - 19.0 * k, 7.0 + 12.0 * k)
            orb(f, float(c[0]), float(c[1]), 0.0, 5.6 * k, "drop", 7.0)
    def ant(u, k, g):                                                    # g: which way it faces
        def q(x, h, z=0.0):
            return on(u + g * x * k, 6.0 + h * k, z)
        E = D * g
        for x, w, l in ((-27.0, 8.0, 4.0), (-22.6, 14.0, 4.6), (-17.6, 16.0, 4.6), (-12.8, 11.0, 4.4)):
            f.plate(q(x, 21.0), NEAR, S, (l * k, 12.0 * k, w * k), "gaster")
        f.plate(q(-8.0, 18.6), NEAR, S, (3.4 * k, 6.0, 6.6 * k), "waist")
        for x, w in ((-3.4, 7.6), (1.4, 9.6), (6.0, 9.0)):
            f.plate(q(x, 19.0 + 0.4 * x), NEAR, S, (4.3 * k, 8.0 * k, w * k), "chest")
        for x, w in ((12.0, 10.0), (16.6, 12.6), (21.0, 9.6)):
            f.plate(q(x, 24.0), NEAR, S, (4.3 * k, 11.0 * k, w * k), "head")
        f.plate(q(25.0, 20.0), NEAR, W.unit(E - S * 0.8), (3.0 * k, 5.0, 6.0 * k), "jaw")
        for z in (-1.0, 1.0):
            a, b, c = q(19.0, 29.0, 5.0 * z), q(27.0, 38.0, 7.0 * z), q(38.0, 27.0, 8.0 * z)      # bent feelers
            bar(f, a, b, 2.4 * k, 2.4, "feeler", 7.0); bar(f, b, c, 2.4 * k, 2.4, "feeler", 7.0)
            for x0, x1, x2 in ((-3.0, -13.0, -19.0), (1.4, 0.0, -4.0), (5.0, 13.0, 18.0)):
                a, b, c = q(x0, 15.0, 4.0 * z), q(x1, 21.0 if x1 else 17.0, 14.0 * z), q(x2, 0.6, 15.0 * z)
                bar(f, a, b, 2.8 * k, 2.8, "limb", 7.0); bar(f, b, c, 2.4 * k, 2.4, "limb", 7.0)
    aphid(18.0, 0.92, False)
    aphid(141.0, 1.3, True)
    ant(66.0, 1.25, 1.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_good_swing():
    """A bolas spider hunting: a twig across the top with a leaf, a round-bellied spider hanging under it by its hind legs, one long front leg held out with a thread, and at the thread's end a round sticky drop; at the right a fat moth with spread wings coming in to it."""
    f = Figure()
    chain(f, ((-94.0, 74.0, 0.0), (-56.0, 82.0, 0.0), (-10.0, 80.0, 0.0), (30.0, 88.0, 0.0)), 8.0, 4.0, "twig", 9.0, 8.0)
    for i in range(5):
        w = (6.0, 14.0, 17.0, 12.0, 5.0)[i]
        f.plate(at(33.0 + 6.4 * i, 90.0 + 2.4 * i), NEAR, W.unit(at(1.0, 0.35)), (w, 3.0, 6.6), "leaf")
    X, Y = -48.0, 38.0
    for y, w in ((-20.0, 14.0), (-13.4, 27.0), (-6.6, 35.0), (0.2, 38.0), (7.0, 35.0), (13.6, 26.0)):       # the belly
        f.plate(at(X, Y + y), NEAR, RIGHT, (6.2, 26.0 * w / 38.0 + 4.0, w), "belly")
    for g in (-1.0, 1.0):                                                # its two humps
        f.plate(at(X + 11.0 * g, Y + 19.6), NEAR, W.unit(at(0.4 * g, 1.0)), (8.0, 8.0, 7.0), "belly")
    for y, w in ((-26.6, 15.0), (-32.0, 17.0), (-37.2, 12.0)):           # the head end
        f.plate(at(X, Y + y), NEAR, RIGHT, (4.8, 12.0, w), "chest")
    for a, b, c in (((-8.0, -28.0), (-32.0, -6.0), (-30.0, 38.0)), ((8.0, -28.0), (28.0, 0.0), (22.0, 41.0)), ((-8.0, -31.0), (-40.0, -24.0), (-42.0, 34.0)),
                    ((-7.0, -35.0), (-26.0, -42.0), (-22.0, -60.0)), ((6.0, -36.0), (16.0, -48.0), (6.0, -62.0)), ((-3.0, -38.0), (-10.0, -52.0), (-4.0, -66.0))):
        pts = [at(X + x, Y + y, 4.0) for x, y in (a, b, c)]
        bar(f, pts[0], pts[1], 3.6, 4.0, "leg", 7.0); bar(f, pts[1], pts[2], 3.0, 3.4, "leg", 7.0)
    chain(f, ((X + 8.0, Y - 32.0, 4.0), (X + 34.0, Y - 20.0, 4.0), (X + 62.0, Y - 22.0, 4.0)), 4.0, 3.0, "leg", 4.0, 7.0)      # the one with the line
    chain(f, ((14.0, 15.0, 4.0), (19.0, -8.0, 4.0), (22.0, -32.0, 4.0)), 1.8, 1.8, "thread", 2.4, 6.0)
    orb(f, 23.0, -43.0, 4.0, 9.4, "drop", 7.0)
    # the moth, seen from above, coming in from the lower right
    M = at(66.0, -28.0); d = W.unit(at(-1.0, -0.10)); s = np.cross(d, NEAR)
    for u, w in ((12.0, 9.0), (6.4, 13.0), (0.4, 14.0), (-5.6, 12.0), (-11.4, 11.0), (-17.0, 9.0), (-22.4, 6.0)):
        f.plate(M + d * u, NEAR, d, (w, 11.0, 5.6), "moth")
    for g in (-1.0, 1.0):
        for i, (a, b) in enumerate(((-2, 12), (-6, 14), (-10, 16), (-13, 18), (-14, 20), (-12, 21), (-7, 21))):   # fore wing: strips across it
            c = M + s * (g * (8.0 + 6.2 * i)) + d * (0.5 * (a + b) + 0.6 * i)
            if i in (3, 4):                                              # a spot left dark
                f.plate(c + d * (0.34 * (b - a)), NEAR, d, (5.7, 3.2, 0.30 * (b - a)), "wing"); f.plate(c - d * (0.24 * (b - a)), NEAR, d, (5.7, 3.2, 0.50 * (b - a)), "wing"); continue
            f.plate(c, NEAR, d, (5.7, 3.2, b - a), "wing")
        for i, (a, b) in enumerate(((-24, -6), (-29, -10), (-32, -14), (-31, -16), (-26, -17))):      # hind wing
            f.plate(M + s * (g * (8.6 + 6.2 * i)) + d * (0.5 * (a + b)), NEAR, d, (5.7, 3.2, b - a), "wing")
        for i in range(6):                                               # feathered feelers
            f.plate(M + d * (16.0 + 3.4 * i) + s * (g * (4.0 + 2.6 * i)), NEAR, W.unit(s * g - d * 0.3), (2.0, 2.4, 8.0 - i), "feeler")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PaidByTheDrop": (paid_by_the_drop, "An ant minding aphids on a stem, asking for its drop of sugar.", "A herd, a herder, and milk. Each element is its own plant."),
    "OneGoodSwing": (one_good_swing, "A bolas spider with its sticky drop on a line, and the moth it smells like a friend to.", "The invitation is in handwriting he knows. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
