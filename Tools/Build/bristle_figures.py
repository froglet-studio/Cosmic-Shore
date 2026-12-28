#!/usr/bin/env python3
"""Making itself bigger, or shut: a hedgehog, a frilled lizard, a pufferfish."""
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


def quills(f, c, a, b, d, lean, L, part, keep, n=60, w=2.0, off=1.6):
    """Spines standing off an egg-shaped body (half sizes a, b, d), evenly spread; lean tips them back along RIGHT."""
    for i in range(n):
        y = 1.0 - 2.0 * (i + 0.5) / n
        r, t = math.sqrt(1.0 - y * y), i * 2.399963
        u = at(r * math.cos(t), y, r * math.sin(t))
        if not keep(u):
            continue
        p = c + RIGHT * a * float(u @ RIGHT) + UP * b * float(u @ UP) + NEAR * d * float(u @ NEAR)
        o = W.unit(RIGHT * float(u @ RIGHT) / a + UP * float(u @ UP) / b + NEAR * float(u @ NEAR) / d)
        v = W.unit(o + RIGHT * lean)
        side = np.cross(v, NEAR)
        side = W.unit(side) if np.linalg.norm(side) > 0.2 else UP
        f.plate(p + o * off + v * (L * 0.5 + 0.6), W.unit(np.cross(side, v)), v, (w, w, L), part)


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


def closes_the_door():
    """How a hedgehog shuts itself, in four pictures, two over two: trotting along with its pointed face out, stopped with its head pulled down under its brow of spines, half rolled with only the nose and feet showing, and a ball of spines standing out every way."""
    f = Figure()

    def face(c, turn, k=1.0):
        """A pointed snout looking left, turned down by `turn`."""
        d = at(-math.cos(turn), -math.sin(turn))
        u = at(-math.sin(turn), math.cos(turn))
        for g in (-1.0, 1.0):
            orb(f, *[float((c + d * 7.6 * k + u * 3.4 * k + NEAR * g * 5.6 * k) @ e) for e in (RIGHT, UP, NEAR)], 1.8 * k, "eye", 1.6)
            f.plate(c + d * 0.5 * k + u * 10.4 * k + NEAR * g * 7.6 * k, W.unit(d + NEAR * g * 1.2), u, (7.0, 2.4, 7.4), "ear")
        body(f, [c - d * 5.0 * k, c, c + d * 5.0 * k, c + d * 10.0 * k, c + d * 14.0 * k], [9.4 * k, 9.0 * k, 6.6 * k, 3.8 * k, 2.4 * k], [9.4 * k, 8.8 * k, 6.4 * k, 3.8 * k, 2.4 * k], 4, 9, "face", thick=2.2)
        orb(f, *[float((c + d * 17.6 * k + u * 0.8) @ e) for e in (RIGHT, UP, NEAR)], 2.7 * k, "nose", 1.8)

    def foot(x, y, z, up=1.0):
        f.plate(at(x, y + 4.4 * up, z), NEAR, UP, (5.4, 4.6, 6.6), "foot")
        f.plate(at(x - 2.4, y + 0.2 * up, z), UP, RIGHT, (5.0, 2.2, 8.8), "foot")

    def floor(x, y):
        ground(f, x - 40.0, x + 40.0, y, rows=4, deep=22.0, wave=0.0)
    # trotting
    x, G = -44.0, 14.0
    c = at(x + 6.0, G + 23.0)
    shell(f, c, RIGHT, UP, NEAR, 25.0, 17.0, 16.0, 7, 14, "body", thick=2.4)
    quills(f, c, 25.0, 17.0, 16.0, 0.95, 9.0, "spine", lambda u: float(u @ UP) > -0.15 and float(u @ RIGHT) > -0.74, n=150, w=2.3)
    face(at(x - 17.0, G + 18.0), 0.10)
    for g in (-1.0, 1.0):
        foot(x - 8.0 - 3.0 * g, G + 1.6, 8.6 * g)
        foot(x + 20.0 + 3.0 * g, G + 1.6, 8.6 * g)
    floor(x, G - 2.6)
    # head pulled down
    x, G = 48.0, 14.0
    c = at(x + 2.0, G + 22.0)
    shell(f, c, RIGHT, UP, NEAR, 22.0, 18.0, 17.0, 7, 14, "body", thick=2.4)
    quills(f, c, 22.0, 18.0, 17.0, 0.30, 9.6, "spine", lambda u: float(u @ UP) > -0.10 or float(u @ RIGHT) > 0.80, n=130, w=2.3)
    face(at(x - 15.0, G + 11.0), 0.30, 0.74)
    for g in (-1.0, 1.0):
        foot(x - 2.0, G + 1.6, 8.6 * g)
        foot(x + 14.0, G + 1.6, 8.6 * g)
    floor(x, G - 2.6)
    # half rolled
    x, G = -44.0, -76.0
    c = at(x + 4.0, G + 25.0)
    shell(f, c, UP, RIGHT, NEAR, 20.0, 20.0, 18.0, 8, 14, "body", thick=2.4, skip=lambda p: float(p @ RIGHT) < x - 11.0 and abs(float(p @ UP) - G - 21.0) < 13.0)
    quills(f, c, 20.0, 20.0, 18.0, 0.0, 10.4, "spine", lambda u: not (float(u @ RIGHT) < -0.42 and -0.95 < float(u @ UP) < 0.62) and float(u @ UP) > -0.78, n=130, w=2.3)
    d = W.unit(at(-1.0, -0.12))
    q = at(x - 8.0, G + 25.0)
    body(f, [q, q + d * 7.0, q + d * 14.0], [6.6, 4.4, 2.2], [6.6, 4.4, 2.2], 3, 8, "face", thick=2.0)
    orb(f, *[float((q + d * 17.0) @ e) for e in (RIGHT, UP, NEAR)], 2.6, "nose", 1.8)
    for g in (-1.0, 1.0):
        orb(f, *[float((q + d * 5.0 + UP * 4.0 + NEAR * g * 4.6) @ e) for e in (RIGHT, UP, NEAR)], 1.6, "eye", 1.6)
        for y in (13.0, 36.0):
            f.plate(at(x - 19.0, G + y, g * 6.4), UP, RIGHT, (4.6, 3.0, 9.6), "foot")
            f.plate(at(x - 24.6, G + y + 1.6, g * 6.4), RIGHT, UP, (4.8, 2.0, 5.4), "foot")
    floor(x, G - 2.6)
    # the ball
    x, G = 48.0, -76.0
    c = at(x, G + 27.0)
    shell(f, c, UP, RIGHT, NEAR, 18.0, 18.0, 18.0, 8, 15, "body", thick=2.4)
    quills(f, c, 18.0, 18.0, 18.0, 0.0, 12.6, "spine", lambda u: float(u @ UP) > -0.72, n=130, w=2.3)
    floor(x, G - 2.6)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def twice_the_size():
    """How a frilled lizard makes itself big, in three pictures looking straight at it: sitting up with its frill folded down round its neck like a cape, the frill half open, and the frill thrown wide in a great round wheel with the mouth agape."""
    f = Figure()

    def lizard(cx, by, k, spread, gape):
        """Standing up on its hind legs, looking at you. spread: how far round the frill reaches; k: size."""
        P_ = lambda x, y, z=0.0: at(cx + k * x, by + k * y, k * z)
        c = P_(0, 55, 5)
        # the frill: pleats out from the throat
        if spread <= 0.0:
            for i in range(9):                                   # folded: long pleats hanging from the neck over the shoulders
                u = (i - 4) / 4
                for j in range(4):
                    f.plate(P_(u * (8.6 + 2.0 * j), 45.0 - 5.6 * j - 1.6 * u * u, 9.0 - 6.0 * u * u), W.unit(at(u, 0.15, 1.0 - 0.6 * abs(u))), W.unit(at(0.32 * u, -1.0)), (2.7 * k * (0.8 + 0.12 * j), 2.0, 5.3 * k), "frill")
        else:
            first, lean = (17.0, 0.0) if spread > 0.7 else (14.0, 0.8)
            n = round(30 * spread)
            for i in range(n + 1):
                a = -math.pi / 2 + (i / n - 0.5) * TAU * 0.965
                o = at(math.cos(a), math.sin(a))
                m = 4 if spread > 0.7 else 2
                for j in range(m):
                    r = (first + 6.4 * j) * k
                    w = TAU * 0.93 / n * r
                    f.plate(c + o * r - NEAR * (12.0 - lean * 6.0 * j) + NEAR * (1.3 if i % 2 else -1.3), NEAR, o, (w * 0.84, 2.2, 5.9 * k), "frill")
                f.plate(c + o * (first + 6.4 * m + 0.2) * k - NEAR * (12.0 - lean * 6.0 * m), NEAR, o, (2.2, 2.2, 4.6 * k), "edge")
        body(f, [P_(0, 6), P_(0, 14), P_(0, 26), P_(0, 38), P_(0, 46)], [6 * k, 9 * k, 8.4 * k, 6 * k, 4.6 * k], [5 * k, 7 * k, 6.6 * k, 5 * k, 4 * k], 6, 9, "body", thick=2.2)
        for s in (-1.0, 1.0):
            for a, b in ((P_(7.4 * s, 12, 3), P_(17 * s, 8, 6)), (P_(17 * s, 7, 6), P_(13 * s, 0.0, 6))):
                bar(f, a, b, 4.4 * k, 4.0 * k, "leg", 7.0)
            for q in (-1, 0, 1):
                dd = W.unit(at(s * 0.7 + 0.5 * q, -0.12, 0.8))
                f.plate(P_(13 * s, -2.0, 8) + dd * 5.0 * k, UP, dd, (1.9, 1.9, 8.0 * k), "toe")
            for a, b in ((P_(8.6 * s, 34, 3), P_(14 * s, 25, 6)), (P_(14 * s, 24, 6), P_(11.6 * s, 17, 10))):
                bar(f, a, b, 3.4 * k, 3.2 * k, "arm", 6.0)
            for q in (-1, 0, 1):
                dd = W.unit(at(s * 0.4 + 0.45 * q, -1.0, 0.5))
                f.plate(P_(11.6 * s, 15.6, 11) + dd * 3.6 * k, NEAR, dd, (1.6, 1.6, 5.6 * k), "toe")
        c = P_(0, 55, 5)
        if gape:                                                 # upper jaw thrown up, lower jaw dropped, the mouth open between
            for i in range(9):
                a = math.pi * (i + 0.5) / 9
                f.plate(c + at(9.4 * k * math.cos(a), 3.0 * k + 8.0 * k * math.sin(a), 4.0), W.unit(at(math.cos(a), math.sin(a), 0.5)), W.unit(at(-math.sin(a), math.cos(a))), (6.4, 2.6, 3.1 * k), "head")
                f.plate(c + at(7.4 * k * math.cos(a), -3.4 * k - 8.6 * k * math.sin(a), 4.0), W.unit(at(math.cos(a), -math.sin(a), 0.5)), W.unit(at(-math.sin(a), -math.cos(a))), (5.4, 2.6, 2.7 * k), "jaw")
            for j in range(5):
                f.plate(c + at(k * (-6.0 + 3.0 * j), 5.0 * k, 7.0), NEAR, UP, (1.7, 1.7, 3.6), "tooth")
            f.plate(c + at(0, -5.0 * k, 5.0), W.unit(NEAR + UP), W.unit(at(0, -1, 0.6)), (5.0 * k, 2.2, 8.0 * k), "tongue")
        else:
            shell(f, c + NEAR * 2.0, NEAR, RIGHT, UP, 13.0 * k, 9.6 * k, 6.4 * k, 6, 11, "head", thick=2.2)
            for i in range(5):
                f.plate(c + at(k * (-5.0 + 2.5 * i), -2.6 * k - 0.35 * k * (i - 2) ** 2 * -0.6, 15.6 * k), NEAR, RIGHT, (1.7, 1.8, 2.3 * k), "mouth")
        for s in (-1.0, 1.0):
            orb(f, cx + s * 8.4 * k, by + k * (62.6 if gape else 59.0), 7.0 * k, 2.7 * k, "eye", 1.8)
        for i in range(13):                                      # the long tail, swung out along the ground to one side
            q = i / 12
            p, e = P_(6 + 40 * q, 1.5 - 1.0 * q, -4 - 16 * math.sin(math.pi * q)), P_(6 + 40 * (q + 1 / 12), 1.4 - 1.0 * q, -4 - 16 * math.sin(math.pi * (q + 1 / 12)))
            d = W.unit(e - p)
            f.plate((p + e) / 2, W.unit(np.cross(d, UP)), d, (6.4 * (1.0 - 0.75 * q), 6.0 * (1.0 - 0.75 * q), 3.5 * k), "tail")
    B = -48.0
    lizard(-72.0, B, 0.92, 0.0, False)
    lizard(-22.0, B, 0.92, 0.55, False)
    lizard(50.0, B, 1.12, 1.0, True)
    ground(f, -98.0, 98.0, B - 6.4, rows=5, deep=26.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_long_breath():
    """How a pufferfish blows itself up, in three pictures from left to right: a slim fish with its spines lying flat, the belly half filled and the spines lifting, and a round ball with every spine standing and the fins and tail left looking tiny."""
    f = Figure()

    def puffer(cx, cy, a, b, spine, n, lean):
        c, eyes = at(cx, cy), []
        m = c - RIGHT * (a + 0.6)                                 # a small beak
        for g in (-1.0, 1.0):
            for z in (-1.0, 1.0):
                f.plate(m + UP * 2.6 * g + NEAR * 2.0 * z, W.unit(UP * g - RIGHT * 0.5), RIGHT, (3.6, 2.4, 5.0), "beak")
        for g in (-1.0, 1.0):
            eyes.append(c + at(-0.60 * a, 0.40 * b, 0.69 * b * 0.94 * g))
            orb(f, *[float(eyes[-1] @ v) for v in (RIGHT, UP, NEAR)], 3.6, "eye", 2.0)
            for j in range(5):                                   # the side fin, a small fan
                d = W.unit(at(1.0, 0.7 - 0.35 * j, 0.55 * g))
                q = c + at(-0.10 * a, -0.05 * b, (b * 0.94 + 3.0) * g)
                f.plate(q + d * 6.8, W.unit(np.cross(d, UP)), d, (3.4, 1.8, 11.0), "fin")
        for j in range(4):                                       # back fin and belly fin, far back
            for g in (-1.0, 1.0):
                d = W.unit(at(0.75 + 0.1 * j, g * (1.0 - 0.16 * j)))
                q = c + at(a * (0.62 + 0.07 * j), g * b * (0.80 - 0.10 * j))
                f.plate(q + d * 6.4, NEAR, d, (3.0, 1.9, 8.6), "fin")
        for i in range(2):                                       # the tail stalk and its fan
            f.plate(c + RIGHT * (a + 2.6 + 5.0 * i), NEAR, RIGHT, (8.0 - i, 6.0, 4.8), "tail")
        for j in range(5):
            d = W.unit(at(1.0, 0.42 * (j - 2)))
            f.plate(c + RIGHT * (a + 9.4) + d * 13.0, NEAR, d, (4.4, 2.2, 14.0), "tail")
        shell(f, c, RIGHT, UP, NEAR, a, b, b * 0.94, max(6, round(math.pi * a / 7.0)), max(9, round(TAU * b / 7.0)), "body", thick=2.4, skip=lambda p: any(np.linalg.norm(p - e) < 4.4 + 0.18 * b for e in eyes))
        if spine:
            quills(f, c, a, b, b * 0.94, lean, spine, "spine", lambda u: -0.80 < float(u @ RIGHT) < 0.86 and abs(float(u @ RIGHT) + 0.60) + abs(float(u @ UP) - 0.40) > 0.55, n=n, w=1.9)
    puffer(-56.0, 38.0, 22.0, 9.6, 5.0, 70, 2.6)
    puffer(-56.0, -30.0, 23.0, 18.0, 7.0, 90, 0.8)
    puffer(42.0, 2.0, 31.0, 31.0, 11.0, 150, 0.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ClosesTheDoor": (closes_the_door, "How a hedgehog shuts itself in four pictures: trotting, head pulled under its brow, half rolled, a ball of spines", "Nobody has ever been let in by asking. Each element is its own plant."),
    "TwiceTheSize": (twice_the_size, "How a frilled lizard makes itself big in three pictures, face on: frill folded like a cape, half open, thrown wide with the mouth agape", "It is the same lizard. It has only raised the matter. Each element is its own plant."),
    "OneLongBreath": (one_long_breath, "How a pufferfish blows itself up in three pictures: slim with its spines flat, half filled, a ball with every spine standing", "It was a small fish, and then somebody opened their mouth. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
