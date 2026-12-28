#!/usr/bin/env python3
"""Young things: a frog through its four ages, a ewe with her lamb, and a lynx in the snow."""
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


def frog_ages():
    """The four ages of a frog in a ring, as on a classroom wall: a raft of round eggs each with a dot in it, a tadpole with a long finned tail, a tadpole with hind legs, and the grown frog, with a bent arrow from each to the next."""
    f = Figure()
    ca, sa = math.cos(math.radians(74.0)), math.sin(math.radians(74.0))
    N = P(0.0, ca, sa)                                           # the wall leans a little back
    V = P(0.0, sa, -ca)
    at = lambda x, y, z=0.0: RIGHT * x + V * y + N * z
    for a0 in (62.0, -28.0, -118.0, 152.0):                      # the arrows round the ring
        R = 88.0
        for k in range(7):
            a = math.radians(a0 - 34.0 * k / 6)
            f.plate(at(R * math.cos(a), R * math.sin(a)), N, RIGHT * -math.sin(a) + V * math.cos(a), (7.0, 4.0, 7.6), "arrow")
        tip = at(R * math.cos(a), R * math.sin(a))
        v = RIGHT * math.sin(a) - V * math.cos(a)
        w = W.unit(np.cross(N, v))
        for g in (-1.0, 1.0):
            string(f, [tip + v * 11.0, tip - v * 5.0 + w * 14.0 * g], [6.0, 6.0], 0.6, "arrow", step=7.0)
    for k, (x, y) in enumerate(((0.0, 98.0), (-25.0, 90.0), (25.0, 92.0), (-13.0, 119.0), (14.0, 120.0), (-38.0, 113.0), (39.0, 116.0), (0.0, 72.0))):      # spawn
        c = at(x, y, 3.0 * math.sin(k * 2.0))
        for i in range(13):
            a = math.tau * i / 13
            u = RIGHT * math.cos(a) + V * math.sin(a)
            f.plate(c + u * 10.4, W.unit(N + u * 0.4), -RIGHT * math.sin(a) + V * math.cos(a), (4.0, 4.4, 4.7), "egg")
        shell(f, c, N, RIGHT, V, 4.4, 4.0, 4.0, 3, 6, "dot", thick=2.4)

    def tad(c, d, legs):                                         # a tadpole from above
        w = W.unit(np.cross(N, d))
        shell(f, c, d, w, N, 23.0, 17.0, 12.0, 12, 17, "tadpole", thick=2.8,
              skip=lambda p: any(np.linalg.norm(p - (c + d * 13.0 + w * 9.0 * g + N * 6.0)) < 4.0 for g in (-1.0, 1.0)))
        for i in range(12):
            q = (i + 0.5) / 12
            wide = 21.0 * math.sin(math.pi * (0.24 + 0.72 * q))
            p = c - d * (22.0 + 62.0 * q) + w * 9.0 * math.sin(3.4 * q)
            for g in (-1.0, 0.0, 1.0):
                f.plate(p + w * wide * 0.34 * g, N, d, (wide * 0.31, 4.6 if g == 0.0 else 2.4, 4.8), "tail")
        if legs:
            for g in (-1.0, 1.0):
                r = c - d * 19.0 + w * 9.0 * g
                k1, k2 = r + w * 19.0 * g + d * 7.0, r + w * 21.0 * g - d * 15.0
                string(f, [r, k1, k2], [6.4, 5.4, 4.4], 0.8, "leg", step=6.0)
                for v in (-0.7, 0.0, 0.7):
                    string(f, [k2, k2 + W.unit(w * g - d * 0.3 + d * v) * 13.0], [3.4, 2.6], 0.8, "leg", step=5.0)
    tad(at(104.0, 26.0), W.unit(at(0.25, 1.0)), False)
    tad(at(0.0, -88.0), W.unit(at(1.0, 0.22)), True)
    c = at(-112.0, 0.0)                                          # the frog, from above
    d = W.unit(at(-0.10, 1.0))
    w = W.unit(np.cross(N, d))
    body(f, [c - d * 34.0, c - d * 24.0, c, c + d * 20.0, c + d * 38.0, c + d * 47.0], [8.0, 13.0, 17.0, 16.0, 12.0, 6.0], [10.0, 19.0, 26.0, 25.0, 20.0, 9.0], 17, 19, "frog", thick=3.0)
    for g in (-1.0, 1.0):
        shell(f, c + d * 27.0 + w * 14.0 * g + N * 13.0, N, d, w, 6.4, 6.4, 6.4, 4, 9, "eye", thick=2.6)
        r = c - d * 24.0 + w * 14.0 * g
        k1, k2, k3 = r + w * 30.0 * g + d * 24.0, r + w * 22.0 * g - d * 14.0, r + w * 44.0 * g - d * 20.0
        hose(f, [r, k1], 8.4, 6.4, 6, "leg", around=8)
        hose(f, [k1, k2], 6.0, 4.4, 6, "leg", around=7)
        string(f, [k2, k3], [6.0, 5.0], 0.8, "leg", step=6.0)
        for v in (-0.8, -0.2, 0.4):
            string(f, [k3, k3 + W.unit(w * g + d * v) * 17.0], [4.0, 3.0], 0.7, "leg", step=5.6)
        r = c + d * 19.0 + w * 20.0 * g
        el, hd = r + w * 13.0 * g - d * 3.0, r + w * 12.0 * g + d * 19.0
        string(f, [r, el, hd], [7.0, 6.0, 5.0], 0.8, "leg", step=6.0)
        for v in (-0.7, 0.0, 0.7):
            string(f, [hd, hd + W.unit(d + w * v) * 12.0], [3.6, 2.8], 0.7, "leg", step=5.4)
    lit(f, clear=20.0, far=150.0)
    return f.finish(38.0, heart=8.0)


def ewe_lamb():
    """A ewe and her lamb: a big barrel of curly wool on thin bare legs with a bare narrow face and ears held out sideways, and against her side a small leggy lamb kneeling to drink with its tail up."""
    f = Figure()
    foot = -104.0
    c = P(18.0, -4.0)
    for k in range(300):                                         # curls: small bent pairs of tiles all over an egg
        y = 1.0 - 2.0 * (k + 0.5) / 300
        a = k * 2.39996
        u = (UP * math.sin(a) + NEAR * math.cos(a)) * math.sqrt(1 - y * y)
        nrm = W.unit(RIGHT * y * 0.7 + u)
        p = c + RIGHT * 58.0 * y + u * 38.0 + nrm * 1.6 * (k % 3)
        e1 = W.unit(np.cross(nrm, UP + RIGHT * 0.3))
        e2 = W.unit(np.cross(nrm, e1))
        for g in (-1.0, 1.0):
            f.plate(p + e1 * 3.0 * g, W.unit(nrm + e1 * 0.55 * g), W.unit(e2 + e1 * 0.5 * g), (5.4, 4.4, 8.4), "wool")
    for g in (-1.0, 1.0):
        for x, st in ((34.0, 5.0 * g), (-40.0, -5.0 * g)):
            hose(f, [P(x + 18.0, -34.0, 16.0 * g), P(x + 18.0 + st * 0.4, -68.0, 16.0 * g), P(x + 18.0 + st, foot + 7.0, 16.0 * g)], 7.4, 5.0, 11, "leg", around=8)
            f.plate(P(x + 21.0 + st, foot + 3.0, 16.0 * g), UP, RIGHT, (9.0, 6.0, 12.0), "leg")
    hose(f, [c + P(44.0, 16.0), c + P(62.0, 27.0)], 23.0, 16.0, 5, "wool", around=13)
    h = c + P(76.0, 34.0, 4.0)
    d = W.unit(P(0.84, -0.42) + NEAR * 0.34)
    w = W.unit(np.cross(UP, d))
    o = W.unit(np.cross(d, w))
    for i in range(12):                                          # the face, long, narrow, a little Roman in the nose
        q = (i + 0.5) / 12
        r = float(np.interp(q, [0, 0.25, 0.7, 1.0], [13.0, 16.0, 11.0, 7.4]))
        for k in range(13):
            b = math.tau * (k + 0.5 * (i % 2)) / 13
            u = w * 0.80 * math.cos(b) + o * math.sin(b)
            if abs(q - 0.36) < 0.09 and 0.05 < math.sin(b) < 0.62:
                continue
            f.plate(h + d * (-14.0 + 50.0 * q) + u * r + o * 4.0 * math.sin(math.pi * q), W.unit(u), d, (math.tau * r * 0.9 / 13 * 0.95, 2.8, 4.0), "face")
    for k in range(5):
        a = math.tau * k / 5
        f.plate(h + d * 37.0 + (o * math.sin(a) + w * math.cos(a)) * 4.0, d, o, (5.0, 2.8, 5.0), "face")
    for g in (-1.0, 1.0):
        r = h - d * 6.0 + o * 6.0 + w * 12.0 * g
        string(f, [r, r + w * 13.0 * g + o * 2.0, r + w * 28.0 * g - o * 5.0], [6.4, 9.0, 4.0], 0.7, "ear", step=6.0)
    for k in range(18):                                          # a woolly cap
        a = k * 2.39996
        rr = 3.8 * math.sqrt(k + 0.5)
        f.plate(h - d * 11.0 + o * (18.0 - 0.03 * rr * rr) + w * rr * math.cos(a) + d * rr * 0.8 * math.sin(a), W.unit(o + w * 0.4 * math.cos(a)), W.unit(d + w * math.sin(a)), (6.0, 4.4, 7.0), "wool")
    cl = P(-92.0, -56.0, 30.0)                                   # the lamb, nose under her, rump to the left
    ld = W.unit(P(0.97, 0.06, -0.20))
    lw = W.unit(np.cross(UP, ld))
    body(f, [cl - ld * 32.0 + UP * 7.0, cl - ld * 22.0 + UP * 6.0, cl, cl + ld * 22.0 - UP * 4.0, cl + ld * 34.0], [8.0, 15.0, 15.4, 15.0, 9.0], [7.0, 12.0, 12.4, 12.0, 8.0], 12, 14, "lamb", thick=3.0)
    lh = cl + ld * 47.0 + UP * 13.0
    v = W.unit(ld * 0.70 + UP * 0.50 - NEAR * 0.5)
    vo = W.unit(np.cross(v, W.unit(np.cross(UP, v))))
    hose(f, [cl + ld * 28.0, lh - v * 5.0], 9.0, 8.0, 4, "lamb", around=9)
    shell(f, lh + v * 4.0, v, vo, W.unit(np.cross(v, vo)), 17.0, 10.0, 9.0, 9, 12, "lamb", thick=2.6)
    for g in (-1.0, 1.0):
        r = lh - v * 4.0 + lw * 8.0 * g + vo * 3.0
        string(f, [r, r + lw * 12.0 * g - v * 6.0], [6.4, 4.0], 0.6, "ear", step=5.4)
        a = cl - ld * 23.0 + lw * 8.0 * g - UP * 4.0
        b = P(float(a @ RIGHT) - 3.0 + 5.0 * g, foot + 3.0, float(a @ NEAR))
        hose(f, [a, (a + b) * 0.5 - ld * 6.0, b], 5.4, 4.0, 7, "leg", around=7)
        a = cl + ld * 20.0 + lw * 8.0 * g - UP * 10.0             # down on its front knees
        kn = P(float(a @ RIGHT) + 5.0, foot + 4.0, float(a @ NEAR))
        hose(f, [a, kn], 5.0, 4.4, 5, "leg", around=7)
        string(f, [kn, kn - ld * 19.0], [5.4, 4.0], 0.9, "leg", step=5.4)
    t0 = cl - ld * 33.0 + UP * 12.0
    string(f, [t0, t0 - ld * 9.0 + UP * 12.0, t0 - ld * 15.0 + UP * 29.0, t0 - ld * 25.0 + UP * 33.0], [8.4, 8.0, 7.4, 7.0], 0.9, "lamb", step=5.6)
    for k in range(84):
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        x, z = -6.0 + math.cos(a) * r * 1.12, 10.0 + math.sin(a) * r * 0.70
        f.plate(P(x, foot - 5.0, z), UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (13.0, 4.0, 13.0), "grass")
        if k % 3 == 0:
            string(f, [P(x, foot - 2.0, z), P(x + 3.0, foot + 13.0, z)], [4.0, 2.4], 0.3, "grass", step=8.0)
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def lynx_snow():
    """A lynx in the snow, sitting face on: a wide round face with a beard of fur hanging from each cheek, tall pointed ears each with a long black tuft, a spotted chest, thick straight forelegs on paws as big as snowshoes, and a bob of a tail."""
    f = Figure()
    foot = -112.0
    for i in range(18):                                          # a sitting body, a pear, seen from in front
        q = (i + 0.5) / 18
        y = foot + 8.0 + 122.0 * q
        r = float(np.interp(q, [0, 0.18, 0.55, 0.85, 1.0], [40.0, 46.0, 36.0, 27.0, 21.0]))
        m = int(math.tau * r / 9.6)
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            if math.sin(a) > -0.1 and math.hypot(((a * r) % 27.0) - 13.5, ((y + 13.0 * (int(a * r / 27.0) % 2)) % 25.0) - 12.5) < 5.0:
                continue                                         # spots
            f.plate(P(0.0, y, -14.0) + RIGHT * r * math.cos(a) + NEAR * r * 0.92 * math.sin(a), W.unit(u + UP * 0.2), UP, (math.tau * r / m * 0.93, 3.4, 6.2), "fur")
    h = P(0.0, 44.0, 6.0)
    ey = [W.unit(NEAR * 0.86 + RIGHT * 0.42 * g + UP * 0.20) for g in (-1.0, 1.0)]
    shell(f, h, NEAR, RIGHT, UP, 28.0, 33.0, 29.0, 17, 29, "head", thick=3.2, skip=lambda p: any(float(W.unit(p - h) @ e) > 0.965 for e in ey) or float((p - h) @ NEAR) < -12.0)
    for e in ey:
        f.plate(h + e * 27.0, e, UP, (3.4, 3.0, 8.0), "eye")
    shell(f, h + NEAR * 25.0 - UP * 9.0, NEAR, RIGHT, UP, 9.0, 13.0, 9.0, 5, 13, "muzzle", thick=2.8)
    f.plate(h + NEAR * 36.0 - UP * 4.0, W.unit(NEAR + UP * 0.3), RIGHT, (6.0, 3.0, 9.0), "nose")
    for g in (-1.0, 1.0):
        r = h + RIGHT * 20.0 * g + UP * 19.0                       # ear: a tall triangle and its tuft
        v = W.unit(UP + RIGHT * 0.24 * g)
        s_ = W.unit(RIGHT - v * float(RIGHT @ v))
        for i in range(6):
            q = (i + 0.5) / 6
            wide = 33.0 * (1.0 - q) + 4.0
            m = max(1, int(round(wide / 6.4)))
            for k in range(m):
                z = wide * ((k + 0.5) / m - 0.5)
                f.plate(r + v * 34.0 * q + s_ * z - NEAR * 0.012 * z * z, W.unit(NEAR + s_ * 0.02 * z), v, (wide / m * 0.94, 3.0, 5.4), "ear")
        tp = r + v * 34.0
        for k in range(3):
            string(f, [tp, tp + v * 10.0 + s_ * 1.6 * (k - 1), tp + v * 21.0 + s_ * 2.4 * (k - 1)], [4.4, 4.0, 2.4], 0.9, "tuft", step=6.4)
        for k in range(11):                                      # the beard
            a = math.radians(14.0 - 9.0 * k)
            u = RIGHT * g * math.cos(a) + UP * math.sin(a)
            p = h + u * 30.0 + NEAR * 8.0
            L = 14.0 + 24.0 * math.sin(math.pi * min(1.0, 0.05 + 0.82 * k / 11.0))
            string(f, [p, p + u * L * 0.5 - UP * 5.0, p + u * L * 0.8 - UP * (13.0 + L * 0.3)], [7.4, 7.0, 3.4], 0.3, "beard", step=8.0)
        for k in range(3):
            r = h + NEAR * 31.0 - UP * (9.0 + 3.0 * k) + RIGHT * 9.0 * g
            string(f, [r, r + RIGHT * 34.0 * g + UP * (4.0 - 5.0 * k) + NEAR * 5.0], [2.2, 1.6], 0.95, "whisker", step=8.0)
        hose(f, [P(17.0 * g, -18.0, 20.0), P(18.0 * g, -60.0, 30.0), P(20.0 * g, foot + 11.0, 34.0)], 13.0, 11.0, 12, "leg", around=11)
        shell(f, P(21.0 * g, foot + 7.0, 45.0), NEAR, RIGHT, UP, 21.0, 18.0, 10.0, 9, 15, "paw", thick=3.0)
        shell(f, P(52.0 * g, foot + 7.0, 20.0), NEAR, RIGHT, UP, 26.0, 15.0, 10.0, 9, 13, "paw", thick=3.0)
        shell(f, P(42.0 * g, foot + 30.0, -4.0), UP, RIGHT, NEAR, 29.0, 17.0, 26.0, 10, 15, "fur", thick=3.2)
    hose(f, [P(38.0, foot + 20.0, -48.0), P(66.0, foot + 26.0, -46.0), P(84.0, foot + 38.0, -40.0)], 10.0, 11.0, 6, "tail", around=9)
    for k in range(96):                                          # snow, in soft drifts
        a = k * 2.39996
        r = 14.8 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r, math.sin(a) * r * 0.78
        f.plate(P(x, foot - 5.0 + 5.0 * math.sin(x * 0.045 + 1.0) * math.cos(z * 0.05), z), W.unit(UP - RIGHT * 0.2 * math.cos(x * 0.045 + 1.0)), RIGHT, (13.4, 4.0, 13.4), "snow")
    lit(f, clear=20.0, far=145.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "FrogAges": (frog_ages, "a ring of bent arrows, and between them a raft of dotted eggs, a finned swimmer, a finned swimmer with legs, and what it was all for",
        "Nobody told it which part was the good part. Each element is its own plant."),
    "EweLamb": (ewe_lamb, "short grass, a barrel of curls on thin legs, and a small one kneeling against it with its tail in the air",
        "It knows her by her voice alone. Each element is its own plant."),
    "LynxSnow": (lynx_snow, "drifts, and sitting on them a wide bearded face under two tall ears with a tuft on each, over paws like snowshoes",
        "It has already heard you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
