#!/usr/bin/env python3
"""In armour and in leaves: a leafy seadragon, an armadillo beside one that has rolled itself up, and horseshoe crabs coming ashore."""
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


def seadragon_leaves():
    """A leafy seadragon: a body bent like a bow, ringed, a long pipe of a snout, a tail that curls down, and out of its brow, back, belly and tail, on thin stalks, broad ragged leaves that are not leaves."""
    f = Figure()
    way = [P(62.0, 86.0), P(34.0, 78.0), P(14.0, 52.0), P(10.0, 18.0), P(-10.0, -12.0), P(-46.0, -30.0), P(-86.0, -46.0), P(-112.0, -76.0), P(-112.0, -110.0), P(-90.0, -128.0), P(-70.0, -116.0)]
    way = [p + P(-6.0, 6.0) for p in way]
    body(f, way, [13.0, 11.0, 12.0, 20.0, 27.0, 21.0, 12.0, 8.0, 6.4, 5.0, 3.6], [11.0, 10.0, 10.0, 16.0, 20.0, 16.0, 10.0, 7.4, 6.0, 5.0, 3.6], 47, 15, "dragon", thick=3.0)
    h = P(64.0, 92.0)
    d = W.unit(P(0.96, 0.27))
    o = W.unit(P(-0.27, 0.96))
    shell(f, h, d, o, NEAR, 22.0, 15.0, 13.0, 11, 15, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 2.0, float((p - h) @ o) - 3.0) < 4.4)
    hose(f, [h + d * 18.0, h + d * 48.0 + o * 2.0, h + d * 76.0 + o * 1.0], 7.0, 5.4, 9, "snout", around=8)
    for g in (-1.0, 1.0):
        string(f, [h + d * 76.0 + o * 1.0, h + d * 86.0 + o * 7.0 * g], [7.0, 5.0], 0.8, "snout", step=6.0)

    def frond(p, ang, L, size, z):                               # a stalk, then a ragged blade in three lobes
        v = P(math.cos(ang), math.sin(ang))
        w = W.unit(np.cross(NEAR, v))
        q0 = p + v * L * 0.5 + w * 4.0 + NEAR * z * 0.5
        q1 = p + v * L + NEAR * z
        string(f, [p, q0, q1], [5.0, 4.0, 4.4], 0.9, "stalk", step=7.0)
        for a, s in ((0.0, 1.0), (0.85, 0.72), (-0.85, 0.72)):
            u = W.unit(v * math.cos(a) + w * math.sin(a))
            c_ = W.unit(np.cross(NEAR, u))
            n = max(3, int(round(size * s / 7.4)))
            for i in range(n):
                q = (i + 0.5) / n
                wide = size * 0.46 * s * math.sin(math.pi * (0.16 + 0.74 * q)) * (1.0 if i % 2 else 0.74)
                for k in (-0.5, 0.5):
                    f.plate(q1 + u * (3.0 + size * s * q) + c_ * wide * k, W.unit(NEAR + c_ * 0.5 * k), u, (wide * 0.94, 3.0, size * s / n * 0.92), "leaf")
    for x, y, ang, L, size, z in ((52.0, 108.0, 2.0, 20.0, 34.0, 8.0), (62.0, 108.0, 1.1, 20.0, 30.0, -8.0),
            (6.0, 68.0, 2.75, 26.0, 44.0, 10.0), (-28.0, -2.0, 2.05, 30.0, 48.0, -10.0), (-74.0, -26.0, 1.75, 26.0, 42.0, 10.0), (-116.0, -58.0, 2.7, 18.0, 32.0, -6.0),
            (30.0, 8.0, -0.25, 28.0, 46.0, 12.0), (6.0, -36.0, -0.95, 28.0, 46.0, -10.0), (-44.0, -56.0, -1.15, 24.0, 40.0, 10.0), (-80.0, -134.0, -0.3, 18.0, 30.0, 6.0)):
        frond(P(x, y), ang, L, size, z)
    for g in (-1.0, 1.0):                                        # the little clear fin it really swims with
        for k in range(5):
            a = 2.5 + 0.2 * k
            string(f, [P(24.0, 82.0, 10.0 * g), P(24.0 + 17.0 * math.cos(a), 82.0 + 17.0 * math.sin(a), 15.0 * g)], [3.4, 2.6], 0.95, "fin", step=6.0)
    lit(f, clear=24.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


def armadillo_ball():
    """An armadillo beside one that has shut: the walker a low long shell in three parts, shoulder shield, nine hoops and hip shield, with tall ears, a pointed face and a ringed tail; next to it a ball made of the same hoops with only the head plate and the tail showing in the seam."""
    f = Figure()
    foot = -86.0
    c = P(-62.0, -40.0)
    rad = lambda x: (46.0 * (1.0 - min(1.0, abs(x + 4.0) / 84.0) ** 3.2) ** 0.55 + 4.0)
    parts = [(-80.0, -36.0, 4, "shield"), (24.0, 66.0, 4, "shield")]
    for a, b, n, name in parts:
        for i in range(n):
            x = a + (b - a) * (i + 0.5) / n
            R = rad(x)
            m = max(9, int(round(R * 0.40)))
            for k in range(m):
                t_ = -1.85 + 3.7 * (k + 0.5) / m
                nn = W.unit(UP * math.cos(t_) + NEAR * math.sin(t_) + RIGHT * 0.012 * (x + 4.0))
                f.plate(c + RIGHT * x + (UP * math.cos(t_) + NEAR * 0.92 * math.sin(t_)) * R, nn, W.unit(RIGHT - nn * float(RIGHT @ nn)), (3.7 * R / m * 0.92, 4.4, (b - a) / n * 0.92), name)
    for i in range(6):                                           # hoops, each a clear step apart
        x = -30.0 + 9.6 * i
        R = rad(x) + 1.0
        for k in range(15):
            t_ = -1.85 + 3.7 * (k + 0.5) / 15
            nn = W.unit(UP * math.cos(t_) + NEAR * math.sin(t_))
            f.plate(c + RIGHT * x + (UP * math.cos(t_) + NEAR * 0.92 * math.sin(t_)) * R, W.unit(nn + RIGHT * 0.22), W.unit(RIGHT - nn * 0.22), (3.7 * R / 15 * 0.96, 4.0, 6.4), "hoop")
    for x in np.linspace(-68.0, 54.0, 12):                       # belly
        for z in (-14.0, 0.0, 14.0):
            f.plate(c + P(x, -20.0, z), -UP, RIGHT, (12.0, 3.0, 9.6), "belly")
    h = c + P(84.0, -6.0)
    d = W.unit(P(0.86, -0.51))
    o = W.unit(P(0.51, 0.86))
    for i in range(11):                                          # head: a long cone
        q = (i + 0.5) / 11
        r = 19.0 * (1.0 - q) ** 0.7 + 4.0
        n = max(6, int(round(r * 0.72)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (i % 2)) / n
            p = h + d * (62.0 * q - 14.0) + o * r * math.cos(a) + NEAR * r * 0.9 * math.sin(a)
            if i in (4, 5) and abs(math.sin(a)) > 0.75 and math.cos(a) > 0.0:
                continue
            f.plate(p, W.unit(o * math.cos(a) + NEAR * math.sin(a)), d, (math.tau * r / n * 0.90, 3.0, 5.4), "head")
    for g in (-1.0, 1.0):                                        # tall ears
        v = W.unit(P(-0.25, 1.0) + NEAR * 0.35 * g)
        w = W.unit(np.cross(NEAR, v))
        for i in range(5):
            q = (i + 0.5) / 5
            wide = 15.0 * math.sin(math.pi * (0.20 + 0.66 * q))
            for k in (-0.5, 0.5):
                f.plate(h - d * 6.0 + o * 15.0 + NEAR * 9.0 * g + v * 30.0 * q + w * wide * 0.52 * k, W.unit(NEAR + w * 0.7 * k), v, (wide * 0.48, 3.0, 5.6), "ear")
    tail = [c + P(-82.0, -12.0), c + P(-98.0, -28.0), c + P(-112.0, -38.0), c + P(-128.0, -42.0)]
    for i in range(12):
        q = (i + 0.5) / 12
        s_ = q * 3
        k0 = min(int(s_), 2)
        p = tail[k0] * (1 - s_ + k0) + tail[k0 + 1] * (s_ - k0)
        r = 9.0 * (1 - q) + 2.6
        v = W.unit(tail[k0 + 1] - tail[k0])
        w = W.unit(np.cross(NEAR, v))
        for k in range(7):
            a = math.tau * k / 7
            f.plate(p + w * r * math.cos(a) + NEAR * r * math.sin(a), W.unit(w * math.cos(a) + NEAR * math.sin(a)), v, (math.tau * r / 7 * 0.92, 2.8, 5.0), "tail")
    for x, z in ((46.0, 26.0), (-56.0, 28.0), (56.0, -26.0), (-44.0, -28.0)):
        ft = P(-62.0 + x + 5.0, foot + 5.0, z)
        hose(f, [c + P(x, -14.0, z), ft], 11.0, 7.4, 4, "leg", around=8)
        for a in (-0.4, 0.0, 0.4):
            string(f, [ft, ft + RIGHT * 17.0 * math.cos(a) + NEAR * 17.0 * math.sin(a) - UP * 3.0], [5.4, 3.0], 0.95, "claw", step=7.0)
    b = P(134.0, -50.0, 8.0)                                      # the ball: hoops as slices round an axis across the view
    R = 36.0
    for i in range(10):
        ph = math.radians(-62.0 + 33.0 * i)                       # the seam faces front and left
        for k in range(9):
            la = math.radians(-72.0 + 18.0 * k)
            u = P(math.cos(ph), math.sin(ph)) * math.cos(la) + NEAR * math.sin(la)
            along = W.unit(-P(math.cos(ph), math.sin(ph)) * math.sin(la) + NEAR * math.cos(la))
            f.plate(b + u * R, u, W.unit(np.cross(u, along)), (10.6, 4.4, 3.4 + 14.6 * math.cos(la)), "ball")
    sv = P(math.cos(math.radians(272.0)), math.sin(math.radians(272.0)))
    for j in range(4):                                           # head plate and tail, side by side in the seam
        for s_ in (-1.0, 1.0):
            f.plate(b + P(-9.0 + 5.0 * j, -R + 3.0 + 0.6 * abs(j - 1.5)) + NEAR * 9.0 * s_ + NEAR * (3.0 - j) * 2.0 * s_, sv, RIGHT, (12.0 - 2.0 * j, 3.6, 4.6), "ball")
    for k in range(82):
        a = k * 2.39996
        r = 15.6 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.30 + NEAR * math.sin(a) * r * 0.62, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 16.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def horseshoe_shore():
    """Horseshoe crabs coming ashore: seen from above on wet sand, a great smooth horseshoe of a shield with two small eyes and three ridges, behind it a six-sided plate with spines down both edges, and a long straight spike of a tail; a smaller one follows."""
    f = Figure()

    def crab(cx, cy, s, ang, z0):
        v = P(math.cos(ang), math.sin(ang))
        w = W.unit(np.cross(NEAR, v))
        at = lambda a, b, z: P(cx, cy) + v * a * s + w * b * s + NEAR * (z0 + z * s)
        dome = lambda a, b: 34.0 * math.sqrt(max(0.0, 1.0 - (a / 78.0) ** 2 - (b / 72.0) ** 2))
        step = 10.6 / s if s < 0.8 else 10.6
        A = np.arange(-54.0, 74.0, step)
        for i, a in enumerate(A):
            half = 70.0 * math.sqrt(max(0.0, 1.0 - (max(a, 0.0) / 76.0) ** 2)) * (1.0 - 0.06 * max(0.0, -a / 54.0))
            lo = 0.0 if a > -6.0 else 34.0 + 22.0 * (-6.0 - a) / 48.0   # the two horns, swept back
            n = max(1, int(round((half - lo) / (step * 0.98))))
            for g in (-1.0, 1.0):
                for k in range(n):
                    b = g * (lo + (half - lo) * (k + 0.5) / n)
                    if math.hypot(a - 18.0, abs(b) - 38.0) < 6.4:
                        continue                                 # an eye
                    zz = dome(a, b)
                    nn = W.unit(NEAR * 1.2 + v * a / 78.0 + w * b / 72.0)
                    f.plate(at(a, b, zz), nn, W.unit(v - nn * float(v @ nn)), ((half - lo) / n * s * 0.92, 4.0, step * s * 0.92), "shield")
        for g in (-1.0, 1.0):
            string(f, [at(30.0, 30.0 * g, dome(30, 30) + 5.0), at(4.0, 34.0 * g, dome(4, 34) + 6.0), at(-16.0, 34.0 * g, dome(-16, 34) + 5.0)], [4.0 * s + 1.0] * 3, 0.95, "ridge", step=9.0)
        for i in range(9):                                       # the plate behind
            a = -20.0 - 9.0 * i
            half = np.interp(i, [0, 3, 8], [27.0, 39.0, 11.0])
            n = max(2, int(round(2 * half / 10.0 * (1.0 if s > 0.8 else 0.7))))
            for k in range(n):
                b = half * (2 * (k + 0.5) / n - 1)
                f.plate(at(a, b, 20.0 * math.cos(b / half * 1.3)), W.unit(NEAR + w * 0.7 * b / half), v, (2 * half / n * s * 0.92, 3.6, 7.8 * s), "plate")
            if 3 <= i <= 8:
                for g in (-1.0, 1.0):
                    p = at(a, half * g + 1.0 * g, 6.0)
                    string(f, [p, p + (w * g - v * 0.9) * 17.0 * s], [5.0 * s + 0.6, 2.6], 0.95, "spine", step=6.0)
        string(f, [at(-102.0, 0.0, 10.0), at(-140.0, 0.0, 8.0), at(-184.0, 0.0, 4.0)], [8.0 * s, 6.4 * s, 3.0], 0.95, "tail", step=9.0)
    crab(44.0, 44.0, 0.96, math.radians(74.0), 8.0)
    crab(-88.0, -40.0, 0.50, math.radians(66.0), 4.0)
    for i in range(17):                                          # sand, behind, rippled
        for j in range(15):
            x, y = -152.0 + 19.0 * i + 9.0 * (j % 2), -146.0 + 20.6 * j
            if math.hypot(x, y) > 152.0:
                continue
            f.plate(P(x, y, -10.0 + 3.0 * math.sin(x * 0.05 + y * 0.03)), NEAR, UP, (6.4, 3.0, 6.4), "sand")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "SeadragonLeaves": (seadragon_leaves, "a bent ringed thing with a pipe for a mouth, wearing leaves on stalks from its brow to its tail",
        "It would like to be taken for weed. Each element is its own plant."),
    "ArmadilloBall": (armadillo_ball, "bare ground, a long low thing in a shell of hoops with tall ears, and beside it a ball of the same hoops",
        "One of them has heard something. Each element is its own plant."),
    "HorseshoeShore": (horseshoe_shore, "wet sand from above, a great horseshoe shield with a spined plate and a spike behind, and a small one following it",
        "Older than the beach. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
