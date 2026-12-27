#!/usr/bin/env python3
"""Bringing it home: a robin at a worm, a shrike at its larder, and an emu father with his striped chicks."""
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


def songbird(f, c, s, tilt, part, tail=0.0, head_at=(38.0, 30.0), head_tilt=0.0, beak=(20.0, 0.0), mask=False, breast=None):
    """A round perching bird facing right: a drop of a body, a big head, a folded wing and a straight tail. Returns its head, and the way it looks."""
    ca, sa = math.cos(tilt), math.sin(tilt)
    d, o = P(ca, sa), P(-sa, ca)
    at = lambda x, y=0.0, z=0.0: c + (d * x + o * y + NEAR * z) * s

    def fold(p):                                                 # a dark line round the breast patch
        if breast is None:
            return False
        x, y = float((p - c) @ d) / s, float((p - c) @ o) / s
        return abs(math.hypot(x - breast[0], y - breast[1]) - breast[2]) < 3.4
    body(f, [at(-46.0, 0.0), at(-34.0, 1.0), at(-6.0, 0.0), at(20.0, 6.0), at(32.0, 20.0)], [10.0 * s, 20.0 * s, 31.0 * s, 28.0 * s, 17.0 * s], [9.0 * s, 17.0 * s, 26.0 * s, 24.0 * s, 16.0 * s], 19, 22, part, thick=3.2, skip=fold)
    h = at(*head_at)
    e, u = P(math.cos(tilt + head_tilt), math.sin(tilt + head_tilt)), P(-math.sin(tilt + head_tilt), math.cos(tilt + head_tilt))
    if mask:
        cut = lambda p: abs(float((p - h) @ u) / s - 2.0) < 4.4 and float((p - h) @ e) / s > -14.0
    else:
        cut = lambda p: math.hypot(float((p - h) @ e) / s - 8.0, float((p - h) @ u) / s - 4.0) < 5.0
    shell(f, h, e, u, NEAR, 21.0 * s, 20.0 * s, 18.0 * s, 14, 21, part, thick=3.0, skip=cut)
    if mask:
        for g in (-1.0, 1.0):
            f.plate(h + (e * 8.0 + u * 2.0 + NEAR * 16.6 * g) * s, NEAR * g, e, (5.0 * s, 3.0, 5.0 * s), "eye")
    b0 = h + (e * 19.0 - u * 1.0) * s
    hose(f, [b0, b0 + (e * beak[0] * 0.6) * s, b0 + (e * beak[0] - u * beak[1]) * s], 5.0 * s, 1.8, 6, "beak", around=7)
    for g in (-1.0, 1.0):                                        # the folded wing, a step out from the flank
        for i in range(4):
            for k in range(5):
                q = k / 4
                p = at(10.0 - 14.0 * i - 3.0 * q, 11.0 - 6.2 * k - 1.0 * i, (29.0 - 2.6 * i) * g)
                f.plate(p, W.unit(NEAR * g + o * (0.4 - 0.5 * q)), W.unit(d + o * 0.22), (5.4 * s, 3.0, 13.4 * s), "wing")
        for k in range(4):
            r = at(-44.0, 7.0 - 5.0 * k, 17.0 * g)
            string(f, [r, r - (d * (26.0 - 5.0 * k) - o * 2.0) * s], [4.8 * s, 3.4 * s], 0.2, "wing", step=7.0)
    td = P(math.cos(tilt + tail + math.pi), math.sin(tilt + tail + math.pi))
    for k in range(5):
        z = (k - 2) * 5.0
        r = at(-44.0, 3.0, z * 0.6)
        string(f, [r, r + td * 26.0 * s + NEAR * z * 0.5 * s, r + td * 58.0 * s + NEAR * z * s], [5.4 * s, 6.4 * s, 6.0 * s], 0.85, "tail", step=8.0)
    return at, e, u, b0 + (e * beak[0] - u * beak[1]) * s


def robin_worm():
    """A robin pulling a worm: a round bird leaning back on two thin straight legs, its breast patch outlined, its beak low, and stretched tight between the beak and a hole in the lawn a ringed worm."""
    f = Figure()
    foot = -92.0
    at, e, u, tip = songbird(f, P(-26.0, 6.0), 1.22, math.radians(4.0), "robin", tail=math.radians(-24.0), head_at=(40.0, 26.0), head_tilt=math.radians(-12.0), beak=(30.0, 1.0), breast=(26.0, -4.0, 25.0))
    for g in (-1.0, 1.0):
        a, b = P(-26.0, -28.0, 12.0 * g), P(-2.0 + 10.0 * g, foot + 3.0, 14.0 * g)
        kn = (a + b) * 0.5 - RIGHT * 9.0
        string(f, [a, kn, b], [6.0, 4.6, 4.6], 0.95, "leg", step=6.4)
        for v in (-0.5, 0.0, 0.5):
            string(f, [b, b + W.unit(RIGHT + NEAR * v) * 24.0], [4.6, 3.0], 0.8, "leg", step=6.0)
        string(f, [b, b - RIGHT * 17.0], [4.6, 3.0], 0.8, "leg", step=6.0)
    hole = P(122.0, foot, 6.0)
    worm = [tip - e * 5.0 + NEAR * 7.0, tip + e * 2.0 - UP * 2.0, tip * 0.5 + hole * 0.5 - UP * 3.0 - RIGHT * 2.0, hole + UP * 2.0, hole - UP * 9.0]
    hose(f, worm, 2.6, 3.4, 26, "worm", around=6)
    for t_ in (0.40, 0.46):                                      # its collar
        p = tip * (1 - t_) + hole * t_ - UP * 2.4
        for k in range(7):
            a = math.tau * k / 7
            v = W.unit(hole - tip)
            w = W.unit(np.cross(NEAR, v))
            f.plate(p + (w * math.cos(a) + NEAR * math.sin(a)) * 4.8, w * math.cos(a) + NEAR * math.sin(a), v, (4.0, 3.0, 6.0), "worm")
    for k in range(9):                                           # crumbs of earth about the hole
        a = math.tau * k / 9
        f.plate(hole + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 16.0 + UP * 3.0, W.unit(UP + RIGHT * math.cos(a) * 0.7 + NEAR * math.sin(a) * 0.7), RIGHT, (9.0, 6.0, 8.0), "earth")
    for k in range(84):                                          # lawn
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        x, z = 6.0 + math.cos(a) * r * 1.02, math.sin(a) * r * 0.70
        if math.hypot(x - 122.0, z - 6.0) < 14.0:
            continue
        f.plate(P(x, foot - 5.0, z), UP, RIGHT, (13.6, 4.0, 13.6), "lawn")
        if k % 2:
            f.plate(P(x + 3.0, foot + 4.0, z), W.unit(NEAR + RIGHT * math.sin(k)), W.unit(UP + RIGHT * 0.4 * math.sin(k * 1.7)), (3.6, 2.4, 14.0), "grass")
    lit(f, clear=22.0, far=145.0)
    return f.finish(38.0, heart=8.0)


def shrike_larder():
    """A shrike at its larder: a hook-beaked bird with a dark mask on the top of a thorn bush, and stuck on the long thorns below it a grasshopper, a beetle and a lizard."""
    f = Figure()
    at, e, u, tip = songbird(f, P(-6.0, 82.0), 0.92, math.radians(38.0), "shrike", tail=math.radians(6.0), head_at=(38.0, 24.0), head_tilt=math.radians(-40.0), beak=(17.0, 7.0), mask=True)
    main = [P(0.0, -146.0), P(-7.0, -90.0), P(8.0, -30.0), P(-4.0, 24.0), P(0.0, 52.0)]
    hose(f, main, 9.0, 5.0, 32, "bush", around=8)
    for g in (-1.0, 1.0):
        string(f, [at(0.0, -28.0, 8.0 * g), P(1.0, 51.0, 5.0 * g)], [4.6, 4.2], 0.95, "leg", step=5.6)
    arms = [(-116.0, -1.0, 74.0, 30.0), (-86.0, 1.0, 96.0, 32.0), (-34.0, -1.0, 104.0, 36.0), (0.0, 1.0, 92.0, 40.0)]
    base = {-116.0: -3.0, -86.0: -6.0, -34.0: 7.0, 0.0: 2.0}
    ends = []
    for y, g, L, rise in arms:
        r = P(base[y], y)
        m1, e1 = r + P(g * L * 0.5, rise * 0.75, 6.0), r + P(g * L, rise, 10.0)
        hose(f, [r, m1, e1], 5.4, 3.0, 14, "bush", around=7)
        ends.append((r, m1, e1, g))
        for k in range(5):                                       # long bare thorns, in pairs
            q = 0.22 + 0.17 * k
            p = r * (1 - 2 * q) + m1 * 2 * q if q < 0.5 else m1 * (2 - 2 * q) + e1 * (2 * q - 1)
            for v in (P(-0.25 * g, 1.0), P(0.45 * g, -1.0)):
                string(f, [p, p + W.unit(v) * 22.0], [4.4, 2.0], 0.95, "thorn", step=5.6)
    r, m1, e1, g = ends[3]                                       # a grasshopper, right
    c = e1 + P(-6.0, 26.0, 4.0)
    string(f, [e1 - P(6.0, 2.0), c + UP * 14.0], [4.4, 2.0], 0.95, "thorn", step=5.6)
    d = W.unit(P(0.95, 0.25))
    o = W.unit(P(-0.25, 0.95))
    shell(f, c, d, o, NEAR, 26.0, 6.4, 6.0, 10, 9, "hopper", thick=2.6)
    shell(f, c + d * 26.0, d, o, NEAR, 7.4, 8.4, 6.4, 4, 9, "hopper", thick=2.6)
    for s_ in (-1.0, 1.0):
        k0 = c - d * 2.0 + NEAR * 6.0 * s_
        string(f, [k0, k0 - d * 19.0 + o * 22.0, k0 - d * 34.0 - o * 13.0], [6.0, 3.4, 2.4], 0.95, "hopper", step=5.4)
        string(f, [c + d * 31.0 + o * 5.0, c + d * 50.0 + o * 19.0 + NEAR * 8.0 * s_], [2.4, 1.8], 0.95, "hopper", step=6.4)
        string(f, [c + d * 13.0, c + d * 17.0 - o * 18.0 + NEAR * 8.0 * s_], [3.0, 2.4], 0.95, "hopper", step=5.4)
    r, m1, e1, g = ends[2]                                       # a lizard, left, hanging over its thorn
    c = e1 + P(4.0, 22.0, 6.0)
    string(f, [e1 + P(4.0, 0.0), c + UP * 13.0], [4.4, 2.0], 0.95, "thorn", step=5.6)
    liz = [c + P(-30.0, -22.0, 4.0), c + P(-20.0, -5.0, 3.0), c, c + P(20.0, -7.0, 3.0), c + P(30.0, -34.0, 4.0), c + P(26.0, -68.0, 4.0)]
    hose(f, liz[1:], 7.4, 2.4, 19, "lizard", around=8)
    v = W.unit(liz[0] - liz[1])
    w = W.unit(np.cross(NEAR, v))
    shell(f, liz[1] + v * 11.0, v, w, NEAR, 13.0, 8.0, 6.4, 6, 10, "lizard", thick=2.6)
    for b0 in (liz[1] + P(5.0, 2.0), liz[3] + P(0.0, 0.0)):
        for s_ in (-1.0, 1.0):
            k1 = b0 + P(-4.0, -13.0, 12.0 * s_)
            string(f, [b0, k1, k1 + P(3.0, -15.0, 2.0 * s_)], [4.4, 3.8, 3.4], 0.9, "lizard", step=5.4)
    r, m1, e1, g = ends[1]                                       # a beetle, right and low
    c = e1 + P(-4.0, 20.0, 6.0)
    string(f, [e1 - P(4.0, 0.0), c - UP * 6.0], [4.4, 2.4], 0.95, "thorn", step=5.6)
    shell(f, c, UP, RIGHT, NEAR, 17.0, 12.4, 8.0, 9, 13, "beetle", thick=2.8, skip=lambda p: abs(float((p - c) @ RIGHT)) < 1.4 and float((p - c) @ UP) < 7.0)
    shell(f, c + UP * 18.0, UP, RIGHT, NEAR, 6.0, 7.0, 5.4, 3, 8, "beetle", thick=2.6)
    for s_ in (-1.0, 1.0):
        for k in range(3):
            q = c + UP * (9.0 - 9.0 * k) + RIGHT * 11.0 * s_
            string(f, [q, q + RIGHT * 11.0 * s_ + UP * (6.0 - 6.0 * k), q + RIGHT * 16.0 * s_ + UP * (15.0 - 15.0 * k)], [3.0, 2.8, 2.2], 0.95, "beetle", step=5.0)
    for y, g, L, rise in arms:                                   # small leaves low on the boughs only
        r = P(base[y], y)
        for k in range(4):
            p = r + P(g * L * (0.14 + 0.09 * k), rise * (0.2 + 0.13 * k), 5.0)
            a = 1.3 * k + y
            v = W.unit(P(math.cos(a), math.sin(a)) + NEAR * 0.5)
            f.plate(p + v * 10.0, W.unit(np.cross(v, P(-math.sin(a), math.cos(a)))), v, (8.0, 2.4, 13.0), "leaf")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=ROOM)


def emu_chicks():
    """An emu father with his chicks: a haystack of long drooping feathers parted along the back, a long thin neck with a small flat-beaked head, two strong bare legs with three toes, and at his feet three small chicks striped along their backs."""
    f = Figure()
    foot = -132.0
    body(f, [P(-78.0, -8.0), P(-62.0, 4.0), P(-24.0, 14.0), P(14.0, 10.0), P(34.0, 14.0)], [13.0, 31.0, 40.0, 33.0, 17.0], [11.0, 27.0, 34.0, 28.0, 14.0], 15, 21, "emu", thick=3.4)
    for g in (-1.0, 1.0):                                        # the coat: long limp feathers from the parting
        for tier in range(3):
            for k in range(13):
                x = -84.0 + 9.0 * k + 3.0 * tier
                ht = float(np.interp(x, [-84, -62, -24, 14, 34], [10, 34, 54, 43, 30]))
                y0 = ht - 17.0 * tier
                z0 = (6.0 + 14.0 * tier + 6.0 * math.sin(math.pi * k / 12)) * g
                L = 38.0 + 5.0 * math.sin(k * 2.1 + tier)
                r = P(x, y0, z0)
                string(f, [r, r + P(-9.0, -L * 0.45, 9.0 * g), r + P(-20.0, -L, 7.0 * g)], [6.0, 6.0, 3.0], 0.4, "coat", step=9.0)
    hose(f, [P(30.0, 16.0), P(50.0, 34.0), P(58.0, 70.0), P(62.0, 110.0)], 15.0, 6.4, 21, "neck", around=10)
    h = P(68.0, 122.0)
    d = W.unit(P(0.96, -0.20))
    o = W.unit(P(0.20, 0.96))
    shell(f, h, d, o, NEAR, 16.0, 12.0, 11.0, 9, 14, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 4.0, float((p - h) @ o) - 2.0) < 3.6)
    for i in range(5):                                           # the beak, flat and broad
        q = (i + 0.5) / 5
        for k in range(7):
            b = math.tau * k / 7
            f.plate(h + d * (13.0 + 23.0 * q) - o * 2.0 + NEAR * 7.4 * (1 - 0.5 * q) * math.cos(b) + o * 4.4 * (1 - 0.4 * q) * math.sin(b), W.unit(o * math.sin(b) + NEAR * 0.5 * math.cos(b)), d, (5.4, 2.6, 4.4), "beak")
    for k in range(6):                                           # hair standing on the crown
        r = h - d * (11.0 - 3.4 * k) + o * 10.0
        string(f, [r, r + o * 7.0 - d * 6.0], [3.0, 2.2], 0.9, "coat", step=5.6)
    for g, step in ((1.0, 20.0), (-1.0, -20.0)):
        z = 14.0 * g
        a, k1, b = P(-22.0, -12.0, z), P(-34.0 + step * 0.6, -66.0, z), P(-18.0 + step, foot + 4.0, z)
        hose(f, [a, k1], 14.0, 7.0, 9, "leg", around=9)
        hose(f, [k1, b], 6.4, 5.0, 10, "leg", around=7)
        for v in (-0.6, 0.0, 0.6):
            string(f, [b, b + W.unit(RIGHT + NEAR * v) * 26.0], [7.0, 5.0], 0.7, "leg", step=6.4)
    for (x, z, s, up) in ((52.0, 60.0, 1.0, 0.0), (-84.0, 44.0, 0.94, 0.3), (110.0, 6.0, 0.9, -0.2)):      # the chicks
        c = P(x, foot + 37.0 * s, z)
        a0 = 0.10 + up * 0.3
        d1, o1 = P(math.cos(a0), math.sin(a0)), P(-math.sin(a0), math.cos(a0))
        n = 11
        for i in range(n):
            q = (i + 0.5) / n
            r = 19.0 * s * math.sqrt(max(0.05, 1.0 - (2 * q - 1.0) ** 2))
            for k in range(12):
                b = math.tau * k / 12
                if k in (1, 4, 7, 10) and 0.1 < q < 0.92:
                    continue                                     # stripes, end to end
                u1 = o1 * math.sin(b) + NEAR * math.cos(b)
                f.plate(c + d1 * (-25.0 + 50.0 * q) * s + u1 * r, W.unit(u1), d1, (math.tau * r / 12 * 0.94, 2.8, 4.5 * s), "chick")
        nk = c + (d1 * 21.0 + o1 * 8.0) * s
        hd = nk + (d1 * 11.0 + o1 * 26.0) * s
        hose(f, [nk, hd], 7.0 * s, 5.4 * s, 5, "chick", around=8)
        shell(f, hd + d1 * 3.0 * s + o1 * 4.0 * s, d1, o1, NEAR, 10.0 * s, 8.4 * s, 7.6 * s, 6, 10, "chick", thick=2.6)
        string(f, [hd + (d1 * 11.0 + o1 * 3.0) * s, hd + (d1 * 23.0 + o1 * 1.0) * s], [5.0, 3.4], 0.7, "chick", step=5.0)
        for g in (-1.0, 1.0):
            t0 = c - o1 * 13.0 * s + NEAR * 6.0 * g
            t1 = P(x + 5.0 * g, foot + 2.0, z + 7.0 * g)
            string(f, [t0, t1], [4.6, 4.0], 0.95, "chick", step=5.6)
            string(f, [t1, t1 + RIGHT * 11.0], [4.6, 3.4], 0.8, "chick", step=5.0)
    for k in range(80):
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.08, math.sin(a) * r * 0.72
        f.plate(P(x, foot - 5.0 + 2.0 * math.sin(x * 0.05), z), W.unit(UP + RIGHT * 0.10 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 15.0), "ground")
    lit(f, clear=24.0, far=155.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "RobinWorm": (robin_worm, "a lawn, a round bird leaning back on thin legs, and something long and ringed stretched tight between its beak and a hole",
        "Neither of them will let go first. Each element is its own plant."),
    "ShrikeLarder": (shrike_larder, "a bush with very long thorns, a hook-beaked bird in a mask on top, and a hopper, a beetle and a lizard hung up below",
        "It keeps a tidy pantry. Each element is its own plant."),
    "EmuChicks": (emu_chicks, "a haystack on two strong legs with a thin neck, and three small striped ones about its feet",
        "He sat eight weeks without his dinner. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
