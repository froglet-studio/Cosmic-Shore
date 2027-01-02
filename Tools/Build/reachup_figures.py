#!/usr/bin/env python3
"""Reaching up: a trout rising to a mayfly, a coconut crab climbing for its dinner, and a llama on a high pass."""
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


def trout_rise():
    """A trout rising to a mayfly: a spotted fish curving up out of a ring of water with its mouth open, and just above it a mayfly with upright wings and three long tail threads."""
    f = Figure()
    way = [P(-86.0, -96.0), P(-78.0, -58.0), P(-58.0, -18.0), P(-26.0, 18.0), P(14.0, 42.0), P(40.0, 53.0)]

    def spot(p):
        x, y, z = float(p @ RIGHT), float(p @ UP), float(p @ NEAR)
        s = x * 0.75 + y * 0.66
        c = -x * 0.66 + y * 0.75
        u, v = s / 15.0, c / 12.0
        k = math.floor(v)
        a, b = (u + 0.5 * (k % 2)) % 1.0 - 0.5, v % 1.0 - 0.5
        return abs(z) > 5.0 and math.hypot(a * 15.0, b * 12.0) < 3.4 and c > 8.0 and s < 20.0
    body(f, way, [7.0, 14.0, 24.0, 29.0, 23.0, 17.0], [4.0, 8.0, 15.0, 18.0, 16.0, 12.0], 34, 21, "trout", skip=spot, thick=3.0)
    d = W.unit(way[5] - way[4])
    o = W.unit(np.cross(NEAR, d))
    o = o if float(o @ UP) > 0 else -o
    h = way[5]
    for g, L, bend in ((1.0, 26.0, 0.50), (-1.0, 24.0, -0.62)):     # the jaws, open
        v = W.unit(d + o * bend)
        for i in range(5):
            q = (i + 0.5) / 5
            for k in range(9):
                b = math.pi * (k + 0.5) / 9
                rr = 15.0 * (1.0 - 0.45 * q)
                u = NEAR * math.cos(b) + o * g * math.sin(b) * 0.7
                f.plate(h + o * g * 4.0 + v * L * q + u * rr, u, v, (math.pi * rr / 9 * 0.95, 3.0, L / 5 * 0.93), "jaw")
    for g in (-1.0, 1.0):
        e = h - d * 6.0 + o * 7.0 + NEAR * 13.4 * g
        for k in range(8):
            a = math.tau * k / 8
            f.plate(e + (d * math.cos(a) + o * math.sin(a)) * 5.0 + NEAR * g * 1.6, NEAR * g, W.unit(-d * math.sin(a) + o * math.cos(a)), (3.0, 3.0, 3.6), "eye")
        r = P(6.0, 14.0, 15.0 * g)
        for k in range(4):
            v = W.unit(P(-0.62 + 0.10 * k, -0.72) + NEAR * 0.35 * g)
            string(f, [r, r + v * (30.0 - 4.0 * k)], [5.0, 4.0], 0.3, "fin", step=7.0)
    for k in range(9):                                           # back fin
        q = k / 8
        p = P(-44.0, 0.0) * (1 - q) + P(-14.0, 30.0) * q + P(-0.68, 0.74) * 24.0
        v = W.unit(P(-0.86, 0.44))
        string(f, [p, p + v * (11.0 + 15.0 * math.sin(math.pi * (0.2 + 0.7 * q)))], [4.2, 3.6], 0.3, "fin", step=7.0)
    q0 = P(-80.0, -58.0)
    string(f, [q0 - RIGHT * 8.0, q0 + P(-21.0, 6.0)], [5.0, 5.0], 0.3, "fin", step=6.0)     # the little fat fin
    sea = -98.0
    for ring in range(6):
        R = 24.0 + 18.0 * ring
        m = max(8, int(math.tau * R / 16.0))
        for k in range(m):
            a = math.tau * (k + 0.5 * (ring % 2)) / m
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(P(-82.0, sea + 5.0 * math.cos(ring * 1.7)) + u * R, W.unit(UP + u * 0.3 * math.sin(ring * 1.7)), W.unit(np.cross(UP, u)), (10.6, 4.0, 13.4), "water")
    m0 = P(92.0, 104.0)                                          # the mayfly
    dm = W.unit(P(0.86, 0.50))
    om = W.unit(P(-0.50, 0.86))
    hose(f, [m0 - dm * 40.0 + om * 7.0, m0 - dm * 16.0, m0 + dm * 10.0], 3.0, 6.4, 13, "mayfly", around=7)
    shell(f, m0 + dm * 16.0, dm, om, NEAR, 6.0, 6.0, 6.4, 4, 9, "mayfly", thick=2.6)
    for g in (-1.0, 0.0, 1.0):
        e = m0 - dm * 40.0 + om * 7.0
        string(f, [e, e - dm * 26.0 + om * 12.0 + om * 9.0 * g + NEAR * 7.0 * g, e - dm * 56.0 + om * (16.0 + 22.0 * g) + NEAR * 12.0 * g], [2.6, 2.4, 1.8], 0.9, "thread", step=9.0)
    for g in (-1.0, 1.0):
        r = m0 + om * 5.0 + NEAR * 3.0 * g
        for k in range(6):                                       # the wings, held up together
            q = k / 5
            v = W.unit(om * math.cos(math.radians(38.0 - 62.0 * q)) - dm * math.sin(math.radians(38.0 - 62.0 * q)) + NEAR * 0.22 * g)
            L = 46.0 + 14.0 * math.sin(math.pi * (0.25 + 0.6 * q))
            string(f, [r, r + v * L * 0.5, r + v * L], [3.6, 7.0, 8.0], 0.25, "wing", step=9.0)
        string(f, [m0 + dm * 10.0 + NEAR * 4.0 * g, m0 + dm * 26.0 + om * 2.0 + NEAR * 8.0 * g, m0 + dm * 46.0 + om * 12.0 + NEAR * 9.0 * g], [2.6, 2.4, 1.8], 0.9, "leg", step=8.0)
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def coconut_crab():
    """A coconut crab climbing a palm: a leaning ringed trunk with a crown of fronds and a bunch of coconuts, and clasped round it from the side a huge crab with long jointed legs, heavy claws, feelers and a rounded tail."""
    f = Figure()
    tr = [P(-22.0, -140.0), P(-16.0, -80.0), P(-2.0, -10.0), P(18.0, 70.0), P(36.0, 128.0)]
    hose(f, tr, 13.0, 9.0, 30, "trunk", around=11)
    top = tr[-1]
    for k in range(9):                                           # the crown
        a = math.tau * k / 9 + 0.2
        u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.8
        s = [top, top + u * 34.0 + UP * 24.0, top + u * 72.0 + UP * 14.0, top + u * 100.0 - UP * 22.0]
        w = W.unit(np.cross(UP, u))
        for i in range(12):
            q = (i + 0.5) / 12 * 3
            j = min(int(q), 2)
            p = s[j] * (1 - q + j) + s[j + 1] * (q - j)
            v = W.unit(s[j + 1] - s[j])
            f.plate(p, W.unit(np.cross(w, v)), v, (3.6, 3.0, 8.6), "frond")
            if i:
                L = 26.0 * math.sin(math.pi * (0.10 + 0.78 * i / 12))
                for g in (-1.0, 1.0):
                    f.plate(p + w * g * (3.0 + L * 0.5) - UP * L * 0.20 + v * L * 0.25, W.unit(UP + w * g * 0.4), W.unit(w * g + v * 0.5 - UP * 0.4), (5.0, 2.0, L), "frond")
    for k in range(4):
        a = math.tau * k / 4 + 0.7
        shell(f, top + RIGHT * 15.0 * math.cos(a) + NEAR * 15.0 * math.sin(a) - UP * 13.0, UP, RIGHT, NEAR, 13.0, 11.0, 11.0, 6, 10, "coconut", thick=2.8)
    ax = W.unit(tr[2] - tr[1])                                   # up the trunk
    out = W.unit(NEAR * 0.98 + RIGHT * 0.20)                      # the crab clings to this side
    out = W.unit(out - ax * float(out @ ax))
    side = W.unit(np.cross(ax, out))
    c = P(-8.0, -44.0) + out * 36.0
    shell(f, c + ax * 14.0, ax, side, out, 34.0, 25.0, 17.0, 14, 21, "crab", thick=3.4)      # the fore part
    for i in range(6):                                           # the tail part, in broad plates
        q = i / 5
        rr = 29.0 * math.sin(math.pi * (0.52 + 0.40 * q))
        for k in range(9):
            b = -1.25 + 2.5 * k / 8
            f.plate(c - ax * (22.0 + 8.6 * i) + side * rr * math.sin(b) + out * (rr * 0.72 * math.cos(b) - 2.0), W.unit(side * math.sin(b) + out * math.cos(b)), ax, (2.5 * rr / 8 * 0.98, 4.0, 7.4), "tail")
    for g in (-1.0, 1.0):
        for k, (a, L) in enumerate(((40.0, 100.0), (4.0, 112.0), (-34.0, 100.0))):       # walking legs, bent up and back round the trunk
            r = math.radians(a)
            v = ax * math.sin(r) + side * g * math.cos(r)
            s0 = c + ax * (24.0 - 14.0 * k) + side * 21.0 * g
            kn = s0 + v * L * 0.52 + out * 16.0
            s1 = s0 + v * L * 0.92 - out * 14.0 - ax * 12.0
            s2 = s1 - out * 20.0 - side * g * 16.0 - ax * 20.0
            hose(f, [s0, kn], 7.4, 6.4, 5, "leg", around=7)
            hose(f, [kn, s1, s2], 6.0, 2.4, 8, "leg", around=6)
        s0 = c + ax * 38.0 + side * 13.0 * g                       # the claws, thick, the left the larger
        big = 1.2 if g > 0 else 0.92
        el = s0 + ax * 26.0 + side * 34.0 * g + out * 12.0
        hose(f, [s0, el], 7.4, 9.4, 5, "claw", around=8)
        v = W.unit(ax * 0.95 - side * 0.32 * g)
        w = W.unit(side - v * float(side @ v))
        shell(f, el + v * 19.0 * big, v, w, W.unit(np.cross(v, w)), 21.0 * big, 14.0 * big, 11.0 * big, 9, 13, "claw", thick=3.2)
        tp = el + v * 38.0 * big
        string(f, [tp - w * 7.0 * g, tp + v * 13.0 * big - w * 9.0 * g, tp + v * 27.0 * big - w * 1.0 * g], [8.4, 7.0, 3.4], 0.95, "claw", step=6.0)
        string(f, [tp + w * 7.0 * g, tp + v * 12.0 * big + w * 9.0 * g, tp + v * 25.0 * big + w * 3.0 * g], [8.4, 7.0, 3.4], 0.95, "claw", step=6.0)
        e = c + ax * 47.0 + side * 5.0 * g + out * 8.0
        string(f, [e, e + ax * 11.0 + out * 6.0], [4.4, 5.4], 0.95, "eye", step=5.0)
        string(f, [e, e + ax * 18.0 + out * 16.0 + side * 5.0 * g, e + ax * 20.0 + out * 34.0 + side * 13.0 * g], [3.4, 3.0, 2.0], 0.8, "feeler", step=7.0)
    for k in range(48):                                          # sand
        a = k * 2.39996
        r = 13.6 * math.sqrt(k + 0.5)
        f.plate(P(-22.0, -146.0) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r * 0.8, UP, RIGHT, (13.0, 4.0, 13.0), "sand")
    lit(f, clear=26.0, far=160.0)
    return f.finish(38.0, heart=ROOM)


def llama_pass():
    """A llama on a high pass: a long upright neck, a small head with tall banana-shaped ears turned to look at you, a thick square body of wool on thin legs, a short raised tail, and stones and tufts of stiff grass."""
    f = Figure()
    foot = -124.0
    body(f, [P(-84.0, -14.0), P(-72.0, -8.0), P(-36.0, -4.0), P(4.0, -6.0), P(36.0, -4.0), P(48.0, 2.0)], [14.0, 35.0, 42.0, 41.0, 37.0, 20.0], [12.0, 28.0, 33.0, 32.0, 28.0, 16.0], 17, 24, "wool", thick=4.0)
    hose(f, [P(38.0, 4.0), P(56.0, 34.0), P(62.0, 74.0), P(62.0, 106.0)], 25.0, 13.0, 17, "neck", around=14)
    h = P(68.0, 122.0, 5.0)
    d = W.unit(P(0.72, -0.08) + NEAR * 0.68)
    w = W.unit(np.cross(UP, d))
    o = W.unit(np.cross(d, w))
    o = o if float(o @ UP) > 0 else -o
    shell(f, h, d, o, w, 20.0, 16.0, 14.4, 11, 17, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ d) - 5.0, float((p - h) @ o) - 4.0) < 4.0)
    shell(f, h + d * 24.0 - o * 4.0, d, o, w, 15.0, 9.4, 9.4, 8, 13, "muzzle", thick=3.0, skip=lambda p: abs(float((p - h) @ o) + 8.4) < 1.4 and float((p - h) @ d) > 26.0)
    for g in (-1.0, 1.0):                                        # the ears, curved in like two bananas
        r = h - d * 7.0 + o * 13.0 + w * 9.0 * g
        string(f, [r, r + o * 15.0 + w * 8.0 * g, r + o * 31.0 + w * 7.0 * g, r + o * 44.0 - w * 2.0 * g], [7.4, 10.0, 8.0, 3.4], 0.4, "ear", step=6.0)
        for x, hind in ((32.0, 0), (-66.0, 1)):
            z = 17.0 * g
            dx = 6.0 * g
            hose(f, [P(x + dx * 0.4, -34.0, z), P(x + dx + (-7.0 if hind else 1.0), -72.0, z), P(x + dx, foot + 9.0, z)], 15.0 if hind else 13.0, 5.4, 14, "leg", around=9)
            for v in (-1.0, 1.0):
                f.plate(P(x + dx + 4.0, foot + 4.0, z + 3.6 * v), W.unit(UP + RIGHT * 0.3), RIGHT, (6.4, 6.0, 12.0), "hoof")
    hose(f, [P(-88.0, 12.0), P(-104.0, 25.0), P(-118.0, 18.0), P(-122.0, 0.0)], 9.0, 6.4, 9, "tail", around=8)
    for k in range(17):                                          # wool hanging under
        q = k / 16
        for g in (-1.0, 1.0):
            r = P(-74.0 + 112.0 * q, -32.0, 21.0 * g)
            string(f, [r, r - UP * (15.0 + 4.0 * math.sin(k * 2.1))], [7.0, 5.0], 0.5, "wool", step=8.0)
    for k in range(80):
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.1, math.sin(a) * r * 0.72
        f.plate(P(-12.0 + x, foot - 4.0 + 5.0 * math.sin(x * 0.04 + z * 0.03), z), W.unit(UP + RIGHT * 0.2 * math.sin(k * 1.3)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 5.0, 14.0), "stone")
    for x, z in ((92.0, 36.0), (112.0, -14.0), (-100.0, 50.0), (-118.0, -20.0), (20.0, 76.0)):
        for k in range(9):
            a = math.tau * k / 9
            u = W.unit(UP + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 0.55)
            r = P(x, foot, z)
            string(f, [r, r + u * 15.0, r + u * 29.0 + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 5.0], [4.0, 3.4, 2.0], 0.3, "grass", step=9.0)
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "TroutRise": (trout_rise, "a ring of water, a spotted fish curving up out of it with its mouth open, and a small winged thing with three threads just ahead",
        "One of them has waited all day, the other has only the day. Each element is its own plant."),
    "CoconutCrab": (coconut_crab, "a leaning palm with its crown and its nuts, and clasped round the trunk a many-legged climber with heavy claws",
        "It has all night and very strong hands. Each element is its own plant."),
    "LlamaPass": (llama_pass, "stones and stiff grass, and a square woolly body on thin legs with a tall neck and two curved ears",
        "It has carried half a mountain and has opinions. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
