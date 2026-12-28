#!/usr/bin/env python3
"""A woodlouse, a pair of lungs and a shoal."""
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


def shuts_like_a_shield():
    """How a woodlouse rolls up, in three pictures along one strip of bark: walking flat on its many short legs with its feelers out, half curled with its feet drawn in, and shut into a ball of overlapping plates."""
    f = Figure()
    B = -40.0

    def louse(cx, cy, turn, L, r, n=11):
        """A row of arched plates along an arc that turns through turn; the back is outside, the head at the left."""
        R = L / max(turn, 1e-3)
        for i in range(n):
            q = (i + 0.5) / n
            a = math.pi / 2 + turn * (0.5 - q)                           # along the arc, from head to tail
            up = at(math.cos(a), math.sin(a))
            al = at(math.sin(a), -math.cos(a))
            c = at(cx, cy) + up * R - UP * R if turn < 2.0 else at(cx, cy) + up * R
            rr = r * (0.80 + 0.20 * math.sin(math.pi * min(1.0, q * 1.1 + 0.06)))
            for j in range(7):
                b = math.pi * (j - 3) / 7.4
                o = up * math.cos(b) + NEAR * math.sin(b)
                f.plate(c + o * rr - up * rr * 0.4, W.unit(o - al * 0.28), W.unit(np.cross(o, al)), (L / n * 1.02 * (1.0 + r * 0.5 / R), 3.2, math.pi * rr / 7.4 * 0.95), "plate")
            if 1 <= i <= 7:
                for g in (-1.0, 1.0):
                    k = 1.0 if turn < 1.0 else 0.55 if turn < 4.0 else 0.0
                    if not k:
                        continue
                    p = c - up * r * 0.30 + NEAR * g * rr * 0.66
                    m = p - up * 6.0 * k + NEAR * 5.0 * g
                    bar(f, p, m, 2.2, 2.2, "leg", 6.0)
                    bar(f, m, m - up * 7.0 * k + al * 2.0, 1.9, 1.9, "leg", 6.0)
            if i == 0:
                d = -al
                for g in (-1.0, 1.0):
                    if turn > 4.0:
                        continue
                    p = c + d * 5.0 + NEAR * 5.0 * g
                    f.plate(p + d * 1.0 + up * 2.0, W.unit(NEAR * g + d), up, (3.6, 3.0, 3.6), "eye")
                    bar(f, p, p + d * 9.0 + up * 5.0 + NEAR * 3.0 * g, 2.2, 2.0, "feeler", 5.4)
                    bar(f, p + d * 9.0 + up * 5.0 + NEAR * 3.0 * g, p + d * 18.0 - up * 1.0 + NEAR * 7.0 * g, 1.9, 1.8, "feeler", 5.4)
    louse(-54.0, B + 25.0, 0.55, 60.0, 15.0)
    louse(14.0, B + 19.0, 2.9, 58.0, 14.0)
    louse(70.0, B + 27.0, 5.9, 62.0, 16.0)
    for g in (-1.0, 1.0):                                                # the ball is closed at the sides
        f.plate(at(70.0, B + 27.0, 14.0 * g), NEAR * g, UP, (13.0, 3.4, 13.0), "plate")
    for i in range(29):
        x = -95.0 + 190.0 * (i + 0.5) / 29
        for g in range(4):
            f.plate(at(x, B + 0.8 * math.sin(2.3 * i + 1.7 * g), 21.0 - 14.0 * g), W.unit(UP + RIGHT * 0.12 * math.sin(3.0 * i + g)), RIGHT, (12.6, 4.4, 6.0), "bark")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def twelve_times_a_minute():
    """How we breathe, in two pictures side by side, each a windpipe that forks into two lungs over the sheet of muscle that works them: breathing in, with an arrow down the pipe, the lungs wide and the sheet pulled flat; breathing out, with an arrow up, the lungs small and the sheet pushed up in a dome."""
    f = Figure()

    def chest(cx, k, dome, way):
        top = 62.0
        for i in range(9):                                               # the ringed windpipe
            y = top - 5.6 * i
            for j in range(7):
                a = TAU * j / 7
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(cx, y) + o * 5.2, o, UP, (4.6, 2.6, 4.2), "pipe")
        for s in (-1.0, 1.0):
            chain(f, ((cx + 2.0 * s, top - 49.0, 0.0), (cx + 13.0 * s * k, top - 58.0, 3.0), (cx + 22.0 * s * k, top - 66.0, 4.0)), 5.6, 4.0, "pipe", 5.0, 5.0)
            lung = ((7.0, 24.0), (13.0, 33.0), (21.0, 35.0), (30.0, 27.0), (36.0, 12.0), (39.0, -6.0), (39.0, -26.0), (31.0, -25.0), (19.0, -19.0), (9.0, -17.0), (8.0, -2.0))
            if s < 0:                                                    # room for the heart on one side
                lung = ((7.0, 24.0), (13.0, 33.0), (21.0, 35.0), (30.0, 27.0), (36.0, 12.0), (39.0, -6.0), (39.0, -26.0), (31.0, -25.0), (20.0, -20.0), (16.0, -8.0), (8.0, -2.0))
            shape(f, lung, cx, 0.0 + (1.0 - k) * 14.0, k, "lung", 13.0, 4.9, (), s)
        n = 13                                                           # the sheet of muscle under them
        for i in range(n):
            u = -1.0 + 2.0 * (i + 0.5) / n
            y = -44.0 + dome * (1.0 - u * u)
            t = W.unit(at(1.0, -2.0 * u * dome / 41.0))
            for g in range(4):
                f.plate(at(cx + 41.0 * u, y - 0.5 * dome * ((g - 1.5) / 3.0) ** 2, 15.0 - 10.0 * g), W.unit(np.cross(NEAR, t)), t, (9.0, 3.6, 82.0 / n * (1.0 + 0.012 * dome)), "sheet")
        for i in range(3):                                               # which way the air goes
            f.plate(at(cx, 96.0 - 6.4 * i), NEAR, UP, (3.4, 3.0, 5.6), "arrow")
        for s in (-1.0, 1.0):
            y = 78.0 if way < 0 else 98.0
            f.plate(at(cx + 3.6 * s, y), NEAR, W.unit(at(0.8 * s, -way * 1.0 * 1.0)), (3.4, 3.0, 8.0), "arrow")
        for s in (-1.0, 1.0):                                            # and the sheet
            x = cx + 30.0 * s
            for i in range(2):
                f.plate(at(x, -66.0 - 6.0 * i), NEAR, UP, (2.8, 2.8, 5.2), "arrow")
            for e in (-1.0, 1.0):
                y = -77.0 if way < 0 else -62.0
                f.plate(at(x + 3.0 * e, y), NEAR, W.unit(at(0.8 * e, -way)), (2.8, 2.8, 6.6), "arrow")
    chest(-48.0, 1.0, 5.0, -1.0)
    chest(48.0, 0.76, 27.0, 1.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def all_at_once():
    """What a shoal does about a shark, in two pictures, one over the other: above, a cloud of small fish all heading the same way with a shark coming at it from the right; below, the cloud opened into a ring with an empty space all round the shark in the middle of it."""
    f = Figure()

    def fry(x, y, z, a, k=1.0):
        d = W.unit(at(math.cos(a), math.sin(a), 0.12 * math.sin(3 * x)))
        e = W.unit(np.cross(d, NEAR))
        for i, w in enumerate((3.4, 5.4, 3.6)):
            f.plate(at(x, y, z) + d * (3.4 - 3.6 * i) * k, NEAR, d, (w * k, 2.8, 3.5 * k), "fry")
        for s in (-1.0, 1.0):
            f.plate(at(x, y, z) - d * 7.6 * k + e * 1.9 * s * k, NEAR, W.unit(-d + e * 0.7 * s), (1.9 * k, 1.8, 4.6 * k), "tail")
    shark = ((-42.0, 2.0), (-32.0, 8.0), (-14.0, 11.0), (-9.0, 13.0), (0.0, 25.0), (4.0, 23.0), (6.0, 11.0), (22.0, 6.0), (30.0, 5.0), (45.0, 27.0), (50.0, 26.0), (39.0, 3.0), (44.0, -8.0), (40.0, -9.0), (30.0, 0.0), (18.0, -3.0), (2.0, -7.0), (-2.0, -9.0), (4.0, -21.0), (-2.0, -21.0), (-15.0, -10.0), (-30.0, -5.0), (-34.0, -3.0))
    Y = 52.0
    n = 0
    for j in range(7):                                                   # a cloud, thick in the middle
        y = -27.0 + 9.0 * j
        w = 46.0 * math.sqrt(max(0.05, 1.0 - (y / 32.0) ** 2))
        m = max(2, round(2 * w / 15.0))
        for i in range(m):
            x = -w + 2 * w * (i + 0.5) / m + 3.0 * (-1) ** j
            fry(-46.0 + x, Y + y, 9.0 * math.sin(2.1 * i + 1.3 * j), math.pi + 0.10 * math.sin(i + j))
            n += 1
    shape(f, shark, 56.0, Y, 0.88, "shark", 10.0, 4.8, ((-31.0, 2.8, 2.6),))
    Y = -56.0
    for r, m in ((1.0, 20), (1.24, 24)):                                 # the same shoal, opened round it
        for i in range(m):
            a = TAU * (i + 0.5 * (r > 1.1)) / m
            x, y = 66.0 * r * math.cos(a), 36.0 * r * math.sin(a)
            x, y = min(88.0, max(-88.0, x)), y
            fry(x, Y + y, 8.0 * math.sin(2.4 * i), math.atan2(0.62 * math.cos(a), -math.sin(a)) + (math.pi if math.sin(a) < 0 else 0.0))
    shape(f, shark, 0.0, Y - 2.0, 0.92, "shark", 10.0, 4.8, ((-31.0, 2.8, 2.6),))
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ShutsLikeAShield": (shuts_like_a_shield, "A woodlouse rolling up in three pictures: walking flat with its feelers out, half curled, and shut into a ball of overlapping plates.", "It is a cousin of the crab, and it came prepared. Each element is its own plant."),
    "TwelveTimesAMinute": (twelve_times_a_minute, "Breathing in two pictures: in, with the lungs wide and the muscle under them flat, and out, with the lungs small and the muscle domed.", "You were not doing it on purpose until just now. Each element is its own plant."),
    "AllAtOnce": (all_at_once, "A shoal and a shark in two pictures: a cloud of small fish with the shark coming at it, and the cloud opened into a ring with the shark alone in the middle.", "Nobody told the others. They all knew. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
