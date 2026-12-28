#!/usr/bin/env python3
"""A bear at a seal's hole, a beetle's hot answer, and a fish having its teeth done."""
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


def waits_at_the_hole():
    """A polar bear waiting at a seal's breathing hole: a thick floor of sea ice cut open to show the water under it, a round hole through it, the bear standing over the hole with its nose down to it, and below, a seal coming up with its nose towards the light and a few bubbles ahead of it."""
    f = Figure()
    for s, x0, x1 in ((-1.0, -96.0, -28.0), (1.0, 4.0, 96.0)):            # the ice, with the gap for the hole
        n = int(round((x1 - x0) / 11.5))
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            for g in range(3):
                f.plate(at(x, 2.0 + 1.2 * math.sin(1.3 * i + g), 15.0 - 15.0 * g), UP, RIGHT, (14.4, 4.0, (x1 - x0) / n * 0.96), "ice")
            for j in range(2):
                f.plate(at(x, -6.0 - 9.6 * j, 20.0), NEAR, UP, ((x1 - x0) / n * 0.96, 4.0, 9.0), "ice")
            f.plate(at(x, -21.0 - 1.4 * math.sin(2.1 * i), 4.0), UP, RIGHT, (30.0, 3.4, (x1 - x0) / n * 0.96), "ice")
    bear = ((-44, 6), (-37, 3), (-28, 8), (-22, 15), (-13, 24), (0, 30), (14, 30), (28, 31), (40, 26), (46, 14), (47, 0), (48, -14), (46, -22), (34, -22), (34, -8), (26, 2), (12, 2), (4, 0), (5, -14), (4, -22), (-8, -22), (-8, -8), (-10, 0), (-16, -1), (-24, -6), (-34, -11), (-43, -8), (-48, -2))
    shape(f, bear, 36.0, 28.0, 1.0, "bear", 13.0, 4.8, (), 1.0)
    for g in (-1.0, 1.0):
        f.plate(at(1.0, 34.0, 6.0 * g), W.unit(at(-0.4, 1.0)), NEAR, (5.4, 3.4, 5.4), "ear")
        f.plate(at(-4.0, 27.0, 8.0 * g), NEAR * g, UP, (3.4, 3.0, 3.4), "eye")
        chain(f, ((44.0, 32.0, 12.0 * g), (45.0, 20.0, 13.0 * g), (43.0, 8.0, 13.0 * g)), 11.0, 10.0, "leg", 6.0, 6.0)
        chain(f, ((72.0, 32.0, 12.0 * g), (77.0, 20.0, 13.0 * g), (75.0, 8.0, 13.0 * g)), 12.0, 10.0, "leg", 6.0, 6.0)
    # the seal, coming up on a slant
    c, s = math.cos(-0.95), math.sin(-0.95)
    rot = lambda x, y: (-2.0 + c * x - s * y, -66.0 + s * x + c * y)
    seal = ((-35, 2), (-31, 7), (-24, 9), (-15, 9), (0, 14), (16, 12), (30, 6), (38, 3), (50, 9), (52, 4), (44, 0), (52, -5), (49, -9), (38, -4), (30, -6), (16, -11), (0, -13), (-14, -9), (-24, -7), (-32, -5))
    shape(f, [rot(x, y) for x, y in seal], 0.0, 0.0, 1.0, "seal", 14.0, 4.6, (), 1.0)
    for g in (-1.0, 1.0):
        a, b = rot(-6.0, -4.0), rot(6.0, -20.0)
        chain(f, ((a[0], a[1], 9.0 * g), (b[0], b[1], 16.0 * g)), 8.0, 6.0, "flipper", 3.0, 6.0)
        q = rot(-28.0, 3.0)
        f.plate(at(q[0], q[1], 7.6 * g), NEAR * g, UP, (4.6, 3.0, 4.6), "eye")
        for k in (-0.4, 0.0, 0.4):
            q = rot(-34.0, 0.0)
            u = W.unit(at(-0.6 + k, 0.3 - k, 1.1 * g))
            f.plate(at(q[0], q[1], 4.0 * g) + u * 6.0, NEAR, u, (1.6, 1.6, 7.0), "whisker")
    for x, y, r in ((-24.0, -26.0, 3.0), (-15.0, -17.0, 3.6), (-12.0, -6.0, 3.0)):
        orb(f, x, y, 0.0, r + 1.0, "bubble", 2.6)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def hot_answer():
    """A bombardier beetle answering a toad: the beetle side on at the right with its narrow neck, striped wing cases and the tip of its tail bent forward under it, a hot spray shot out of it in a widening cone into the face of a fat toad."""
    f = Figure()
    for i in range(24):
        for g in range(3):
            f.plate(at(-94.0 + 188.0 * (i + 0.5) / 24, -52.0 + 0.9 * math.sin(i + g), 14.0 - 14.0 * g), UP, RIGHT, (13.2, 3.6, 7.5), "ground")
    toad = ((-42, 2), (-43, 14), (-37, 28), (-26, 40), (-12, 49), (0, 55), (7, 62), (15, 62), (19, 55), (29, 49), (33, 42), (31, 36), (25, 28), (21, 14), (8, 10), (-4, 6), (-16, 2))
    shape(f, toad, -52.0, -48.0, 1.0, "toad", 18.0, 4.6, [(4 + 4.0 * i, 28 + 1.4 * i, 3.0) for i in range(8)], 1.0)
    for g in (-1.0, 1.0):
        orb(f, -41.0, 10.0, 10.0 * g, 5.4, "eye", 3.0)
        chain(f, ((-38.0, -26.0, 15.0 * g), (-30.0, -36.0, 20.0 * g), (-32.0, -46.0, 20.0 * g), (-22.0, -47.0, 22.0 * g)), 8.0, 7.0, "leg", 6.0, 5.6)
        chain(f, ((-84.0, -30.0, 16.0 * g), (-64.0, -30.0, 20.0 * g), (-82.0, -42.0, 21.0 * g), (-58.0, -46.0, 21.0 * g)), 9.0, 7.0, "leg", 6.0, 5.6)
        for x, y in ((-78.0, -10.0), (-66.0, 0.0), (-54.0, -4.0), (-70.0, -16.0), (-56.0, -18.0)):
            f.plate(at(x, y + 2.0, 13.0 * g), NEAR * g, UP, (4.4, 5.0, 4.4), "wart")
    case = ((-27, 0), (-29, 9), (-22, 18), (-8, 23), (8, 22), (19, 15), (23, 6), (21, -2), (4, -6), (-16, -6))
    shape(f, case, 52.0, -24.0, 1.0, "case", 18.0, 4.6, (), 1.0)
    for i in range(4):                                                   # ribs along the cases
        for g in (-1.0, 1.0):
            f.plate(at(36.0 + 10.0 * i, -12.0 + (0.0, 2.4, 2.0, -2.0)[i], 11.6 * g), NEAR * g, UP, (3.4, 3.0, 18.0 - 1.6 * i), "rib")
    chain(f, ((77.0, -20.0, 0.0), (84.0, -18.0, 0.0)), 11.0, 9.0, "neck", 9.0, 5.0)
    orb(f, 91.0, -18.0, 0.0, 6.4, "head", 3.0)
    for g in (-1.0, 1.0):
        chain(f, ((94.0, -13.0, 3.0 * g), (99.0, -2.0, 7.0 * g), (96.0, 10.0, 10.0 * g), (88.0, 19.0, 12.0 * g)), 2.8, 2.0, "feeler", 2.4, 5.4)
        for x, e in ((80.0, 93.0), (64.0, 70.0), (48.0, 36.0)):
            chain(f, ((x, -26.0, 8.0 * g), ((x + e) / 2 + 2.0, -22.0, 20.0 * g), (e, -48.0, 26.0 * g)), 3.8, 2.6, "leg", 3.2, 5.6)
    chain(f, ((32.0, -28.0, 0.0), (26.0, -34.0, 0.0), (19.0, -34.0, 0.0)), 8.0, 4.4, "tail", 7.0, 4.6)
    for i in range(6):                                                   # a cloud of hot drops, wider as it goes
        m = 1 + i
        for j in range(m):
            a = 2.72 + (0.0 if m == 1 else 0.62 * (j / (m - 1) - 0.5))
            r = 4.0 + 6.4 * i + 1.0 * ((j * 7 + i) % 3 - 1)
            u = at(math.cos(a), math.sin(a), 0.22 * ((j * 5 + i * 3) % 5 - 2))
            f.plate(at(15.0, -31.0) + u * r, NEAR, W.unit(at(math.cos(a), math.sin(a))), (3.4, 3.4, 4.4), "spray")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def teeth_brushed():
    """A cleaning station on the reef: a big grouper hanging side on with its mouth wide open and its gill cover lifted, a small slim striped fish swimming right into the mouth and a second one picking at its side, over a knob of coral."""
    f = Figure()
    fish = ((-58, 26), (-46, 34), (-28, 40), (-6, 42), (18, 38), (38, 28), (50, 17), (66, 30), (76, 32), (72, 14), (72, -6), (77, -24), (66, -22), (50, -8), (36, -20), (16, -30), (-8, -34), (-26, -32), (-42, -27), (-60, -24), (-52, -12), (-34, -1), (-32, 5), (-44, 14))
    gill = [(-22 + 13 * math.cos(a), 1 + 23 * math.sin(a), 3.3) for a in np.linspace(-1.2, 1.2, 12)] + [(-34, 23, 9.0)]
    shape(f, fish, 14.0, 26.0, 1.0, "grouper", 18.0, 5.0, gill, 1.0)
    for i in range(11):                                                  # back fin, spiny then soft
        x = -14.0 + 7.0 * i
        y = 26.0 + 41.0 - 0.0062 * (x - 8.0) ** 2 * (1.0 if x > 8.0 else 0.4)
        u = W.unit(at(0.45, 1.0))
        f.plate(at(x, y) + u * 6.0, NEAR, u, (5.4, 2.6, 10.0 if i < 6 else 13.0), "fin")
    for g in (-1.0, 1.0):
        q = at(-20.0, 49.0, 12.0 * g)
        f.plate(q, NEAR * g, UP, (6.4, 4.0, 6.4), "eye")
        for i in range(4):
            u = W.unit(at(0.7, -0.5 - 0.35 * i, 0.5 * g))
            f.plate(at(14.0, 18.0, 11.0 * g) + u * 9.0, W.unit(np.cross(u, UP)), u, (5.0, 2.4, 15.0), "fin")
    for i in range(4):
        u = W.unit(at(0.5, -1.0))
        f.plate(at(24.0 + 7.0 * i, -8.0 + 3.0 * i) + u * 7.0, NEAR, u, (6.0, 2.6, 11.0 - i), "fin")

    def wrasse(x, y, a):
        """A finger of a fish, filled in, head to the front."""
        c, s = math.cos(a), math.sin(a)
        side = ((21, 0), (15, 5), (4, 7), (-8, 5), (-15, 3), (-23, 9), (-21, 0), (-23, -9), (-15, -3), (-8, -5), (4, -7), (15, -5))
        shape(f, [(x + c * p - s * q, y + s * p + c * q) for p, q in side], 0.0, 0.0, 1.0, "wrasse", 3.0, 4.2, (), 1.0)
    wrasse(-54.0, 27.0, 0.05)
    wrasse(44.0, 72.0, -2.2)
    wrasse(74.0, -2.0, 2.45)
    for i, (x, y, r) in enumerate(((-34.0, -56.0, 15.0), (-8.0, -50.0, 19.0), (22.0, -55.0, 16.0))):    # coral heads
        orb(f, x, y, 0.0, r, "coral", 4.0)
    for x, y, l, a in ((52.0, -68.0, 44.0, 0.15), (60.0, -68.0, 34.0, 0.5), (46.0, -68.0, 34.0, -0.3), (-62.0, -68.0, 40.0, -0.2), (-70.0, -68.0, 28.0, -0.6), (-56.0, -68.0, 26.0, 0.25)):
        chain(f, ((x, y, 0.0), (x + l * 0.5 * math.sin(a), y + l * 0.5, 0.0), (x + l * math.sin(a), y + l, 0.0)), 6.0, 4.0, "staghorn", 5.4, 6.0)
    for i in range(18):
        for g in range(3):
            f.plate(at(-80.0 + 160.0 * (i + 0.5) / 18, -71.0 + 1.2 * math.sin(1.3 * i + g), 14.0 - 14.0 * g), UP, RIGHT, (13.2, 3.6, 8.6), "sand")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TeethBrushed": (teeth_brushed, "A cleaning station on the reef: a big grouper with its mouth wide open and a small striped fish swimming into it.", "Both of them trust it. Each element is its own plant."),
    "WaitsAtTheHole": (waits_at_the_hole, "A polar bear standing over a seal's breathing hole, the sea ice cut open and the seal coming up from below.", "The seal has eleven others. Each element is its own plant."),
    "HotAnswer": (hot_answer, "A bombardier beetle bending its tail and shooting a hot spray into the face of a toad.", "Boiling, and quite good aim. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
