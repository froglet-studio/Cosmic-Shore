#!/usr/bin/env python3
"""Lessons on a wall: dragonfly or damselfly, octopus or squid, centipede or millipede."""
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


def vane(f, b, d, L, prof, part, n=None, face=NEAR, thin=2.4):
    """A wing: two rows of plates out along d from b, as wide as prof says at each part of its length."""
    e = W.unit(np.cross(face, d))
    n = n or max(5, int(L / 6.6))
    for i in range(n):
        q = (i + 0.5) / n
        ww = prof(q)
        for t in (-1.0, 1.0):
            f.plate(b + d * L * q + e * ww * 0.27 * t, face, d, (ww * 0.46, thin, L / n * 0.92), part)


def dragon_or_damsel():
    """A dragonfly and a damselfly side by side, each at the top of a reed: the dragonfly thick, its four wings held straight out to the sides and its eyes meeting on top of its head, the damselfly thin as a needle, its wings shut together along its back and its eyes set wide apart like a dumb-bell."""
    f = Figure()
    # the dragonfly, from above
    o = at(-44.0, 44.0, 6.0)
    pts = [o + UP * y for y in (10.0, 2.0, -10.0, -30.0, -62.0, -86.0, -92.0)]
    body(f, pts, [6.0, 10.0, 7.0, 6.0, 6.4, 7.4, 4.0], [5.0, 9.0, 6.0, 5.0, 5.4, 5.6, 3.0], 17, 11, "belly", thick=2.8, skip=lambda p: float((p - o) @ UP) < -14.0 and (float((o - p) @ UP) % 12.0) < 2.6)
    shell(f, o + UP * 9.0, UP, RIGHT, NEAR, 15.0, 11.4, 10.0, 7, 13, "chest", thick=3.0)
    h = o + UP * 31.0
    for g in (-1.0, 1.0):
        shell(f, h + at(7.0 * g, 0.0, 1.0), UP, RIGHT, NEAR, 9.0, 8.6, 9.0, 6, 11, "eye", thick=2.8)
    shell(f, h + UP * 8.0 - NEAR * 2.0, UP, RIGHT, NEAR, 5.0, 6.0, 5.0, 3, 7, "face", thick=2.4)
    for g in (-1.0, 1.0):
        for y, a, L, w in ((14.0, 0.10, 66.0, 12.0), (2.0, -0.16, 62.0, 17.0)):
            d = at(math.cos(a) * g, math.sin(a), 0.0)
            b = o + at(9.0 * g, y, 5.0)
            vane(f, b, d, L, lambda q, w=w: w * (0.62 + 0.62 * math.sin(math.pi * min(1.0, 0.10 + 0.82 * q)) - 0.30 * q), "wing", n=9)
            f.plate(b + d * L * 0.86 + UP * w * 0.52, NEAR, d, (3.4, 3.4, 7.4), "mark")
        for k in range(3):
            r = o + at(5.0 * g, 18.0 - 6.0 * k, -9.0)
            string(f, [r, r + at(9.0 * g, 5.0 - 5.0 * k, -7.0), r + at(3.0 * g, 2.0 - 9.0 * k, -15.0)], [3.0, 2.8, 2.4], 0.9, "leg", step=5.4)
    # the damselfly, from the side
    q0 = at(66.0, 62.0, 4.0)
    d = W.unit(RIGHT * 0.40 - UP * 0.92)                         # down its back
    n = W.unit(np.cross(d, NEAR))
    if float(n @ RIGHT) < 0:
        n = -n
    shell(f, q0, d, n, NEAR, 12.0, 7.4, 6.4, 6, 10, "chest", thick=2.8)
    string(f, [q0 + d * 11.0, q0 + d * 40.0 + n * 1.0, q0 + d * 78.0 - n * 1.0, q0 + d * 98.0 - n * 3.0], [5.0, 4.4, 4.4, 6.0], 0.95, "belly", step=9.6)
    h = q0 - d * 17.0 - n * 1.0
    string(f, [h - NEAR * 9.0, h + NEAR * 9.0], [7.0, 7.0], 0.9, "face", step=5.4)
    for g in (-1.0, 1.0):
        shell(f, h + NEAR * 14.0 * g - d * 1.0, NEAR, d, n, 5.6, 6.4, 6.4, 5, 9, "eye", thick=2.6)
        for k in range(3):
            r = q0 - d * (5.0 - 5.0 * k) - n * 6.0 + NEAR * g * 3.0
            string(f, [r, r - n * 10.0 + NEAR * g * 9.0 - d * (3.0 - 3.0 * k), r - n * 20.0 + NEAR * g * 4.0 - d * (0.0 - 6.0 * k)], [2.8, 2.6, 2.2], 0.9, "leg", step=5.4)
    for g, tilt in ((-1.0, 0.36), (1.0, 0.22)):                  # shut together, on a stalk each
        v = W.unit(d + n * tilt)
        b = q0 + n * 7.0 + d * 2.0 + NEAR * g * 2.6
        vane(f, b, v, 74.0, lambda q: 3.4 + 13.0 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, q - 0.12) / 0.98 * 0.94 + 0.02))) ** 0.8, "wing", n=11)
        f.plate(b + v * 63.0 + n * 7.4, NEAR, v, (3.0, 3.4, 6.4), "mark")
    # the reeds
    for x, z, top, part in ((-44.0, -14.0, 62.0, "reed"), (40.0, 4.0, 74.0, "reed"), (-92.0, -10.0, -24.0, "reed"), (102.0, -10.0, -30.0, "reed")):
        string(f, [at(x + 3.0, -108.0, z), at(x - 2.0, -40.0, z), at(x, top, z)], [5.0, 5.0, 4.0], 0.95, part, step=9.0)
        if top < 20.0:                                           # a blade gone to seed
            shell(f, at(x, top + 14.0, z), UP, RIGHT, NEAR, 17.0, 6.4, 6.4, 6, 9, "head", thick=3.0)
    for k in range(3):
        r = at((-92.0, 4.0, 102.0)[k], -100.0, (-10.0, -12.0, -10.0)[k])
        s = (-1.0) ** k
        string(f, [r, r + at(9.0 * s, 34.0), r + at(17.0 * s, 62.0), r + at(31.0 * s, 66.0)], [6.0, 7.0, 5.0, 2.4], 0.3, "blade", step=8.0)
    for i in range(24):                                          # the water they stand in
        x = -112.0 + 10.0 * i
        for z in (-16.0, 0.0, 16.0):
            f.plate(at(x + 3.0 * math.sin(z), -108.0 + 1.4 * math.sin(0.8 * i + z), z), UP, RIGHT, (4.4, 2.8, 8.6), "water")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def eight_or_ten():
    """An octopus and a squid side by side: the octopus with a round bag of a head, two eyes on top and eight curling arms with suckers, the squid a long pointed tube with two fins at its tip like an arrow's, eight short arms and two long ones that end in paddles."""
    f = Figure()
    o = at(-56.0, 34.0)
    shell(f, o + UP * 30.0 - RIGHT * 4.0, W.unit(UP - RIGHT * 0.2), RIGHT, NEAR, 34.0, 27.0, 25.0, 11, 21, "bag", thick=3.0)
    shell(f, o - UP * 9.0, UP, RIGHT, NEAR, 15.0, 19.0, 17.0, 6, 17, "head", thick=3.0)
    for g in (-1.0, 1.0):                                        # eyes that stand up
        c = o + at(16.0 * g, -1.0, 11.0)
        shell(f, c, NEAR, RIGHT, UP, 8.6, 8.0, 8.0, 6, 11, "eye", thick=2.6, skip=lambda p, c=c: abs(float((p - c) @ UP)) < 2.2 and abs(float((p - c) @ RIGHT)) < 5.6 and float((p - c) @ NEAR) > 3.0)
    for k in range(8):                                           # each arm has its own share of the width, near and far by turns
        v = (k - 3.5) / 3.5
        s = 1.0 if v > 0 else -1.0
        z = 13.0 if k % 2 else -13.0
        w = abs(v)
        u = W.unit(RIGHT * v * 1.4 + NEAR * z / 13.0 * 0.6)
        b = o + at(17.0 * v, -17.0, z * 0.8)
        L = 1.0 - 0.30 * w
        curl = s * (1.0 if k not in (3, 4) else -1.0)
        way = [b, b + at(12.0 * v, -16.0 * L, z * 0.3), b + at(30.0 * v, -40.0 * L, z * 0.5), b + at(40.0 * v, -64.0 * L, z * 0.6), b + at(41.0 * v + 9.0 * curl, -79.0 * L, z * 0.6), b + at(41.0 * v + 20.0 * curl, -74.0 * L, z * 0.6), b + at(41.0 * v + 18.0 * curl, -62.0 * L, z * 0.6)]
        hose(f, way, 5.0, 1.9, 16, "arm", around=6)
        for i in range(6):                                       # suckers along the under side
            q = (i + 1.0) / 7.0
            j = q * 3.6
            m = int(j)
            p = way[m] + (way[m + 1] - way[m]) * (j - m)
            f.plate(p - u * (6.4 - 3.4 * q) - UP * (3.0 - 1.4 * q), W.unit(-u - UP * 0.4), UP, (4.4 - 1.6 * q, 3.2, 4.4 - 1.6 * q), "sucker")
    # the squid, head down
    x = 58.0
    pts = [at(x, y) for y in (112.0, 96.0, 70.0, 36.0, 4.0, -10.0)]
    body(f, pts, [2.4, 9.0, 15.0, 18.0, 18.0, 16.0], [2.4, 8.0, 13.0, 16.0, 16.0, 14.0], 18, 15, "mantle", thick=3.0)
    for g in (-1.0, 1.0):                                        # its two fins: one arrowhead
        for i in range(8):
            y = 108.0 - 7.4 * i
            r = float(np.interp(-y, [-112.0, -96.0, -70.0, -36.0], [2.4, 9.0, 15.0, 18.0]))
            w = 40.0 * math.sin(math.pi * min(1.0, (i + 0.6) / 8.6)) ** 0.8 * (1.0 if i < 5 else 0.86)
            m = max(1, int(w / 8.0))
            for k in range(m):
                f.plate(at(x + g * (r + 2.0 + w * (k + 0.5) / m), y - 0.16 * w * (k + 0.5) / m, 0.0), NEAR, RIGHT, (6.8, 3.0, w / m * 0.92), "fin")
    h = at(x, -24.0)
    shell(f, h, UP, RIGHT, NEAR, 11.0, 14.0, 12.0, 5, 13, "head", thick=3.0)
    for g in (-1.0, 1.0):
        c = h + at(14.0 * g, 0.0, 4.0)
        shell(f, c, W.unit(RIGHT * g + NEAR * 0.6), UP, NEAR, 7.0, 7.4, 7.4, 5, 10, "eye", thick=2.6, skip=lambda p, c=c, g=g: np.linalg.norm(p - c - W.unit(RIGHT * g + NEAR * 0.6) * 7.0) < 4.0)
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        u = RIGHT * math.cos(a) + NEAR * math.sin(a)
        b = h - UP * 12.0 + u * 8.0
        string(f, [b, b + u * 4.0 - UP * 18.0, b + u * 8.0 - UP * 36.0, b + u * 13.0 - UP * 48.0], [6.0, 5.4, 4.0, 2.4], 0.9, "arm", step=6.4)
    for g in (-1.0, 1.0):                                        # the two long ones
        b = h + at(12.0 * g, -10.0, 0.0)
        way = [b, b + at(9.0 * g, -18.0), b + at(17.0 * g, -42.0), b + at(13.0 * g, -66.0), b + at(19.0 * g, -78.0)]
        string(f, way, [3.6, 3.4, 3.4, 3.4, 4.0], 0.95, "long arm", step=7.4)
        c = b + at(21.0 * g, -90.0)
        shell(f, c, W.unit(at(0.2 * g, -1.0)), RIGHT, NEAR, 13.0, 6.4, 4.4, 5, 9, "paddle", thick=2.8)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def hundred_or_thousand():
    """A centipede and a millipede seen from above, side by side: the centipede flat and quick, one long leg to each side of every plate, two long feelers and a pair of fangs, the millipede a round tube of close rings with a fringe of short fine legs, two to every ring, and its head end curling in."""
    f = Figure()
    # flat and quick
    n = 17
    spine = lambda q: at(-58.0 + 17.0 * math.sin(4.6 * q + 0.4), 84.0 - 172.0 * q)
    for i in range(n):
        q = (i + 0.5) / n
        p = spine(q)
        d = W.unit(spine(q + 0.01) - spine(q - 0.01))
        e = W.unit(np.cross(NEAR, d))
        if float(e @ RIGHT) < 0:
            e = -e
        w = 25.0 * (0.80 + 0.28 * math.sin(math.pi * min(1.0, q + 0.12)) - 0.30 * q * q)
        for t in (-1.0, 0.0, 1.0):                               # a plate in three, low at the sides
            f.plate(p + e * t * w * 0.33 + NEAR * (3.4 - 2.6 * abs(t)), W.unit(NEAR + e * t * 0.5), d, (w * 0.31, 3.4, 172.0 / n * 0.80), "plate")
            f.plate(p + e * t * w * 0.33 - NEAR * (3.4 - 1.4 * abs(t)), W.unit(-NEAR + e * t * 0.5), d, (w * 0.31, 3.0, 172.0 / n * 0.80), "plate")
        for g in (-1.0, 1.0):
            sw = 9.0 * math.sin(1.25 * i + (0.0 if g > 0 else 1.6))
            back = -0.30 if i < 3 else (0.3 + 0.5 * q)
            r = p + e * g * w * 0.52
            L = 25.0 + (10.0 if i == n - 1 else 0.0)
            string(f, [r, r + e * g * L * 0.46 + d * (sw * 0.3 + back * 4.0) + NEAR * 4.0, r + e * g * L * (0.9 if i < n - 1 else 0.5) + d * (sw + back * 20.0) - NEAR * 3.0], [4.4, 4.0, 2.6], 0.9, "leg", step=6.0)
    h = spine(-0.012)
    shell(f, h + UP * 2.0, UP, RIGHT, NEAR, 9.0, 11.4, 6.0, 5, 12, "head", thick=2.8)
    for g in (-1.0, 1.0):
        string(f, [h + at(5.0 * g, 9.0), h + at(12.0 * g, 21.0, 3.0), h + at(25.0 * g, 27.0, 4.0), h + at(35.0 * g, 20.0, 4.0)], [3.4, 3.2, 3.0, 2.4], 0.9, "feeler", step=6.0)
        string(f, [h + at(12.0 * g, 0.0, -2.0), h + at(14.0 * g, 9.0, -2.0), h + at(5.0 * g, 15.0, -2.0)], [5.0, 4.4, 2.6], 0.9, "fang", step=5.0)
    # round and slow
    m = 33
    way = []
    for i in range(m + 1):
        s = i / m
        if s < 0.62:
            way.append(at(66.0 - 9.0 * math.sin(math.pi * s / 0.62), -96.0 + 134.0 * s / 0.62))
        else:                                                    # the curl of the front end
            a = (s - 0.62) / 0.38 * 4.5
            r = 27.0 - 12.0 * (s - 0.62) / 0.38
            way.append(at(66.0 - 27.0 + r * math.cos(a), 38.0 + r * math.sin(a) + 2.0 * a))
    for i in range(m):
        d = W.unit(way[i + 1] - way[i])
        e = W.unit(np.cross(NEAR, d))
        c = (way[i] + way[i + 1]) / 2
        L = float(np.linalg.norm(way[i + 1] - way[i]))
        r = 9.6 * min(1.0, 0.62 + i / 7.0, 0.80 + (m - i) / 16.0)
        for k in range(9):
            a = TAU * k / 9 + math.pi / 2
            u = e * math.cos(a) + NEAR * math.sin(a)
            f.plate(c + u * r, u, d, (TAU * r / 9 * 0.92, 3.4, L * 0.74), "ring")
        for g in (-1.0, 1.0):
            for j in (-0.25, 0.25):                              # two to a side on every ring
                wave = 2.4 * math.sin(0.9 * i + 2.0 * j)
                p = c + d * L * j + e * g * (r + 5.0) - NEAR * 5.0
                f.plate(p + d * wave * 0.5, NEAR, W.unit(e * g + d * wave * 0.16 - NEAR * 0.3), (1.7, 2.0, 8.4), "leg")
    d = W.unit(way[-1] - way[-2])
    e = W.unit(np.cross(NEAR, d))
    h = way[-1] + d * 5.0
    shell(f, h, d, e, NEAR, 7.0, 8.0, 7.4, 4, 9, "head", thick=2.8)
    for g in (-1.0, 1.0):
        string(f, [h + d * 5.0 + e * g * 4.0 + NEAR * 4.0, h + d * 9.0 + e * g * 7.0 + NEAR * 13.0], [2.8, 2.4], 0.9, "feeler", step=5.0)
    for k in range(9):                                           # a leaf between them
        q = (k + 0.5) / 9
        ww = 23.0 * math.sin(math.pi * (0.08 + 0.84 * q))
        c = at(4.0 + 6.0 * q, -98.0 + 56.0 * q, -7.0)
        for g in (-1.0, 1.0):
            if k == 0 and g > 0:
                string(f, [c - UP * 18.0 - RIGHT * 3.0, c - UP * 3.0], [3.0, 3.0], 0.9, "stalk", step=6.0)
            f.plate(c + RIGHT * g * ww * 0.30, W.unit(NEAR + RIGHT * g * 0.3), W.unit(UP + RIGHT * 0.2 * g), (ww * 0.46, 2.8, 5.8), "leaf")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DragonOrDamsel": (dragon_or_damsel, "A dragonfly with its wings held out beside a damselfly with its wings shut, both among the reeds", "Ask it to sit down. Arms out, or hands folded? Each element is its own plant."),
    "EightOrTen": (eight_or_ten, "An octopus beside a squid: a round bag and eight curling arms, a pointed tube with fins and ten", "Both have three hearts and blue blood. Count what is left over. Each element is its own plant."),
    "HundredOrThousand": (hundred_or_thousand, "A centipede beside a millipede: one long leg a side to each plate, and two short ones a side to each ring", "Neither can count. The one with fewer legs is the one in a hurry. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
