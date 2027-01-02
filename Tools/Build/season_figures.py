#!/usr/bin/env python3
"""One of each season: a thundercloud, a maple leaf come down and a bough hung with icicles (FigureFlora).

    python3 Tools/Build/season_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from weather_figures import billows
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def thundercloud():
    """A thundercloud: a great heap of cloud with a flat dark base, two jagged bolts of lightning coming down out of it, one forked, and slanting rain on both sides of the clear air between them."""
    f = Figure()
    base = 34.0
    heap = [(0, 0, 40, 38), (-44, 4, 30, 31), (44, 2, 32, 33), (-84, -2, 20, 24), (86, 0, 21, 25), (-22, 20, 24, 27), (24, 22, 24, 28), (-60, 20, 16, 20), (62, 20, 17, 21), (-20, -20, 34, 30), (26, -20, 36, 30), (-62, -18, 22, 24), (66, -18, 22, 24), (-112, 2, 12, 16), (114, 2, 12, 16), (6, 2, 72, 27), (-30, 0, 60, 24), (38, -2, 62, 24)]
    billows(f, [(A * x + B * z + UP * (base + y), float(s)) for x, z, y, s in heap], "cloud", size=11.4, flat=base, root=True)

    def bolt(pts, wide):
        """Straight flights of flat plates, each turning hard on the last; broad at the top, a point at the end."""
        total = sum(float(np.linalg.norm(q - p)) for p, q in zip(pts[:-1], pts[1:]))
        gone = 0.0
        for k, (p, q) in enumerate(zip(pts[:-1], pts[1:])):          # each flight a little behind or before the last, so the corners meet
            p, q = p + B * (3.0 if k % 2 else -3.0), q + B * (3.0 if k % 2 else -3.0)
            long = float(np.linalg.norm(q - p))
            m = max(1, round(long / 9.0))
            for s in range(m):
                w = wide * (1.0 - 0.80 * (gone + long * (s + 0.5) / m) / total)
                bar(f, p + (q - p) * s / m, p + (q - p) * (s + 1) / m, B, max(2.6, w), 4.4, "bolt", fill=0.97)
            gone += long

    def at(x, y, z=6.0):
        return A * x + UP * y + B * z
    bolt([at(-34, base - 3), at(-60, base - 42), at(-36, base - 53), at(-70, base - 98), at(-48, base - 109), at(-84, base - 164)], 15.0)
    bolt([at(38, base - 3, 0.0), at(62, base - 38, 0.0), at(42, base - 48, 0.0), at(74, base - 90, 0.0), at(56, base - 100, 0.0), at(82, base - 148, 0.0)], 13.0)
    bolt([at(78, base - 86, 6.0), at(104, base - 108, 3.0), at(96, base - 119, 0.0), at(122, base - 144, 0.0)], 8.0)
    for i in range(21):          # the rain, leaning
        x = (-118.0 + 9.6 * (i % 4)) if i < 12 else 100.0 + 9.6 * (i % 3)
        z = -16.0 + 14.0 * ((i * 5) % 3)
        for s in range(4 + (i * 7) % 4):
            f.plate(at(x - 3.4 * s, base - 9.0 - 12.0 * s, z), B, W.unit(UP + A * 0.28), (2.8, 2.2, 9.6), "rain")
    return f.finish(13.0, heart=ROOM)


def maple_leaf():
    """A maple leaf come down: five toothed points on a curling leaf as big as a boat, veins standing up along each point, the stalk bent round behind, and the hollow of it turned to you."""
    f = Figure()
    look = W.unit(NEAR * 0.90 + UP * 0.42 + RIGHT * 0.10)
    u = W.unit(RIGHT - look * float(RIGHT @ look))
    v = np.cross(look, u)
    v = v if float(v @ UP) > 0 else -v

    def lift(p):          # flat to curled: the tips come forward, like a cupped hand
        x, y = p
        r = math.hypot(x, y)
        return u * x * (1.0 - 0.0000045 * r * r) + v * y * (1.0 - 0.0000045 * r * r) + look * (0.0030 * r * r - 22.0 + 5.0 * math.sin(math.atan2(y, x) * 5.0) * r / 100.0)
    # the outline of half a leaf, from the notch where the stalk goes in, up to the tip
    half = [(0, -44), (10, -50), (30, -62), (52, -66), (47, -52), (62, -46), (50, -34), (66, -22), (92, -10), (124, 4), (104, 12), (110, 26), (88, 24), (84, 36), (62, 26), (46, 24), (48, 46), (54, 72), (40, 66), (34, 86), (24, 80), (18, 104), (0, 134)]
    edge = [(x, y) for x, y in half] + [(-x, y) for x, y in half[::-1][1:-1]]
    E = np.array(edge, float)

    def within(x, y):
        c = False
        j = len(E) - 1
        for i in range(len(E)):
            if (E[i][1] > y) != (E[j][1] > y) and x < (E[j][0] - E[i][0]) * (y - E[i][1]) / (E[j][1] - E[i][1]) + E[i][0]:
                c = not c
            j = i
        return c
    root = (0.0, -44.0)
    tips = [(0.0, 128.0), (118.0, 5.0), (-118.0, 5.0), (50.0, -62.0), (-50.0, -62.0)]

    def plate(x, y, dx, dy, wide, thick, long, part, up=0.0, first=False):
        c = lift((x, y))
        t = W.unit(lift((x + dx, y + dy)) - lift((x - dx, y - dy)))
        s = lift((x - dy, y + dx)) - lift((x + dy, y - dx))
        n = W.unit(np.cross(t, s))
        n = n if float(n @ look) > 0 else -n
        f.plate(c + n * up, n, t, (wide, thick, long), part, root=first)
    first = True
    for k, (tx, ty) in enumerate(tips):          # the five great veins
        x0, y0 = root
        long = math.hypot(tx - x0, ty - y0)
        dx, dy = (tx - x0) / long, (ty - y0) / long
        m = round(long / 9.0)
        for s in range(m):
            w = (s + 0.5) / m
            plate(x0 + (tx - x0) * w, y0 + (ty - y0) * w, dx, dy, 5.6 * (1.0 - 0.55 * w), 5.4, 8.8, "vein", up=1.6, first=first)
            first = False
        for s in range(2, m - 1, 2):          # and the side veins off them
            w = (s + 0.5) / m
            for e in (-1, 1):
                ex, ey = dx * 0.72 - dy * e * 0.70, dy * 0.72 + dx * e * 0.70
                for q in range(1, 6):
                    x, y = x0 + (tx - x0) * w + ex * 9.0 * q, y0 + (ty - y0) * w + ey * 9.0 * q
                    if not within(x + ex * 4.0, y + ey * 4.0):
                        break
                    plate(x, y, ex, ey, 2.8, 3.6, 8.2, "vein", up=1.0)
    step = 8.6
    for i in range(-16, 17):          # the blade
        for j in range(-9, 17):
            x, y = i * step, j * step + (step / 2 if i % 2 else 0.0)
            if within(x, y) and sum(within(x + a * 3.4, y + b * 3.4) for a in (-1, 1) for b in (-1, 1)) >= 3:
                plate(x, y, 0.0, 1.0, 8.0, 2.2, 8.0, "blade", up=-2.4)
    for i in range(len(E)):          # a rim, so the teeth are sharp
        p, q = E[i], E[(i + 1) % len(E)]
        long = float(np.linalg.norm(q - p))
        m = max(1, round(long / 9.4))
        d = (q - p) / long
        for s in range(m):
            c = p + (q - p) * (s + 0.5) / m
            plate(c[0], c[1], d[0], d[1], 3.6, 3.2, long / m * 0.96, "rim")
    b = lift(root)
    P, R = bent([b, b - v * 24.0 - look * 5.0, b - v * 54.0 + u * 7.0 - look * 2.0, b - v * 82.0 + u * 26.0 + look * 8.0], [4.6, 3.8, 3.4, 5.0], 8.0)
    lathe(f, P, R, 5, 2.4, "stalk")
    return f.finish(13.0, heart=ROOM)


def icicle_bough():
    """A bough after a thaw and a frost: a crooked branch with snow lying along the top of it and a long fringe of icicles underneath, deepest at the ends with a gap in the middle, and a few red berries left on the twigs."""
    f = Figure()
    way = [A * -132.0 + UP * 44.0, A * -84.0 + UP * 58.0, A * -30.0 + UP * 54.0 + B * 8.0, A * 28.0 + UP * 66.0 - B * 4.0, A * 84.0 + UP * 60.0, A * 134.0 + UP * 78.0]
    P, R = bent(way, [11.0, 10.0, 9.0, 8.0, 6.4, 3.4], 8.6)
    lathe(f, P, R, 7, 3.2, "bark", root=True)
    twigs = []
    for k, (i, z, up) in enumerate(((5, 1, 0.5), (9, -1, 0.8), (14, 1, 0.4), (19, -1, 0.7), (24, 1, 0.6))):
        d = W.unit(A * 0.7 + B * z * 0.9 + UP * up)
        run = [P[i], P[i] + d * 26.0, P[i] + d * 50.0 + UP * 5.0, P[i] + d * 68.0 + A * 8.0]
        Q, S = bent(run, [5.0, 4.0, 3.2, 2.2], 8.4)
        lathe(f, Q, S, 5, 2.4, "bark")
        twigs.append((Q, S))
        for q in range(4):          # berries at the end of it
            o = turned(q, 4, k)
            c = Q[-1] + o * 7.0 + UP * 3.0
            f.plate(c, W.unit(o + UP * 0.4), W.unit(np.cross(o, UP)), (6.4, 6.4, 6.4), "berry")
    for i in range(1, len(P) - 1):          # snow along the top
        t = W.unit(P[i + 1] - P[i - 1])
        for z in (-1, 0, 1):
            n = W.unit(UP + B * z * 0.7)
            f.plate(P[i] + n * (R[i] + 5.0 + (3.0 if z == 0 else 0.0) + 1.5 * math.sin(i * 1.3)), n, t, (9.0, 6.0, 9.0), "snow")

    def icicle(p, long, r):
        m = max(2, round(long / 8.6))
        pts = [p - UP * long * s / m + A * 1.2 * math.sin(s * 1.1 + long) for s in range(m + 1)]
        lathe(f, pts, [r * (1.0 - s / m) ** 0.75 * (1.0 + (0.09 if s % 2 else -0.03)) + 0.8 for s in range(m + 1)], max(4, round(r * 0.95)), 2.4, "ice")
    for i in range(1, len(P) - 1):          # the fringe
        x = float(P[i] @ A)
        gap = min(1.0, abs(x) / 62.0)
        long = (16.0 + 112.0 * gap ** 1.5) * (1.0, 0.42, 0.78, 0.30)[(i // 2) % 4]
        if i % 2:          # air between them
            continue
        icicle(P[i] - UP * (R[i] + 1.0) + B * 4.0 * math.sin(i * 2.4), long, 3.4 + 0.034 * long)
    for Q, S in twigs:
        for i in range(2, len(Q) - 1, 2):
            icicle(Q[i] - UP * (S[i] + 1.0), 18.0 + 13.0 * abs(math.sin(i * 1.9 + S[1])), 3.0)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Thundercloud": (thundercloud, "a great heap of cloud with a flat base, two jagged bolts coming down out of it, one forked, and slanting rain either side",
        "Count from the light to the noise. You did not get far. Each element is its own plant."),
    "MapleLeaf": (maple_leaf, "one five-pointed toothed leaf as big as a boat, curled like a cupped hand, veins standing up along each point and a bent stalk",
        "It let go when it was ready. Each element is its own plant."),
    "IcicleBough": (icicle_bough, "a crooked branch with snow along the top and a long fringe of icicles underneath, deepest at the ends with a gap in the middle, and berries on the twigs",
        "It is only dripping very, very slowly. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
