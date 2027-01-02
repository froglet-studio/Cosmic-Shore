#!/usr/bin/env python3
"""From the kitchen table: an olive sprig, tomatoes on the vine, radishes, garlic and pears (FigureFlora).

    python3 Tools/Build/bowl_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

None of them needs ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from market_figures import bent, blade
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np
X, FACE = polar(1.0, 0.0), -polar(1.0, math.pi / 2)          # across the picture, and out of it


def globe(f, c, axis, r, long, n, part, rows=6, door=0):
    """A whole round fruit of staves: r across, long from end to end along axis; `door` rows left out at the foot let a vessel in."""
    P, R = [], []
    for k in range(rows + 1):
        s = -1.0 + 2.0 * k / rows
        t = s * math.pi / 2 * 0.90
        P.append(c + axis * (long / 2 * math.sin(t)))
        R.append(r * math.cos(t))
    lathe(f, P, R, n, 2.2, part, 0.95, skip=lambda k, i: k < door)


def olive():
    """An olive sprig: a thin arching twig, stiff narrow leaves in pairs, and fat smooth olives on short stalks, the greatest open below round the crystal."""
    f = Figure()
    back = -FACE * 8.0
    twig = [back - X * 104.0 - UP * 6.0, back - X * 60.0 + UP * 22.0, back - X * 10.0 + UP * 42.0, back + X * 44.0 + UP * 44.0, back + X * 92.0 + UP * 26.0, back + X * 128.0 - UP * 2.0]
    P, r = bent(twig, [4.6, 4.2, 3.6, 3.0, 2.4, 1.6])
    lathe(f, P, r, 6, 2.0, "twig", root=True)
    for k in range(2, len(P) - 1, 3):          # leaves, a pair at each knot
        d = W.unit(P[k + 1] - P[k])
        up = W.unit(np.cross(FACE, d)) if float(np.dot(np.cross(FACE, d), UP)) > 0 else -W.unit(np.cross(FACE, d))
        long = 50.0 - 12.0 * k / len(P)
        blade(f, P[k] + up * 3.0, W.unit(d * 0.62 + up * 0.78 + FACE * 0.15), W.unit(FACE + up * 0.1), long, 4.8, 8, 0.10)
        if k % 2 == 0 or k > 12:
            blade(f, P[k] - up * 3.0, W.unit(d * 0.70 - up * 0.70 + FACE * 0.30), W.unit(FACE - up * 0.1), long * 0.86, 4.6, 7, 0.10)
    blade(f, P[-1], W.unit(P[-1] - P[-2]), FACE, 40.0, 5.6, 5, 0.1)
    tilt = W.unit(UP + X * 0.12)
    globe(f, tilt * 0.0, tilt, 25.0, 66.0, 18, "olive", 8, door=2)
    top = min(P, key=lambda p: float(np.linalg.norm(p - UP * 44.0)))
    lathe(f, *bent([tilt * 31.0, top - UP * 3.0], [2.0, 2.0], 7.0), 5, 1.6, "stalk")
    for x, drop, big in ((-58.0, 30.0, 19.0), (-34.0, 58.0, 16.0), (44.0, 34.0, 20.0), (70.0, 48.0, 17.0), (100.0, 30.0, 15.0)):
        p = min(P, key=lambda p: abs(float(np.dot(p, X)) - x))
        c = p - UP * (drop + big) + FACE * (4.0 if big > 17 else -6.0)
        ax = W.unit(p - c)
        lathe(f, *bent([p - UP * 2.0, c + ax * big * 1.22], [1.6, 1.6], 7.0), 5, 1.5, "stalk")
        globe(f, c, ax, big, big * 2.6, 14, "olive", 7)
    return f.finish(12.0, heart=ROOM)


def tomato():
    """Tomatoes on the vine: one zigzag stem with a knuckle at every fruit, six globes, and on each a green star of five long points."""
    f = Figure()

    def fruit(c, ax, r, big=False):
        shape = np.array(((-0.78, 0.14), (-0.72, 0.50), (-0.50, 0.82), (-0.16, 0.99), (0.20, 0.99), (0.52, 0.80), (0.68, 0.50), (0.66, 0.14))) * r
        walk = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(shape, axis=0), axis=1))]          # along the skin, not along the axis
        even = np.linspace(0.0, walk[-1], round(walk[-1] / 9.0) + 1)
        P, R = [c + ax * h for h in np.interp(even, walk, shape[:, 0])], np.interp(even, walk, shape[:, 1])
        lathe(f, P, R, 22 if big else 18, 2.4, "fruit", 0.95, skip=lambda k, i: big and k < 3)          # the greatest is open below, so a vessel can reach the crystal
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        for i in range(5):          # the star, lying broad on the shoulders
            o = u * math.cos(i * TAU / 5 + 0.3) + v * math.sin(i * TAU / 5 + 0.3)
            line = [c + ax * r * 0.74 + o * r * 0.10, c + ax * r * 0.80 + o * r * 0.42, c + ax * r * 0.66 + o * r * 0.76, c + ax * r * 0.46 + o * r * 1.02, c + ax * r * 0.50 + o * r * 1.20]
            for k, w in enumerate((6.4, 8.4, 6.2, 3.0)):
                bar(f, line[k], line[k + 1], ax, w * r / 34.0 * 1.25, 2.0, "star")
    back = -FACE * 30.0
    stem = [back + UP * 118.0 - X * 34.0, back + UP * 84.0 - X * 4.0, back + UP * 50.0 + X * 12.0, back + UP * 8.0 + X * 2.0, back - UP * 40.0 + X * 14.0, back - UP * 84.0 + X * 4.0, back - UP * 112.0 + X * 12.0]
    P, r = bent(stem, [5.2, 5.0, 4.6, 4.2, 3.6, 3.0, 2.4])
    lathe(f, P, r, 6, 2.0, "stem", root=True)
    at = lambda h: min(P, key=lambda p: abs(float(np.dot(p, UP)) - h))
    for h, c, ax, size in ((62.0, FACE * 0.0 - UP * 2.0, W.unit(UP + X * 0.1 + FACE * 0.25), 38.0), (60.0, X * 68.0 + UP * 42.0 - FACE * 16.0, W.unit(UP - X * 0.45 + FACE * 0.3), 31.0),
                         (52.0, -X * 66.0 + UP * 38.0 - FACE * 16.0, W.unit(UP + X * 0.45 + FACE * 0.3), 32.0), (-8.0, X * 62.0 - UP * 38.0 - FACE * 16.0, W.unit(UP - X * 0.45 + FACE * 0.3), 30.0),
                         (-34.0, -X * 44.0 - UP * 60.0 - FACE * 14.0, W.unit(UP + X * 0.5 + FACE * 0.3), 27.0), (-78.0, X * 42.0 - UP * 104.0 - FACE * 12.0, W.unit(UP - X * 0.4 + FACE * 0.3), 21.0)):
        g, t = at(h), c + ax * size * 0.66
        knee = (g + t) / 2 + UP * 9.0
        lathe(f, *bent([g + W.unit(knee - g) * 7.0, knee, t], [2.8, 3.8, 2.6], 8.0), 5, 1.8, "stem")          # before the fruit: the later prism yields
        fruit(c, ax, size, size > 35)
    return f.finish(12.0, heart=ROOM)


def rind(f, c, ax, shape, n, part, lobes=0, deep=0.0, door=None, row=8.6, turn=0.0):
    """A fruit's skin from its outline: shape is (along the axis, out from it) from one end to the other, evened out along
    the skin. With `lobes` it swells between that many grooves, the first at `turn`. Staves that face `door` are left out where the fruit
    is widest, so a vessel can come in that way and nothing shows from below."""
    shape = np.array(shape, float)
    walk = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(shape, axis=0), axis=1))]
    even = np.linspace(0.0, walk[-1], max(2, round(walk[-1] / row)) + 1)
    H, R = np.interp(even, walk, shape[:, 0]), np.interp(even, walk, shape[:, 1])
    u = W.unit(FACE - ax * float(np.dot(FACE, ax)))
    v = np.cross(ax, u)
    swell = lambda a: 1.0 - deep * (1.0 - abs(math.sin(lobes * (a - turn) / 2.0))) ** 2 if lobes else 1.0
    way = lambda a: u * math.cos(a) + v * math.sin(a)
    for k in range(len(H) - 1):
        for i in range(n):
            a = (i + 0.5) * TAU / n
            o = way(a)
            r = swell(a) * (R[k] + R[k + 1]) / 2
            if door is not None and r > 0.74 * max(R) and float(np.dot(o, door)) > 0.80:
                continue
            p, q = (c + ax * H[j] + o * (R[j] * swell(a)) for j in (k, k + 1))
            slope = W.unit(np.cross(np.cross(q - p, o), q - p))
            bar(f, p, q, slope if float(np.dot(slope, o)) > 0 else -slope, max(1.4, TAU * r / n * 0.94), 2.4, part, fill=0.95)


def radish():
    """A bunch of radishes: round roots side by side, each running out below into one long thin tail, tied by their stalks under a sheaf of ragged leaves."""
    f = Figure()
    tie = UP * 66.0 - FACE * 14.0
    for x, y, z, r, lean in ((0.0, 0.0, 0.0, 30.0, 0.0), (-52.0, 6.0, -16.0, 24.0, -0.30), (52.0, 4.0, -18.0, 25.0, 0.32), (27.0, -8.0, -56.0, 23.0, 0.12), (-28.0, -4.0, -54.0, 24.0, -0.12)):
        c = X * x + UP * y + FACE * z
        ax = W.unit(UP - X * lean)
        top = c + ax * r * 0.92
        lathe(f, *bent([top, (top + tie) / 2 - X * lean * 6.0, tie + X * x * 0.10 + FACE * z * 0.08], [3.4, 2.8, 2.6], 8.0), 5, 1.8, "stalk", root=r > 28)
        end = c - ax * r * 0.96
        tail = [end, end - ax * r * 0.7 + X * 2.0, end - ax * r * 1.5 - X * 3.0, end - ax * r * 2.3 + X * (4.0 + 8.0 * lean)]
        lathe(f, *bent(tail, [4.6, 2.2, 1.4, 0.9], 8.0), 4, 1.5, "tail")
        rind(f, c, ax, ((0.94 * r, 0.12 * r), (0.90 * r, 0.42 * r), (0.62 * r, 0.80 * r), (0.10 * r, 1.0 * r), (-0.36 * r, 0.90 * r), (-0.74 * r, 0.56 * r), (-0.98 * r, 0.14 * r)),
             20 if r > 28 else 16, "root", door=-FACE if r > 28 else None)
    lathe(f, [tie - UP * 5.0, tie + UP * 5.0], [9.0, 9.0], 9, 2.6, "tie")
    for k in range(7):          # the leaves, one broad blade each with a ragged edge
        a = (k - 3) * 0.30
        out = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * (0.16 if k % 2 else -0.22))
        p = tie + UP * 5.0 + X * 2.2 * (k - 3)
        bar(f, p, p + out * 12.0, FACE, 3.0, 2.6, "stalk")
        bar(f, p + out * 12.0, p + out * 24.0, FACE, 2.8, 2.4, "stalk")
        blade(f, p + out * 24.0, out, W.unit(FACE + UP * 0.1), 74.0 - 5.0 * abs(k - 3), 13.0, 8, 0.25 * (1 if k % 2 else -0.6), wave=0.16)
    return f.finish(12.0, heart=ROOM)


def garlic():
    """A bulb of garlic: fat cloves side by side under one papery skin, drawn up into a long neck, a beard of roots below, and two loose cloves beside it."""
    f = Figure()
    bulb = ((-34.0, 13.0), (-35.0, 26.0), (-27.0, 42.0), (-10.0, 51.0), (8.0, 47.0), (24.0, 34.0), (36.0, 20.0), (46.0, 12.0), (60.0, 8.0), (80.0, 6.6), (98.0, 7.6))
    lathe(f, [-UP * 35.0, -UP * 40.0], [13.0, 11.0], 10, 2.4, "plate", root=True)
    for i in range(22):          # the beard
        a = i * W.GOLDEN
        r = 11.0 * math.sqrt((i + 0.5) / 22)
        p = polar(r, a, -39.0)
        d = W.unit(polar(0.55 * r / 11.0 + 0.1, a, -1.0))
        for k in range(3):
            q = p + d * 8.0
            bar(f, p, q, polar(1.0, a), 1.5, 1.4, "beard", root=False)
            p, d = q, W.unit(d + polar(0.24, a + 1.2 * (k % 2 * 2 - 1)))
    rind(f, UP * 0.0, UP, bulb, 32, "skin", lobes=8, deep=0.26, door=-FACE)
    for x, z, turn in ((73.0, 14.0, 0.5), (-74.0, 6.0, -0.75)):          # loose cloves: a fat crescent with one sharp end
        ax = W.unit(X * math.sin(turn) + UP * math.cos(turn))
        c = X * x - UP * 22.0 + FACE * z
        rind(f, c, ax, ((-22.0, 4.0), (-20.0, 10.0), (-8.0, 15.0), (6.0, 13.0), (18.0, 7.0), (30.0, 1.6)), 12, "skin")
        side = math.copysign(1.0, x)
        for a, b in ((38.0, 46.0), (46.0, 53.0), (53.0, 60.0)):          # a shred of skin still holds it
            bar(f, X * side * a - UP * 24.0 + FACE * z * a / 74.0, X * side * b - UP * 24.0 + FACE * z * b / 74.0, UP, 2.4, 1.6, "thread")
    return f.finish(12.0, heart=ROOM)


def pear():
    """Pears on the bough: a broad foot drawn up into a narrow shoulder, a thin curved stalk, a dry star at the foot, and glossy pointed leaves."""
    f = Figure()
    back = -FACE * 10.0
    twig = [back - X * 88.0 + UP * 74.0, back - X * 44.0 + UP * 88.0, back + UP * 92.0, back + X * 46.0 + UP * 90.0, back + X * 92.0 + UP * 100.0]
    P, r = bent(twig, [6.0, 5.4, 5.0, 4.2, 3.0])
    lathe(f, P, r, 6, 2.2, "bough", root=True)
    at = lambda x: min(P, key=lambda p: abs(float(np.dot(p, X)) - x))
    for x, c, lean, s in ((-4.0, UP * 0.0, 0.05, 1.0), (62.0, X * 74.0 + UP * 16.0 - FACE * 14.0, -0.16, 0.80), (-58.0, -X * 72.0 + UP * 10.0 - FACE * 12.0, 0.14, 0.74)):
        ax = W.unit(UP + X * lean)
        top = c + ax * 58.0 * s
        g = at(x) - UP * 5.0
        lathe(f, *bent([g, (g + top) / 2 + X * 5.0, top], [2.4, 1.9, 2.2], 7.5), 5, 1.6, "stalk")
        body = ((58.0, 5.0), (56.0, 11.0), (46.0, 15.0), (32.0, 18.0), (18.0, 25.0), (4.0, 35.0), (-10.0, 40.0), (-24.0, 37.0), (-35.0, 26.0), (-39.0, 13.0), (-36.0, 6.0))
        rind(f, c, ax, [(h * s, w * s) for h, w in body], 22 if s == 1.0 else 18, "skin", door=-FACE if s == 1.0 else None)
        for i in range(5):          # the dry star at the foot
            o = X * math.cos(i * TAU / 5) + FACE * math.sin(i * TAU / 5)
            bar(f, c - ax * 37.0 * s + o * 5.0 * s, c - ax * 43.0 * s + o * 10.0 * s, UP, 3.2, 1.8, "star")
    for x, a, long in ((-78.0, -0.70, 46.0), (-34.0, -0.30, 50.0), (18.0, 0.25, 52.0), (44.0, -0.15, 44.0), (84.0, 0.75, 46.0), (24.0, 2.30, 40.0), (-30.0, -2.40, 38.0)):
        d = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * 0.25)
        p = at(x) + d * 4.0
        bar(f, p, p + d * 9.0, FACE, 2.0, 1.8, "stalk")
        blade(f, p + d * 9.0, d, W.unit(FACE + UP * 0.2), long, 13.0, 6, 0.2)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Olive": (olive, "an arching sprig of stiff narrow leaves in pairs, fat smooth olives hanging on short stalks, the greatest open below round the crystal",
        "Nobody has ever enjoyed one straight off the tree. Somebody tried again with salt, and we have been grateful for six thousand years. Each element is its own plant."),
    "Tomato": (tomato, "tomatoes on the vine: a stem with a knuckle at every fruit, round globes each under a green star of five long points, the greatest open below round the crystal",
        "Snap the stem and smell your fingers. That is the smell people think is the tomato. Each element is its own plant."),
    "Radish": (radish, "a bunch of round roots each running out into one long thin tail, tied by the stalks under a sheaf of ragged leaves",
        "Four weeks from seed to supper, which makes it the only vegetable a six-year-old will wait for. It bites back. Each element is its own plant."),
    "Garlic": (garlic, "a bulb of fat cloves under one papery skin drawn up into a neck, a beard of roots below, two loose cloves beside it",
        "Leave it in the ground and every clove becomes a bulb of its own. Leave it in the kitchen and it tries anyway. Each element is its own plant."),
    "Pear": (pear, "pears on the bough, broad at the foot and narrow at the shoulder, on thin curved stalks among pointed leaves",
        "It ripens from the inside out, and only once it has been picked. For about ten minutes it is perfect. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
