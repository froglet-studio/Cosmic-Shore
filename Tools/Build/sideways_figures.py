#!/usr/bin/env python3
"""A wasp with a drill, and a snake that goes sideways."""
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


DX = 49.0                                                               # where the drill goes down


def straight_through_the_wood():
    """An ichneumon wasp drilling into a log: the log lying on its side and cut open to show a winding tunnel with a fat ringed grub in it, and on top of the log the wasp, side on, long thin waisted body arched high, two netted wings swept back, long feelers, and a drill longer than itself going straight down through the wood into the tunnel to the grub."""
    f = Figure()
    room = tuple((x, -51.0, 14.0) for x in (34.0, 43.0, 52.0, 61.0, 68.0))
    log = ((-98, -72), (-98, -18), (-90, -14), (96, -14), (98, -22), (92, -44), (98, -70), (90, -78), (-88, -78))
    tunnel = [(-70.0, -56.0), (-54.0, -48.0), (-38.0, -46.0), (-22.0, -50.0), (-6.0, -54.0), (10.0, -52.0), (26.0, -46.0), (42.0, -44.0), (58.0, -50.0)]
    holes = tuple((x, y, 10.0) for x, y in tunnel) + tuple((0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]), 10.0) for a, b in zip(tunnel, tunnel[1:])) + tuple((DX, y, 4.4) for y in (-18.0, -24.0, -30.0, -36.0, -42.0))
    shape(f, log, 0.0, 0.0, 1.0, "wood", 9.0, 5.2, holes + room, 1.0)
    for i in range(23):
        f.plate(at(-92.0 + 8.3 * i, -10.6, 0.0), UP, RIGHT, (24.0, 4.0, 7.9), "bark")
        f.plate(at(-92.0 + 8.3 * i, -81.4, 0.0), UP, RIGHT, (24.0, 4.0, 7.9), "bark")
    for i in range(9):                                                   # the grub, ring by ring
        x = DX - 14.0 + 6.2 * i
        y = -53.0 + 3.0 * math.sin(0.6 * i)
        r = 7.4 if i else 5.6
        for k in range(6):
            a = 2.0 * math.pi * k / 6
            o = at(0.0, math.cos(a), math.sin(a))
            f.plate(at(x, y) + o * r, o, RIGHT, (6.4, 2.6, 4.6), "grub" if i else "grubhead")
    # the wasp, head to the left; its tail stands high and the drill hangs from the end of it
    chest = ((-34, 22), (-30, 30), (-20, 33), (-10, 29), (-8, 20), (-14, 14), (-26, 14))
    shape(f, chest, 4.0, 0.0, 1.0, "wasp", 6.0, 4.0, (), 1.0)
    head = ((-46, 20), (-43, 28), (-36, 29), (-33, 22), (-37, 15), (-43, 14))
    shape(f, head, 4.0, 0.0, 1.0, "wasp", 5.0, 3.8, ((-41.0, 22.0, 2.0),), 1.0)
    chain(f, ((-6.0, 26.0, 0.0), (2.0, 36.0, 0.0), (12.0, 50.0, 0.0), (26.0, 58.0, 0.0), (40.0, 56.0, 0.0), (49.0, 46.0, 0.0)), 3.4, 9.0, "belly", 7.0, 5.0)
    bar(f, at(DX, 46.0), at(DX, -44.0), 3.0, 3.0, "drill", 7.0)
    for s in (-1.0, 1.0):                                                # the sheaths, thrown up in a loop behind
        chain(f, ((52.0, 46.0, 3.0 * s), (66.0, 56.0, 6.0 * s), (76.0, 48.0, 7.0 * s), (78.0, 32.0, 7.0 * s)), 2.0, 1.8, "sheath", 2.0, 6.0)
        chain(f, ((-39.0, 28.0, 2.0 * s), (-50.0, 42.0, 6.0 * s), (-66.0, 46.0, 10.0 * s), (-80.0, 38.0, 12.0 * s)), 2.2, 1.8, "feeler", 2.2, 5.6)
        for x, dx in ((-24.0, -22.0), (-16.0, 2.0), (-9.0, 24.0)):       # legs, long and bent
            chain(f, ((x + 2.0, 15.0, 5.0 * s), (x + 0.5 * dx + 1.0, 22.0, 11.0 * s), (x + dx, 4.0, 13.0 * s), (x + dx + 0.12 * dx, -7.0, 12.0 * s)), 3.6, 2.2, "leg", 3.4, 5.4)
        for (x0, y0), (x1, y1), w in (((-18.0, 35.0), (-30.0, 98.0), 13.0), ((-12.0, 34.0), (-2.0, 84.0), 8.0)):    # wings
            a, b = at(x0, y0, 4.0 * s), at(x1, y1, 26.0 * s)
            d = W.unit(b - a); n = W.unit(np.cross(d, at(1.0, 0.1, 0.2 * s))); e = np.cross(n, d)
            L = float(np.linalg.norm(b - a))
            for q in (-0.5, 0.5):
                for i in range(int(L / 7.4)):
                    u = (i + 0.5) / int(L / 7.4)
                    f.plate(a + (b - a) * u + e * (q * w * (0.35 + 0.75 * math.sin(math.pi * min(1.0, 0.12 + 0.8 * u)))), n, d, (2.4, 2.2, 7.0), "wing")
            for i in range(int(L / 11.0)):
                u = (i + 0.7) / int(L / 11.0)
                ww = w * (0.35 + 0.75 * math.sin(math.pi * min(1.0, 0.12 + 0.8 * u)))
                f.plate(a + (b - a) * min(u, 0.99), n, e, (2.0, 2.0, ww - 2.6), "wing")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def nothing_touches_but_twice():
    """A sidewinder crossing a slope of sand, seen from above: the snake in two wide loops thrown up the slope, a flat three-cornered head with a small horn over each eye looking the way it goes, and behind it the marks it left, three straight slanting bars side by side, each bent over in a hook at its end, on sand with a few ripples."""
    f = Figure()
    for j in range(5):                                                   # ripples, few and broken
        y = -96.0 + 48.0 * j
        for i in range(20):
            x = -95.0 + 10.0 * i
            yy = y + 4.0 * math.sin(0.07 * x + 0.8 * j)
            if (i + 3 * j) % 7 == 0 or any(abs((x - bx) - 0.36 * yy) < 9.0 and -66.0 < yy < 66.0 for bx in (-84.0, -58.0, -32.0)):
                continue
            f.plate(at(x, yy, -14.0), NEAR, RIGHT, (3.0, 4.0, 9.4), "ripple")
    for bx in (-84.0, -58.0, -32.0):                                     # the marks: bars that lean, a hook at the end
        chain(f, ((bx - 24.0, -60.0, -12.0), (bx - 13.0, -34.0, -12.0), (bx - 4.0, -6.0, -12.0), (bx + 8.0, 22.0, -12.0), (bx + 14.0, 42.0, -12.0), (bx + 21.0, 52.0, -12.0), (bx + 30.0, 50.0, -12.0), (bx + 33.0, 41.0, -12.0)), 4.0, 7.0, "track", 4.0, 5.6)
    P = []                                                               # the snake itself, thick in the middle
    ctrl = [(4.0, -78.0), (14.0, -84.0), (24.0, -74.0), (24.0, -52.0), (22.0, -26.0), (24.0, 0.0), (32.0, 24.0), (44.0, 38.0), (56.0, 32.0), (60.0, 12.0), (58.0, -14.0), (60.0, -38.0), (70.0, -52.0), (82.0, -44.0), (86.0, -22.0), (86.0, 4.0), (88.0, 28.0)]
    for i in range(len(ctrl) - 1):
        p0, p1, p2, p3 = (np.array(ctrl[max(0, min(len(ctrl) - 1, k))]) for k in (i - 1, i, i + 1, i + 2))
        for u in np.linspace(0.0, 1.0, 5)[:-1]:
            P.append(0.5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    P.append(np.array(ctrl[-1]))
    S = [0.0]
    for a, b in zip(P, P[1:]):
        S.append(S[-1] + float(np.linalg.norm(b - a)))
    n = int(S[-1] / 6.0)
    for i in range(n):
        s = S[-1] * (i + 0.5) / n
        x, y = np.interp(s, S, [p[0] for p in P]), np.interp(s, S, [p[1] for p in P])
        x1, y1 = np.interp(s + 1.0, S, [p[0] for p in P]), np.interp(s + 1.0, S, [p[1] for p in P])
        d = W.unit(at(float(x1 - x) + 1e-6, float(y1 - y)))
        e = np.cross(NEAR, d)
        w = 3.0 + 9.0 * min(1.0, 3.2 * i / n) * (1.0 if i < 0.9 * n else 0.72)
        for q in (-1.0, 1.0):
            f.plate(at(float(x), float(y), 2.0) + e * (0.27 * w * q), W.unit(NEAR + e * (0.6 * q)), d, (0.56 * w, 5.0, 5.7), "snake")
        if i % 4 == 2 and i > 4:
            f.plate(at(float(x), float(y), 7.4), NEAR, d, (0.6 * w, 2.4, 5.0), "saddle")
    head = ((83, 28), (73, 33), (72, 41), (79, 53), (84, 63), (94, 63), (99, 53), (106, 41), (105, 33), (95, 28))
    shape(f, head, 0.0, 0.0, 1.0, "head", 4.0, 4.0, ((80.5, 44.0, 2.4), (97.5, 44.0, 2.4)), 1.0)
    for s in (-1.0, 1.0):
        f.plate(at(89.0 + 11.0 * s, 48.0, 9.0), NEAR, W.unit(at(0.9 * s, 1.0)), (3.4, 5.0, 8.0), "horn")
        bar(f, at(89.0, 74.0), at(89.0 + 5.0 * s, 81.0), 1.8, 2.4, "tongue", 5.0)
    bar(f, at(89.0, 64.0), at(89.0, 74.0), 1.8, 2.4, "tongue", 5.0)
    for i in range(4):                                                   # the rattle
        f.plate(at(1.0 - 4.4 * i, -75.0 + 3.6 * i, 2.0), NEAR, W.unit(at(-4.4, 3.6)), (6.4 - 0.7 * i, 6.0, 4.4), "rattle")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StraightThroughTheWood": (straight_through_the_wood, "An ichneumon wasp on a log, its long drill going down through the wood to a grub in its tunnel.", "It heard somebody chewing. Each element is its own plant."),
    "NothingTouchesButTwice": (nothing_touches_but_twice, "A sidewinder crossing rippled sand, with the slanting marks it left behind it.", "The sand is hot, so it writes and moves on. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
