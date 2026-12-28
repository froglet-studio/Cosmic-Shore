#!/usr/bin/env python3
"""Lessons on a wall: wolf or fox, lizard or newt, swan or goose."""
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
    return RIGHT * x + UP * y + NEAR * z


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
        return s and near > 4.4, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (4.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for j in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


WOLF = [(-52, 20), (-58, 8), (-60, -8), (-54, -18), (-56, -30), (-52, -50), (-54, -56), (-43, -56), (-44, -50), (-44, -34), (-38, -20), (-30, -8), (-6, -4), (12, -8), (20, -16), (22, -32), (22, -50), (20, -56), (32, -56), (32, -48), (33, -30), (34, -12), (40, 2), (48, 12), (60, 10), (78, 5), (82, 11), (78, 18), (64, 24), (58, 32), (50, 34), (40, 32), (26, 25), (0, 22), (-30, 24)]
FOX = [(-44, 12), (-49, 2), (-48, -10), (-46, -22), (-44, -38), (-46, -44), (-37, -44), (-37, -36), (-36, -22), (-30, -10), (-22, -3), (-4, -1), (12, -5), (18, -14), (19, -28), (19, -38), (17, -44), (27, -44), (27, -36), (28, -22), (30, -6), (36, 6), (44, 8), (58, 1), (72, -3), (74, 1), (62, 13), (54, 23), (44, 26), (34, 24), (22, 18), (0, 15), (-26, 16)]


def howl_or_bark():
    """A wolf and a fox, one over the other, side on: the wolf tall on long legs with a deep chest, a blunt muzzle and its tail hanging straight, the fox half its size and low, with ears too big for it, a needle of a nose and a brush as thick as its own body."""
    f = Figure()
    for side, ox, oy, k, s, wolf in ((WOLF, -4.0, 52.0, 1.0, 1.0, True), (FOX, 8.0, -58.0, 0.86, -1.0, False)):
        shape(f, side, ox, oy, k, "body", deep=13.0, flip=s, holes=(((62.0, 19.0, 3.0),) if wolf else ((53.0, 14.0, 3.2),)))
        P = lambda x, y, z=0.0: at(ox + s * k * x, oy + k * y, z)
        foot = -56.0 if wolf else -44.0
        for x, a in ((-40.0, 9.0), (14.0, -9.0)):                # the far pair of legs
            hose(f, [P(x, -4.0, -13.0), P(x + a * 0.4, foot * 0.55, -14.0), P(x + a, foot + 3.0, -14.0)], 6.4 * k, 3.6 * k, 6, "leg", around=6)
        for g in (-1.0, 1.0):                                    # ears
            bx, by = (48.0, 33.0) if wolf else (42.0, 24.0)
            L, w = (17.0, 12.0) if wolf else (19.0, 12.0)
            for i in range(4):
                q = (i + 0.5) / 4
                f.plate(P(bx - 3.0 * q - (5.0 if wolf else 13.0) * (g < 0), by, 7.0 * g) + UP * L * q + NEAR * 2.0 * g * q, W.unit(NEAR + RIGHT * s * 0.4 * g), UP, (w * (1.05 - q), 3.0, L / 4 * 0.92), "ear")
        # the nose, and the tail
        n = P(82.0, 13.0) if wolf else P(76.0, 0.0)
        shell(f, n, UP, RIGHT, NEAR, 3.8, 3.8, 4.6, 3, 7, "nose", thick=2.2)
        if wolf:
            way, rr = [P(-56.0, 16.0), P(-68.0, 4.0), P(-73.0, -14.0), P(-73.0, -34.0)], (4.6, 7.4, 7.4, 3.0)
        else:
            way, rr = [P(-46.0, 8.0), P(-64.0, 4.0), P(-88.0, -2.0), P(-112.0, 4.0)], (4.6, 14.0, 15.0, 3.6)
        body(f, way, list(rr), list(rr), 8 if wolf else 12, 9 if wolf else 12, "tail", thick=2.8)
        if wolf:                                                 # a ruff on its neck
            for g in (-1.0, 1.0):
                for i in range(6):
                    b = P(46.0 - 4.0 * i, 24.0 - 1.0 * i, 14.5 * g)
                    string(f, [b, b + at(-s * 3.0, -9.0, 4.0 * g), b + at(-s * 6.0, -18.0, 2.0 * g)], [4.6, 5.0, 2.4], 0.6, "ruff", step=6.0)
        for i in range(14):
            for j in range(4):
                f.plate(at(ox - 86.0 * (1.0 if wolf else 0.92) + 12.4 * i, oy + k * foot - 5.0 + 1.2 * math.sin(0.9 * i + j), -24.0 + 12.4 * j), UP, RIGHT, (13.0, 3.8, 10.4), "ground")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def scale_or_skin():
    """A lizard and a newt side by side, seen from above: the lizard rough, with a wedge of a head, long thin toes with claws and a whip of a tail, the newt smooth and soft, a round head, stubby toes, a tail flattened into a paddle and a wavy crest all down its back."""
    f = Figure()

    def beast(x0, lizard):
        # the line it lies along, head up
        A = 17.0 if lizard else 13.0
        def mid(t):                                              # t from 0 at the nose to 1 at the tail's end
            y = 92.0 - 184.0 * t
            return at(x0 + A * math.sin(6.6 * t + 0.2) * min(1.0, 2.2 * t), y, 0.0)
        N = 44
        def half(t):
            if lizard:
                k = [(0.0, 3.0), (0.05, 9.0), (0.12, 13.0), (0.18, 7.0), (0.25, 11.0), (0.38, 13.0), (0.48, 9.4), (0.56, 6.0), (0.75, 3.6), (1.0, 1.4)]
            else:
                k = [(0.0, 8.0), (0.05, 12.6), (0.12, 13.0), (0.18, 8.6), (0.28, 13.0), (0.40, 13.6), (0.50, 9.0), (0.58, 5.4), (0.80, 4.0), (1.0, 1.6)]
            for (a, u), (b, v) in zip(k, k[1:]):
                if a <= t <= b:
                    return u + (v - u) * (t - a) / (b - a)
            return k[-1][1]
        L = 184.0 / N
        for i in range(N):
            t = (i + 0.5) / N
            c, w = mid(t), half(t)
            d = W.unit(mid(min(1.0, t + 0.01)) - mid(max(0.0, t - 0.01)))
            e = W.unit(np.cross(d, NEAR))
            m = max(5, round(TAU * w / 6.4))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = e * math.cos(a) + NEAR * math.sin(a) * 0.72
                p = c + u * w
                if 0.035 < t < 0.085 and abs(abs(math.cos(a)) - 0.62) < 0.30 and math.sin(a) > 0.2:
                    continue                                     # eyes
                n = W.unit(e * math.cos(a) * 0.72 + NEAR * math.sin(a))
                if lizard and 0.19 < t < 0.9:                    # keeled scales lie like slates
                    n = W.unit(n - d * 0.45)
                f.plate(p, n, d, (TAU * w / m * 0.88, 2.8, L * 1.0), "body")
        for g in (-1.0, 1.0):                                    # eyes stand out
            e = mid(0.06) + at(6.6 * g, 0.0, 7.0)
            shell(f, e, UP, RIGHT, NEAR, 3.2, 3.2, 3.2, 3, 7, "eye", thick=2.0)
        for t, back in ((0.23, 0.0), (0.46, 1.0)):
            for g in (-1.0, 1.0):
                b = mid(t) + at(g * half(t) * 0.9, 0.0, -1.0)
                up = (1.0 if not back else -0.55) + (0.5 if (g > 0) == bool(back) else -0.2)
                reach = 1.0 if lizard else 0.78
                kn = b + at(g * 17.0 * reach, (-3.0 if not back else 9.0) * reach, 5.0)
                ft = kn + at(g * 9.0 * reach, up * 17.0 * reach, -6.0)
                hose(f, [b, kn, ft], 4.6 if lizard else 4.8, 3.0 if lizard else 4.0, 8, "leg", around=6)
                n = 5 if lizard else 4
                for k in range(n):
                    a = math.atan2(up, g * 0.7) + (k - (n - 1) / 2) * (0.42 if lizard else 0.62)
                    q = at(math.cos(a), math.sin(a), -0.1)
                    LT = (19.0 + 3.0 * (k == 3)) if lizard else 12.5
                    string(f, [ft + q * (3.0 if lizard else 5.0), ft + q * LT * 0.6, ft + q * LT], [2.6, 2.4, 1.6] if lizard else [3.6, 3.8, 3.4], 0.9, "toe", step=5.0)
        if not lizard:                                           # crest and paddle
            for i in range(30):
                t = 0.20 + 0.78 * (i + 0.5) / 30
                c, w = mid(t), half(t)
                d = W.unit(mid(min(1.0, t + 0.01)) - mid(t - 0.01))
                e = W.unit(np.cross(d, NEAR))
                h = (9.0 + 3.0 * (i % 2)) if t < 0.52 else 13.0 * math.sin(math.pi * (0.15 + 0.85 * (t - 0.52) / 0.48)) + 3.0
                f.plate(c + NEAR * (w * 0.72 + h * 0.5 + 1.0), e, d, (h, 2.4, 184.0 * 0.78 / 30 * 0.9), "crest")
                if t > 0.54:                                     # leaned over, so that it shows from above
                    for g in (-1.0, 1.0):
                        f.plate(c + e * g * (w + 0.4 + 0.5 * (8.4 * math.sin(math.pi * (0.12 + 0.86 * (t - 0.52) / 0.48)) + 2.2)), W.unit(NEAR + e * g * 0.4), d, (8.4 * math.sin(math.pi * (0.12 + 0.86 * (t - 0.52) / 0.48)) + 2.2, 2.4, 4.4), "paddle")
    beast(-50.0, True)
    beast(50.0, False)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SWAN = [(-54, 4), (-66, 16), (-60, 20), (-44, 18), (-24, 30), (0, 30), (20, 20), (32, 8), (36, -4), (28, -14), (6, -20), (-24, -19), (-44, -10)]
GOOSE = [(-54, 8), (-66, 14), (-60, 18), (-40, 18), (-18, 24), (6, 22), (26, 20), (36, 10), (34, -4), (22, -14), (0, -18), (-26, -14), (-44, -4)]


def curve_or_straight():
    """A swan and a goose, one over the other, side on: the swan afloat, its neck in a long S, a knob over its bill and its wings arched like sails, the goose on the grass, its neck straight up like a post, a short wedge of a bill and two big webbed feet."""
    f = Figure()

    def head(p, s, r, swan):
        e = p + at(s * 2.0, 2.4)
        shell(f, p, UP, RIGHT, NEAR, r * 0.9, r * 1.2, r * 0.85, 6, 13, "head", thick=2.6, skip=lambda q: math.hypot(float((q - e) @ RIGHT), float((q - e) @ UP)) < 3.0)
        L = 25.0 if swan else 17.0
        dip = -12.0 if swan else -5.0
        for y, w in ((2.0, 1.0), (-2.8, 0.8)):
            string(f, [p + at(s * (r * 1.2 + 2.6), y), p + at(s * (r * 1.2 + L * 0.5), y + dip * 0.4), p + at(s * (r * 1.2 + L), y * 0.6 + dip)], [8.4 * w, 7.0 * w, 5.0 * w], 0.5, "bill", step=4.8)
        if swan:
            shell(f, p + at(s * (r * 1.2 + 6.0), 5.4), UP, RIGHT, NEAR, 3.4, 4.0, 3.8, 3, 7, "knob", thick=2.2)
    # afloat
    ox, oy, s = 10.0, 34.0, 1.0
    shape(f, SWAN, ox, oy, 1.0, "body", deep=19.0, flip=s)
    P = lambda x, y, z=0.0: at(ox + s * x, oy + y, z)
    way = [P(24.0, 6.0), P(39.0, 10.0), P(46.0, 24.0), P(38.0, 40.0), P(31.0, 54.0), P(35.0, 69.0), P(46.0, 72.0)]
    hose(f, way, 9.0, 5.0, 22, "neck", around=8)
    head(P(54.0, 70.0), s, 8.4, True)
    for g in (-1.0, 1.0):                                        # wings up like sails
        for i in range(9):
            q = (i + 0.5) / 9
            b = P(16.0 - 58.0 * q, 6.0 + 4.0 * q, 24.0 * g)
            L = 30.0 + 13.0 * math.sin(math.pi * q)
            d = W.unit(at(-s * (0.35 + 0.65 * q), 1.0, 0.36 * g))
            string(f, [b, b + d * L * 0.55, b + d * L - at(s * 6.0, 0.0, 6.0 * g)], [7.0, 7.6, 4.0], 0.5, "wing", step=7.0)
    for r in range(3):                                           # rings on the water
        for i in range(26 + 6 * r):
            n = 26 + 6 * r
            a = TAU * (i + 0.5 * (r % 2)) / n
            A, B = 50.0 + 13.0 * r, 27.0 + 8.0 * r
            f.plate(P(-10.0 + A * math.cos(a), -16.0, B * math.sin(a)), UP, W.unit(at(-A * math.sin(a), 0.0, B * math.cos(a))), (5.4, 2.8, TAU * (A + B) / 2 / n * (0.86 if (i + r) % 5 else 0.5)), "water")
    # ashore
    ox, oy, s = -14.0, -64.0, -1.0
    shape(f, GOOSE, ox, oy, 0.94, "body", deep=19.0, flip=s)
    P = lambda x, y, z=0.0: at(ox + s * 0.94 * x, oy + 0.94 * y, z)
    hose(f, [P(26.0, 8.0), P(37.0, 22.0), P(39.0, 40.0), P(41.0, 56.0)], 8.4, 5.4, 14, "neck", around=8)
    head(P(44.0, 63.0), s, 8.4, False)
    for g in (-1.0, 1.0):
        for i in range(6):                                       # wing, folded
            b = P(18.0 - 7.0 * i, 10.0 - 1.0 * i, 24.0 * g)
            string(f, [b, b + at(-s * 13.0, -4.0, 1.0 * g), b + at(-s * 28.0, 0.0, -4.0 * g)], [6.0, 6.6, 3.0], 0.5, "wing", step=7.0)
        a = 8.0 * g
        ank = P(0.0 + a, -34.0, 9.0 * g)
        hose(f, [P(-2.0 + a * 0.5, -14.0, 9.0 * g), ank], 4.4, 3.4, 4, "leg", around=6)
        for w in (-1.0, 0.0, 1.0):
            d = W.unit(at(s, -0.10, 0.55 * w))
            string(f, [ank - UP * 1.0, ank - UP * 2.0 + d * 10.0, ank - UP * 3.0 + d * 20.0], [4.0, 5.4, 6.6], 0.45, "foot", step=6.0)
    for i in range(13):
        for j in range(5):
            f.plate(at(ox - 72.0 + 12.0 * i, oy - 38.0 + 1.0 * math.sin(1.1 * i + j), -26.0 + 13.0 * j), UP, RIGHT, (12.8, 3.6, 10.8), "grass")
            if (3 * i + 5 * j) % 7 == 0:
                r = at(ox - 72.0 + 12.0 * i, oy - 35.0, -26.0 + 13.0 * j)
                string(f, [r, r + at(1.0, 8.0), r + at(4.0, 15.0)], [2.6, 2.4, 1.8], 0.8, "blade", step=6.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HowlOrBark": (howl_or_bark, "A wolf over a fox, side on: long legs, a blunt muzzle and a hanging tail, big ears, a needle nose and a great brush", "One of them is what the other one's grandmother warned it about. Each element is its own plant."),
    "ScaleOrSkin": (scale_or_skin, "A lizard beside a newt, from above: long clawed toes and a whip of a tail, a crest and a paddle", "One left the water for good. The other still goes back to say sorry. Each element is its own plant."),
    "CurveOrStraight": (curve_or_straight, "A swan afloat over a goose on the grass: a neck in a long curve with wings like sails, a neck like a post", "The same bird, asked two different questions. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
