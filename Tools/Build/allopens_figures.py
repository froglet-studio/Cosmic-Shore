#!/usr/bin/env python3
"""Opening and shutting: a ladybird, a storm, a sea anemone."""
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


def case_then_wing():
    """How a ladybird takes off, in three pictures seen from above, heads up: shut and round with seven spots, its two spotted cases swung open like doors with the folded wings showing, and the long clear wings spread out behind the raised cases."""
    f = Figure()

    def half(cx, cy, s, turn, k, lift=0.0):
        """One wing case: half a dome, turned about its shoulder; its spots are holes with a ring round them."""
        px, py = cx + s * 3.0 * k, cy + 19.0 * k                          # the hinge at the shoulder
        c, w = math.cos(s * turn), math.sin(s * turn)
        spots = ((9.0, 8.0), (16.0, -4.0), (7.5, -13.0))
        for i in range(8):
            y = 17.5 - 5.4 * i
            half_ = 24.0 * math.sqrt(max(0.0, 1.0 - (y / 24.0) ** 2))
            m = max(1, round(half_ / 5.0))
            for j in range(m):
                x = half_ * (j + 0.5) / m
                if any(math.hypot(x - a, y - b) < 3.7 for a, b in spots):
                    continue
                z = 13.0 * math.sqrt(max(0.0, 1.0 - (x * x + y * y) / 640.0))
                X, Y = cx + s * (x + 0.7) * k - px, cy + y * k - py
                n = at(s * x / 24.0 * 0.8, y / 24.0 * 0.8, 1.0)
                n = at(c * float(n @ RIGHT) - w * float(n @ UP), w * float(n @ RIGHT) + c * float(n @ UP), 1.0)
                f.plate(at(px + s * (9.0 if turn > 1.0 else 0.0) * k + c * X - w * Y, py + w * X + c * Y, (z + lift) * k), W.unit(n), at(-w, c), (half_ / m * k * 0.90, 3.0, 4.9 * k), "case")

    def bug(cx, cy, open_, wings, k=1.0):
        half(cx, cy, 1.0, open_, k, 4.0 if open_ else 0.0)
        half(cx, cy, -1.0, open_, k, 4.0 if open_ else 0.0)
        for i, w in enumerate((19.0,)):                             # the shoulders, two pale marks left dark
            m = 3 if i == 0 else 2
            for j in range(m):
                f.plate(at(cx + w * k * ((j + 0.5) / m - 0.5), cy + (24.0 + 5.6 * i) * k, 7.0 - 2.0 * i), W.unit(NEAR + UP * 0.3), UP, (w * k / m * 0.88, 4.0, 5.0 * k), "neck")
        f.plate(at(cx, cy + 30.0 * k, 3.0), NEAR, UP, (9.6 * k, 4.4, 5.0 * k), "head")
        for s in (-1.0, 1.0):
            f.plate(at(cx + 5.4 * s * k, cy + 29.4 * k, 5.0), NEAR, UP, (3.0, 3.6, 3.6), "eye")
            bar(f, at(cx + 4.0 * s * k, cy + 34.0 * k, 2.0), at(cx + 12.0 * s * k, cy + 42.0 * k, 3.0), 2.0, 2.0, "feeler", 5.0)
            for y, a in ((17.0, 0.55), (4.0, 0.0), (-9.0, -0.6)):        # six short legs
                r0 = 25.0 if not open_ else 13.0
                p = at(cx + s * r0 * k * (1.0 - 0.012 * abs(y)), cy + y * k, -4.0)
                bar(f, p, p + at(s * 12.0 * math.cos(a), 12.0 * math.sin(a), -3.0) * k, 2.8, 2.6, "leg", 5.4)
            if open_:
                L, base = (30.0, 0.22) if not wings else (62.0, 0.70)
                d = W.unit(at(s * math.sin(base * (1.0 if not wings else 1.9)), -math.cos(base * (1.0 if not wings else 1.9)), 0.05))
                e = W.unit(np.cross(NEAR, d))
                n = round(L * k / 5.6)
                for i in range(n):
                    q = (i + 0.5) / n
                    wd = (9.0 if not wings else 24.0) * k * math.sin(math.pi * min(1.0, 0.18 + 0.80 * q)) ** 0.7
                    m = max(1, round(wd / 6.0))
                    for j in range(m):
                        f.plate(at(cx + s * 5.0 * k, cy + 13.0 * k, 3.0 if not wings else -7.0) + d * L * k * q + e * wd * ((j + 0.5) / m - 0.5), NEAR, d, (wd / m * 0.80, 1.8, L * k / n * 0.88), "wing")
        if open_:                                                        # the ringed soft back underneath
            for i in range(7):
                w = 20.0 * math.sin(math.pi * (0.32 + 0.62 * (i + 0.5) / 7))
                for j in range(2):
                    f.plate(at(cx + w * k * (j - 0.5) * 0.5, cy + (15.0 - 5.6 * i) * k, 0.0), NEAR, UP, (w / 2 * k * 0.92, 5.0, 5.0 * k), "back")
    bug(-52.0, 32.0, 0.0, False, 0.95)
    bug(52.0, 32.0, 0.62, False, 0.95)
    bug(0.0, -62.0, 1.95, True, 1.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def builds_all_afternoon():
    """How a thunderstorm grows, in three pictures from left to right over one strip of ground: a small flat-footed heap of cloud, the heap grown into a tall tower, and the tower spread out flat at the top like an anvil, with rain and a bolt of lightning coming down."""
    f = Figure()
    B = -78.0

    def heap(balls, part="cloud"):
        """Balls of cloud run into one: no tile inside another ball."""
        for i, (x, y, z, r) in enumerate(balls):
            rows, m = max(3, round(math.pi * r / 7.4)), None
            for a in range(rows):
                t = math.pi * (a + 0.5) / rows
                m = max(3, round(TAU * r * math.sin(t) / 7.4))
                for j in range(m):
                    p = TAU * (j + 0.5 * (a % 2)) / m
                    o = UP * math.cos(t) + (RIGHT * math.cos(p) + NEAR * math.sin(p)) * math.sin(t)
                    c = at(x, y, z) + o * r
                    if any(k != i and np.linalg.norm(c - at(X, Y, Z)) < R - 0.6 for k, (X, Y, Z, R) in enumerate(balls)):
                        continue
                    f.plate(c, o, W.unit(np.cross(UP, o) + RIGHT * 1e-3), (math.pi * r / rows * 0.9, 3.0, TAU * r * math.sin(t) / m * 0.9), part)

    def foot(x0, x1, y):
        n = max(1, round((x1 - x0) / 7.4))
        for i in range(n):
            for g in range(3):
                f.plate(at(x0 + (x1 - x0) * (i + 0.5) / n, y, 11.0 - 11.0 * g), UP, RIGHT, (9.8, 3.0, (x1 - x0) / n * 0.92), "base")
    y = -20.0
    heap([(-80.0, y + 7.0, 0.0, 8.0), (-68.0, y + 11.0, 0.0, 11.0), (-56.0, y + 7.0, 0.0, 8.0)])
    foot(-88.0, -48.0, y)
    heap([(-20.0, y + 9.0, 0.0, 10.0), (-5.0, y + 12.0, 0.0, 13.0), (11.0, y + 9.0, 0.0, 10.0), (-11.0, y + 29.0, 0.0, 12.0), (3.0, y + 33.0, 0.0, 12.0), (-4.0, y + 49.0, 0.0, 12.0)])
    foot(-29.0, 20.0, y)
    heap([(47.0, y + 9.0, 0.0, 10.0), (62.0, y + 12.0, 0.0, 13.0), (77.0, y + 9.0, 0.0, 10.0), (57.0, y + 30.0, 0.0, 12.0), (70.0, y + 33.0, 0.0, 12.0), (63.0, y + 51.0, 0.0, 12.0), (63.0, y + 67.0, 0.0, 11.0)])
    foot(38.0, 87.0, y)
    for lay, (x0, x1) in enumerate(((37.0, 86.0), (29.0, 92.0))):       # the anvil, flat and wide
        for rr in (0.92, 0.62, 0.30):
            R0 = (x1 - x0) / 2 * rr
            n = max(5, round(TAU * R0 * 0.8 / 8.0))
            for i in range(n):
                a = TAU * i / n
                f.plate(at((x0 + x1) / 2 + R0 * math.cos(a), y + 80.0 + 6.0 * lay, R0 * 0.6 * math.sin(a)), UP, RIGHT, (8.6, 5.0, 8.0), "anvil")
    for i in range(8):                                                   # rain
        for j in range(4):
            f.plate(at(43.0 + 5.6 * i - 1.4 * j, y - 9.0 - 12.0 * j - 4.0 * (i % 2), 6.0 * math.sin(2.0 * i)), NEAR, W.unit(at(0.12, 1.0)), (1.9, 1.9, 7.6), "rain")
    P = [at(66.0, y - 3.0, 14.0), at(58.0, y - 20.0, 14.0), at(68.0, y - 24.0, 14.0), at(58.0, y - 40.0, 14.0), at(66.0, y - 43.0, 14.0), at(58.0, B + 4.0, 14.0)]
    for i in range(5):
        bar(f, P[i], P[i + 1], 5.4 - 0.7 * i, 3.4, "bolt", 6.0)
    n = 27
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        for g in range(3):
            f.plate(at(x, B + 3.0 * math.sin(0.35 * i + 0.4), 16.0 - 16.0 * g), UP, RIGHT, (14.4, 4.0, 194.0 / n * 0.93), "ground")
    for x in (-84.0, -60.0, -34.0, 0.0, 22.0):                           # small trees, to say how tall it is
        f.plate(at(x, B + 9.0), NEAR, UP, (2.4, 2.4, 9.0), "tree")
        for i, w in enumerate((12.0, 8.0, 4.0)):
            f.plate(at(x, B + 15.5 + 5.4 * i), NEAR, UP, (w, w * 0.6, 4.8), "tree")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def pulls_itself_in():
    """How a sea anemone shuts, in three pictures from left to right, each on its own stone: wide open with a crowd of long fingers waving, the fingers drawn half in as a small fish goes by, and a smooth round knob with only the tips showing in the hole at the top."""
    f = Figure()
    B = -66.0

    def one(cx, tall, r0, r1, r2, L, rings, k=1.0):
        rows = max(3, round(tall / 7.0))
        for i in range(rows):                                            # the stout ribbed column
            q = (i + 0.5) / rows
            r = (r0 + (r1 - r0) * math.sin(0.5 * math.pi * min(1.0, 2.0 * q)) + (r2 - r1) * max(0.0, 2.0 * q - 1.0) ** 1.6)
            m = max(6, round(TAU * r / 7.0))
            for j in range(m):
                a = TAU * j / m
                o = at(math.cos(a), 0.0, math.sin(a))
                sl = (r2 - r1) * max(0.0, 2.0 * q - 1.0) / tall * 2.6
                f.plate(at(cx, B + 5.0 + tall * q) + o * r, W.unit(o - UP * sl), W.unit(UP + o * sl), (TAU * r / m * 0.86, 3.2, tall / rows * 0.94), "column")
        y = B + 5.0 + tall
        for g, (rr, m) in enumerate(rings):
            for j in range(m):
                a = TAU * (j + 0.5 * g) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                p = at(cx, y) + o * rr
                n = max(1, round(L / 6.0))
                lean = 0.20 + 0.95 * rr / max(r2, 1.0)
                for i in range(n):
                    v = W.unit(UP * (1.0 - 0.16 * i * lean) + o * lean * (1.0 + 0.1 * i) + at(-math.sin(a), 0.0, math.cos(a)) * 0.35 * math.sin(1.1 * i + 2.1 * j))
                    f.plate(p + v * L / n / 2, W.unit(np.cross(v, at(-math.sin(a), 0.0, math.cos(a)))), v, (4.6 - 0.30 * i, 4.0 - 0.3 * i, L / n * 0.92), "finger")
                    p = p + v * L / n
        m = 11                                                           # the stone it holds
        for lay, (rr, yy) in enumerate(((r0 + 10.0, 0.0), (r0 + 3.0, 0.4), (r0 - 5.0, 0.8))):
            m = max(5, round(TAU * rr / 9.0))
            for j in range(m):
                a = TAU * j / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(cx, B + yy) + o * rr, W.unit(UP + o * (0.6 if lay == 0 else 0.1)), at(-math.sin(a), 0.0, math.cos(a)), (7.6, 4.4, TAU * rr / m * 0.9), "stone")
    one(-60.0, 38.0, 17.0, 12.0, 20.0, 40.0, ((5.0, 6), (12.0, 11), (19.0, 16)))
    one(8.0, 32.0, 17.0, 16.0, 13.0, 17.0, ((4.0, 5), (10.6, 11)))
    one(68.0, 25.0, 18.0, 20.0, 9.0, 5.0, ((5.0, 7),))
    for i, w in enumerate((8.0, 3.0, 7.0, 10.0, 11.0, 8.6, 4.4)):         # a small fish going by
        for z in (-1.0, 1.0):
            f.plate(at(22.0 + 4.6 * i, 6.0 + 0.4 * i, 1.9 * z), NEAR * z, RIGHT, (w, 2.8, 4.3), "fish")
    f.plate(at(37.0, 14.6), NEAR, RIGHT, (4.0, 2.2, 8.0), "fin")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CaseThenWing": (case_then_wing, "A ladybird taking off in three pictures from above: shut with its spots, its two cases swung open, and its long clear wings spread.", "Nobody would guess how much of it is folded. Each element is its own plant."),
    "BuildsAllAfternoon": (builds_all_afternoon, "A thunderstorm growing in three pictures: a small flat-footed cloud, a tall tower, and an anvil with rain and a bolt under it.", "At noon it was a sheep. Each element is its own plant."),
    "PullsItselfIn": (pulls_itself_in, "A sea anemone shutting in three pictures: open with its long fingers waving, half drawn in, and a smooth knob with only the tips showing.", "Touch it, and there was never a flower here. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
