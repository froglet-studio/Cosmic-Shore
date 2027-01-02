#!/usr/bin/env python3
"""Whole lives on one wall chart: a bean, a hen and a jellyfish, each in a ring of bent arrows."""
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


class Wall:
    """A wall chart that leans a little back: x to the right, y up it, z out of it, and a ring of bent arrows on it."""

    def __init__(self, f, lean=74.0):
        ca, sa = math.cos(math.radians(lean)), math.sin(math.radians(lean))
        self.f, self.N, self.V = f, P(0.0, ca, sa), P(0.0, sa, -ca)

    def at(self, x, y, z=0.0):
        return RIGHT * x + self.V * y + self.N * z

    def ring(self, starts, span, R=88.0):
        """Bent arrows, clockwise, each from its start in degrees over a span."""
        f = self.f
        for a0 in starts:
            for k in range(6):
                a = math.radians(a0 - span * k / 6)
                f.plate(self.at(R * math.cos(a), R * math.sin(a)), self.N, RIGHT * -math.sin(a) + self.V * math.cos(a), (7.0, 4.0, 7.6), "arrow")
            a = math.radians(a0 - span)
            tip = self.at(R * math.cos(a), R * math.sin(a))
            v = RIGHT * math.sin(a) - self.V * math.cos(a)
            for y, wide in ((0.0, 27.0), (5.6, 20.0), (11.2, 13.0), (16.8, 6.0)):      # a solid head: rows that touch are dropped, and it reads as a bar
                f.plate(tip + v * y, self.N, v, (wide, 4.0, 5.2), "arrow")

    def leaf(self, r, a, L, wide, part, curl=0.0):
        """A flat leaf from r at the angle a (degrees), in two halves on a dark rib."""
        v = RIGHT * math.cos(math.radians(a)) + self.V * math.sin(math.radians(a))
        e = W.unit(np.cross(self.N, v))
        m = max(4, int(L / 6.4))
        for i in range(m):
            q = (i + 0.5) / m
            ww = wide * math.sin(math.pi * (0.10 + 0.84 * q) ** 0.8)
            for g in (-1.0, 1.0):
                self.f.plate(r + v * L * q + e * ww * 0.27 * g + self.N * (curl * q * q), W.unit(self.N + e * 0.35 * g), W.unit(v + e * 0.35 * g), (ww * 0.46, 2.8, L / m * 0.96), part)


def sprout_ages():
    """The ages of a bean plant in a ring: a dry bean with its scar, a bean split with a root coming down, a seedling bent like a hook with its two seed leaves, and a tall plant with pods, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((60.0, -36.0, -122.0, 148.0), 30.0)

    def bean(x, y, s, tilt, scar=True):
        a = math.radians(tilt)
        d, o = RIGHT * math.cos(a) + V * math.sin(a), -RIGHT * math.sin(a) + V * math.cos(a)
        for i in range(13):
            q = (i + 0.5) / 13
            t = -1.0 + 2.0 * q
            r = 17.0 * math.sqrt(max(0.05, 1.0 - t * t)) * s
            p0 = at(x, y) + d * 31.0 * t * s + o * (-16.0 * t * t + 6.0) * s
            m = max(6, int(math.tau * r / 7.0))
            for k in range(m):
                b = math.tau * (k + 0.5 * (i % 2)) / m
                u = o * math.cos(b) + N * math.sin(b)
                if scar and abs(t) < 0.34 and 0.15 < math.sin(b) and -0.95 < math.cos(b) < 0.10:
                    continue                                     # the scar where it hung in the pod
                f.plate(p0 + u * r, u, W.unit(d - o * 1.0 * t), (math.tau * r / m * 0.94, 3.0, 4.6 * s), "bean")
    bean(0.0, 100.0, 1.12, 0.0)
    bean(106.0, 24.0, 0.94, 78.0, scar=False)                    # split, with a root
    root = [at(98.0, 6.0), at(108.0, -14.0), at(100.0, -36.0), at(106.0, -56.0)]
    hose(f, root, 5.4, 2.2, 11, "root", around=7)
    for k in range(6):
        p = root[1] * (1 - k / 6) + root[3] * (k / 6)
        string(f, [p, p + (RIGHT * (1.0 if k % 2 else -1.0) - V * 0.5) * 13.0], [2.6, 1.8], 0.9, "root", step=5.0)
    base = at(6.0, -128.0)                                       # the hook, with its seed leaves half out
    hook = [base, base + V * 30.0, base + V * 56.0 - RIGHT * 5.0, base + V * 66.0 - RIGHT * 20.0, base + V * 54.0 - RIGHT * 32.0]
    hose(f, hook, 5.0, 4.6, 15, "stem", around=7)
    for g in (-1.0, 1.0):
        c.leaf(hook[-1], -112.0 + 32.0 * g, 26.0, 21.0, "seedleaf")
    for k, (a, L) in enumerate(((-140.0, 30.0), (-90.0, 34.0), (-42.0, 30.0))):
        v = RIGHT * math.cos(math.radians(a)) + V * math.sin(math.radians(a))
        string(f, [base, base + v * L * 0.5, base + v * L - V * 4.0], [4.0, 3.0, 2.0], 0.9, "root", step=6.0)
    for k in range(9):
        f.plate(base + RIGHT * (-38.0 + 9.6 * k) - V * 1.0, V, RIGHT, (9.0, 4.0, 8.6), "soil")
    b0 = at(-108.0, -62.0)                                       # the grown plant
    st = [b0, b0 + V * 40.0 + RIGHT * 5.0, b0 + V * 82.0 - RIGHT * 4.0, b0 + V * 124.0 + RIGHT * 3.0]
    hose(f, st, 5.4, 3.0, 21, "stem", around=7)
    for t, a in ((0.22, 160.0), (0.46, 28.0), (0.62, 156.0), (0.82, 30.0), (1.0, 100.0)):
        q = t * 3
        i = min(int(q), 2)
        p = st[i] * (1 - q + i) + st[i + 1] * (q - i)
        v = RIGHT * math.cos(math.radians(a)) + V * math.sin(math.radians(a))
        if t < 1.0:
            string(f, [p, p + v * 14.0], [3.4, 3.0], 0.9, "stem", step=5.4)
            p = p + v * 14.0
        c.leaf(p, a, 38.0, 32.0, "leaf")
    for t, g in ((0.44, -1.0), (0.68, 1.0), (0.27, 1.0)):        # pods, bumped by their beans
        q = t * 3
        i = min(int(q), 2)
        p = st[i] * (1 - q + i) + st[i + 1] * (q - i)
        way = [p, p + RIGHT * 9.0 * g - V * 6.0, p + RIGHT * 15.0 * g - V * 26.0, p + RIGHT * 13.0 * g - V * 46.0]
        hose(f, way, 3.0, 2.4, 9, "pod", around=6)
    lit(f, clear=20.0, far=150.0)
    return f.finish(38.0, heart=8.0)


def chick_ages():
    """The ages of a hen in a ring: a whole egg, an egg cracked round with a beak at the crack, a ball of down on two legs, and the hen with her comb and her tail up, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((60.0, -36.0, -122.0, 150.0), 30.0)

    def egg(x, y, s, cut):
        o = at(x, y)
        n = 14
        for i in range(n):
            q = (i + 0.5) / n
            t = -1.0 + 2.0 * q
            r = 23.0 * math.sqrt(max(0.04, 1.0 - t * t)) * (1.0 - 0.17 * t) * s
            m = max(6, int(math.tau * r / 7.6))
            for k in range(m):
                b = math.tau * (k + 0.5 * (i % 2)) / m
                u = RIGHT * math.cos(b) + N * math.sin(b)
                h = 31.0 * t * s
                if cut and abs(h - 7.0 - 5.0 * math.copysign(1.0, math.sin(7.0 * b))) < 3.4:
                    continue                                     # a crack in teeth, all the way round
                if cut and math.sin(b) > 0.55 and abs(math.cos(b)) < 0.55 and -6.0 < h < 15.0:
                    continue                                     # and a hole
                f.plate(o + u * r + V * h, W.unit(u + V * 0.7 * t), V, (math.tau * r / m * 0.94, 3.0, 4.4 * s), "egg")
    egg(0.0, 102.0, 1.12, False)
    egg(106.0, 0.0, 1.16, True)
    hose(f, [at(106.0, 4.0, 14.0), at(108.0, 3.0, 27.0), at(110.0, 0.0, 37.0)], 6.4, 1.8, 7, "beak", around=7)
    q0 = at(0.0, -96.0)                                          # the chick
    shell(f, q0, V, RIGHT, N, 20.0, 23.0, 19.0, 11, 19, "down", thick=3.0)
    hd = q0 + V * 27.0 + RIGHT * 13.0
    shell(f, hd, RIGHT, V, N, 14.0, 13.4, 12.4, 9, 15, "down", thick=2.8, skip=lambda p: math.hypot(float((p - hd) @ RIGHT) - 5.0, float((p - hd) @ V) - 3.0) < 3.4)
    hose(f, [hd + RIGHT * 12.0, hd + RIGHT * 22.0 - V * 1.0], 4.4, 1.8, 4, "beak", around=6)
    for g in (-1.0, 1.0):
        l0 = q0 - V * 17.0 + RIGHT * 6.0 * g
        string(f, [l0, l0 - V * 17.0], [3.6, 3.4], 0.95, "leg", step=5.0)
        for v in (-0.8, 0.0, 0.8):
            string(f, [l0 - V * 17.0, l0 - V * 19.0 + W.unit(RIGHT * 0.6 + N * v) * 11.0], [3.4, 2.4], 0.8, "leg", step=5.0)
    for i in range(3):
        for k in range(3):
            f.plate(q0 + RIGHT * (-4.0 - 6.0 * i) + V * (4.0 - 6.0 * k + 2.0 * i) + N * (20.0 - 1.6 * i), N, W.unit(-RIGHT + V * 0.3), (5.0, 3.0, 7.0), "down")
    h0 = at(-110.0, 6.0)                                         # the hen, facing in
    body(f, [h0 - RIGHT * 34.0 + V * 9.0, h0 - RIGHT * 22.0 + V * 2.0, h0, h0 + RIGHT * 20.0 + V * 5.0, h0 + RIGHT * 28.0 + V * 24.0, h0 + RIGHT * 31.0 + V * 40.0], [8.0, 19.0, 25.0, 21.0, 12.0, 8.0], [7.0, 16.0, 20.0, 17.0, 10.0, 7.4], 19, 19, "hen", thick=3.2)
    hh = h0 + RIGHT * 34.0 + V * 46.0
    shell(f, hh, RIGHT, V, N, 11.0, 10.0, 9.0, 7, 12, "head", thick=2.6, skip=lambda p: math.hypot(float((p - hh) @ RIGHT) - 3.0, float((p - hh) @ V) - 2.0) < 3.0)
    hose(f, [hh + RIGHT * 9.0, hh + RIGHT * 19.0 - V * 3.0], 4.0, 1.6, 4, "beak", around=6)
    for k in range(5):                                           # comb
        r = hh + RIGHT * (-9.0 + 4.4 * k) + V * 9.0
        string(f, [r, r + V * (9.0 + 4.0 * math.sin(math.pi * (k + 0.5) / 5)) - RIGHT * 2.0], [4.6, 3.4], 0.3, "comb", step=5.0)
    string(f, [hh + RIGHT * 7.0 - V * 9.0, hh + RIGHT * 6.0 - V * 19.0], [5.0, 5.4], 0.4, "comb", step=5.0)
    for k in range(7):                                           # tail, up
        a = math.radians(104.0 + 9.0 * k)
        v = RIGHT * math.cos(a) + V * math.sin(a)
        r = h0 - RIGHT * 28.0 + V * (12.0 - 1.4 * k)
        string(f, [r, r + v * 22.0, r + v * (42.0 - 2.0 * k)], [6.0, 7.0, 5.0], 0.3, "tail", step=7.0)
    for i in range(4):
        for k in range(4):
            f.plate(h0 + RIGHT * (13.0 - 11.0 * i) + V * (9.0 - 7.0 * k + 1.0 * i) + N * (22.0 - 0.8 * i), N, W.unit(-RIGHT + V * 0.25), (6.0, 3.0, 11.0), "wing")
    for g in (-1.0, 1.0):
        l0 = h0 - V * 21.0 + RIGHT * 7.0 * g
        string(f, [l0, l0 - V * 30.0], [5.4, 4.0], 0.95, "leg", step=5.6)
        for v in (-0.8, 0.0, 0.8):
            string(f, [l0 - V * 30.0, l0 - V * 32.0 + W.unit(RIGHT * 0.7 + N * v) * 16.0], [4.0, 2.8], 0.8, "leg", step=5.4)
    lit(f, clear=20.0, far=155.0)
    return f.finish(38.0, heart=8.0)


def jelly_ages():
    """The ages of a jellyfish in a ring: a tiny oval swimmer, a polyp like a flower on a stalk, a stalk stacked like saucers with the top one lifting off, a little eight-armed star, and the grown jellyfish with its bell and long arms, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    for a0, span in ((112.0, 32.0), (33.0, 36.0), (-50.0, 20.0), (-107.0, 20.0), (-172.0, 28.0)):
        c.ring((a0,), span)
    for i in range(7):                                           # the oval swimmer, furred
        t = -1.0 + 2.0 * (i + 0.5) / 7
        r = 12.0 * math.sqrt(1.0 - t * t)
        m = max(6, int(math.tau * r / 6.0))
        for k in range(m):
            b = math.tau * k / m
            u = V * math.cos(b) + N * math.sin(b)
            p = at(62.0, 82.0) + RIGHT * 19.0 * t + u * r
            f.plate(p, W.unit(u + RIGHT * t * 0.6), RIGHT, (5.4, 2.8, 5.0), "swimmer")
            if k % 2 == i % 2:
                string(f, [p + u * 2.0, p + u * 10.0 + RIGHT * 4.0 * t], [2.4, 1.8], 0.9, "hair", step=5.0)
    r0 = at(106.0, -62.0)                                        # the polyp
    hose(f, [r0, r0 + V * 24.0], 4.4, 6.0, 5, "stalk", around=8)
    for i in range(3):
        r = 8.0 + 4.4 * i
        for k in range(12):
            a = math.tau * k / 12
            u = RIGHT * math.cos(a) + N * math.sin(a)
            f.plate(r0 + V * (28.0 + 6.0 * i) + u * r, W.unit(u - V * 0.5), V, (r * 0.48, 2.8, 6.4), "cup")
    for k in range(12):
        a = math.tau * k / 12
        u = RIGHT * math.cos(a) + N * math.sin(a)
        p = r0 + V * 44.0 + u * 17.0
        string(f, [p, p + u * 9.0 + V * 11.0, p + u * 21.0 + V * 13.0], [3.2, 2.8, 2.0], 0.9, "tentacle", step=5.4)
    for k in range(6):
        f.plate(r0 + RIGHT * (-20.0 + 8.0 * k) - V * 3.0, V, RIGHT, (8.0, 4.0, 7.4), "stone")
    s0 = at(0.0, -134.0)                                         # the stack of saucers
    hose(f, [s0, s0 + V * 14.0], 4.4, 5.0, 3, "stalk", around=8)
    for i in range(5):
        y = 20.0 + 9.4 * i + (9.0 if i == 4 else 0.0)
        r = 14.0 + 2.6 * i
        for k in range(16):
            a = math.tau * k / 16
            u = RIGHT * math.cos(a) + N * math.sin(a)
            rr = r * (1.0 if k % 2 else 0.76)
            f.plate(s0 + V * (y + (4.0 if k % 2 else 1.0)) + u * rr, W.unit(V - u * 0.6), u, (r * 0.36, 2.8, 8.4), "saucer")
        for k in range(6):
            a = math.tau * k / 6
            u = RIGHT * math.cos(a) + N * math.sin(a)
            f.plate(s0 + V * (y - 1.0) + u * r * 0.36, V, u, (r * 0.36, 2.8, 7.0), "saucer")
    e0 = at(-104.0, -62.0)                                       # the little star
    for k in range(8):
        a = math.tau * k / 8 + 0.2
        u = RIGHT * math.cos(a) + V * math.sin(a)
        w = W.unit(np.cross(N, u))
        for i in range(4):
            f.plate(e0 + u * (6.0 + 6.0 * i), W.unit(N - u * 0.12 * i), u, (6.4 - 0.6 * i, 3.0, 5.8), "star")
        for g in (-1.0, 1.0):
            string(f, [e0 + u * 26.0 + w * 2.4 * g, e0 + u * 37.0 + w * 7.0 * g], [4.4, 3.0], 0.4, "star", step=5.4)
    j0 = at(-80.0, 92.0)                                         # the grown jelly
    for i in range(9):
        th = math.pi / 2 * (i + 0.5) / 9 * 1.12
        r, y = 38.0 * math.sin(th), 30.0 * math.cos(th)
        m = max(5, int(math.tau * r / 8.0))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(a) + N * math.sin(a)
            f.plate(j0 + u * r + V * y, W.unit(u * math.sin(th) + V * math.cos(th) * 1.2), W.unit(u * math.cos(th) - V * math.sin(th)), (math.tau * r / m * 0.94, 2.8, 7.0), "bell")
    for k in range(16):
        a = math.tau * k / 16
        u = RIGHT * math.cos(a) + N * math.sin(a)
        p = j0 + u * 37.0 - V * 6.0
        string(f, [p, p - V * 24.0 + RIGHT * 4.0, p - V * (44.0 + 6.0 * math.sin(k * 2.0)) - RIGHT * 3.0], [2.6, 2.2, 1.6], 0.95, "tentacle", step=6.4)
    for k in range(4):
        a = math.tau * k / 4 + 0.6
        u = RIGHT * math.cos(a) + N * math.sin(a)
        p = j0 + u * 7.0 + V * 6.0
        string(f, [p, p - V * 26.0 + u * 5.0, p - V * 58.0 + u * 2.0 - RIGHT * 5.0], [8.0, 7.4, 3.0], 0.4, "arm", step=7.0)
    lit(f, clear=20.0, far=155.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SproutAges": (sprout_ages, "a ring of bent arrows, and between them a bean, a bean with a root, a bent hook with two leaves, and a tall one hung with pods",
        "It ends with what it began with, several times over. Each element is its own plant."),
    "ChickAges": (chick_ages, "a ring of bent arrows, and between them an egg, an egg with a crack in it, a ball of down, and a comb with a tail",
        "Nobody has settled which goes first. Each element is its own plant."),
    "JellyAges": (jelly_ages, "a ring of bent arrows, and between them a small oval swimmer, a flower on a stalk, a stack of saucers, a star, and a bell trailing threads",
        "For half its life it is a pile of plates. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
