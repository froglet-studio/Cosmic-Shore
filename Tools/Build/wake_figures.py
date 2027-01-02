#!/usr/bin/env python3
"""Company: a vulture on what is left of somebody, two macaws preening, and a ladybird at a row of aphids."""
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


def vulture_ribs():
    """A vulture on a rib cage: a backbone lying on the sand with tall curved ribs, a long horned skull at its end, and on top a hunched bird, bare neck crooked down out of a ruff, wings half open like a coat."""
    f = Figure()
    foot = -146.0
    spine = [P(-120.0, -92.0), P(-70.0, -78.0), P(-10.0, -72.0), P(50.0, -78.0), P(98.0, -96.0)]
    for i in range(23):                                          # backbone: knuckle by knuckle
        q = i / 22 * 4
        k = min(int(q), 3)
        e = q - k
        p = spine[k] * (1 - e) + spine[k + 1] * e
        v = W.unit(spine[k + 1] - spine[k])
        f.plate(p, UP, v, (15.0, 9.0, 8.0), "bone")
        f.plate(p + UP * 9.0, NEAR, UP, (6.0, 4.4, 11.0), "bone")
    for i in range(6):                                           # ribs, down and round to the sand
        x = -66.0 + 24.0 * i
        y = -80.0 + 6.0 * math.sin(math.pi * i / 5)
        R = 46.0 + 18.0 * math.sin(math.pi * (i + 0.6) / 6.2)
        for g in (-1.0, 1.0):
            pts = [P(x, y - 2.0, 8.0 * g), P(x - 8.0, y + 1.0, R * 0.62 * g), P(x - 17.0, y - 20.0, R * g), P(x - 9.0, foot + 26.0, R * 0.92 * g), P(x + 12.0, foot + 13.0, R * 0.60 * g)]
            string(f, pts, [10.0, 9.6, 9.0, 7.0, 4.4], 0.95, "bone", step=8.0)
    d = W.unit(P(0.86, -0.42) + NEAR * 0.30)                      # the skull, at the right
    o = W.unit(UP - d * float(UP @ d))
    s = W.unit(np.cross(d, o))
    h = P(124.0, -108.0, 10.0)
    shell(f, h, d, o, s, 25.0, 15.0, 15.0, 11, 17, "skull", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ d) + 4.0, float((p - h) @ o) - 3.0) < 6.0)
    shell(f, h + d * 24.0 - o * 3.0, d, o, s, 19.0, 9.0, 9.6, 8, 12, "skull", thick=2.8)
    for g in (-1.0, 1.0):
        string(f, [h - d * 14.0 + s * 12.0 * g + o * 8.0, h - d * 18.0 + s * 34.0 * g + o * 16.0, h - d * 14.0 + s * 44.0 * g + o * 38.0], [9.0, 7.0, 4.0], 0.95, "horn", step=8.0)
    b = P(-46.0, 14.0)                                           # the bird
    bd = W.unit(P(0.52, 0.85))
    body(f, [b - bd * 56.0, b - bd * 36.0, b - bd * 6.0, b + bd * 22.0, b + bd * 40.0], [8.0, 22.0, 29.0, 28.0, 14.0], [7.0, 20.0, 27.0, 26.0, 14.0], 17, 24, "vulture", thick=3.2)
    r0 = P(-24.0, 54.0)                                          # the ruff
    nk = W.unit(P(0.80, 0.60))
    e1 = W.unit(np.cross(nk, NEAR))
    for k in range(19):
        a = math.tau * k / 19
        v = W.unit(e1 * math.cos(a) + NEAR * math.sin(a) + nk * 0.45)
        for i in range(2):
            f.plate(r0 + v * (13.0 + 8.0 * i), W.unit(nk - v * float(nk @ v)), v, (6.4, 3.2, 8.4), "ruff")
    hose(f, [r0, P(2.0, 76.0), P(26.0, 80.0), P(44.0, 66.0)], 9.0, 6.4, 12, "neck", around=8)
    hd = W.unit(P(0.70, -0.70))
    ho = W.unit(P(0.70, 0.70))
    hh = P(50.0, 60.0)
    shell(f, hh, hd, ho, NEAR, 17.0, 13.0, 11.0, 9, 15, "head", thick=2.6, skip=lambda p: math.hypot(float((p - hh) @ hd) - 1.0, float((p - hh) @ ho) - 2.0) < 2.9)
    string(f, [hh + hd * 13.0 + ho * 1.0, hh + hd * 31.0 + ho * 1.0, hh + hd * 40.0 - ho * 11.0], [12.0, 10.0, 5.0], 0.95, "bill", step=6.0)
    for g in (-1.0, 1.0):                                        # wings held half open, like a coat
        top = P(-40.0, 44.0, 24.0 * g)
        out = W.unit(P(-0.62, 0.50) + NEAR * 0.80 * g)
        down = W.unit(P(-0.30, -0.95) + NEAR * 0.10 * g)
        nn = W.unit(np.cross(out, down))
        for i in range(9):
            q = (i + 0.5) / 9
            L = 62.0 + 34.0 * math.sin(math.pi * (0.15 + 0.6 * q))
            for k in range(7):
                f.plate(top + out * 66.0 * q + UP * 10.0 * math.sin(math.pi * q) + down * L * (k + 0.5) / 7 + out * 4.0 * k / 7, nn, down, (6.8, 3.2, L / 7 * 0.92), "wing")
    for z in (-9.0, 9.0):
        hose(f, [P(-52.0, -22.0, z), P(-46.0, -44.0, z), P(-50.0, -64.0, z)], 8.0, 5.4, 6, "leg", around=7)
        for a in (-0.5, 0.2, 0.9):
            v = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a))
            string(f, [P(-50.0, -64.0, z), P(-50.0, -66.0, z) + v * 14.0], [4.6, 3.4], 0.95, "leg", step=7.0)
    for k in range(72):                                          # sand
        a = k * 2.39996
        r = 14.4 * math.sqrt(k + 0.5)
        f.plate(P(4.0, foot - 5.0 + 3.0 * math.sin(k * 0.6)) + RIGHT * math.cos(a) * r * 1.2 + NEAR * math.sin(a) * r * 0.62, UP, W.unit(RIGHT + NEAR * 0.3 * math.sin(k)), (11.0, 4.0, 17.0), "sand")
    lit(f, clear=26.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


def macaw_pair():
    """Two macaws on a branch leaning together: hooked bills touching, one with its head tucked under the other's, wings folded, and two very long tails hanging side by side below the bough."""
    f = Figure()
    hose(f, [P(-158.0, -52.0, -10.0), P(-80.0, -62.0, -10.0), P(0.0, -60.0, -10.0), P(80.0, -66.0, -10.0), P(156.0, -44.0, -10.0)], 11.0, 9.0, 30, "bough", around=8)
    for x, y, L, lean in ((-140.0, -48.0, 58.0, -0.6), (146.0, -40.0, 60.0, 0.5), (124.0, -52.0, 46.0, 1.1)):          # broad leaves at the ends
        p, v = P(x, y, -8.0), W.unit(P(lean, 1.0))
        w = W.unit(np.cross(NEAR, v))
        for i in range(6):
            q = (i + 0.5) / 6
            wide = 30.0 * math.sin(math.pi * (0.10 + 0.84 * q))
            for g in (-0.5, 0.5):
                f.plate(p + v * L * q * 1.1 + w * wide * 0.52 * g, W.unit(NEAR + w * 0.5 * g), v, (wide * 0.48, 3.0, L / 6), "leaf")

    def macaw(g, tilt, hy, hx, look):
        """g the side it sits on"""
        way = [P(62.0 * g, -60.0), P(64.0 * g, -40.0), P(63.0 * g, -8.0), P((56.0 - tilt) * g, 24.0), P((48.0 - tilt) * g, 44.0), P((hx + 1.0) * g, hy - 12.0)]
        body(f, way, [12.0, 19.0, 23.0, 20.0, 17.0, 15.0], [12.0, 18.0, 21.0, 19.0, 16.0, 14.0], 18, 21, "macaw", thick=3.0)
        h = P(hx * g, hy)
        d = W.unit(P(look[0] * g, look[1]))
        o = W.unit(UP - d * float(UP @ d))
        e = h + d * 3.0 + o * 3.0
        shell(f, h, d, o, NEAR, 24.0, 21.0, 18.0, 13, 22, "head", thick=2.8, skip=lambda p: 5.0 < math.hypot(float((p - e) @ d), float((p - e) @ o)) < 9.4 or math.hypot(float((p - e) @ d), float((p - e) @ o)) < 2.0)
        b0 = h + d * 17.0 + o * 3.0                                # the bill: a deep hook
        for i in range(7):
            q = (i + 0.5) / 7
            c = b0 + d * 19.0 * math.sin(q * 1.7) - o * (30.0 * (1.0 - math.cos(q * 1.7)) * 0.92)
            t_ = W.unit(d * math.cos(q * 1.7) - o * math.sin(q * 1.7) * 1.4)
            w = 23.0 * (1.0 - q) ** 0.70 + 4.0
            for zz in (-1.0, 1.0):
                for u in (-0.5, 0.5):
                    f.plate(c + NEAR * zz * w * 0.24 + W.unit(np.cross(NEAR, t_)) * w * 0.54 * u, NEAR, t_, (w * 0.50, w * 0.44, 7.6), "bill")
        shell(f, b0 - d * 2.0 - o * 19.0, d, o, NEAR, 9.0, 7.0, 7.0, 5, 8, "bill", thick=2.4)
        for zz in (-1.0, 1.0):                                   # folded wing, three lengths of feather
            for row, (n, L, y0) in enumerate(((5, 20.0, 22.0), (5, 24.0, 2.0), (4, 46.0, -20.0))):
                for k in range(n):
                    a = (k - (n - 1) / 2) * 0.40
                    p = P((62.0 + 24.0 * math.sin(a + 0.35)) * g, y0 - L * 0.4, zz * (9.0 + 15.0 * math.cos(a)))
                    nn = W.unit(P(math.sin(a + 0.35) * g, 0.0) + NEAR * zz * math.cos(a))
                    f.plate(p, nn, W.unit(-UP + RIGHT * 0.10 * g), (9.4, 3.4, L), "wing")
        for zz in (-8.0, 8.0):                                   # feet
            for a in (-0.45, 0.15):
                string(f, [P(60.0 * g + 14.0 * a, -46.0, zz + 6.0), P(58.0 * g + 20.0 * a, -52.0, zz + 12.0), P(58.0 * g + 20.0 * a, -70.0, zz + 4.0)], [5.4, 4.6, 3.6], 0.95, "foot", step=7.0)
        for k in range(5):                                       # the tail: very long, its middle feathers longest
            L = 100.0 - 17.0 * abs(k - 2)
            v = W.unit(P((0.05 + 0.095 * (k - 2)) * g, -1.0))
            for i in range(8):
                q = (i + 0.5) / 8
                f.plate(P(64.0 * g, -62.0, 4.0 - 2.0 * abs(k - 2)) + v * (6.0 + L * q), NEAR, v, (11.0 * (1.05 - 0.45 * q), 3.2, L / 8 * 0.92), "tail")
    macaw(-1.0, 4.0, 74.0, 51.0, (-0.98, -0.20))
    macaw(1.0, 2.0, 62.0, 57.0, (-0.96, 0.28))
    lit(f, clear=26.0, far=120.0)
    return f.finish(38.0, heart=ROOM)


def ladybird_aphids():
    """A ladybird walking up a stem to a row of aphids: a high round dome with seven dark spots and a line down its back, a small head with a pale cheek, six short legs, and above it plump little bodies sucking at the stem, with a leaf either side."""
    f = Figure()
    stem = [P(-150.0, -118.0), P(-90.0, -100.0), P(-20.0, -88.0), P(50.0, -72.0), P(110.0, -36.0), P(146.0, 24.0), P(156.0, 84.0)]
    hose(f, stem, 13.0, 8.0, 40, "stem", around=9)
    c = P(-52.0, -26.0)                                          # the beetle, side on and a little from above
    d = W.unit(P(0.97, 0.20))
    o = W.unit(P(-0.20, 0.97))
    tilt = W.unit(o * 0.86 + NEAR * 0.52)                        # its back leans to the viewer
    s = W.unit(np.cross(d, tilt))
    dots = [(40.0, 0.0), (24.0, 30.0), (24.0, -30.0), (-14.0, 36.0), (-14.0, -36.0), (-14.0, 13.0), (-42.0, 22.0), (-42.0, -18.0)]

    def case(p):
        q = p - c
        u, v, w = float(q @ d), float(q @ s), float(q @ tilt)
        if w < -10.0:
            return True                                          # open underneath, so that a spot shows the dark
        return any(math.hypot(u - a, (v - b) * 1.0) < 7.4 for a, b in dots)
    shell(f, c - tilt * 6.0, d, tilt, s, 62.0, 52.0, 56.0, 29, 50, "case", thick=3.4, skip=case)
    hc = c + d * 64.0 - tilt * 6.0
    shell(f, hc, d, tilt, s, 15.0, 21.0, 31.0, 8, 22, "shield", thick=3.0, skip=lambda p: abs(abs(float((p - hc) @ s)) - 18.0) < 5.0 and float((p - hc) @ d) > 1.0)
    h = hc + d * 17.0 - tilt * 4.0
    shell(f, h, d, tilt, s, 12.0, 11.0, 15.0, 7, 14, "head", thick=2.6)
    for g in (-1.0, 1.0):
        string(f, [h + d * 8.0 + s * 9.0 * g, h + d * 22.0 + s * 20.0 * g + tilt * 6.0, h + d * 32.0 + s * 20.0 * g + tilt * 2.0], [3.8, 3.2, 5.0], 0.95, "feeler", step=6.0)
        for k in range(3):
            r = c + d * (42.0 - 34.0 * k) + s * 46.0 * g - tilt * 14.0
            kn = r + s * 17.0 * g + d * (10.0 - 12.0 * k)
            string(f, [r, kn, kn - UP * 26.0 + d * (6.0 - 8.0 * k) - s * 4.0 * g], [8.0, 6.4, 4.6], 0.95, "leg", step=7.0)
    for q, side, big in ((4.05, 1.0, 1.0), (4.5, 1.0, 0.86), (4.95, 1.0, 1.0), (5.4, 1.0, 0.8), (4.45, -1.0, 0.9), (5.2, -1.0, 0.95)):       # aphids, heads down on the stem
        k = min(int(q), 5)
        e = q - k
        p = stem[k] * (1 - e) + stem[k + 1] * e
        v = W.unit(stem[k + 1] - stem[k])
        w = W.unit(np.cross(NEAR, v)) * side
        a = p + w * (11.0 + 15.0 * big)
        ax = W.unit(v * 0.72 + w * 0.69)
        ay = W.unit(np.cross(NEAR, ax))
        shell(f, a, ax, ay, NEAR, 17.0 * big, 12.0 * big, 12.0 * big, 8, 13, "aphid", thick=2.6)
        shell(f, a - ax * 19.0 * big, ax, ay, NEAR, 6.0 * big, 6.0 * big, 6.0 * big, 4, 8, "aphid", thick=2.4)
        for g in (-1.0, 1.0):
            t0 = a + ax * 12.0 * big + NEAR * 7.0 * g + w * 5.0
            string(f, [t0, t0 + ax * 12.0 + w * 5.0], [3.0, 2.4], 0.95, "aphid", step=6.0)     # tail pipes
            string(f, [a - ax * 22.0 * big, a - ax * 30.0 * big + w * 9.0 + NEAR * 7.0 * g, a - ax * 14.0 * big + w * 21.0 + NEAR * 10.0 * g], [2.6, 2.2, 1.8], 0.95, "aphid", step=7.0)
            string(f, [a - ax * 5.0 * big + NEAR * 9.0 * g, a - ax * 8.0 * big + NEAR * 16.0 * g, p + NEAR * 9.0 * g - v * 6.0], [3.0, 2.6, 2.2], 0.95, "aphid", step=6.0)
    for a0, v, L in ((P(-132.0, -112.0, 8.0), W.unit(P(-0.35, -0.75) + NEAR * 0.5), 74.0), (P(60.0, -72.0, 4.0), W.unit(P(0.75, -0.62) + NEAR * 0.2), 92.0)):       # leaves
        w = W.unit(np.cross(v, W.unit(UP * 0.4 + NEAR)))
        n = W.unit(np.cross(w, v))
        for i in range(9):
            q = (i + 0.5) / 9
            wide = 24.0 * math.sin(math.pi * (0.08 + 0.88 * q))
            for g in (-1.0, 1.0):
                for j in range(2):
                    f.plate(a0 + v * (8.0 + L * q) + w * g * wide * (0.27 + 0.5 * j) + n * 4.0 * j, W.unit(n - w * 0.35 * g), W.unit(v + w * 0.5 * g), (wide * 0.44, 3.0, L / 9 * 0.95), "leaf")
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "VultureRibs": (vulture_ribs, "sand, a backbone with its ribs still standing, a horned skull, and a hunched bird in a ruff on top of it all",
        "It was here first. Well, second. Each element is its own plant."),
    "MacawPair": (macaw_pair, "a bough with two hook-billed birds pressed together on it, their long tails hanging below",
        "Fifty years, one branch. Each element is its own plant."),
    "LadybirdAphids": (ladybird_aphids, "a stem, a spotted dome with six legs walking up it, and a row of small plump things that have not looked round",
        "Fifty a day. They never look round. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
