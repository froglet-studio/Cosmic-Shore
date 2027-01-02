#!/usr/bin/env python3
"""A caterpillar, a mole and a crocodile at work."""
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


def nothing_but_the_ribs():
    """How a caterpillar eats a leaf, in four pictures, two over two, the same leaf each time: whole, with the caterpillar at its edge; a scalloped bite out of one side; half of it gone; and nothing left but the rib and its veins, with a fat caterpillar on the stalk."""
    f = Figure()

    def leaf(cx, cy, keep):
        """A broad leaf standing on its stalk; keep(u, v) says which tiles are left, u up the leaf, v out from the rib."""
        L, W_ = 74.0, 25.0
        chain(f, ((cx - 3.0, cy - 46.0, 0.0), (cx, cy - 36.0, 0.0), (cx + 1.0, cy, 1.5), (cx, cy + 38.0, 0.0)), 3.6, 2.0, "rib", 3.4, 6.0)
        n = 11
        for i in range(n):
            q = (i + 0.5) / n
            w = W_ * math.sin(math.pi * min(1.0, 0.10 + 0.93 * q)) ** 0.75
            m = max(1, round(w / 6.4))
            for s in (-1.0, 1.0):
                for j in range(m):
                    v = (j + 0.5) / m
                    if not keep(q, s * v * w):
                        continue
                    f.plate(at(cx + s * (2.8 + v * w), cy - 34.0 + (L - 4.0) * q + 5.0 * v, 3.0 * v), W.unit(NEAR - RIGHT * s * 0.35), W.unit(at(0.25 * s, 1.0)), (w / m * 0.92, 2.6, L / n * 0.88), "blade")
        for i in range(5):                                               # the side veins
            y = cy - 26.0 + 13.0 * i
            r = (13.0, 19.0, 19.0, 15.0, 8.0)[i]
            for s in (-1.0, 1.0):
                if keep(-1.0, s * (i + 1)):
                    bar(f, at(cx + 2.0 * s, y, -2.6), at(cx + r * s, y + 0.7 * r, -2.6), 1.9, 1.9, "vein", 5.4)

    def grub(p, d, n, r, hump=0.0):
        """Rings in a row with small feet, the head last."""
        d = W.unit(d)
        e = W.unit(np.cross(NEAR, d))
        for i in range(n):
            c = p + d * r * 1.35 * i + e * hump * math.sin(math.pi * i / (n - 1))
            orb(f, float(c @ RIGHT), float(c @ UP), float(c @ NEAR), r * (0.86 if 0 < i < n - 1 else 0.74), "grub", 2.4)
        c = p + d * r * 1.35 * (n - 0.4)
        for s in (-1.0, 1.0):
            f.plate(c + e * 2.6 * s, NEAR, W.unit(d + e * 0.8 * s), (1.8, 1.8, 5.0), "feeler")
    X, Y = 47.0, 50.0
    leaf(-X, Y, lambda q, v: True)
    grub(at(-X + 31.0, Y - 28.0, 3.0), at(0.10, 1.0), 5, 5.2)
    bites = ((0.36, 27.0, 13.0), (0.56, 25.0, 12.0), (0.76, 23.0, 12.0))
    leaf(X, Y, lambda q, v: v < 0 or q < 0 or not any(math.hypot((q - a) * 74.0, v - b) < r for a, b, r in bites))
    grub(at(X + 17.0, Y - 34.0, 4.0), at(0.10, 1.0), 4, 5.6, 2.0)
    leaf(-X, -Y, lambda q, v: v < 0 and (q < 0 or q < 0.62 or v > -9.0) or (q >= 0 and q < 0.22))
    grub(at(-X + 14.0, -Y - 16.0, 4.0), at(0.0, 1.0), 6, 6.8, 3.0)
    leaf(X, -Y, lambda q, v: q < 0)
    grub(at(X + 13.0, -Y - 40.0, 5.0), at(0.12, 1.0), 6, 8.6, 4.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def hill_from_below():
    """How a mole makes a molehill, in two pictures, one over the other, the ground cut open: above, the mole swimming through the earth with its broad hands, its tunnel open behind it and the grass above untouched; below, the mole pushing a plug of soil up a shaft with its hands, and a cone of crumbs standing on the lawn."""
    f = Figure()
    st = 6.6

    def mole(cx, cy, tilt, k=1.0):
        c, s = math.cos(tilt), math.sin(tilt)
        w = lambda x, y, z=0.0: at(cx + k * (x * c - y * s), cy + k * (x * s + y * c), z)
        shell(f, w(-4.0, 0.0), W.unit(at(c, s)), W.unit(at(-s, c)), NEAR, 17.0 * k, 10.0 * k, 9.0 * k, 8, 11, "mole", thick=2.8)
        for i in range(3):                                               # a pointed pink nose
            f.plate(w(15.0 + 4.0 * i, -1.0), NEAR, W.unit(at(c, s)), ((8.0, 5.4, 3.0)[i] * k, (7.0, 5.0, 3.0)[i], 3.8 * k), "nose")
        for g in (-1.0, 1.0):
            for q in (-0.6, 0.6):
                bar(f, w(18.0, -1.0 + q * 2, 1.0 * g), w(20.0, 7.0 * q - 1.0, 6.0 * g), 1.3, 1.3, "whisker", 5.0)
            p = w(9.0, -5.0, 8.0 * g)                                    # the spade of a hand, turned out
            bar(f, p, w(12.0, -9.0, 11.0 * g), 5.4 * k, 4.4, "arm", 5.0)
            for j in range(5):
                a = -0.9 + 0.42 * j
                d = W.unit(at(c * math.cos(a) - s * math.sin(a), s * math.cos(a) + c * math.sin(a), 0.25 * g))
                q0 = w(13.0, -9.6, 11.5 * g)
                f.plate(q0 + d * 4.6, W.unit(NEAR * g + UP * 0.2), d, (3.8, 3.0, 7.0), "hand")
                f.plate(q0 + d * 11.4, W.unit(NEAR * g + UP * 0.2), d, (2.0, 2.2, 5.6), "claw")
        chain(f, ((float(w(-21.0, 1.0) @ RIGHT), float(w(-21.0, 1.0) @ UP), 0.0), (float(w(-28.0, 5.0) @ RIGHT), float(w(-28.0, 5.0) @ UP), 0.0)), 3.0, 2.0, "tail", 3.0, 5.0)

    def block(top, rows, gone, bare=()):
        for i in range(29):
            x = -95.0 + st * (i + 0.5)
            for j in range(rows):
                y = top - 3.0 - st * j
                if gone(x, y):
                    continue
                f.plate(at(x, y, 13.0), W.unit(NEAR + RIGHT * 0.16 * math.sin(3.1 * i + 1.7 * j)), UP, (st * 0.92, 5.0, st * 0.92), "earth")
                if j == rows - 1:
                    f.plate(at(x, y, -2.0), UP, RIGHT, (14.0, 4.0, st * 0.92), "earth")
            if any(abs(x - a) < b for a, b in bare):
                continue
            for z in (3.0, -9.0):
                f.plate(at(x, top + 1.6, z), UP, RIGHT, (10.8, 3.4, st * 0.92), "turf")
            f.plate(at(x + 1.5 * (-1) ** i, top + 7.0, 5.0 * (-1) ** i), NEAR, W.unit(at(0.25 * (-1) ** i, 1.0)), (1.9, 1.9, 7.6), "grass")
    T1 = 74.0
    yt = T1 - 28.0
    block(T1, 9, lambda x, y: (abs(y - yt) < 11.0 and x < 6.0) or (math.hypot((x - 26.0) / 1.9, y - yt) < 20.0))
    mole(20.0, yt + 2.0, 0.0, 1.32)
    T2 = -42.0
    yb = T2 - 28.0
    block(T2, 7, lambda x, y: (abs(y - yb) < 11.0 and x < 30.0) or (abs(x - 26.0) < 19.0 and y > yb - 11.0), bare=((26.0, 27.0),))
    mole(26.0, yb + 4.0, 1.45, 1.22)
    for i in range(6):                                                   # the hill, crumb on crumb
        r = 27.0 * (1.0 - i / 6.0) + 2.0
        m = max(3, round(TAU * r * 0.9 / 8.0))
        for j in range(m):
            a = TAU * (j + 0.5 * (i % 2)) / m
            o = at(math.cos(a), 0.0, 0.75 * math.sin(a))
            f.plate(at(26.0, T2 + 3.0 + 4.7 * i) + o * r, W.unit(at(math.cos(a), 0.9, math.sin(a)) + at(0.3 * math.sin(3 * j + i), 0.2 * math.cos(5 * j))), W.unit(at(-math.sin(a), 0.3 * (-1) ** j, math.cos(a))), (6.0, 4.6, 6.6), "crumb")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def only_a_log():
    """How a crocodile hunts, in two pictures, one over the other: above, a sheet of still water with nothing on it but two eyes, two nostrils and a row of bumps, the whole beast hanging underneath; below, the same crocodile burst up out of the water with its jaws wide open and splashes round it."""
    f = Figure()

    def water(y, hole):
        for g in range(4):
            z = 21.0 - 14.0 * g
            for i in range(29):
                x = -95.0 + 190.0 * (i + 0.5) / 29
                if hole(x, z):
                    continue
                f.plate(at(x, y + 0.7 * math.sin(0.4 * x + g), z), UP, RIGHT, (10.4, 2.4, 6.0), "water")
    S1 = 84.0
    low = ((-84.0, -10.0), (-60.0, -6.0), (-36.0, -3.0), (0.0, -3.0), (22.0, -4.0), (32.0, 0.0), (38.0, 5.0), (43.0, 0.0), (58.0, -3.0), (76.0, -2.0), (81.0, 3.0), (86.0, -4.0), (84.0, -10.0), (60.0, -13.0), (36.0, -15.0), (20.0, -22.0), (-6.0, -25.0), (-34.0, -21.0), (-58.0, -15.0))
    shape(f, low, 0.0, S1 - 1.0, 1.0, "croc", 13.0, 5.0, ((37.6, -1.0, 2.4),))
    for i in range(11):                                                  # the bumps that show
        x = -70.0 + 9.0 * i
        for g in (-1.0, 1.0):
            f.plate(at(x, S1 + 2.4, 5.0 * g), W.unit(NEAR * g + UP), UP, (5.0, 3.0, 5.4), "ridge")
    for x, a in ((8.0, -0.5), (-32.0, -0.35)):                           # legs hanging
        for g in (-1.0, 1.0):
            p = at(x, S1 - 18.0, 9.0 * g)
            q = p + at(-7.0 + 4.0 * g, -11.0, 4.0 * g)
            bar(f, p, q, 6.0, 4.6, "leg", 5.4)
            for j in range(3):
                bar(f, q, q + at(-5.0 + 5.0 * j, -6.4, 1.0 * g), 2.2, 2.2, "toe", 5.4)
    for g in (-1.0, 1.0):                                                # all that shows: eyes and nostrils
        orb(f, 38.0, S1 + 6.0, 7.0 * g, 4.4, "eye", 2.4)
        orb(f, 81.0, S1 + 4.0, 4.4 * g, 3.0, "nostril", 2.2)
    water(S1, lambda x, z: abs(z) < 12.0 and (30.0 < x < 45.0 or 74.0 < x < 88.0))
    S2 = -80.0
    c, s = math.cos(0.72), math.sin(0.72)
    up = lambda x, y: (x * c - y * s, x * s + y * c)
    body = ((-26.0, -15.0), (-22.0, 15.0), (4.0, 14.0), (20.0, 13.0), (28.0, 18.0), (34.0, 12.0), (36.0, 5.0), (32.0, -2.0), (28.0, -10.0), (12.0, -14.0))
    shape(f, tuple(up(x, y) for x, y in body), -63.0, S2 + 22.0, 1.0, "croc", 13.0, 5.0, (up(28.0, 11.6) + (2.6,),))
    base = at(-63.0, S2 + 22.0)
    for a0, L, side in ((1.02, 50.0, 1.0), (0.22, 52.0, -1.0)):           # the two jaws, wide apart, toothed inside
        r0 = up(33.0, 7.0 if side > 0 else -4.0)
        p = base + at(*r0)
        d = at(math.cos(a0), math.sin(a0))
        e = W.unit(np.cross(d, NEAR))                                    # towards the left of the way it points
        e = e if float(e @ UP) * side < 0 else -e                        # always into the mouth
        n = 9
        for i in range(n):
            q = (i + 0.5) / n
            w = 15.0 - 8.0 * q + (3.4 if i == n - 1 else 0.0)
            deep = 16.0 - 6.0 * q
            for g in (-1.0, 1.0):
                f.plate(p + d * L * q + NEAR * deep * 0.5 * g, NEAR * g, d, (w, 3.4, L / n * 0.92), "jaw")
                f.plate(p + d * L * q + e * (w * 0.5 + 3.2) + NEAR * deep * 0.44 * g, W.unit(NEAR * g + d * 0.1), e, (2.6, 2.4, 6.0 if i % 2 else 4.4), "tooth")
            f.plate(p + d * L * q - e * w * 0.5, -e, d, (deep * 0.9, 3.0, L / n * 0.92), "jaw")
    d = at(math.cos(1.02), math.sin(1.02))                               # an eye and a nostril knob on the upper jaw
    p = base + at(*up(33.0, 7.0))
    for q, rr in ((-2.0, 4.6), (47.0, 3.4)):
        c0 = p + d * q + at(-math.sin(1.02), math.cos(1.02)) * (11.0 if q < 0 else 7.6)
        orb(f, float(c0 @ RIGHT), float(c0 @ UP), 0.0, rr, "eye", 2.4)
    for i in range(5):
        x, y = up(-20.0 + 9.0 * i, 18.0)
        f.plate(base + at(x, y), NEAR, at(-s, c), (5.0, 5.0, 5.6), "ridge")
    for g in (-1.0, 1.0):                                                # forelegs flung out
        p = base + at(*up(8.0, -12.0)) + NEAR * 8.0 * g
        q = p + at(15.0, -3.0, 5.0 * g)
        bar(f, p, q, 6.0, 4.6, "leg", 5.4)
        for j in range(3):
            bar(f, q, q + at(6.0, 4.0 - 5.0 * j, 1.0 * g), 2.2, 2.2, "toe", 5.4)
    for i in range(3):                                                   # water torn open round it
        m = (15, 13, 11)[i]
        r = (26.0, 32.0, 39.0)[i]
        for j in range(m):
            a = TAU * (j + 0.5 * i) / m
            o = at(math.cos(a), 0.0, 0.6 * math.sin(a))
            f.plate(at(-74.0, S2 + 5.0 + 8.0 * i) + o * r, W.unit(at(math.cos(a), 0.0, math.sin(a))), W.unit(UP + o * 0.7), ((4.6, 3.4, 2.4)[i], 2.2, (8.4, 6.0, 4.0)[i]), "splash")
    water(S2, lambda x, z: math.hypot(x + 74.0, z / 0.6) < 25.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NothingButTheRibs": (nothing_but_the_ribs, "A caterpillar eating a leaf in four pictures: the leaf whole, bitten at one side, half gone, and nothing left but its ribs with a fat caterpillar beside them.", "It is building something, and this is the timber. Each element is its own plant."),
    "HillFromBelow": (hill_from_below, "A mole making a molehill in two pictures, the ground cut open: swimming through the earth on its broad hands, then pushing the soil up a shaft into a hill.", "It has never seen the hills it is famous for. Each element is its own plant."),
    "OnlyALog": (only_a_log, "A crocodile hunting in two pictures: only eyes, nostrils and bumps above still water, then burst up with its jaws wide open.", "The pond was quiet for an hour. That was the hour. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
