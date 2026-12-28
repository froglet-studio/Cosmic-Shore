#!/usr/bin/env python3
"""Follow, fall and gather: a shrew leading her young nose to tail, a gannet dropping on a fish, and macaws at a clay bank."""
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


def shrew_line():
    """A shrew leading her young in a caravan: a small velvet body with a long whiskered pointed nose in front, and behind her four little ones in a curving line, each holding on to the rump of the one before."""
    f = Figure()
    foot = -20.0
    ca, sa = math.cos(math.radians(46.0)), math.sin(math.radians(46.0))
    U, N = P(0.0, ca, sa), P(0.0, -sa, ca)                       # the ground tipped a little to the eye
    at = lambda x, y=0.0, z=0.0: RIGHT * x + U * y + N * z
    R = 88.0
    line = [(96.0, 1.18), (163.0, 0.74), (208.0, 0.72), (252.0, 0.70), (295.0, 0.68)]      # round a bend, so each is seen whole
    for i, (phi, s) in enumerate(line):
        ph = math.radians(phi)
        x, z, yaw = R * 1.10 * math.cos(ph) - 4.0, R * math.sin(ph), math.atan2(-math.cos(ph), math.sin(ph))
        d = RIGHT * math.cos(yaw) + N * math.sin(yaw)
        w = W.unit(np.cross(U, d))
        c = at(x, foot + 25.0 * s, z)
        q = lambda a, b=0.0, g=0.0: c + (d * a + U * b + w * g) * s
        n = 17 if i == 0 else 11
        way = [q(-38.0, -4.0), q(-26.0, 2.0), q(-2.0, 6.0), q(20.0, 0.0), q(36.0, -3.0), q(54.0, -3.0), q(76.0, 4.0)]
        hs = [r * s for r in (8.0, 17.0, 20.0, 17.0, 12.0, 6.4, 3.0)]
        body(f, way, hs, [r * 0.86 for r in hs], n + 5, 17 if i == 0 else 13, "shrew", thick=2.8,
             skip=lambda p, e=q(33.0, 4.0): math.hypot(float((p - e) @ d), float((p - e) @ U)) < 3.0 + s)
        shell(f, q(78.0, 5.0), d, U, w, 4.6 * s + 1.0, 4.4 * s + 1.0, 4.4 * s + 1.0, 3, 7, "nose", thick=2.6)
        for g in (-1.0, 1.0):
            e = q(17.0, 15.0, 11.0 * g)
            for k in range(5):
                a = math.pi * k / 4
                f.plate(e + (d * math.cos(a) + U * math.sin(a)) * 7.4 * s, W.unit(w * g + U * 0.4), W.unit(-d * math.sin(a) + U * math.cos(a)), (3.6, 2.4, 4.4 * s + 1.0), "ear")
            if i == 0:
                for k in range(5):
                    b = -0.5 + 0.25 * k
                    r = q(54.0 - 2.0 * k, -1.0, 5.0 * g)
                    string(f, [r, r + W.unit(d * 0.35 + w * g + U * b) * 21.0], [2.0, 1.6], 0.95, "whisker", step=6.0)
            for a in (24.0, -22.0):
                r = q(a, -12.0, 13.0 * g)
                b = r + (d * 3.0 * g + w * 4.0 * g) * s
                b = b + U * (foot + 2.0 - float(b @ U))
                string(f, [r, b, b + d * 11.0 * s], [6.0 * s + 1.0, 4.6 * s + 1.0, 3.6], 0.9, "leg", step=5.4)
        if i in (0, 4):
            t0 = q(-40.0, -3.0)
            side = -1.0 if i == 0 else 1.0
            string(f, [t0, t0 - d * 26.0 * s + w * 13.0 * s * side + U * 4.0, t0 - d * 56.0 * s + w * 16.0 * s * side, t0 - d * 80.0 * s + w * 4.0 * side], [3.6, 3.4, 3.0, 2.0], 0.95, "tail", step=6.4)
    for k in range(110):                                         # the path, not under them
        a = k * 2.39996
        r = 14.0 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r, math.sin(a) * r
        if 64.0 < r < 112.0 and k % 2:
            continue
        f.plate(at(x, foot - 4.0, z), U, W.unit(RIGHT * math.cos(k * 0.9) + N * math.sin(k * 0.9)), (9.4, 3.0, 11.4), "path")
    for x, z in ((0.0, 0.0), (22.0, 14.0), (-24.0, 10.0)):
        for k in range(8):                                       # the tuft they go round
            a = math.tau * k / 8
            u = W.unit(U + (RIGHT * math.cos(a) + N * math.sin(a)) * 0.45)
            r = at(x, foot, z)
            string(f, [r, r + u * 20.0, r + u * 40.0 + (RIGHT * math.cos(a) + N * math.sin(a)) * 8.0], [4.4, 3.8, 2.0], 0.3, "grass", step=9.0)
    lit(f, clear=20.0, far=145.0)
    return f.finish(38.0, heart=8.0)


def gannet_dive():
    """A gannet diving: a white arrow of a bird falling head first, dagger beak down, its wings swept right back beside its tail like a folded umbrella, above rings of water and a shoal turning away."""
    f = Figure()
    d = W.unit(P(0.30, -0.95))                                    # the way it falls
    o = W.unit(P(0.95, 0.30))
    c = P(-14.0, 44.0)
    at = lambda a, b=0.0, g=0.0: c + d * a + o * b + NEAR * g
    body(f, [at(-62.0), at(-46.0), at(-12.0), at(20.0), at(44.0), at(60.0), at(72.0)], [6.0, 14.0, 23.0, 23.0, 15.0, 13.0, 8.0], [6.0, 13.0, 21.0, 21.0, 14.0, 12.0, 7.4], 29, 19, "gannet", thick=3.2,
         skip=lambda p: math.hypot(float((p - at(60.0, 4.0)) @ d), float((p - at(60.0, 4.0)) @ o)) < 3.8)
    hose(f, [at(72.0), at(90.0), at(112.0)], 7.0, 1.6, 11, "beak", around=7)
    for k in range(5):                                           # tail, a wedge
        g = (k - 2) * 4.0
        string(f, [at(-60.0, 0.0, g * 0.5), at(-84.0, 0.4 * g, g), at(-112.0 + 5.0 * abs(k - 2), 0.8 * g, g)], [6.0, 6.0, 3.0], 0.3, "tail", step=8.0)
    for g in (-1.0, 1.0):                                        # wings, half shut: elbow out, hand swept up behind
        sh, el, tp = at(20.0, 17.0 * g, 3.0), at(-14.0, 60.0 * g, -2.0), at(-128.0, 74.0 * g, -8.0)
        hose(f, [sh, el], 8.4, 7.0, 7, "wing", around=8)
        hose(f, [el, (el * 0.5 + tp * 0.5) + o * 5.0 * g, tp], 6.4, 2.4, 14, "wing", around=6)
        for k in range(19):
            q = k / 18
            p = sh * (1 - 3 * q) + el * 3 * q if q < 1 / 3 else el * (1.5 - 1.5 * q) + tp * (1.5 * q - 0.5)
            v = W.unit(-d * (0.95 + 0.6 * q) - o * g * (0.50 - 0.42 * q))
            L = 62.0 * (1.0 - 0.62 * q) if q > 0.1 else 44.0
            m = max(2, int(L / 13.0))
            for i in range(m):
                f.plate(p + v * (6.0 + L * (i + 0.5) / m), W.unit(NEAR + o * 0.15 * g), v, (5.6, 2.6, L / m * 0.94), "wing")
    sea = -98.0
    for ring in range(6):
        R = 22.0 + 19.0 * ring
        m = max(8, int(math.tau * R / 16.0))
        for k in range(m):
            a = math.tau * (k + 0.5 * (ring % 2)) / m
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(P(24.0, sea + 5.0 * math.cos(ring * 1.7)) + u * R, W.unit(UP + u * 0.3 * math.sin(ring * 1.7)), W.unit(np.cross(UP, u)), (10.6, 4.0, 13.4), "water")
    for k in range(7):                                           # the shoal under it
        a = math.tau * k / 7 + 0.4
        u = RIGHT * math.cos(a) + NEAR * math.sin(a)
        p = P(24.0, sea - 25.0 - 7.0 * (k % 2)) + u * (30.0 + 13.0 * (k % 3))
        w = W.unit(np.cross(UP, u))
        for i in range(5):
            r = (3.4, 7.4, 8.4, 6.0, 3.0)[i]
            for g in (-1.0, 1.0):
                f.plate(p + u * (12.0 - 6.0 * i) + w * 2.6 * g, w * g, u, (r * 1.6, 2.4, 5.6), "fish")
        for g in (-1.0, 1.0):
            f.plate(p - u * 19.0 + UP * 5.0 * g, w, W.unit(-u + UP * 0.8 * g), (4.4, 2.4, 10.0), "fish")
    lit(f, clear=22.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def macaw_clay():
    """Macaws at a clay lick: a bare stack of clay in ledges, three big long-tailed parrots clinging to it with their hooked beaks at the clay, and one coming in with wide wings."""
    f = Figure()
    for i in range(12):                                          # the bank: a wall, bowed, in ledges
        y = -140.0 + 21.0 * i
        dep = 4.0 + 6.0 * math.sin(i * 1.9)
        for k in range(5):
            a = -1.0 + 2.0 * k / 4
            x = 40.0 * a + 4.0 * (i % 2)
            f.plate(P(x, y, dep - 22.0 * a * a + 4.0 * math.sin(k * 2.3 + i)), W.unit(NEAR + RIGHT * 0.5 * a + UP * 0.25 * math.sin(i * 1.9 + k)), UP, (18.0, 6.0, 17.0), "clay")

    def perched(x, y, g, s):                                     # side on, clinging upright; g the way it faces
        c = P(x, y, 8.0)
        d, o = W.unit(P(0.30 * g, 0.95)), W.unit(P(0.95 * g, -0.30))
        at = lambda a, b=0.0, z=0.0: c + (d * a + o * b + NEAR * z) * s
        body(f, [at(-36.0, -2.0), at(-22.0), at(4.0, 2.0), at(24.0, 1.0), at(35.0, 2.0)], [8.0 * s, 15.0 * s, 20.0 * s, 16.0 * s, 13.0 * s], [7.0 * s, 13.0 * s, 17.0 * s, 14.0 * s, 12.0 * s], 14, 16, "macaw", thick=3.0)
        h = at(46.0, 6.0)
        shell(f, h, o, d, NEAR, 17.0 * s, 16.0 * s, 14.0 * s, 10, 16, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ o) - 5.0 * s, float((p - h) @ d) - 2.0 * s) < 4.6)
        f.plate(h + o * 5.0 * s + d * 2.0 * s + NEAR * 13.0 * s, NEAR, o, (3.4, 2.6, 3.4), "eye")
        hose(f, [h + o * 13.0 * s + d * 4.0 * s, h + o * 25.0 * s + d * 2.0 * s, h + o * 30.0 * s - d * 9.0 * s, h + o * 24.0 * s - d * 19.0 * s], 9.4 * s, 2.0, 8, "beak", around=8)
        for k in range(5):                                       # wing folded
            r = at(16.0, 6.0 - 6.4 * k, 18.0)
            string(f, [r, r - d * 34.0 * s - o * 2.0, r - d * (60.0 - 4.0 * k) * s - o * 9.0 * s], [6.4 * s, 6.4 * s, 3.4], 0.3, "wing", step=9.0)
        for k in range(4):                                       # and a tail as long as the bird
            r = at(-36.0, 3.0 - 4.4 * k, 4.0)
            string(f, [r, r - d * 40.0 * s - o * 4.0, r - d * (92.0 - 11.0 * k) * s - o * 9.0 * s], [5.4 * s, 5.0 * s, 2.4], 0.4, "tail", step=9.0)
        for v in (0.0, 1.0):
            r = at(-12.0 + 7.0 * v, 13.0)
            string(f, [r, r + o * 13.0 * s - d * 4.0, r + o * 19.0 * s + d * 5.0], [4.6, 4.0, 3.0], 0.9, "leg", step=5.4)
    perched(-86.0, 30.0, 1.0, 1.12)
    perched(88.0, 52.0, -1.0, 1.12)
    perched(86.0, -62.0, -1.0, 1.0)
    c = P(-52.0, 136.0, 24.0)                                    # one flying in
    d, o = W.unit(P(0.92, -0.26, -0.28)), W.unit(P(0.26, 0.96))
    w = W.unit(np.cross(d, o))
    hose(f, [c - d * 24.0, c, c + d * 20.0], 6.0, 11.0, 9, "macaw", around=11)
    shell(f, c + d * 31.0, d, o, w, 13.0, 12.0, 11.0, 7, 12, "head", thick=2.8)
    hose(f, [c + d * 42.0 + o * 2.0, c + d * 51.0, c + d * 53.0 - o * 10.0], 7.0, 2.0, 5, "beak", around=7)
    for k in range(4):
        z = (k - 1.5) * 4.0
        string(f, [c - d * 24.0 + w * z * 0.4, c - d * 56.0 + w * z + o * 2.0, c - d * (92.0 - 6.0 * abs(z)) + w * z], [5.0, 4.6, 2.4], 0.7, "tail", step=8.4)
    for g in (-1.0, 1.0):
        v = W.unit(w * g * 0.55 + o * 0.84)
        for k in range(11):
            q = k / 10
            r = c + v * (8.0 + 62.0 * q) + d * (10.0 * math.sin(math.pi * q) + 4.0)
            u = W.unit(-d * (1.0 - 0.55 * q) + v * 0.75 * q)
            L = 38.0 - 5.0 * q
            string(f, [r, r + u * L], [7.0, 5.4], 0.3, "wing", step=9.0)
    lit(f, clear=20.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "ShrewLine": (shrew_line, "a path through grass, and along it one long-nosed velvet thing with four small ones behind, each holding on to the last",
        "Nobody let go. Each element is its own plant."),
    "GannetDive": (gannet_dive, "rings on the water, a shoal turning away, and above them a bird falling beak first with its wings folded back",
        "From up there the sea is one thin sheet. Each element is its own plant."),
    "MacawClay": (macaw_clay, "a bare stack of clay in ledges, and on its sides long-tailed hook-beaked birds, with one more coming in",
        "A bitter breakfast wants a mouthful of earth. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
