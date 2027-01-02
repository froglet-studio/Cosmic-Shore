#!/usr/bin/env python3
"""The last good day, the making of the moon, and a frog's tongue."""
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


def lands_on(f, x, y, r, only=None):
    """Proud patches on the near side of a world."""
    for a, b, w in ((0.35, 0.5, 6.4), (0.1, 0.3, 6.0), (-0.35, 0.35, 5.0), (0.3, -0.45, 6.0), (-0.1, -0.6, 5.0), (-0.45, -0.3, 4.4)):
        o = W.unit(at(math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a)))
        f.plate(at(x, y) + o * (r + 2.2), o, UP, (w * r / 17.0, 4.0, w * r / 17.0), "land")


def last_good_day():
    """A tyrannosaur looking up at a rock falling out of the sky: the great lizard on its two hind legs with its jaws open, tiny arms and a long tail held out behind, on a strip of ground with two ferns, and over it a burning rock with a tail of fire right across the sky."""
    f = Figure()
    B = -84.0
    K = 1.16
    X, Y = 13.0, -56.0
    top = ((-41, 47), (-43, 54), (-37, 60), (-25, 60), (-16, 54), (-9, 44), (2, 37), (14, 35), (30, 32), (50, 36), (68, 44), (54, 27), (36, 17), (26, 13), (27, 4), (30, -5), (24, -13), (27, -20), (13, -20), (15, -7), (12, 1), (4, 6), (-5, 10), (-11, 20), (-15, 30), (-21, 38), (-24, 45))
    shape(f, top, X, Y, K, "lizard", 17.0, 5.0, ((-30.0, 53.0, 3.4),), 1.0)
    shape(f, ((-24, 43), (-22, 36), (-16, 30), (-24, 30), (-38, 34), (-39, 38)), X, Y, K, "jaw", 13.0, 4.4, (), 1.0)
    for i in range(5):                                                   # teeth
        f.plate(at(X + (-39.0 + 3.9 * i) * K, Y + 43.4 * K), NEAR, UP, (2.4, 9.0, 5.0), "tooth")
    chain(f, ((X - 8.0 * K, Y + 16.0 * K, 9.0), (X - 16.0 * K, Y + 13.0 * K, 11.0), (X - 18.0 * K, Y + 19.0 * K, 11.0)), 4.0, 2.6, "arm", 3.8, 5.0)
    chain(f, ((X + 14.0, Y + 12.0, -12.0), (X + 6.0, Y - 2.0, -13.0), (X + 10.0, Y - 14.0, -13.0), (X + 2.0, B + 6.0, -13.0)), 12.0, 6.0, "leg", 9.0, 6.0)
    for x, z in ((X + 22.0, 4.0), (X + 2.0, -13.0)):
        for g in (-0.4, 0.0, 0.4):
            u = W.unit(at(-1.0, 0.0, g))
            f.plate(at(x, B + 4.0, z) + u * 9.0, UP, u, (3.6, 3.4, 13.0), "toe")
    for i in range(30):
        x = -94.0 + 188.0 * (i + 0.5) / 30
        for g in range(4):
            f.plate(at(x, B + 1.4 * math.sin(0.7 * i + g), 24.0 - 16.0 * g), UP, RIGHT, (14.6, 4.0, 6.0), "ground")
    for cx, k in ((-70.0, 1.0), (72.0, 0.8)):                           # ferns
        for i in range(7):
            a = (i - 3) * 0.36
            chain(f, tuple((cx + k * 30.0 * t * math.sin(a) * (0.6 + 0.6 * t), B + 3.0 + k * (34.0 * t - 15.0 * t * t * abs(a)), 5.0 * (-1) ** i * t) for t in (0.0, 0.33, 0.66, 1.0)), 5.6 * k + 1.0, 2.6, "fern", 2.8, 5.6)
    rock = (-64.0, 40.0)
    d = W.unit(at(0.90, 0.42))
    e = W.unit(np.cross(d, NEAR))
    orb(f, rock[0], rock[1], 0.0, 12.5, "rock", 4.0)
    for j, (k, L) in enumerate(((-9.0, 84.0), (-4.6, 128.0), (0.0, 150.0), (4.6, 122.0), (9.0, 78.0))):
        n = round(L / 9.0)
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(*rock) + d * (14.0 + L * q) + e * k * (1.0 - 0.35 * q), NEAR, d, (4.6 * (1.0 - 0.55 * q), 3.4, L / n * 0.92), "fire")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def out_of_a_crash():
    """How the moon was made, in three pictures from left to right: a small world running into the young Earth and pieces flying off, the Earth with a ring of broken rock round it, and the Earth with one round moon."""
    f = Figure()
    X = (-54.0, 0.0, 64.0)
    ys = (30.0, -46.0, 30.0)

    def world(cx, cy, r):
        ball(f, cx, cy, r, "world")
    x, y = X[0], ys[0]
    world(x, y, 21.0)
    ball(f, x - 21.0, y + 26.0, 9.6, "small")
    u = W.unit(at(-0.62, 0.78))
    e = W.unit(np.cross(u, NEAR))
    for k in (-6.0, 0.0, 6.0):                                           # it came in fast
        for i in range(3):
            f.plate(at(x - 21.0, y + 26.0) + u * (14.0 + 7.4 * i) + e * k, NEAR, u, (2.8, 2.8, 6.6), "streak")
    rng = np.random.default_rng(4)
    for i in range(24):                                                  # pieces thrown out both ways from where they touch
        s = 1.0 if i % 2 else -1.0
        q = (i // 2) / 12.0
        o = W.unit(e * s + u * (0.1 + 1.1 * q))
        p = at(x - 13.5, y + 17.0) + o * (24.0 + 20.0 * q + 5.0 * (i % 3)) + NEAR * rng.uniform(2, 16)
        a = rng.uniform(0, TAU)
        f.plate(p, W.unit(NEAR + at(0.5 * math.cos(a), 0.5 * math.sin(a))), at(math.cos(a), math.sin(a)), (6.0 - 2.4 * q, 4.4, 7.0 - 2.4 * q), "piece")
    x, y = X[1], ys[1]
    world(x, y, 18.0)
    tilt = 0.26
    R, U2 = at(math.cos(tilt), math.sin(tilt)), at(-math.sin(tilt), math.cos(tilt))
    for r0, n in ((28.0, 19), (34.0, 22), (40.0, 25)):
        for i in range(n):
            a = TAU * (i + 0.3 * math.sin(5 * i + r0)) / n
            o = R * math.cos(a) + NEAR * math.sin(a)
            b = 1.7 * i + r0
            f.plate(at(x, y) + o * (r0 + 1.6 * math.sin(3 * b)) + U2 * 1.4 * math.sin(2 * b), W.unit(U2 + o * 0.6 * math.sin(b)), W.unit(np.cross(U2, o) + U2 * 0.5 * math.cos(b)), (3.4 + 1.2 * math.sin(b), 3.0, 4.6 + 1.4 * math.cos(b)), "rubble")
    x, y = X[2], ys[2]
    world(x - 4.0, y - 6.0, 21.0)
    lands_on(f, x - 4.0, y - 6.0, 21.0)
    ball(f, x + 16.0, y + 38.0, 7.6, "moon")
    for i in range(20):                                                  # its road
        a = TAU * i / 20
        p = np.array([x - 4.0 + 37.0 * math.cos(a), y - 6.0 + 49.0 * math.sin(a)])
        if p[0] > 95.0 or np.linalg.norm(p - np.array([x + 16.0, y + 38.0])) < 12.0 or np.linalg.norm(p) < 13.0 or p[1] < y - 6.0 - 40.0:
            continue
        f.plate(at(*p), NEAR, W.unit(at(-37.0 * math.sin(a), 49.0 * math.cos(a))), (2.0, 2.2, 6.0), "road")
    arrow(f, (-52.0, -14.0, 0.0), (-40.0, -28.0, 0.0), 4.0)
    arrow(f, (44.0, -34.0, 0.0), (54.0, -18.0, 0.0), 4.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def gone_in_a_blink():
    """How a frog catches a fly, in three pictures from the top down: a frog sitting with a fly in front of it, its long tongue shot out with the fly stuck on the end, and the frog with its mouth shut and its eyes squeezed down, and no fly."""
    f = Figure()

    def frog(cx, y, shut):
        K = 1.22
        body = [(31, 25), (29, 30), (20, 33), (9, 34), (-3, 29), (-14, 20), (-22, 10), (-27, 2), (-22, 0), (-9, 1), (0, 8), (9, 13), (16, 18), (25, 21)]
        shape(f, tuple(body), cx, y, K, "frog", 15.0, 4.8, (), 1.0)
        for g in (-1.0, 1.0):
            if shut:
                f.plate(at(cx + 16.0 * K, y + 34.6 * K, 6.6 * g), UP, RIGHT, (6.4, 3.0, 9.0), "eye")
            else:
                orb(f, cx + 15.0 * K, y + 38.0 * K, 7.0 * g, 6.0, "eye", 2.8)
            z = 11.5 * g
            chain(f, ((cx - 20.0 * K, y + 6.0, z), (cx - 1.0 * K, y + 14.0 * K, z + 2.0 * g), (cx - 15.0 * K, y + 2.4, z + 3.0 * g), (cx + 5.0 * K, y + 2.0, z + 5.0 * g)), 9.0, 3.6, "leg", 5.4, 5.4)
            chain(f, ((cx + 11.0 * K, y + 16.0 * K, z), (cx + 17.0 * K, y + 9.0 * K, z + 1.0 * g), (cx + 14.0 * K, y + 2.0, z + 1.0 * g), (cx + 22.0 * K, y + 2.0, z + 3.0 * g)), 5.0, 3.2, "leg", 4.4, 5.0)
        for i in range(22):                                              # a flat stone to sit on
            for q in range(3):
                f.plate(at(cx - 38.0 + 76.0 * (i % 11 + 0.5) / 11, y - 2.6 - 4.0 * (i // 11), 14.0 - 14.0 * q), UP, RIGHT, (12.8, 3.4, 6.6), "stone")

    def fly(x, y):
        orb(f, x, y, 0.0, 4.4, "fly", 2.6)
        orb(f, x - 6.6, y + 0.6, 0.0, 3.2, "fly", 2.2)
        for s in (-1.0, 1.0):
            u = W.unit(at(0.7, 0.7, 0.6 * s))
            for i in range(2):
                f.plate(at(x, y + 3.6, 1.8 * s) + u * (4.0 + 6.4 * i), W.unit(np.cross(u, RIGHT) + NEAR * 0.4), u, (5.6, 2.0, 6.0), "wing")
            chain(f, ((x - 1.0, y - 4.0, 2.0 * s), (x - 3.0, y - 9.0, 4.0 * s)), 1.8, 1.7, "fly", 1.8, 4.4)
            chain(f, ((x + 3.0, y - 3.6, 2.0 * s), (x + 6.0, y - 8.6, 4.0 * s)), 1.8, 1.7, "fly", 1.8, 4.4)
    X = -48.0
    Y = (34.0, -46.0, -112.0)
    frog(X, Y[0], False)
    fly(22.0, Y[0] + 40.0)
    for i in range(7):                                                   # it was buzzing about
        a = 0.9 * i
        f.plate(at(33.0 + 4.6 * i, Y[0] + 36.0 - 7.0 * math.sin(a)), NEAR, W.unit(at(1.0, -1.2 * math.cos(a))), (1.9, 2.0, 4.4), "buzz")
    frog(X, Y[1], False)
    m = X + 31.0 * 1.22
    chain(f, ((m, Y[1] + 31.0, 0.0), (m + 20.0, Y[1] + 33.0, 0.0), (m + 40.0, Y[1] + 38.0, 0.0), (m + 58.0, Y[1] + 45.0, 0.0)), 4.6, 5.4, "tongue", 6.0, 5.4)
    orb(f, m + 62.0, Y[1] + 47.0, 0.0, 5.4, "tongue", 3.0)
    fly(m + 71.0, Y[1] + 53.0)
    frog(X, Y[2], True)
    f.plate(at(m - 6.0, Y[2] + 28.4, 0.0), NEAR, RIGHT, (1.8, 22.0, 9.0), "smile")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LastGoodDay": (last_good_day, "A tyrannosaur looking up at a burning rock falling out of the sky: jaws open, tiny arms, a long tail out behind, two ferns, and fire right across the sky.", "A fine evening. What is that? Each element is its own plant."),
    "OutOfACrash": (out_of_a_crash, "How the moon was made in three pictures: a small world running into the young Earth, a ring of broken rock, and one round moon.", "The best thing that ever came of an accident. Each element is its own plant."),
    "GoneInABlink": (gone_in_a_blink, "How a frog catches a fly in three pictures: sitting, its long tongue out with the fly on the end, and its mouth shut and its eyes squeezed down.", "It swallows with its eyes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
