#!/usr/bin/env python3
"""Lessons on a wall: snail or slug, crab or lobster, horse or donkey."""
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
    return RIGHT * x + UP * y + NEAR * z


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
        return s and near > 4.4, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (4.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for j in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def house_or_none():
    """A snail and a slug, one over the other, each gliding along a stalk with two long eye stalks and two short feelers: the snail with a coiled shell on its back, the slug with nothing but a smooth saddle and a hole in its side to breathe by, a bright trail behind each."""
    f = Figure()

    def crawler(ox, oy, s, high, part):
        """A body on its foot: s the way it goes. Tail to head, the head lifted."""
        P0 = lambda x, y, z=0.0: at(ox + s * x, oy + y, z)
        way = [P0(-78.0, 4.0), P0(-50.0, 7.0), P0(-16.0, 9.0), P0(18.0, 10.0), P0(42.0, 14.0), P0(56.0, 23.0)]
        body(f, way, [2.0, 7.0, high, high, 10.0, 8.4], [3.0, 8.0, 11.4, 11.4, 10.0, 8.4], 21, 14, part, thick=3.0, skip=(lambda p: np.linalg.norm(p - P0(20.0, 14.0, 11.0)) < 5.4) if part == "slug" else None)
        for i in range(17):                                      # the foot, a frill under all of it
            x = -70.0 + 7.0 * i
            w = 13.0 * math.sin(math.pi * (0.08 + 0.80 * (i + 0.5) / 17)) ** 0.6
            for g in (-1.0, 1.0):
                f.plate(P0(x, 0.4 + 0.8 * math.sin(1.3 * i), g * (w - 1.0)), W.unit(UP + NEAR * g * 0.4), RIGHT, (6.0, 3.0, 6.4), "foot")
        for g in (-1.0, 1.0):
            b = P0(58.0, 29.0, 4.0 * g)
            e = P0(72.0, 56.0, 11.0 * g)
            string(f, [b, (b + e) / 2 + at(-s * 2.0, 1.0), e], [4.0, 3.4, 3.0], 0.95, "stalk", step=6.4)
            shell(f, e + UP * 4.0, UP, RIGHT, NEAR, 4.6, 4.6, 4.6, 4, 7, "eye", thick=2.4)
            string(f, [P0(62.0, 20.0, 4.0 * g), P0(74.0, 17.0, 7.0 * g)], [3.4, 2.6], 0.95, "feeler", step=6.0)
        for k in range(9):                                       # what it leaves behind
            f.plate(P0(-86.0 - 5.4 * k, -1.0 - 0.0 * k, 3.0 * math.sin(1.1 * k)), UP, RIGHT, (9.0 - 0.5 * k, 2.2, 4.4), "trail")
        return P0
    P0 = crawler(10.0, 20.0, 1.0, 11.0, "snail")
    c = P0(-8.0, 44.0)                                           # its house: a coil, side on
    turns, m = 2.35, 58
    for i in range(m):
        q = i / m
        a = -1.9 - TAU * turns * (1.0 - q)
        r = 34.0 * 0.30 ** ((1.0 - q) * turns * 0.62)
        t = 0.62 * r
        mid = c + at(math.cos(-a) * (r - t * 0.5), math.sin(-a) * (r - t * 0.5), 9.0 * (1.0 - q))
        u = at(math.cos(-a), math.sin(-a))
        v = at(-math.sin(-a), math.cos(-a))
        L = TAU * turns / m * r * 1.0
        if L < 1.6:
            continue
        for k in range(7):
            b = math.pi * (k + 0.5) / 7 * 2.0
            w = u * math.cos(b) * 0.5 + NEAR * math.sin(b) * 0.72
            f.plate(mid + w * t, W.unit(u * math.cos(b) / 0.5 + NEAR * math.sin(b) / 0.72), v, (t * 0.50, 3.0, max(2.4, L * 0.92)), "house")
    P1 = crawler(-10.0, -72.0, -1.0, 13.0, "slug")
    for i in range(6):                                           # its saddle
        for k in range(5):
            a = (k - 2.0) * 0.42
            x = 1.0 + 6.4 * i
            f.plate(P1(x, 10.0 + 15.6 * math.cos(a), 15.0 * math.sin(a)), W.unit(UP * math.cos(a) + NEAR * math.sin(a)), RIGHT, (6.0, 3.4, 5.8), "saddle")
    for oy, z0 in ((9.0, 0.0), (-83.0, 0.0)):                    # the stalks they go along
        hose(f, [at(-112.0, oy - 4.0), at(-50.0, oy), at(20.0, oy - 1.0), at(80.0, oy), at(116.0, oy + 7.0)], 4.6, 3.6, 26, "stem", around=7)
        for x, a in ((114.0, -0.2),):
            d = at(math.cos(a), math.sin(a), 0.2)
            e = W.unit(np.cross(NEAR, d))
            for i in range(5):
                q = (i + 0.5) / 5
                w = 15.0 * math.sin(math.pi * (0.1 + 0.8 * q))
                for g in (-1.0, 1.0):
                    f.plate(at(x, oy) + d * (8.0 + 27.0 * q) + e * g * w * 0.27, W.unit(NEAR + e * g * 0.3), d, (w * 0.46, 2.6, 5.0), "leaf")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def crab_or_lobster():
    """A crab and a lobster side by side, seen from above: the crab a wide shell like a fan with its tail tucked out of sight, eight legs out to the sides and two round claws in front, the lobster long, with a jointed tail and a fan at the end of it, two feelers longer than its body and two great unequal claws."""
    f = Figure()

    def claw(b, d, L, w, fat=1.0):
        """A pair of pincers from b along d, open a little."""
        d = W.unit(d)
        e = W.unit(np.cross(NEAR, d))
        shell(f, b + d * L * 0.30, d, e, NEAR, L * 0.34, w * 0.52, w * 0.36, 6, 12, "claw", thick=3.0)
        for g, r in ((1.0, 1.0), (-1.0, 0.8)):
            hose(f, [b + d * L * 0.46 + e * g * w * 0.24, b + d * L * 0.78 + e * g * w * 0.50 * fat, b + d * L * (0.76 + 0.34 * r) + e * g * w * 0.10], w * 0.21, 1.8, 6, "pincer", around=7, squash=0.8)

    def leg(pts, w=5.0):
        string(f, pts, [w, w, w * 0.8, w * 0.5][:len(pts)], 0.9, "leg", step=6.4)
    # the crab
    c = at(-56.0, 6.0)
    for i in range(11):
        y = 25.0 - 5.0 * i
        q = (y + 25.0) / 50.0
        r = 44.0 * max(0.0, 1.0 - ((y - 7.0) / (19.5 if y > 7.0 else 34.0)) ** 2) ** 0.5
        if r < 6.0:
            continue
        n = max(3, int(2 * r / 7.0))
        for k in range(n):
            v = 2.0 * (k + 0.5) / n - 1.0
            z = 11.0 * math.sqrt(max(0.0, 1.0 - 0.86 * v * v)) * (1.0 - 0.45 * abs(2 * q - 1.0) ** 2)
            for g in (-1.0, 1.0):
                f.plate(c + at(v * r, y, z * g if g > 0 else -z * 0.6), W.unit(NEAR * g + RIGHT * v * 0.5), UP, (2 * r / n * 0.92, 3.2, 4.7), "shell")
    for g in (-1.0, 1.0):
        for k in range(5):                                       # teeth along the front edge
            a = math.radians(20.0 + 13.0 * k)
            f.plate(c + at(46.0 * math.cos(a) * g, 7.0 + 20.0 * math.sin(a)), NEAR, at(math.cos(a) * g, math.sin(a)), (4.4, 3.4, 6.0), "tooth")
        string(f, [c + at(7.0 * g, 27.0, 3.0), c + at(9.0 * g, 36.0, 6.0)], [3.4, 3.4], 0.95, "stalk", step=5.0)
        shell(f, c + at(9.4 * g, 40.0, 7.0), UP, RIGHT, NEAR, 4.6, 4.6, 4.6, 4, 7, "eye", thick=2.4)
        for k in range(4):
            a = 0.10 - 0.42 * k
            r = c + at(g * (42.0 - 5.0 * k), 0.0 - 8.0 * k)
            v = at(g * math.cos(a), math.sin(a))
            if k < 3:
                leg([r, r + v * 18.0 + at(0.0, 7.0, 7.0), r + v * 32.0 + at(0.0, -2.0, 2.0), r + v * 41.0 + at(0.0, -15.0, -6.0)], 5.4)
            else:                                                # the last pair, flat paddles
                leg([r, r + v * 14.0 + at(0.0, 0.0, 4.0), r + v * 24.0], 5.4)
                for j in range(3):
                    f.plate(r + v * (29.0 + 5.4 * j), NEAR, v, ((10.0, 12.0, 7.0)[j], 3.0, 5.0), "paddle")
        b = c + at(33.0 * g, 21.0)
        leg([b, b + at(17.0 * g, 15.0, 4.0), b + at(10.0 * g, 33.0, 6.0)], 9.0)
        claw(b + at(8.0 * g, 36.0, 6.0), at(-0.55 * g, 0.85), 38.0, 23.0)
    # the lobster
    c = at(66.0, 0.0)
    pts = [c + UP * y for y in (40.0, 32.0, 16.0, -2.0, -10.0)]
    body(f, pts, [3.0, 9.0, 15.0, 15.6, 13.0], [3.0, 8.0, 12.0, 12.0, 10.0], 9, 14, "back", thick=3.0)
    for i in range(6):                                           # its tail, ring under ring
        y = -15.0 - 9.4 * i
        r = 13.6 - 1.2 * i
        for k in range(12):
            a = TAU * k / 12
            u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.76
            f.plate(c + at(0.0, y) + u * r, W.unit(u - UP * 0.35), W.unit(UP + u * 0.35), (TAU * r / 12 * 0.86, 3.0, 7.8), "tail")
        for g in (-1.0, 1.0):
            f.plate(c + at((r + 3.6) * g, y - 3.4), NEAR, W.unit(at(0.5 * g, -1.0)), (4.0, 3.0, 6.0), "tail")
    for k in range(5):                                           # the fan
        a = math.radians(-90.0 + 32.0 * (k - 2))
        d = at(math.cos(a), math.sin(a))
        e = np.cross(NEAR, d)
        for i in range(4):
            w = (6.4, 9.4, 11.0, 8.0)[i]
            f.plate(c + at(0.0, -70.0) + d * (6.0 + 6.0 * i) + NEAR * (2.0 - 1.0 * (k % 2)), NEAR, d, (w, 3.0, 5.6), "fan")
    for g in (-1.0, 1.0):
        for k in range(4):
            r = c + at(14.0 * g, 14.0 - 7.4 * k, -4.0)
            v = 0.35 - 0.36 * k
            leg([r, r + at(14.0 * g, 9.0 * v + 3.0, 4.0), r + at(27.0 * g, 24.0 * v, -5.0)], 4.4)
        string(f, [c + at(4.0 * g, 41.0, 3.0), c + at(15.0 * g, 62.0, 8.0), c + at(33.0 * g, 98.0, 9.0), c + at(45.0 * g, 116.0, 7.0)], [3.0, 2.8, 2.4, 1.8], 0.95, "feeler", step=8.0)
        shell(f, c + at(8.4 * g, 35.0, 6.0), UP, RIGHT, NEAR, 4.0, 4.0, 4.0, 3, 7, "eye", thick=2.2)
        b = c + at(13.0 * g, 25.0)
        leg([b, b + at(12.0 * g, 9.0, 3.0), b + at(14.0 * g, 24.0, 4.0)], 8.0)
        claw(b + at(14.0 * g, 27.0, 4.0), at(-0.06 * g, 1.0), 50.0 if g > 0 else 44.0, 27.0 if g > 0 else 20.0, fat=1.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


HORSE = [(-44, 28), (-52, 24), (-55, 8), (-50, -10), (-52, -26), (-48, -48), (-50, -56), (-39, -56), (-39, -48), (-41, -28), (-36, -12), (-28, 0), (-6, -4), (14, -2), (22, -14), (22, -30), (23, -48), (21, -56), (32, -56), (31, -48), (32, -28), (36, -6), (40, 8), (46, 26), (52, 40), (60, 38), (74, 27), (81, 30), (80, 38), (68, 54), (58, 66), (55, 75), (51, 67), (42, 62), (32, 48), (20, 34), (0, 29), (-20, 31)]
DONKEY = [(-40, 22), (-46, 18), (-48, 4), (-44, -10), (-45, -26), (-42, -44), (-44, -50), (-33, -50), (-34, -42), (-35, -26), (-30, -12), (-22, -4), (-4, -9), (14, -6), (21, -16), (22, -30), (22, -44), (20, -50), (31, -50), (30, -42), (31, -26), (34, -6), (38, 8), (44, 20), (48, 30), (56, 27), (70, 14), (79, 17), (79, 27), (66, 43), (56, 51), (50, 50), (40, 42), (28, 28), (12, 23), (-10, 21), (-26, 25)]


def ears_and_tail():
    """A horse and a donkey, one over the other, side on: the horse tall, with short ears, a mane that falls over and a tail all of long hair, the donkey lower and heavier in the head, with ears as long as its face, a mane that stands up like a brush and a tail like a rope with a tuft at the end."""
    f = Figure()
    for side, ox, oy, k, s in ((HORSE, -8.0, 62.0, 0.88, 1.0), (DONKEY, 8.0, -80.0, 0.94, -1.0)):
        horse = s > 0
        shape(f, side, ox, oy, k, "horse" if horse else "donkey", deep=12.0, holes=(((62.0, 51.0, 3.2) if horse else (59.0, 40.0, 3.2)),), flip=s)
        P0 = lambda x, y, z=0.0: at(ox + s * k * x, oy + k * y, z)
        foot = -55.0 if horse else -49.0
        for x, y, a, b in ((-40.0, -4.0, 12.0, 9.0), (30.0, -4.0, -8.0, -13.0)):      # the far legs, a step on
            string(f, [P0(x, y, -13.0), P0(x + a, (y + foot) / 2 + 2.0, -13.0), P0(x + b, foot, -13.0)], [11.0, 7.0, 6.4], 0.9, "leg", step=8.0)
        for i in range(19):                                      # turf
            x = -88.0 + 9.8 * i
            for z in (-14.0, 0.0, 14.0):
                f.plate(at(ox + x, oy + k * foot - 5.0 + 1.0 * math.sin(1.2 * i + z), z), UP, RIGHT, (12.6, 3.8, 9.0), "turf")
        if horse:
            for g in (-1.0, 1.0):
                string(f, [P0(52.0, 67.0, 6.0 * g), P0(54.0, 77.0, 7.0 * g)], [6.4, 3.0], 0.6, "ear", step=5.4)
            for i in range(9):                                   # mane, fallen to our side
                q = i / 8
                r = P0(53.0 - 34.0 * q, 72.0 - 36.0 * q, 9.0)
                string(f, [r, r + at(-3.0 * s, -8.0, 6.0), r + at(-7.0 * s, -19.0, 5.0)], [4.6, 4.4, 2.4], 0.6, "mane", step=6.0)
            for j in range(5):                                   # all hair
                a = 4.0 * (j - 2)
                string(f, [P0(-49.0, 26.0, a * 0.4), P0(-64.0, 22.0 + a * 0.6, a * 0.8), P0(-73.0 - a * 0.7, -4.0, a), P0(-70.0 - a * 1.3, -36.0 + abs(a), a)], [4.4, 5.0, 5.0, 2.6], 0.8, "tail", step=7.4)
        else:
            for g in (-1.0, 1.0):
                for w in (-1.0, 1.0):
                    string(f, [P0(47.0 + 2.0 * w, 50.0, 6.0 * g), P0(43.0 + 4.0 * w, 68.0, 10.0 * g), P0(42.0 + 0.6 * w, 87.0, 12.0 * g)], [4.4, 5.0, 2.6], 0.6, "ear", step=6.4)
            for i in range(10):                                  # a brush
                q = i / 9
                r = P0(45.0 - 28.0 * q, 47.0 - 20.0 * q)
                f.plate(r + at(-3.4 * s, 5.0), NEAR, W.unit(at(-0.55 * s, 1.0)), (2.4, 4.4, 9.0), "mane")
            string(f, [P0(-46.0, 16.0), P0(-56.0, 4.0), P0(-58.0, -14.0)], [4.0, 3.4, 3.0], 0.95, "tail", step=6.4)
            for j in range(5):
                a = j - 2.0
                string(f, [P0(-58.0, -16.0), P0(-59.0 + 2.6 * a, -26.0, 2.0 * a), P0(-59.0 + 1.6 * a, -36.0, 1.0 * a)], [3.4, 3.6, 2.2], 0.9, "tuft", step=5.6)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HouseOrNone": (house_or_none, "A snail with its coiled house over a slug with none, each on a stalk with its eyes out", "One pays rent on its own back. The other never stops looking over its shoulder. Each element is its own plant."),
    "CrabOrLobster": (crab_or_lobster, "A crab beside a lobster, from above: a wide fan with its tail tucked under, and a long one with its tail out", "One goes sideways and one goes backwards. Forward is for fish. Each element is its own plant."),
    "EarsAndTail": (ears_and_tail, "A horse over a donkey, side on: short ears and a tail of hair, long ears and a tail like a rope", "Between the two of them there is a mule, and it is not coming. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
