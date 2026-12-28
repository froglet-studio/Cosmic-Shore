#!/usr/bin/env python3
"""What an owl leaves, and how a spider flies."""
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


def last_nights_dinner():
    """An owl and what it leaves: above, an owl face on, upright on a bough, with a round face, two great ringed eyes and small ear tufts; below on the ground, a pellet broken open, and laid out in a row beside it the bones that were in it: a mouse's skull with its long front teeth, a leg bone, a row of ribs on a spine."""
    f = Figure()
    for i in range(13):
        f.plate(at(-84.0 + 14.0 * i, -100.0 + 1.0 * math.sin(2.0 * i)), NEAR, UP, (13.4, 58.0, 9.0), "ground")
    chain(f, ((-76.0, 24.0), (-30.0, 20.0), (20.0, 23.0), (66.0, 32.0)), 9.0, 6.0, "bough", 10.0, step=11.0)
    chain(f, ((40.0, 27.0), (60.0, 12.0)), 5.0, 3.0, "bough", 6.0, step=8.0)
    X = -20.0
    for m in range(9):                                                   # the owl's body, breast to you, narrowing to the tail
        x = 6.4 * (m - 4)
        q = x / 29.0
        lo = 30.0 + 9.0 * abs(q) ** 2 * 1.6
        hi = 66.0 - 4.0 * q * q
        f.plate(at(X + x, (lo + hi) / 2, -4.0), NEAR, UP, (6.2, 24.0 * math.sqrt(1.0 - 0.6 * q * q), hi - lo), "owl")
    for m in range(9):                                                   # its head, broad and round
        x = 6.8 * (m - 4)
        q = x / 31.0
        h = 40.0 * math.sqrt(max(0.0, 1.0 - q * q)) ** 0.8
        f.plate(at(X + x, 87.0, -4.0), NEAR, UP, (6.6, 26.0 * math.sqrt(1.0 - 0.6 * q * q), h), "head")
    for s in (-1.0, 1.0):
        f.plate(at(X + 20.0 * s, 108.0, -4.0), NEAR, W.unit(at(0.35 * s, 1.0)), (7.0, 6.0, 15.0), "tuft")
        for m in range(10):                                              # a ring round each eye
            a = TAU * m / 10
            d = at(math.cos(a), math.sin(a))
            f.plate(at(X + 12.4 * s, 88.0, 16.0) + d * 9.4, NEAR, W.unit(np.cross(NEAR, d)), (3.0, 4.0, 5.4), "ring")
        f.plate(at(X + 12.4 * s, 88.0, 17.0), NEAR, UP, (6.4, 5.0, 6.4), "eye")
        for m in range(4):                                               # a folded wing down each side
            f.plate(at(X + (31.0 - 1.4 * m) * s, 64.0 - 10.0 * m, 2.0), NEAR, W.unit(at(-0.12 * s, 1.0)), (7.0, 18.0, 9.6), "wing")
        for t in (-1.0, 0.0, 1.0):                                       # toes over the bough
            f.plate(at(X + 11.0 * s + 3.6 * t, 25.0, 9.0), NEAR, UP, (2.8, 5.0, 9.0), "toe")
    f.plate(at(X, 81.0, 17.0), NEAR, UP, (4.6, 6.0, 10.0), "beak")
    for m in range(3):
        f.plate(at(X + 7.0 * (m - 1), 9.0, -8.0), NEAR, UP, (6.4, 4.0, 18.0), "tailfeather")
    for m in range(8):                                                   # the pellet, a felt sausage, its near half open
        x = -78.0 + 5.6 * m
        r = 14.0 * math.sqrt(max(0.05, 1.0 - ((m - 3.5) / 4.2) ** 2))
        f.plate(at(x, -80.0, -10.0), NEAR, UP, (5.4, 12.0, 2.0 * r), "pellet")
        f.plate(at(x, -80.0 - 0.72 * r, 6.0), UP, RIGHT, (18.0, 4.0, 5.4), "pellet")
    for m, a in enumerate((0.6, -0.5, 0.9, -0.2)):                       # small bones sticking in the felt
        f.plate(at(-71.0 + 8.4 * m, -79.0 + 2.0 * (m % 2), 1.0), NEAR, W.unit(at(math.sin(a), math.cos(a))), (2.4, 3.0, 13.0), "bone")
    S = at(-18.0, -68.0, 8.0)                                            # the skull, side on
    for x, lo, hi in ((-10.0, -8.0, 7.0), (-4.8, -10.0, 10.0), (0.4, -10.0, 11.0), (5.6, 3.0, 10.0), (10.8, -5.0, 9.0), (16.0, -5.0, 6.5), (21.2, -5.0, 4.0)):
        f.plate(S + 1.5 * at(x, (lo + hi) / 2), NEAR, UP, (7.4, 16.0 if x < 8 else 10.0, 1.5 * (hi - lo)), "skull")
    f.plate(S + 1.5 * at(5.6, -7.0), NEAR, UP, (7.4, 14.0, 10.0), "skull")
    chain(f, ((14.0, -76.0), (17.0, -90.0)), 4.4, 3.0, "tooth", 3.6, step=6.0, z=8.0)
    for x, L in ((30.0, 30.0), (41.0, 25.0)):                            # two leg bones, knobs at both ends
        for k in range(2):
            f.plate(at(x, -72.0 + L * 0.5 * (k - 0.5), 8.0), NEAR, UP, (4.0, 4.4, L * 0.49), "bone")
        for g in (-1.0, 1.0):
            f.plate(at(x, -72.0 + g * (L / 2 + 2.0), 8.0), NEAR, UP, (8.4, 7.0, 5.4), "knob")
    for m in range(6):                                                   # a spine lying along the ground with its ribs up
        x = 53.0 + 6.6 * m
        f.plate(at(x, -89.0, 8.0), NEAR, RIGHT, (4.4, 5.0, 6.4), "spine")
        h = (24.0, 31.0, 34.0, 33.0, 28.0, 20.0)[m]
        f.plate(at(x + 1.0, -86.0 + h / 4, 8.0), NEAR, W.unit(at(0.12, 1.0)), (2.4, 3.0, h / 2), "rib")
        f.plate(at(x + 4.4, -86.0 + 0.72 * h, 8.0), NEAR, W.unit(at(0.5, 1.0)), (2.4, 3.0, h / 2), "rib")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def flies_without_wings():
    """How a spider flies: at the left a spider on tiptoe on the tip of a bent grass blade, its tail end lifted, letting out a fan of long silk threads that stream up on the wind; at the upper right another one already in the air, hanging with folded legs under its own fan of threads."""
    f = Figure()
    for i in range(12):
        f.plate(at(-84.0 + 14.0 * i, -106.0 + 1.0 * math.sin(2.0 * i)), NEAR, UP, (13.4, 44.0, 9.0), "ground")
    for x, h, b in ((-62.0, 40.0, -14.0), (-14.0, 34.0, 16.0), (14.0, 44.0, 12.0), (44.0, 30.0, 14.0), (64.0, 38.0, 12.0)):
        chain(f, ((x, -102.0), (x + 0.3 * b, -102.0 + 0.6 * h), (x + b, -102.0 + h)), 5.4, 2.6, "grass", 3.0, step=9.0, z=10.0 * math.sin(x))
    chain(f, ((-46.0, -102.0), (-46.0, -66.0), (-40.0, -34.0)), 6.4, 4.0, "grass", 4.4, step=9.0)
    def spider(x, y, legs, k, tilt):
        d = at(math.cos(tilt), math.sin(tilt))                          # from the head to the tail end
        for m, w in enumerate((8.0, 11.0, 10.0)):                        # the front part
            f.plate(at(x, y) + d * k * (-16.0 + 5.2 * m), NEAR, d, (w * k, w * k, 5.0 * k), "front")
        for m, w in enumerate((9.0, 15.0, 18.0, 18.0, 14.0, 7.0)):       # the round back part
            f.plate(at(x, y) + d * k * (1.6 + 5.2 * m), NEAR, d, (w * k, w * k, 5.0 * k), "back")
        for root, knee, foot in legs:                                    # eight legs: the four far ones a little behind and between the near ones
            for z, dx in ((7.0, 0.0), (-9.0, 7.0)):
                g = [(x + k * a, y + k * b) for a, b in (root, (knee[0] + dx, knee[1] + 0.4 * dx), foot)]
                chain(f, g, 2.8 * k, 2.0 * k, "leg", 2.4 * k, step=7.0, z=z * k)
        return at(x, y) + d * k * 31.0
    S = spider(-40.0, 2.0, (((-12.0, -8.0), (-38.0, 2.0), (-10.0, -36.0)), ((-9.0, -8.0), (-24.0, -12.0), (-4.0, -36.0)), ((-3.0, -6.0), (10.0, -14.0), (3.0, -36.0)), ((1.0, -4.0), (27.0, -2.0), (9.0, -36.0))), 1.0, 1.0)
    T = spider(48.0, 14.0, (((-12.0, -8.0), (-34.0, -4.0), (-30.0, -24.0)), ((-9.0, -10.0), (-21.0, -22.0), (-13.0, -36.0)), ((-3.0, -8.0), (8.0, -22.0), (2.0, -36.0)), ((1.0, -5.0), (24.0, -8.0), (22.0, -27.0))), 0.9, 1.05)
    for P, n, top in ((S, 4, 62.0), (T, 4, 62.0)):                       # the silk, a fan of long thin threads
        for j in range(n):
            a = 0.12 + 0.26 * j if P is S else -0.1 + 0.24 * j
            q = []
            for m in range(8):
                L = 6.0 + (top / 7.0) * m
                aa = a + 0.05 * math.sin(1.3 * m)
                q.append((float(np.dot(P, RIGHT)) + L * math.sin(aa), float(np.dot(P, UP)) + L * math.cos(aa)))
            chain(f, q, 1.9, 1.5, "silk", 1.9, step=9.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LastNightsDinner": (last_nights_dinner, "An owl on its bough, and below it a pellet broken open with a mouse's skull, leg bones and ribs laid out.", "It keeps the good part and hands back the rest. Each element is its own plant."),
    "FliesWithoutWings": (flies_without_wings, "A spider on tiptoe on a grass blade letting out silk to the wind, and another already flying under its threads.", "It has crossed oceans this way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
