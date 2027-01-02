#!/usr/bin/env python3
"""Lessons on a wall: four galaxies, four volcanoes, how a bee is made."""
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


def four_galaxies():
    """Four galaxies, two above two: one with two long arms wound out of a round heart, one whose arms start from the ends of a straight bar, one that is only a smooth crowded egg of stars, and one seen edge on as a thin disc with a swelling in the middle and a dark lane along it."""
    f = Figure()

    def frame(o, tilt, turn):
        n = W.unit(NEAR * math.cos(tilt) + UP * math.sin(tilt))
        a = W.unit(RIGHT * math.cos(turn) + np.cross(n, RIGHT) * math.sin(turn))
        a = W.unit(a - n * float(a @ n))
        return o, a, np.cross(n, a), n

    def star(p, r, n=NEAR, part="star"):
        f.plate(p, n, W.unit(np.cross(n, RIGHT + UP * 0.3)), (r, r, r), part)

    def arm(fr, r0, r1, a0, sweep, wide, part="arm"):
        """One arm: a ribbon of tiles that widens in the middle, ragged at its edges, with loose stars beyond it."""
        o, a, b, n = fr
        L = 0.0
        k = 0
        while L < 1.0:
            r = r0 + (r1 - r0) * L ** 1.1
            g = a0 + sweep * L
            u = a * math.cos(g) + b * math.sin(g)
            v = b * math.cos(g) - a * math.sin(g)
            d = W.unit(v * r * abs(sweep) + u * (r1 - r0))
            e = np.cross(n, d)
            w = wide * (0.45 + 0.9 * math.sin(math.pi * min(1.0, 0.12 + 0.88 * L)))
            f.plate(o + u * r, n, d, (w, 3.4, 6.8), part)
            if k % 2:
                star(o + u * r + e * (w * 0.5 + 4.0) * (1 if k % 4 == 1 else -1) + n * 1.5, 3.4, n)
            L += 7.4 / math.hypot(r * abs(sweep), r1 - r0)
            k += 1
    c1 = frame(at(-58.0, 57.0), 0.42, 0.3)                       # the wound one
    shell(f, c1[0], c1[3], c1[1], c1[2], 8.0, 13.0, 13.0, 6, 13, "heart", thick=2.8)
    for k in range(2):
        arm(c1, 18.0, 56.0, math.pi * k, 3.9, 9.0)
    c2 = frame(at(60.0, 57.0), 0.42, -0.5)                       # the barred one
    o, a, b, n = c2
    for i in range(10):
        x = -27.0 + 6.0 * i
        w = 9.0 + 9.0 * math.exp(-(x / 9.0) ** 2)
        for g in (-1.0, 1.0):
            f.plate(o + a * x + b * w * 0.26 * g + n * (4.0 * math.exp(-(x / 9.0) ** 2)), n, a, (w * 0.48, 4.4, 5.6), "bar")
    for k in range(2):
        arm(c2, 31.0, 53.0, math.pi * k + 0.06, 2.9, 8.4)
    o = at(-58.0, -57.0)                                         # the egg
    d = W.unit(RIGHT + UP * 0.45)
    e = np.cross(NEAR, d)
    shell(f, o, d, e, NEAR, 17.0, 12.0, 12.0, 7, 13, "heart", thick=2.8)
    for q, m, w in ((0.50, 60, 4.8), (0.72, 74, 4.0), (1.0, 66, 3.4)):      # skins of stars, thinner outward
        for k in range(m):
            h = 1.0 - 2.0 * (k + 0.5) / m
            g = k * math.pi * (3.0 - math.sqrt(5.0))
            s = math.sqrt(1.0 - h * h)
            star(o + d * 52.0 * q * h + (e * math.cos(g) + NEAR * math.sin(g)) * 35.0 * q * s, w)
    o = at(60.0, -57.0)                                          # edge on
    d = W.unit(RIGHT - UP * 0.38)
    e = np.cross(NEAR, d)
    for i in range(23):
        x = -57.0 + 57.0 / 11 * i
        h = 2.6 + 15.0 * math.exp(-(x / 13.0) ** 2) + 2.0 * (1.0 - abs(x) / 60.0)
        for g in (-1.0, 1.0):                                    # above and below the dark lane
            rows = max(1, int(h / 5.0))
            for j in range(rows):
                for z in (-1.0, 1.0):
                    f.plate(o + d * x + e * g * (3.2 + h / rows * (j + 0.5)) + NEAR * z * (3.0 + 6.0 * math.exp(-(x / 13.0) ** 2) * (1.0 - j / rows)), W.unit(NEAR * z + e * g * 0.3), d, (h / rows * 0.92, 2.8, 4.9), "disc")
    for k in range(34):                                          # and what lies between
        g = k * 2.39996
        r = 118.0 * math.sqrt((k + 0.5) / 34)
        p = at(r * math.cos(g), r * math.sin(g) * 0.95, 14.0 * math.sin(3.0 * k))
        if min(np.linalg.norm(p - q) for q in (c1[0], c2[0], at(-58.0, -57.0), at(60.0, -57.0))) > 60.0 or r < 22.0:
            star(p, 3.4)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_volcanoes():
    """Four volcanoes, two above two: a low wide shield with streams of lava running off it, a tall steep cone with a great ash cloud standing over it, a small cinder cone throwing sparks, and one that blew its own top off, a broad broken ring with a lake in it and a little island in the lake."""
    f = Figure()

    def hill(o, foot, top, high, rows, part, power=1.0, lean=0.30, gully=0.0, lift=lambda a: 0.0):
        """Rings of plates from the foot up to the rim, seen a little from above."""
        u = W.unit(UP + NEAR * lean)
        z = W.unit(np.cross(RIGHT, u))
        for i in range(rows):
            q = (i + 0.5) / rows
            r = top + (foot - top) * (1.0 - q) ** power
            r2 = top + (foot - top) * max(0.0, 1.0 - q - 0.5 / rows) ** power
            r1 = top + (foot - top) * (1.0 - q + 0.5 / rows) ** power
            m = max(9, int(TAU * r / 8.4))
            step = high / rows
            slope = math.hypot(r1 - r2, step)
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                c = RIGHT * math.cos(a) + z * math.sin(a)
                h = high * q + (lift(a) if q > 0.72 else 0.0)
                g = 1.0 + gully * math.cos(9 * a) * (1.0 - q)
                f.plate(o + c * r * g + u * h, W.unit(c * step + u * (r1 - r2)), W.unit(u * step - c * (r1 - r2)), (TAU * r / m * 0.88, 3.4, slope * 0.92), part)
        return u, z
    # the shield
    o = at(-61.0, 30.0)
    u, z = hill(o, 53.0, 8.0, 19.0, 6, "shield", power=1.0, lean=0.42)
    for a, L in ((5.5, 1.0), (4.6, 1.0), (3.8, 0.8)):
        way = [o + (RIGHT * math.cos(a + 0.16 * math.sin(5 * q)) + z * -math.sin(a + 0.16 * math.sin(5 * q)) * -1.0) * (9.0 + 46.0 * q) + u * (22.0 - 19.0 * q) for q in (0.0, 0.33, 0.66, L)]
        string(f, way, [6.0, 7.0, 8.0, 9.0], 0.5, "lava", step=6.4)
    for k in range(7):                                           # a fountain, low
        a = 0.45 * (k - 3)
        string(f, [o + u * 21.0, o + u * (36.0 - abs(k - 3) * 2.0) + RIGHT * 9.0 * a, o + u * (30.0 - 4.0 * abs(k - 3)) + RIGHT * 19.0 * a], [3.4, 3.0, 2.4], 0.9, "fire", step=6.0)
    # the tall cone
    o = at(61.0, 14.0)
    u, z = hill(o, 46.0, 9.0, 56.0, 9, "cone", power=1.25, lean=0.22, gully=0.08)
    for (dx, h, r) in ((0.0, 65.0, 9.0), (3.0, 75.0, 10.0), (-7.0, 84.0, 12.0), (9.0, 88.0, 14.0), (26.0, 92.0, 13.0), (42.0, 95.0, 10.0), (-22.0, 91.0, 10.0), (-3.0, 98.0, 13.0), (56.0, 97.0, 7.0)):
        c = o + u * h + RIGHT * dx
        shell(f, c, UP, RIGHT, NEAR, r * 0.8, r, r, max(4, int(r / 2.3)), max(8, int(r * 0.95)), "ash", thick=2.8)
    # the cinder cone
    o = at(-61.0, -90.0)
    u, z = hill(o, 35.0, 11.0, 34.0, 6, "cinder", power=1.0, lean=0.34)
    for k in range(11):
        a = 0.17 * (k - 5)
        L = 48.0 + 9.0 * math.cos(2.3 * k)
        b = o + u * 34.0
        v = lambda q: b + (RIGHT * math.sin(a) * 1.6 + NEAR * 0.3 * math.sin(3.0 * k)) * L * 0.75 * q + u * (L * 1.7 * q - L * 0.75 * q * q)
        string(f, [v(0.05), v(0.35), v(0.7), v(0.98)], [3.0, 3.0, 2.6, 2.4], 0.9, "spark", step=7.0)
        shell(f, v(1.08), UP, RIGHT, NEAR, 3.4, 3.4, 3.4, 2, 5, "bomb", thick=2.4)
    # the one with a lake
    o = at(57.0, -68.0)
    u, z = hill(o, 54.0, 36.0, 24.0, 4, "ring", power=0.9, lean=0.40, lift=lambda a: 5.0 * math.sin(3 * a + 1.0) + 3.0 * math.sin(7 * a))
    for i in range(3):                                           # the inner wall
        r = 35.0 - 2.0 * i
        for k in range(24):
            a = TAU * (k + 0.5) / 24
            c = RIGHT * math.cos(a) + z * math.sin(a)
            f.plate(o + c * (r - 3.0) + u * (19.0 - 6.0 * i), W.unit(u * 0.3 - c), u, (TAU * r / 24 * 0.86, 2.8, 5.6), "wall")
    for i in range(4):                                           # the lake, in rings with gaps
        r = 13.0 + 5.6 * i
        m = int(TAU * r / 9.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            c = RIGHT * math.cos(a) + z * math.sin(a)
            f.plate(o + c * r + u * 5.0, u, W.unit(z * math.cos(a) - RIGHT * math.sin(a)), (3.4, 2.4, TAU * r / m * 0.74), "lake")
    for i in range(3):                                           # its island
        r = 8.0 - 2.6 * i
        for k in range(8 - 2 * i):
            a = TAU * k / (8 - 2 * i)
            c = RIGHT * math.cos(a) + z * math.sin(a)
            f.plate(o + c * r + u * (7.0 + 5.0 * i), W.unit(c + u * 0.7), W.unit(u - c * 0.7), (5.0, 3.0, 5.6), "island")
    for k, (x, y) in enumerate(((-20.0, -100.0), (-8.0, -94.0), (3.0, -98.0), (12.0, -104.0), (0.0, 22.0), (8.0, 14.0))):      # stones between them
        shell(f, at(x, y, 6.0 * math.sin(2.0 * k)), UP, RIGHT, NEAR, 4.0, 5.4, 5.0, 3, 6, "stone", thick=2.6)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def bee_ages():
    """How a bee is made, in five rooms of a comb side by side: an egg stood on end like a grain of rice, a fat white grub curled round the room, a still pale bee with its legs folded under a cap, a bee biting its way out, and the bee on the comb with its wings spread."""
    f = Figure()
    R = 37.0
    spots = [(-64.0, 38.0), (0.0, 38.0 + 37.0), (64.0, 38.0), (-64.0, -36.0), (64.0, -36.0), (0.0, 1.0), (0.0, -73.0)]
    sides = {}
    for x, y in spots:                                           # six-sided rooms that share their walls
        P6 = [(x + R * 1.155 * math.cos(TAU * k / 6), y + R * 1.155 * math.sin(TAU * k / 6)) for k in range(6)]
        for p, q in zip(P6, P6[1:] + P6[:1]):
            m = (round((p[0] + q[0]) / 2 / 6), round((p[1] + q[1]) / 2 / 6))
            sides[m] = (p, q)
    for p, q in sides.values():
        n = W.unit(at(q[1] - p[1], p[0] - q[0]))
        for i in range(5):
            for z in (-11.0, 0.0, 11.0):
                s = (i + 0.5) / 5
                f.plate(at(p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s, z), n, NEAR, (7.6, 4.6, 10.2), "wax")
    rays = lambda o, r: [o + at(r * math.cos(TAU * k / 6), r * math.sin(TAU * k / 6), 0.0) for k in range(6)]
    # the egg
    x, y = spots[3]
    hose(f, [at(x - 5.0, y - 17.0), at(x + 1.0, y - 3.0), at(x + 1.0, y + 9.0), at(x - 4.0, y + 19.0)], 5.4, 4.2, 7, "egg", around=8)
    f.plate(at(x - 5.6, y + 21.6), W.unit(at(-0.4, 1.0)), NEAR, (5.0, 3.0, 5.0), "egg")
    string(f, [at(x - 5.0, y - 18.0), at(x - 6.0, y - 30.0)], [6.0, 8.0], 0.8, "egg", step=6.0)
    # the grub
    x, y = spots[0]
    way = [at(x + 21.0 * math.cos(a), y + 21.0 * math.sin(a)) for a in (0.75, -0.25, -1.25, -2.25, -3.25, -4.3, -4.75)]
    for i in range(13):                                          # rings of a fat body
        s = i / 12 * 5.0
        a = 0.75 - s
        c = at(x + 18.0 * math.cos(a), y + 18.0 * math.sin(a))
        d = at(math.sin(a), -math.cos(a))
        r = 11.6 * math.sin(math.pi * (0.16 + 0.70 * i / 12)) ** 0.6
        e = at(math.cos(a), math.sin(a))
        for k in range(9):
            b = TAU * k / 9
            v = e * math.cos(b) + NEAR * math.sin(b)
            f.plate(c + v * r, v, d, (TAU * r / 9 * 0.86, 3.0, 5.4 * (1.0 + 0.4 * math.cos(b))), "grub")

    def bee(x, y, s, wings, legs, part="bee", band=True):
        """A bee seen from its back, head up."""
        o = at(x, y, 4.0)
        shell(f, o - UP * 12.0 * s, UP, RIGHT, NEAR, 16.0 * s, 10.4 * s, 9.0 * s, 9, 13, part, thick=2.8, skip=(lambda p: int((float((p - o) @ UP) / s + 60.0) / 3.6) % 2 == 0 and float((p - o) @ UP) < -5.0 * s) if band else None)
        shell(f, o + UP * 9.0 * s, UP, RIGHT, NEAR, 8.0 * s, 8.6 * s, 7.6 * s, 5, 11, part, thick=2.8)
        h = o + UP * 21.6 * s
        shell(f, h, UP, RIGHT, NEAR, 5.4 * s, 7.4 * s, 5.4 * s, 4, 9, part, thick=2.6)
        for g in (-1.0, 1.0):
            string(f, [h + at(2.4 * g * s, 5.0 * s), h + at(5.4 * g * s, 10.0 * s), h + at(10.0 * g * s, 11.0 * s)], [2.8, 2.6, 2.4], 0.9, "feeler", step=5.0)
            if wings:
                for a, L, w in ((0.12, 34.0, 12.0), (-0.42, 25.0, 9.0)):
                    d = at(math.cos(a) * g, math.sin(a), 0.1)
                    e = W.unit(np.cross(NEAR, d))
                    b = o + at(7.0 * g * s, 12.0 * s - (0.0 if a > 0 else 5.0), 6.0)
                    for i in range(6):
                        q = (i + 0.5) / 6
                        ww = w * s * (0.45 + 0.75 * math.sin(math.pi * min(1.0, 0.1 + 0.8 * q)))
                        for t in (-1.0, 1.0):
                            f.plate(b + d * L * s * q + e * ww * 0.27 * t, NEAR, d, (ww * 0.46, 2.2, L * s / 6 * 0.92), "wing")
            for k in range(3):
                v = at(g * math.cos(0.7 - 0.7 * k), math.sin(0.7 - 0.7 * k))
                b = o + UP * (13.0 - 5.0 * k) * s + v * 7.4 * s - NEAR * 2.0
                if legs:
                    string(f, [b, b + v * 9.0 * s, b + v * 14.0 * s + at(0.0, (3.0 - 6.0 * k) * s * 0.7)], [3.6, 3.2, 2.4], 0.9, "leg", step=5.4)
    # asleep under its cap, a thread of wax round it
    x, y = spots[1]
    bee(x, y - 4.0, 0.86, False, False, part="sleeper", band=False)
    for g in (-1.0, 1.0):
        for k in range(3):
            string(f, [at(x + g * 7.0, y + 6.0 - 4.4 * k, 13.0), at(x + g * 2.6, y - 1.0 - 6.0 * k, 15.0)], [2.8, 2.4], 0.9, "folded", step=5.0)
    for k in range(18):                                          # what is left of the cap
        a = TAU * k / 18
        f.plate(at(x + 29.0 * math.cos(a), y + 29.0 * math.sin(a), 14.0), W.unit(NEAR + at(math.cos(a), math.sin(a)) * 0.4), at(-math.sin(a), math.cos(a)), (8.0, 2.6, 9.0), "cap")
    # biting out: head and two feelers through a ragged hole
    x, y = spots[2]
    for k in range(17):
        if k % 5 == 3:                                           # a bite gone here and there
            continue
        a = TAU * (k + 0.5) / 17
        f.plate(at(x + 28.4 * math.cos(a), y + 28.4 * math.sin(a), 14.0), W.unit(NEAR + at(math.cos(a), math.sin(a)) * 0.4), at(-math.sin(a), math.cos(a)), (7.0 + 2.0 * math.sin(3 * k), 2.6, 9.0), "cap")
    h = at(x, y, 15.0)
    eyes = [h + at(8.4 * g, 3.0, 6.0) for g in (-1.0, 1.0)]
    shell(f, h, UP, RIGHT, NEAR, 14.0, 16.0, 10.0, 8, 19, "face", thick=2.8, skip=lambda p: any(math.hypot(float((p - e) @ RIGHT), float((p - e) @ UP) * 0.6) < 5.4 for e in eyes))
    for g in (-1.0, 1.0):
        string(f, [h + at(4.0 * g, 12.0, 8.0), h + at(9.0 * g, 21.0, 11.0), h + at(19.0 * g, 21.0, 13.0)], [3.6, 3.4, 3.0], 0.9, "feeler", step=5.0)
        string(f, [h + at(6.0 * g, -13.0, 5.0), h + at(2.4 * g, -19.0, 6.0)], [3.4, 2.6], 0.9, "jaw", step=4.6)
    # done
    x, y = spots[4]
    bee(x + 34.0, y - 40.0, 1.15, True, True)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourGalaxies": (four_galaxies, "Four galaxies: a spiral, a barred one, a smooth egg of stars, and one seen edge on with a dark lane", "Four cities with all their lights left on. Nobody has walked across one yet. Each element is its own plant."),
    "FourVolcanoes": (four_volcanoes, "Four volcanoes: a shield, a tall cone under its ash, a cinder cone throwing sparks, and a crater lake", "One dribbles, one towers, one spits and one lost its temper and its top. Each element is its own plant."),
    "BeeAges": (bee_ages, "How a bee is made, room by room: an egg, a grub, a sleeper under its cap, one biting out, and the bee", "Three weeks in a room with six walls, and then all that sky. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
