#!/usr/bin/env python3
"""Slow and sudden: a cave pillar, a starfish's arm, a whale's leap."""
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


def arrow(f, a, b, part, w=2.6):
    """A line of tiles with two barbs at its far end."""
    bar(f, a, b, w, 2.4, part, 5.4)
    d = W.unit(b - a)
    s = W.unit(np.cross(NEAR, d))
    for g in (-1.0, 1.0):
        v = W.unit(-d + s * 0.8 * g)
        f.plate(b + d * 4.4 + v * 6.4, NEAR, v, (w, 2.4, 9.6), part)


def drop_by_drop():
    """How a pillar grows in a cave, in four pictures side by side between one roof and one floor: a bare drip and a wet spot, a thin stone point hanging over a low stump, a long one almost touching a tall one, and the two grown into one waisted pillar."""
    f = Figure()
    T, B = 66.0, -66.0

    def cone(x, y0, y1, r0, r1, part, seed):
        """A knobbled round of stone from y0 (half-width r0) to y1 (r1)."""
        n = max(1, round(abs(y1 - y0) / 6.6))
        for i in range(n):
            q = (i + 0.5) / n
            r = (r0 + (r1 - r0) * q ** 0.7) * (1.0 + 0.10 * math.sin(2.6 * i + seed))
            m = max(3, round(TAU * r / 6.6))
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, y0 + (y1 - y0) * q) + o * r, W.unit(o + UP * (r0 - r1) / max(8.0, abs(y1 - y0)) * (1 if y1 > y0 else -1)), W.unit(np.cross(UP, o)), (abs(y1 - y0) / n * 0.92, 2.8, TAU * r / m * 0.9), part)
        if r1 > 4.0 and part != "pillar":                        # the top of a stump is shut
            for g in range(5):
                a = TAU * g / 5
                f.plate(at(x + (r1 * 0.45) * math.cos(a), y1 + 1.6, (r1 * 0.45) * math.sin(a)), UP, RIGHT, (r1 * 0.62, 3.0, r1 * 0.62), part)

    def drip(x, y):
        orb(f, x, y, 0.0, 2.7, "drop", 1.6)
        f.plate(at(x, y + 4.8), NEAR, UP, (1.8, 1.8, 3.4), "drop")
    X = (-74.0, -26.0, 22.0, 72.0)
    # a bare drip
    f.plate(at(X[0], T - 5.0), NEAR, UP, (5.0, 5.0, 4.0), "tip")
    drip(X[0], T - 26.0)
    drip(X[0], T - 66.0)
    for r in (5.0, 12.0):
        n = round(TAU * r / 6.6)
        for i in range(n):
            a = TAU * i / n
            f.plate(at(X[0] + r * math.cos(a), B + 4.4, r * math.sin(a)), UP, at(-math.sin(a), 0.0, math.cos(a)), (3.4, 2.4, 5.4), "wet")
    # a point and a stump
    cone(X[1], T - 3.0, T - 38.0, 9.0, 1.7, "hanging", 0.0)
    drip(X[1], T - 52.0)
    cone(X[1], B + 3.0, B + 19.0, 12.0, 7.0, "standing", 1.0)
    # almost
    cone(X[2], T - 3.0, T - 66.0, 12.0, 1.8, "hanging", 2.0)
    cone(X[2], B + 3.0, B + 50.0, 15.0, 6.0, "standing", 3.0)
    drip(X[2], 6.0 - 11.0)
    # one pillar
    cone(X[3], T - 3.0, 4.0, 18.0, 9.0, "pillar", 4.0)
    cone(X[3], B + 3.0, 4.0, 18.0, 9.0, "pillar", 5.0)
    for s, y in ((1.0, T + 2.0), (-1.0, B - 2.0)):                   # the roof and the floor
        for lay in range(2):
            for i in range(27):
                x = -97.0 + 194.0 * (i + 0.5) / 27
                for g in range(5):
                    if lay and g not in (0, 4):
                        continue
                    f.plate(at(x, y + s * (6.0 * lay + 1.2 * math.sin(1.7 * i + 2.1 * g)), 20.0 - 10.0 * g), UP, RIGHT, (9.2, 5.0, 6.6), "roof" if s > 0 else "floor")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def keeps_a_spare():
    """How a starfish mends itself, in four pictures: a star with one of its five arms bitten off short, a small new bud where the arm was, the new arm half as long as the others, and a whole star again."""
    f = Figure()

    def star(cx, cy, r, last):
        """last: how long the top right arm is, 0 to 1."""
        for k in range(5):
            a = math.pi / 2 - TAU / 5 + TAU * k / 5
            L = 1.0 if k else last
            d, s = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
            thin = 1.0 if k or last >= 1.0 else 0.50 + 0.25 * last
            reach = r * (0.32 + 0.68 * L) if L > 0.12 else r * 0.30
            n = max(1, round((reach - r * 0.14) / 5.6))
            for i in range(n):
                q = r * 0.14 + (reach - r * 0.14) * (i + 0.5) / n
                w = r * 0.235 * (1.0 - 0.72 * (q / r) ** 1.3)
                if q > r * 0.34:
                    w = max(2.2, r * 0.21 * thin * (1.0 - 0.72 * ((q - r * 0.34) / max(1.0, reach - r * 0.34)) ** 1.5))
                m = max(1, round(2.0 * w / 5.4))
                for j in range(m):
                    e = -w + 2.0 * w * (j + 0.5) / m
                    dome = 6.0 * (1.0 - (e / (w + 1.0)) ** 2) * (1.0 - 0.45 * q / r)
                    for g in (1.0, -1.0):
                        f.plate(at(cx, cy) + d * q + s * e + NEAR * g * (dome + 1.2), W.unit(NEAR * g + s * 0.5 * e / w), d, (2.0 * w / m * 0.92, 2.6, (reach - r * 0.14) / n * 0.92), "arm" if k or last >= 1.0 else "new")
                if i % 2 == 0 and w > 3.4:
                    f.plate(at(cx, cy) + d * q + NEAR * 11.0, NEAR, d, (2.6, 3.4, 2.6), "stud")
            if L > 0.12 or k:
                f.plate(at(cx, cy) + d * (reach + 2.0), NEAR, d, (3.0, 4.0, 3.6), "arm" if k else "new")
            elif not k:
                for j in range(3):                               # the ragged stump
                    f.plate(at(cx, cy) + d * (reach + 2.4 + (1.6 if j % 2 else 0.0)) + s * 4.6 * (j - 1), NEAR, d, (3.0, 6.0, 4.4), "stump")
        for g in (1.0, -1.0):
            f.plate(at(cx, cy, g * 8.4), NEAR, UP, (5.4, 3.0, 5.4), "middle")
            for k in range(5):
                a = math.pi / 2 + TAU * k / 5
                f.plate(at(cx + 6.6 * math.cos(a), cy + 6.6 * math.sin(a), g * 10.4), NEAR, at(math.cos(a), math.sin(a)), (6.6, 2.6, 4.6), "middle")
    R = 43.0
    star(-46.0, 44.0, R, 0.0)
    star(48.0, 44.0, R, 0.20)
    star(-46.0, -50.0, R, 0.42)
    star(48.0, -50.0, R, 1.0)
    for a, b in (((-6.0, 40.0), (6.0, 40.0)), ((10.0, 2.0), (-10.0, -10.0)), ((-6.0, -58.0), (6.0, -58.0))):
        arrow(f, at(*a), at(*b), "arrow", 2.6)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def for_no_reason():
    """A humpback whale throwing itself out of the sea, caught four times from left to right: the knobbled head coming straight up, two thirds of it in the air with its long flippers out, tipping over on its back, and nothing left but a flipper, the flukes and a great crown of spray."""
    f = Figure()
    S = -46.0

    def whale(cx, cy, turn, k, bend=0.0, side=1.0, arms=True):
        """Head toward `turn`; the throat side is on its right hand."""
        def way(q):                                               # q: 0 at the snout, 1 at the flukes
            a = turn + bend * q
            return at(cx, cy) - at(math.cos((turn + a) / 2), math.sin((turn + a) / 2)) * 88.0 * k * q
        qs = [0.0, 0.05, 0.14, 0.28, 0.45, 0.62, 0.78, 0.92, 0.98]
        w = [2.6, 6.0, 9.4, 12.2, 12.0, 8.8, 5.2, 2.8, 2.2]
        dry = lambda p: float(p @ UP) < S + 1.0
        body(f, [way(q) for q in qs], [v * k for v in w], [v * k * 0.94 for v in w], 15, 12, "whale", thick=3.0, skip=dry)
        h = at(math.cos(turn), math.sin(turn))
        b = at(-math.sin(turn), math.cos(turn)) * side                    # the back's side
        put = lambda p, n, d, s, part: None if dry(p) else f.plate(p, n, d, s, part)
        for i in range(2):                                       # the snout, closed
            put(way(0.0) + h * (1.6 + 3.2 * i) * k, b, h, ((9.0 - 4.0 * i) * k, (8.0 - 3.6 * i) * k, 3.0 * k), "snout")
        for g in (-1.0, 1.0):                                    # an eye, and the long line of the mouth down to it
            e = way(0.20) + W.unit(NEAR * g - b * 0.12) * (np.interp(0.20, qs, w) * k + 2.4)
            put(e, NEAR * g, h, (4.6, 3.4, 4.6), "eye")
            for i in range(5):
                q = 0.02 + 0.034 * i
                o = W.unit(NEAR * g + b * 0.10)
                put(way(q) + o * (np.interp(q, qs, w) * k + 2.1), o, h, (1.7, 3.0, 2.7 * k), "mouth")
        for i in range(4):                                       # the knobs on the snout
            for g in (-1.0, 0.0, 1.0):
                q = 0.03 + 0.045 * i
                r = np.interp(q, qs, w) * k
                put(way(q) + W.unit(b + NEAR * 0.75 * g) * (r + 2.0), W.unit(b + NEAR * 0.75 * g), h, (2.6, 2.4, 2.6), "knob")
        for g in (-2, -1, 0, 1, 2):                              # the pleats of the throat
            for i in range(6):
                q = 0.08 + 0.055 * i
                o = W.unit(-b + NEAR * 0.50 * g)
                r = np.interp(q, qs, w) * k
                put(way(q) + o * (r + 1.9), W.unit(np.cross(o, h)), h, (1.6, 2.6, 4.2 * k), "pleat")
        for g in (-1.0, 1.0) if arms else ():                    # the long flippers
            d = W.unit(NEAR * 0.85 * g - b * 0.50 - h * 0.35) if g > 0 else W.unit(-b * 1.0 - h * 0.30 - NEAR * 0.25)
            for i in range(7):
                p = way(0.27) + W.unit(NEAR * g - b * 0.4) * 11.0 * k + d * (3.0 + 5.4 * i) * k
                n = W.unit(np.cross(d, h))
                put(p, n, d, ((7.4 - 0.75 * i) * k, 2.4, 5.0 * k), "flipper")
        put(way(0.60) + b * 11.4 * k, NEAR, W.unit(b - h * 0.8), (4.4, 2.6, 6.0 * k), "fin")
        t = way(0.98)
        u = W.unit(way(1.0) - way(0.92))
        s = W.unit(NEAR * 0.35 + b)
        for g in (-1.0, 1.0):
            for i in range(4):
                put(t + u * (2.0 + 1.5 * i) * k + s * g * (3.4 + 4.8 * i) * k, W.unit(np.cross(u, s)), W.unit(s * g + u * 0.30), ((9.0 - 1.6 * i) * k, 2.6, 4.5 * k), "fluke")

    def spray(x, r, n, h, spread):
        for i in range(n):
            a = TAU * (i + 0.5) / n
            o = at(math.cos(a), 0.0, 0.62 * math.sin(a))
            d = W.unit(UP + o * spread)
            m = round(h * (0.75 + 0.25 * math.sin(2.7 * i)) / 6.0)
            for j in range(m):
                f.plate(at(x, S + 3.0) + o * r + d * (2.6 + 6.0 * j) - UP * 0.05 * (6.0 * j) ** 2 * spread * 0.35, W.unit(np.cross(d, W.unit(np.cross(UP, o)))), d, (4.2 - 2.0 * j / max(m, 1), 2.2, 5.2), "spray")
            if i % 2 == 0:
                p = at(x, S + 3.0) + o * r + d * (7.0 + 6.0 * m)
                orb(f, *[float(p @ e) for e in (RIGHT, UP, NEAR)], 1.9, "spray", 1.4)
    whale(-80.0, S + 36.0, math.pi / 2 - 0.05, 0.84, side=-1.0, arms=False)
    spray(-80.0, 13.5, 10, 9.0, 0.5)
    whale(-34.0, S + 84.0, math.pi / 2 - 0.14, 0.90, bend=0.10, side=-1.0)
    spray(-44.0, 14.0, 10, 12.0, 0.6)
    whale(44.0, S + 58.0, 0.50, 0.90, bend=0.40, side=-1.0)
    whale(76.0, S - 64.0, -math.pi / 2, 1.15, arms=False)
    spray(76.0, 17.0, 16, 24.0, 0.75)
    for i in range(27):                                          # the sea
        x = -97.0 + 194.0 * (i + 0.5) / 27
        for g in range(5):
            f.plate(at(x, S - 1.0 + 1.4 * math.sin(0.8 * i + 0.9 * g), 20.0 - 10.0 * g), W.unit(UP + RIGHT * 0.15 * math.cos(0.8 * i)), RIGHT, (9.0, 3.6, 6.6), "sea")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DropByDrop": (drop_by_drop, "How a cave pillar grows in four pictures between one roof and one floor: a drip, a point over a stump, nearly touching, one pillar", "They have been introduced for nine thousand years and are about to shake hands. Each element is its own plant."),
    "KeepsASpare": (keeps_a_spare, "How a starfish mends itself in four pictures: an arm bitten off, a bud, an arm half as long, whole again", "It counts to five, and if it gets four it waits. Each element is its own plant."),
    "ForNoReason": (for_no_reason, "A humpback whale leaping, caught four times: head coming up, most of it in the air, tipping over, a crown of spray", "Forty tons of it, and nobody knows why. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
