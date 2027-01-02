#!/usr/bin/env python3
"""Signals: a fiddler crab waving its one great claw, a rattlesnake coiled with its tail up, and a water strider on the rings it makes."""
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


def fiddler_wave():
    """A fiddler crab waving outside its burrow: a wide square body with two eyes on tall stalks, four pairs of bent legs, one claw tiny and the other bigger than the whole crab, lifted up and open."""
    f = Figure()
    foot = -112.0
    c = P(-6.0, -48.0)
    shell(f, c, RIGHT, UP, NEAR, 56.0, 28.0, 34.0, 17, 23, "crab", thick=3.4)
    for g in (-1.0, 1.0):                                        # eyes on stalks
        b = c + P(14.0 * g - 14.0, 24.0, 16.0)
        string(f, [b, b + P(1.0 * g, 18.0, 4.0), b + P(1.0 * g, 34.0, 6.0)], [6.0, 5.4, 6.0], 0.95, "eye", step=7.0)
        shell(f, b + P(1.0 * g, 42.0, 6.0), UP, RIGHT, NEAR, 9.0, 7.0, 7.0, 6, 10, "eye", thick=2.8)
        for k in range(4):                                       # legs, knees high
            a = (34.0 - 23.0 * k)
            r0 = c + P((42.0 - 2.0 * abs(k - 1)) * g, -8.0, a * 0.9)
            kn = c + P((82.0 - 4.0 * k) * g, 14.0 - 7.0 * k, a * 1.5)
            an = P(float(c @ RIGHT) + (108.0 - 7.0 * k) * g, -84.0, a * 1.7)
            ft = P(float(c @ RIGHT) + (120.0 - 9.0 * k) * g, foot, a * 1.8)
            string(f, [r0, kn], [9.0, 10.4], 0.8, "leg", step=8.0)
            string(f, [kn, an, ft], [9.0, 6.4, 3.0], 0.8, "leg", step=8.0)

    def claw(root, elbow, wrist, ang, L, H, part):
        string(f, [root, elbow, wrist], [H * 0.36, H * 0.40, H * 0.38], 0.95, "arm", step=8.0)
        d = P(math.cos(ang), math.sin(ang))
        o = W.unit(np.cross(NEAR, d))
        palm = wrist + d * L * 0.24
        shell(f, palm, d, o, NEAR, L * 0.27, H * 0.50, H * 0.30, 10 if L > 60 else 5, 19 if L > 60 else 9, part, thick=3.2)
        for g, lift in ((1.0, 0.30), (-1.0, 0.02)):              # two long fingers, a clear gap between
            n = 11 if L > 60 else 4
            for i in range(n):
                q = (i + 0.5) / n
                p = palm + d * L * (0.20 + 0.60 * q) + o * g * H * (0.27 + lift * math.sin(math.pi * q) * 0.8 - 0.14 * q)
                w = H * (0.40 if g < 0 else 0.34) * (1.0 - 0.72 * q ** 1.4) + 2.4
                for z in (-1.0, 1.0):
                    f.plate(p + NEAR * z * w * 0.42, W.unit(NEAR * z + o * g * 0.3), d, (w, w * 0.45, L * 0.60 / n * 0.94), part)
    claw(c + P(42.0, 8.0, 26.0), c + P(92.0, 26.0, 44.0), c + P(78.0, 72.0, 48.0), math.radians(158.0), 176.0, 70.0, "claw")
    claw(c + P(-36.0, 0.0, 26.0), c + P(-46.0, -14.0, 44.0), c + P(-30.0, -18.0, 52.0), math.radians(20.0), 26.0, 13.0, "small")
    hole = P(-112.0, foot - 4.0) + NEAR * 52.0
    for k in range(96):                                          # mud, a burrow, and the little balls it has worked through
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        p = P(0.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.12 + NEAR * math.sin(a) * r * 0.68
        if float(np.linalg.norm(p - hole)) < 18.0:
            continue
        f.plate(p, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (13.0, 4.0, 15.0), "mud")
    for k in range(11):
        a = math.tau * k / 11
        f.plate(hole + RIGHT * 18.0 * math.cos(a) + NEAR * 15.0 * math.sin(a) + UP * 3.0, W.unit(UP + RIGHT * 0.5 * math.cos(a)), W.unit(-RIGHT * math.sin(a) + NEAR * math.cos(a)), (8.0, 6.0, 9.4), "mud")
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def rattler_coil():
    """A rattlesnake coiled to strike: a flat stack of thick loops with diamonds down the back, the neck risen out of the middle in an S with a wide arrow of a head and a forked tongue, and at the side the tail straight up with its rattle of loose rings."""
    f = Figure()
    foot = -104.0
    pts, rad = [], []
    N = 150
    for i in range(N):                                           # three loops, each smaller and higher
        q = i / (N - 1)
        a = math.radians(168.0) + math.tau * 2.75 * q
        r = 92.0 - 56.0 * q
        pts.append(P(r * math.cos(a) * 1.08, foot + 20.0 + 54.0 * q ** 1.15) + NEAR * r * math.sin(a) * 0.92)
        rad.append(float(np.interp(q, [0.0, 0.25, 0.7, 1.0], [12.0, 19.0, 19.0, 14.0])))
    e = pts[-1]
    for p, r in ((P(-22.0, -12.0, 34.0), 13.0), (P(-32.0, 24.0, 40.0), 11.0), (P(-14.0, 54.0, 42.0), 10.0), (P(18.0, 64.0, 46.0), 9.0), (P(44.0, 58.0, 48.0), 8.0)):
        a0, r0 = pts[-1], rad[-1]
        for k in range(1, 13):
            pts.append(a0 + (p - a0) * k / 12)
            rad.append(r0 + (r - r0) * k / 12)
    for _ in range(6):                                           # smooth the joints
        pts = [pts[0]] + [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + float(np.linalg.norm(b - a)))
    M = np.array(pts)
    pos = lambda s: np.array([np.interp(s, acc, M[:, k]) for k in range(3)])
    T = acc[-1]
    n = int(T / 9.6)
    for i in range(n):
        s = T * (i + 0.5) / n
        p, v = pos(s), W.unit(pos(min(T, s + 4.0)) - pos(max(0.0, s - 4.0)))
        r = float(np.interp(s, acc, rad))
        up = W.unit(UP - v * float(UP @ v)) if abs(float(v @ UP)) < 0.9 else W.unit(NEAR - v * float(NEAR @ v))
        w = W.unit(np.cross(v, up))
        m = max(7, int(round(r * 0.72)))
        dia = abs((i % 6) - 2.5)                                 # diamonds: dark places left along the spine
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            if r > 11.0 and abs(math.remainder(a, math.tau)) < 0.62 - 0.22 * dia and dia < 2.0:
                continue
            if s < T * 0.70 and math.cos(a) < -0.55:
                continue                                         # what it lies on is not seen
            f.plate(p + (up * math.cos(a) + w * math.sin(a)) * r, W.unit(up * math.cos(a) + w * math.sin(a)), v, (math.tau * r / m * 0.92, 3.2, 8.8), "snake")
    h = pos(T) + P(14.0, -4.0, 2.0)
    d = W.unit(P(0.95, -0.22, 0.20))
    o = W.unit(UP * 0.72 + NEAR * 0.70 - d * float((UP * 0.72 + NEAR * 0.70) @ d))
    w = W.unit(np.cross(d, o))
    for i in range(9):                                           # the arrow head: broad at the jaw, blunt at the nose
        q = (i + 0.5) / 9
        hw = float(np.interp(q, [0, 0.25, 0.6, 1.0], [9.0, 21.0, 16.0, 9.0]))
        hh = float(np.interp(q, [0, 0.25, 0.6, 1.0], [8.0, 11.4, 10.0, 6.4]))
        for k in range(13):
            a = math.tau * (k + 0.5 * (i % 2)) / 13
            if i in (5, 6) and 0.35 < math.cos(a) < 0.80:
                continue
            f.plate(h + d * (44.0 * q - 14.0) + o * hh * math.cos(a) + w * hw * math.sin(a), W.unit(o * math.cos(a) / hh + w * math.sin(a) / hw), d, (math.tau * (hw + hh) / 26 * 0.92, 3.0, 4.9), "head")
    q0 = h + d * 32.0 - o * 2.0
    string(f, [q0, q0 + d * 15.0], [3.4, 3.0], 0.7, "tongue", step=6.0)
    for g in (-1.0, 1.0):
        string(f, [q0 + d * 15.0, q0 + d * 27.0 + o * 6.0 * g + w * 3.0 * g], [3.0, 2.0], 0.7, "tongue", step=6.0)
    b = pts[0]                                                   # the tail, straight up, and the rattle on it
    up_ = [b, b + P(-14.0, 8.0), b + P(-20.0, 34.0), b + P(-17.0, 72.0)]
    hose(f, up_, 11.0, 6.4, 9, "snake", around=8)
    for i in range(8):
        r = 13.0 - 0.8 * i
        p = b + P(-17.0, 80.0 + 9.4 * i)
        for k in range(8):
            a = math.tau * k / 8
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(p + u * r * (0.75 if i % 2 else 1.0), W.unit(u + UP * 0.5), UP, (math.tau * r / 8 * 0.94, 3.2, 5.6), "rattle")
    for k in range(88):
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        f.plate(P(6.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.10 + NEAR * math.sin(a) * r * 0.78, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 15.0), "sand")
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def strider_rings():
    """A water strider: a narrow boat of a body held up clear of the water on four very long bent legs, two short arms in front, and at every foot a dimple with rings running out from it."""
    f = Figure()
    sea = -74.0
    d = W.unit(RIGHT * 0.94 + NEAR * 0.34)
    w = W.unit(np.cross(UP, d))
    c = P(0.0, -26.0)
    at = lambda x, y, z: c + d * x + UP * y + w * z
    for i in range(23):
        x = -72.0 + 6.4 * i
        r = float(np.interp(x, [-72, -40, 10, 46, 70], [3.4, 9.4, 13.0, 11.0, 7.0]))
        for k in range(9):
            a = math.tau * (k + 0.5 * (i % 2)) / 9
            f.plate(at(x, r * math.cos(a), r * 0.9 * math.sin(a)), W.unit(UP * math.cos(a) + w * math.sin(a)), d, (math.tau * r / 9 * 0.92, 3.0, 6.0), "strider")
    h = at(76.0, 2.0, 0.0)
    shell(f, h, d, UP, w, 11.0, 9.0, 9.0, 6, 11, "head", thick=2.8)
    feet = []
    for g in (-1.0, 1.0):
        shell(f, h + w * 9.4 * g + d * 2.0, UP, d, w, 6.0, 6.0, 5.0, 4, 8, "eye", thick=2.4)
        string(f, [h + d * 9.0 + w * 4.0 * g, h + d * 28.0 + w * 13.0 * g + UP * 9.0, h + d * 44.0 + w * 17.0 * g + UP * 3.0], [3.6, 3.0, 2.2], 0.95, "feeler", step=7.0)
        string(f, [at(52.0, -8.0, 8.0 * g), at(76.0, -6.0, 26.0 * g), at(98.0, -36.0, 18.0 * g)], [6.0, 5.4, 4.0], 0.95, "leg", step=7.0)
        for x0, kx, kz, fx, fz in ((20.0, 66.0, 92.0, 104.0, 128.0), (-2.0, -74.0, 74.0, -140.0, 92.0)):
            kn = at(kx, 40.0, kz * g)
            ft = at(fx, 0.0, fz * g)
            ft = ft + UP * (sea + 2.0 - float(ft @ UP))
            string(f, [at(x0, -4.0, 9.0 * g), at(kx * 0.5 + x0 * 0.5, 26.0, kz * 0.5 * g), kn], [7.0, 6.4, 6.0], 0.95, "leg", step=8.0)
            string(f, [kn, (kn + ft) * 0.5 + UP * 8.0, ft], [5.4, 4.6, 3.6], 0.95, "leg", step=8.0)
            feet.append(ft)
    for ft in feet:                                              # dimple and rings
        for r, dy, tilt in ((9.0, -5.0, -0.7), (21.0, 0.0, 0.0), (34.0, 0.0, 0.0), (47.0, 0.0, 0.0)):
            n = max(7, int(math.tau * r / 12.6))
            for k in range(n):
                a = math.tau * k / n
                u = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(ft + UP * (dy - 3.0) + u * r, W.unit(UP + u * tilt), W.unit(np.cross(UP, u)), (6.0 if r < 12 else 4.4, 3.0, 9.4), "water")
    lit(f, clear=20.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "FiddlerWave": (fiddler_wave, "mud with a round hole in it, and beside it a square body with its eyes on stalks, lifting one claw bigger than itself",
        "Hello. Hello. Hello. Each element is its own plant."),
    "RattlerCoil": (rattler_coil, "sand, and on it a stack of thick loops with a raised head in the middle and a tail standing straight up at the side",
        "It did say. Each element is its own plant."),
    "StriderRings": (strider_rings, "four sets of rings on still water, and a thin body standing over them on four long bent legs",
        "It has never once been in. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
