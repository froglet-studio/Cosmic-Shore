#!/usr/bin/env python3
"""You would not believe it: goats standing in a tree, a giant squid, and a sawfish over the sand."""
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


def goats_tree():
    """Goats in a tree: an old twisted trunk with a few long level boughs and thin clumps of leaf, and on the boughs, standing quite at ease, three goats with beards, short tails and horns swept back."""
    f = Figure()
    foot = -148.0
    hose(f, [P(-4.0, foot), P(8.0, -112.0), P(-6.0, -78.0), P(4.0, -44.0)], 19.0, 13.0, 13, "bark", around=11)
    boughs = [[P(4.0, -44.0), P(-34.0, -22.0), P(-84.0, -16.0), P(-138.0, -8.0)], [P(4.0, -44.0), P(42.0, -34.0), P(92.0, -34.0), P(140.0, -24.0)],
              [P(4.0, -44.0), P(-16.0, 0.0, -26.0), P(-8.0, 38.0, -34.0), P(28.0, 60.0, -30.0), P(84.0, 66.0, -26.0)]]
    for b in boughs:
        hose(f, b, 9.4, 5.0, 19, "bark", around=8)

    def goat(x, y, z, s, g, look):
        q = lambda a, b, c=0.0: P(x + g * a * s, y + b * s, z + c * s)
        body(f, [q(-34, 34), q(-26, 37), q(-6, 35), q(16, 36), q(27, 40)], [7.0 * s, 13.0 * s, 15.0 * s, 14.4 * s, 9.0 * s], [6.0 * s, 10.0 * s, 12.0 * s, 11.0 * s, 7.0 * s], 11, 14, "goat", thick=3.0)
        n0, n1 = q(20, 42), q(35, 64)
        hose(f, [n0, n1], 10.0 * s, 7.0 * s, 4, "goat", around=9)
        h = q(42, 68)
        d = W.unit(P(g * 0.85, look))
        o = W.unit(np.cross(NEAR, d))
        o = o if o @ UP > 0 else -o
        shell(f, h, d, o, NEAR, 15.0 * s, 7.4 * s, 6.4 * s, 9, 10, "goat", thick=2.6)
        string(f, [h + d * 7.0 * s - o * 6.0 * s, h + d * 5.0 * s - o * 21.0 * s], [5.0 * s, 2.6], 0.8, "beard", step=5.0)
        for c in (-1.0, 1.0):
            r = h - d * 6.0 * s + o * 6.0 * s + NEAR * 3.4 * c * s
            string(f, [r, r + o * 14.0 * s - d * 5.0 * s, r + o * 22.0 * s - d * 18.0 * s, r + o * 19.0 * s - d * 32.0 * s], [5.4 * s, 5.0 * s, 4.4 * s, 2.4], 0.95, "horn", step=6.0)
            string(f, [r - d * 4.0 * s - o * 4.0 * s, r - d * 12.0 * s - o * 7.0 * s + NEAR * 9.0 * c * s], [5.0 * s, 3.0], 0.5, "ear", step=5.0)
            for a, f_ in ((19.0, 1.0), (-23.0, -3.0)):
                string(f, [q(a, 26, 6.0 * c), q(a + f_ * 1.0 - (2 if a < 0 else 0), 13, 5.0 * c), q(a + 3.0 * c + f_, 0, 3.6 * c)], [6.4 * s, 5.0 * s, 5.0 * s], 0.95, "leg", step=5.6)
        string(f, [q(-35, 40), q(-43, 50)], [6.0 * s, 3.4], 0.8, "tail", step=5.0)
    goat(-92.0, -9.0, 0.0, 1.10, -1.0, -0.10)
    goat(88.0, -27.0, 0.0, 1.10, 1.0, 0.30)
    goat(46.0, 69.0, -28.0, 1.00, 1.0, -0.45)

    def clump(p, n, r, seed):
        for k in range(n):
            a, b = k * 2.39996 + seed, math.acos(1 - 2 * (k + 0.5) / n)
            u = RIGHT * math.sin(b) * math.cos(a) + UP * math.cos(b) * 0.62 + NEAR * math.sin(b) * math.sin(a)
            f.plate(p + u * r, W.unit(u), W.unit(np.cross(u, RIGHT + UP * 0.3)), (7.0, 3.0, 12.0), "leaf")
    for x, y, z, n, r in ((-150.0, 6.0, 0.0, 17, 17.0), (-34.0, -2.0, 4.0, 13, 14.0), (152.0, -14.0, 0.0, 17, 17.0), (40.0, -18.0, 4.0, 11, 13.0), (102.0, 82.0, -26.0, 19, 18.0), (-20.0, 58.0, -34.0, 19, 19.0), (4.0, 92.0, -30.0, 15, 16.0)):
        clump(P(x, y, z), n, r, x)
    string(f, [P(-8.0, 38.0, -34.0), P(-20.0, 52.0, -34.0)], [7.0, 5.0], 0.9, "bark", step=6.0)
    string(f, [P(-8.0, 38.0, -34.0), P(2.0, 84.0, -31.0)], [7.0, 5.0], 0.9, "bark", step=8.0)
    for k in range(60):
        a = k * 2.39996
        r = 14.0 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 4.0) + RIGHT * math.cos(a) * r * 1.1 + NEAR * math.sin(a) * r * 0.75, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 15.0), "ground")
    lit(f, clear=24.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def squid_giant():
    """A giant squid: a long pointed mantle with a pair of fins at the tip like an arrow, a head with an eye like a dinner plate, eight arms curling, and two tentacles far longer than the rest that end in clubs with suckers."""
    f = Figure()
    d = W.unit(P(0.80, 0.60))                                    # toward the tip
    o = W.unit(P(-0.60, 0.80))
    c = P(6.0, 34.0)
    at = lambda a, b, z=0.0: c + d * a + o * b + NEAR * z
    prof_a, prof_r = [-22, -10, 20, 60, 100, 140], [18.0, 25.0, 27.0, 23.0, 14.0, 3.0]
    n = 25
    for i in range(n):
        a = -22.0 + 162.0 * (i + 0.5) / n
        r = float(np.interp(a, prof_a, prof_r))
        m = max(6, int(round(r * 0.78)))
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            f.plate(at(a, r * math.cos(b), r * 0.92 * math.sin(b)), W.unit(o * math.cos(b) + NEAR * math.sin(b)), d, (math.tau * r / m * 0.92, 3.2, 162.0 / n * 0.92), "mantle")
    for g in (-1.0, 1.0):                                        # fins: a broad arrow head at the tip
        for i in range(10):
            q = (i + 0.5) / 10
            a = 70.0 + 72.0 * q
            r = float(np.interp(a, prof_a, prof_r))
            wide = 40.0 * math.sin(math.pi * min(1.0, 0.10 + 0.88 * q)) ** 0.8
            k = max(1, int(round(wide / 9.0)))
            for j in range(k):
                f.plate(at(a - 0.25 * wide * (j + 0.5) / k, g * (r + 2.0 + wide * (j + 0.5) / k)), NEAR, d, (wide / k * 0.92, 3.4, 6.8), "fin")
    h = at(-40.0, 0.0)
    shell(f, h, d, o, NEAR, 22.0, 18.0, 17.0, 10, 18, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ d), float((p - h) @ o) - 1.0) < 9.4)
    for g in (-1.0, 1.0):                                        # the eye: a ring, a dark plate, a light in it
        for k in range(12):
            a = math.tau * k / 12
            f.plate(h + (d * math.cos(a) + o * math.sin(a)) * 11.0 + o * 1.0 + NEAR * 18.0 * g, NEAR * g, W.unit(-d * math.sin(a) + o * math.cos(a)), (3.6, 4.0, 5.4), "eye")
        f.plate(h + o * 1.0 + NEAR * 15.0 * g, NEAR * g, d, (7.0, 3.0, 7.0), "eye")
    root = lambda k: at(-58.0, 13.0 * math.cos(math.tau * k / 8 + 0.3), 13.0 * math.sin(math.tau * k / 8 + 0.3))
    for k in range(8):                                           # arms, each with its own curl
        t_ = math.tau * k / 8 + 0.3
        u = o * math.cos(t_) + NEAR * math.sin(t_)
        s = 1.0 if math.cos(t_) > 0 else -1.0
        r0 = root(k)
        p1 = r0 - d * 24.0 + u * 12.0
        p2 = r0 - d * (52.0 + 5.0 * (k % 3)) + u * (24.0 + 6.0 * (k % 2))
        p3 = r0 - d * (74.0 + 6.0 * (k % 3)) + u * (42.0 + 5.0 * (k % 2))
        p4 = p3 + u * 13.0 + d * 10.0 + o * 4.0 * s
        string(f, [r0, p1, p2, p3, p4], [10.4, 9.4, 7.4, 5.0, 3.0], 0.9, "arm", step=8.0)
    for g, mid, end in ((1.0, (-110.0, 40.0), (-196.0, 34.0)), (-1.0, (-118.0, -22.0), (-184.0, -50.0))):      # the two long ones
        r0 = at(-58.0, 7.0 * g, 10.0 * g)
        pts = [r0, at(-84.0, 16.0 * g, 14.0 * g), at(mid[0], mid[1], 16.0 * g), at((mid[0] + end[0]) / 2 - 4.0, (mid[1] + end[1]) / 2 + 10.0 * g, 12.0 * g), at(end[0], end[1], 8.0 * g)]
        string(f, pts, [5.4, 4.6, 4.4, 4.4, 5.0], 0.95, "tentacle", step=8.0)
        v = W.unit(pts[-1] - pts[-2])
        w = W.unit(np.cross(NEAR, v))
        for i in range(6):                                       # club, two rows of suckers standing on it
            wide = [7.0, 12.0, 15.0, 14.0, 10.0, 5.0][i]
            p = pts[-1] + v * (5.0 + 7.6 * i)
            f.plate(p, NEAR, v, (wide, 4.4, 7.0), "club")
            if wide > 9:
                for e in (-1.0, 1.0):
                    f.plate(p + w * wide * 0.27 * e + NEAR * 5.4, NEAR, v, (4.4, 4.4, 4.4), "club")
    lit(f, clear=24.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def sawfish_sand():
    """A sawfish over the sand, seen from above: a flat shark's body with two pairs of fins like wings, two back fins and a tail, and out in front a long flat blade of a snout with teeth down both edges; small fish scatter from it."""
    f = Figure()
    ang = math.radians(38.0)
    d = P(math.cos(ang), math.sin(ang))
    o = P(-math.sin(ang), math.cos(ang))
    c = P(-22.0, -14.0)

    def at(a, b, z=0.0):
        s = 0.0016 * a * a if a < 0 else 0.0                      # the tail swings
        return c + d * a + o * (b + s) + NEAR * (44.0 + z)
    half = lambda a: float(np.interp(a, [-140, -110, -60, -10, 30, 62, 84], [2.0, 6.0, 13.0, 24.0, 30.0, 27.0, 10.0]))
    n = 31
    for i in range(n):
        a = -140.0 + 224.0 * (i + 0.5) / n
        w = half(a)
        hh = w * 0.46 + 2.0
        m = max(6, int(round(w * 0.74)))
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            if 60.0 < a < 70.0 and 0.45 < abs(math.cos(b)) < 0.80 and math.sin(b) > 0:
                continue                                         # eyes, on top
            f.plate(at(a, w * math.cos(b), hh * math.sin(b)), W.unit(o * math.cos(b) / w + NEAR * math.sin(b) / hh), d, (math.pi * (w + hh) / m * 0.92, 3.2, 224.0 / n * 0.92), "fish")
    for i in range(12):                                          # the saw
        a = 88.0 + 7.4 * i
        w = 15.0 - 0.45 * i
        for e in (-0.5, 0.5):
            f.plate(at(a, w * 0.5 * e, 0.0), NEAR, d, (w * 0.47, 3.6, 6.8), "saw")
        for g in (-1.0, 1.0):
            f.plate(at(a + 1.0, g * (w * 0.5 + 6.0), 0.0), NEAR, W.unit(o * g + d * 0.12), (3.2, 3.2, 9.4), "tooth")
    for g in (-1.0, 1.0):
        for a0, a1, span, m in ((54.0, -8.0, 62.0, 6), (-34.0, -66.0, 36.0, 4)):       # wings
            for j in range(m):
                q = (j + 0.5) / m
                lead, trail = a0 - 34.0 * q, a1 + 2.0 * q
                k = max(1, int(round((lead - trail) / 9.4)))
                for i in range(k):
                    a = trail + (lead - trail) * (i + 0.5) / k
                    f.plate(at(a, g * (half(a) - 1.0 + span * q), -4.0 - 5.0 * q), W.unit(NEAR + o * 0.15 * g), d, (span / m * 0.92, 3.4, (lead - trail) / k * 0.92), "fin")
    for a0 in (-30.0, -84.0):                                     # two back fins, laid a little over so they show
        for i in range(4):
            L = 25.0 - 5.0 * i
            f.plate(at(a0 - 3.0 * i, 3.0 + 6.0 * i, half(a0) * 0.46 + 6.0 + 6.0 * i), W.unit(o * -0.7 + NEAR * 0.7), d, (8.0, 3.2, L), "fin")
    for g, L in ((1.0, 46.0), (-1.0, 32.0)):                     # tail
        r = at(-138.0, 0.0)
        for i in range(5):
            q = (i + 0.5) / 5
            f.plate(r + W.unit(-d * 0.75 + o * g * 0.66) * L * q, NEAR, W.unit(-d * 0.75 + o * g * 0.66), (19.0 * (1 - 0.6 * q), 3.4, L / 5 * 0.92), "fin")
    for x, y, a in ((118.0, 20.0, -0.5), (134.0, -14.0, -0.9), (60.0, 122.0, 1.5), (20.0, 118.0, 2.1), (98.0, -30.0, -1.2), (88.0, 128.0, 1.0), (140.0, 46.0, -0.1)):    # the ones it missed
        v, p = P(math.cos(a), math.sin(a)), P(x, y, 34.0)
        w = P(-math.sin(a), math.cos(a))
        for i, wd in enumerate((5.0, 8.4, 8.0, 5.0)):
            f.plate(p + v * (9.0 - 6.4 * i), NEAR, v, (wd, 5.0, 6.0), "fry")
        for g in (-1.0, 1.0):
            f.plate(p - v * 17.0 + w * 3.6 * g, NEAR, W.unit(-v + w * g * 0.7), (3.4, 3.0, 7.4), "fry")
    for i in range(16):                                          # sand
        for j in range(16):
            x, y = -150.0 + 20.0 * i + 10.0 * (j % 2), -150.0 + 20.0 * j
            if math.hypot(x, y) < 146.0:
                f.plate(P(x, y, 8.0 + 4.0 * math.sin(x * 0.05 + y * 0.03)), NEAR, UP, (6.0, 3.0, 6.0), "sand")
    lit(f, clear=8.0, far=140.0)
    return f.finish(38.0, heart=7.0)


SPECIES = {
    "GoatsTree": (goats_tree, "a twisted old tree with a few level boughs, and three goats standing about in it",
        "There is grass. They have seen it. Each element is its own plant."),
    "SquidGiant": (squid_giant, "a long pointed thing with an arrow for a tail, an eye like a plate, eight curling arms and two far longer",
        "Nobody had filmed one until 2004. Each element is its own plant."),
    "SawfishSand": (sawfish_sand, "sand from above, small fish flying apart, and over it a flat winged shark with a toothed blade for a nose",
        "It is a ray, and it is a saw. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
