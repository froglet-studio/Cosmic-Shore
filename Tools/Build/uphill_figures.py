#!/usr/bin/env python3
"""Up and down: a salmon at the falls, an ant lion's pit."""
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


def against_the_stairs():
    """A salmon going up a waterfall, caught four times on one bow: waiting nose up in the pool, bursting out of the foam, bent hard over at the top of its leap in front of the falling water, and sliding away into the smooth river above."""
    f = Figure()
    LO, HI = -58.0, 26.0
    E = 34.0                                                      # where the ledge stands

    def salmon(cx, cy, turn, bend, k=1.0):
        """Side on. turn: which way it heads; bend: how its back is bowed."""
        def way(q):
            a = turn + bend * (0.5 - q)
            return at(cx, cy) + at(math.cos((turn + a) / 2), math.sin((turn + a) / 2)) * 60.0 * k * (0.5 - q) + at(-math.sin(turn), math.cos(turn)) * (-bend) * 26.0 * k * (0.5 - q) ** 2 * 2.0
        def head(q):
            return W.unit(way(q - 0.02) - way(q + 0.02))
        qs = [0.0, 0.05, 0.14, 0.32, 0.55, 0.78, 0.90]
        w = [1.4, 3.6, 5.6, 7.4, 6.6, 3.8, 2.4]
        u_ = lambda q: (lambda h: at(-float(h @ UP), float(h @ RIGHT)) if math.cos(turn) >= -0.05 else at(float(h @ UP), -float(h @ RIGHT)))(head(q))
        for z in (-1.0, 1.0):
            e = way(0.09) + u_(0.09) * 1.6 * k + NEAR * z * 4.4 * k
            orb(f, *[float(e @ v) for v in (RIGHT, UP, NEAR)], 1.7 * k, "eye", 1.5)
        body(f, [way(q) for q in qs], [v * k for v in w], [v * k * 0.66 for v in w], 9, 11, "fish", thick=2.2)
        h = head(0.0)                                            # the hooked lower jaw
        f.plate(way(0.02) - u_(0.02) * 3.4 * k + h * 2.4, NEAR, W.unit(h + u_(0.0) * 0.5), (2.4, 2.8, 6.0 * k), "jaw")
        t, h = way(0.94), head(0.94)
        b = u_(0.94)
        for i, (dd, hh) in enumerate(((2.6, 2.8), (7.2, 6.0), (11.8, 9.6), (16.4, 12.4))):   # the tail, spread and notched
            m = (1, 3, 4, 5)[i]
            for j in range(m):
                e = -hh + 2.0 * hh * (j + 0.5) / m
                if i == 3 and abs(e) < 3.0:
                    continue
                f.plate(t - h * dd * k + b * e * k, NEAR, h, (2.0 * hh / m * 0.92 * k, 2.6, 4.2 * k), "tail")
        for q, s, n, L in ((0.38, 1.0, 4, 8.0), (0.74, 1.0, 1, 4.4), (0.70, -1.0, 3, 6.4), (0.20, -1.0, 1, 7.0)):
            for j in range(n):
                p = way(q + 0.05 * j)
                r = float(np.interp(q + 0.05 * j, qs, w)) * k
                d = W.unit(u_(q) * s - head(q) * 0.8)
                f.plate(p + u_(q) * s * r + d * (L * 0.5 * k + 0.6), NEAR, d, (3.2 * k, 1.9, L * k), "fin")
    # the river above, the ledge, the sheet, the pool
    for i in range(9):
        for g in range(5):
            f.plate(at(E + 3.5 + 7.2 * i, HI + 0.7 * math.sin(1.1 * i + g), 20.0 - 10.0 * g), UP, RIGHT, (9.0, 3.2, 6.6), "river")
    for g in range(11):                                          # the falling water, in long ropes that leap out from the lip
        z = 22.0 - 4.4 * g
        out = 3.0 + 2.0 * math.sin(1.7 * g)
        for j in range(6):
            q0, q1 = j / 6, (j + 0.80) / 6
            p = [at(E - 2.0 - (out + 8.0) * q ** 0.6, HI + 2.0 - 82.0 * q ** 1.25 - 2.0 * (g % 2), z) for q in (q0, q1)]
            d = W.unit(p[1] - p[0])
            f.plate((p[0] + p[1]) / 2, W.unit(np.cross(NEAR, d)), d, (3.4, 2.8, float(np.linalg.norm(p[1] - p[0]))), "fall")
    for i in range(9):                                           # rock, broken into uneven lumps
        y, j = HI - 5.0, 0
        while y > LO + 4.0:
            h = 6.4 + 5.2 * abs(math.sin(2.9 * i + 1.7 * j))
            f.plate(at(E + 9.0 + 7.2 * i, y - h / 2, 17.0 + 4.0 * math.sin(4.1 * i + 2.3 * j)), W.unit(NEAR + RIGHT * 0.35 * math.sin(3.3 * i + j) + UP * 0.3 * math.sin(2.1 * j + i)), UP, (6.5, 6.0, h * 0.93), "rock")
            y -= h
            j += 1
    for i in range(18):
        x = -97.0 + 7.0 * (i + 0.5)
        for g in range(5):
            f.plate(at(x, LO + 1.4 * math.sin(0.9 * i + 0.8 * g), 20.0 - 10.0 * g), UP, RIGHT, (9.0, 3.4, 6.4), "pool")
    for i in range(8):                                           # foam at the foot
        orb(f, 14.0 + 7.0 * math.sin(2.4 * i), LO + 6.0 + 3.0 * (i % 3), -18.0 + 5.2 * i, 3.2 + 0.8 * (i % 2), "foam", 2.0)
    salmon(-80.0, LO + 30.0, 1.25, 0.0, 0.90)
    salmon(-28.0, 4.0, 0.92, 0.35, 0.90)
    salmon(8.0, 56.0, 0.10, 1.05, 0.90)
    salmon(76.0, HI + 10.0, 0.0, 0.0, 0.90)
    for r in (9.0, 17.0):                                         # rings round the one that waits
        n = round(TAU * r / 7.0)
        for i in range(n):
            a = TAU * i / n
            f.plate(at(-86.0 + r * math.cos(a), LO + 4.0, 0.9 * r * math.sin(a)), UP, W.unit(at(-math.sin(a), 0.0, math.cos(a))), (2.8, 2.4, 5.8), "ring")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def patient_hole():
    """An ant lion's trap, in three pictures side by side, the sand cut through each time: the grub backing round at the bottom flinging sand out of a shallow dish, a steep round pit with only two long jaws showing at the bottom and an ant on its edge, and the ant slid down among rolling grains with the jaws shut on it."""
    f = Figure()
    T = 6.0

    def pit(cx, half, r, d):
        """A block of sand with a cone sunk in it, cut through the middle."""
        top = lambda x, z: T - d * max(0.0, 1.0 - math.hypot(x, z) / r) + 2.4 * math.exp(-((math.hypot(x, z) - r - 2.0) / 3.0) ** 2)
        n = round(2 * half / 5.6)
        w = 2 * half / n
        for i in range(n):
            x = -half + w * (i + 0.5)
            for g in range(5):
                z = 0.0 - 7.0 * g
                y0, y1 = top(x - w / 2, z), top(x + w / 2, z)
                t = W.unit(at(w, y1 - y0))
                zz = W.unit(at(0.0, top(x, z + 2.0) - top(x, z - 2.0), 4.0))
                if math.hypot(x, z) < 4.0:
                    continue
                f.plate(at(cx + x, top(x, z), z), W.unit(np.cross(zz, t)), t, (6.4, 2.6, w * 0.92 * float(np.hypot(w, y1 - y0)) / w), "sand")
            h = top(x, 2.0) + 58.0
            m = max(1, round(h / 6.6))
            for j in range(m):
                y = -58.0 + (h + 1.0) * (j + 0.5) / m
                if ((x / 14.0) ** 2 + ((y - T + d + 13.0) / 19.0) ** 2) < 1.0:   # the room it sits in, left open
                    continue
                f.plate(at(cx + x, -58.0 + (h + 1.0) * (j + 0.5) / m, 6.0), NEAR, UP, (w * 0.92, 3.0, h / m * 0.92), "cut")

    def lion(cx, cy, open_, whole):
        """Seen from the side of the cut, jaws up."""
        if whole:
            body(f, [at(cx, cy - 25, 13), at(cx, cy - 17, 13), at(cx, cy - 8, 13), at(cx, cy - 3, 13)], [2.6, 8.6, 7.6, 3.6], [2.2, 4.6, 4.4, 3.0], 5, 9, "grub", thick=2.2)
            for g in (-1.0, 1.0):
                for j in range(3):
                    d = W.unit(at(g, 0.5 - 0.5 * j, 0.2))
                    f.plate(at(cx + g * 8.0, cy - 9.0 - 4.4 * j, 13) + d * 4.4, NEAR, d, (1.8, 1.8, 7.0), "leg")
        orb(f, cx, cy + 1.6, 13.0, 4.6, "head", 2.0)
        for g in (-1.0, 1.0):                                    # two sickles
            p = at(cx + g * 3.2, cy + 5.4, 13.0)
            for i in range(5):
                a = math.pi / 2 - g * (open_ - (open_ + 0.75) * i / 4 * 1.25)
                d = at(math.cos(a), math.sin(a))
                f.plate(p + d * 2.4, NEAR, d, (2.7 - 0.35 * i, 2.4, 4.6), "jaw")
                p = p + d * 4.6

    def ant(cx, cy, turn, k=1.0):
        h, u = at(math.cos(turn), math.sin(turn)), at(-math.sin(turn), math.cos(turn))
        c = at(cx, cy, 9.0)
        for q, r in ((9.4, 3.6), (0.0, 2.7), (-9.6, 4.8)):
            orb(f, *[float((c + h * q * k) @ v) for v in (RIGHT, UP, NEAR)], r * k, "ant", 1.8)
        for z in (-1.0, 1.0):
            for j in range(3):
                d = W.unit(h * 0.9 * (1 - j) - u * 0.75 + NEAR * 0.9 * z)
                f.plate(c + h * 2.0 * (1 - j) + d * 7.0 * k, W.unit(np.cross(d, h)), d, (1.5, 1.5, 9.0 * k), "ant leg")
            d = W.unit(h + u * 0.9 + NEAR * 0.5 * z)
            f.plate(c + h * 12.0 * k + d * 4.6 * k, W.unit(np.cross(d, u)), d, (1.4, 1.4, 7.0 * k), "feeler")
    # digging
    pit(-68.0, 25.0, 17.0, 11.0)
    lion(-68.0, T - 14.0, 0.75, True)
    for i in range(16):                                          # sand going up in a spray to one side
        a = 1.15 + 0.62 * ((i * 0.618) % 1.0)
        q = 12.0 + 2.9 * i
        f.plate(at(-68.0 + q * math.cos(a), T + q * math.sin(a), 6.0 * math.sin(2.7 * i)), W.unit(at(math.sin(3 * i), 1.0, math.cos(2 * i))), W.unit(at(math.cos(a), math.sin(a))), (3.4, 3.0, 3.8), "grains")
    # waiting
    pit(-8.0, 31.0, 25.0, 34.0)
    lion(-8.0, T - 34.0, 0.80, True)
    ant(-30.0, T + 11.0, -0.12, 1.15)
    # caught
    pit(62.0, 31.0, 25.0, 34.0)
    lion(62.0, T - 34.0, 0.62, True)
    ant(62.0, T - 10.0, -1.15, 1.15)
    for i in range(7):
        f.plate(at(43.0 + 2.2 * i, T - 1.0 - 3.3 * i + 3.0 * (i % 2), 9.0), W.unit(at(math.sin(3 * i), 1.0, math.cos(2 * i))), W.unit(at(1.0, -1.3)), (3.0, 2.6, 3.4), "grains")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AgainstTheStairs": (against_the_stairs, "A salmon going up a waterfall caught four times: waiting in the pool, bursting out, bent over at the top of its leap, away up the river above", "It is going home, and home is up. Each element is its own plant."),
    "PatientHole": (patient_hole, "An ant lion's trap in three pictures, the sand cut through: flinging out a dish, waiting under a steep pit with an ant on the edge, the ant caught", "It dug a hole and let the world do the rest. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
