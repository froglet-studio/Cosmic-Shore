#!/usr/bin/env python3
"""Parley: an archerfish shooting down a fly, a killer whale looking at a seal on a floe, and a secretary bird stamping on a snake."""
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


def archer_shot():
    """An archerfish shooting an insect off a leaf: the fish tilted up just under the skin of the water with its pointed mouth out, a string of drops flying straight up from it, and at the end of the string a beetle on a hanging leaf."""
    f = Figure()
    d = W.unit(P(-0.72, 0.69))
    o = W.unit(P(0.69, 0.72))
    b = P(62.0, -86.0)
    e0 = b + d * 34.0 + o * 5.0

    def cut(p):
        u, v = float((p - b) @ d), float((p - b) @ o)
        if math.hypot(u - 34.0, v - 5.0) < 7.0:
            return True
        return any(abs(u - x) < 3.6 and v > 3.0 for x in (-22.0, -3.0, 16.0))      # the dark bars on its back
    body(f, [b - d * 50.0, b - d * 36.0, b - d * 12.0, b + d * 12.0, b + d * 34.0, b + d * 52.0], [8.0, 16.0, 30.0, 32.0, 22.0, 7.0], [5.0, 8.0, 14.0, 15.0, 12.0, 6.0], 22, 21, "fish", thick=3.4, skip=cut)
    for e in (-1.0, 1.0):
        shell(f, e0 + NEAR * 9.0 * e, d, o, NEAR, 4.6, 4.6, 3.4, 3, 7, "eye", thick=2.4)
    for g in range(6):                                           # tail
        v = W.unit(-d + o * 0.24 * (g - 2.5))
        for i in range(3):
            f.plate(b - d * 50.0 + v * (8.0 + 9.4 * i), NEAR, v, (3.2 + 2.0 * i, 3.4, 8.8), "fin")
    for u in (1.0, -1.0):                                        # back and belly fins, set far back
        for g in range(6):
            v = W.unit(-d * 0.55 + o * u)
            f.plate(b - d * (34.0 - 6.4 * g) + o * u * (17.0 + 2.2 * g) + v * 10.0, NEAR, v, (5.0, 3.4, 18.0), "fin")
    mouth = b + d * 55.0
    for k in range(15):                                          # the shot: a jet that breaks into drops, away from the heart
        q = (k + 0.5) / 15
        p = mouth + (P(-88.0, 80.0) - mouth) * q
        p = p + P(-26.0, 0.0) * math.sin(math.pi * q)
        w = 3.6 + 2.6 * q
        f.plate(p, NEAR, W.unit(P(-88.0, 80.0) - mouth), (w, w, 11.0 - 4.4 * q), "drop")
    for i in range(4):                                           # the skin of the water, ringed where the mouth breaks it
        r = 20.0 + 21.0 * i
        m = max(8, int(TAU * r * 0.8 / 19.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.62
            p = P(24.0, -48.0) + v * r
            if abs(float(p @ NEAR)) < 17.0 and float(p @ RIGHT) > 14.0:
                continue
            f.plate(p, UP, W.unit(-RIGHT * math.sin(a) + NEAR * 0.62 * math.cos(a)), (6.0, 3.4, 15.4), "water")
    # the leaf, hung from a twig, and the beetle on it
    string(f, [P(-168.0, 116.0), P(-140.0, 126.0), P(-104.0, 122.0), P(-62.0, 128.0), P(-14.0, 122.0)], [8.0, 7.4, 6.4, 5.4, 4.4], 0.95, "twig", step=9.0)
    for x, y0, L, lean in ((-90.0, 120.0, 0.0, 0.0), (-150.0, 118.0, 50.0, -0.25), (-34.0, 122.0, 46.0, 0.20)):
        if L:
            v = W.unit(P(lean, -1.0))
            for i in range(5):
                q = (i + 0.5) / 5
                f.plate(P(x, y0) + v * (6.0 + L * q), W.unit(NEAR + RIGHT * 0.3), v, (20.0 * math.sin(math.pi * (0.12 + 0.80 * q)) + 2.0, 3.4, L / 5 * 0.92), "leaf")
    bt = P(-94.0, 98.0)
    for k in range(4):
        f.plate(P(-92.0, 112.0 - 2.0 * k) + RIGHT * 16.0 * (k - 1.5), W.unit(UP + NEAR * 0.3), RIGHT, (22.0, 3.4, 14.6), "leaf")
    shell(f, bt, RIGHT, UP, NEAR, 15.0, 9.0, 11.0, 7, 12, "bug", thick=2.8)
    shell(f, bt - RIGHT * 17.0, RIGHT, UP, NEAR, 6.0, 5.4, 6.0, 4, 8, "bug", thick=2.4)
    for e in (-1.0, 1.0):
        for k in range(3):
            p = bt + P(9.0 * (k - 1), -5.0, 9.0 * e)
            string(f, [p, p + P(5.0 * (k - 1), -7.0, 8.0 * e), p + P(9.0 * (k - 1), -16.0, 9.0 * e)], [3.0, 2.8, 2.6], 0.95, "bug", step=6.0)
        string(f, [bt + P(-21.0, 2.0, 3.0 * e), bt + P(-34.0, 9.0, 8.0 * e)], [2.6, 2.4], 0.95, "bug", step=6.0)
    lit(f, far=120.0)
    return f.finish(38.0, heart=ROOM)


def orca_floe():
    """A killer whale rising out of the sea to look at a seal on a floe: the blunt head and breast slanting up out of a ring of broken water, the tall fin on its back, the pale patch behind the eye cut out, flippers spread like paddles, and the seal drawn back at the far edge of its small raft of ice."""
    f = Figure()
    sea = -74.0
    lean = W.unit(P(-0.56, 0.83))                                  # it comes up on a slant, back to the right
    fr = W.unit(P(-0.83, -0.56))
    c0 = P(128.0, sea - 26.0)
    way = [c0 + lean * y for y in (0.0, 30.0, 72.0, 110.0, 138.0, 158.0, 170.0)]
    top = c0 + lean * 122.0

    def cut(p):
        u, v = float((p - top) @ fr), float((p - top) @ lean)
        if (((u + 9.0) * 0.80 + (v + 2.0) * 0.6) / 11.0) ** 2 + (((v + 2.0) * 0.80 - (u + 9.0) * 0.6) / 22.0) ** 2 < 1.0:
            return True                                          # the patch
        return u > -4.0 and abs(v - 27.0 + 0.55 * u) < 4.0       # the mouth
    body(f, way, [27.0, 35.0, 40.0, 36.0, 29.0, 19.0, 8.0], [25.0, 33.0, 38.0, 34.0, 27.0, 18.0, 8.0], 22, 24, "whale", thick=4.2, skip=cut)
    d0 = c0 + lean * 52.0 - fr * 37.0                            # the tall back fin
    for i in range(7):
        q = (i + 0.5) / 7
        wide = 38.0 * (1.0 - q) ** 0.8 + 5.0
        m = max(1, int(wide / 11.0 + 0.5))
        for g in range(m):
            f.plate(d0 - fr * 66.0 * q + lean * (wide * ((g + 0.5) / m - 0.5) - 16.0 * q * q), NEAR, -fr, (wide / m * 0.92, 5.0, 8.8), "backfin")
    for e in (-1.0, 1.0):                                        # paddles
        r0 = c0 + lean * 76.0 + NEAR * 32.0 * e + fr * 16.0
        v = W.unit(NEAR * e * 0.55 + fr * 0.75 - lean * 0.30)
        w = W.unit(lean - v * float(lean @ v))
        for i in range(6):
            q = (i + 0.5) / 6
            wide = 32.0 * math.sin(math.pi * (0.22 + 0.58 * q))
            for g in (-1, 0, 1):
                f.plate(r0 + v * (4.0 + 54.0 * q) + w * g * wide / 3, W.unit(np.cross(v, w)), v, (wide / 3 * 0.92, 5.0, 8.6), "paddle")
    for k in range(22):                                          # broken water standing round it
        a = TAU * k / 22
        v = RIGHT * math.cos(a) + NEAR * math.sin(a)
        tall = 12.0 + 9.0 * abs(math.sin(k * 1.7))
        f.plate(P(112.0, sea + tall * 0.5) + v * 50.0, W.unit(v + UP * 0.4), W.unit(UP + v * 0.5), (11.0, 4.6, tall), "foam")
    floe = P(-92.0, sea + 7.0)
    for i in range(3):                                           # the floe: a thick raft, uneven at the edge
        for r, m in ((0.0, 1), (22.0, 6), (43.0, 12), (63.0, 17)):
            if i > 0 and r < 50.0:
                continue
            for k in range(m):
                a = TAU * (k + 0.5 * (int(r) % 2)) / m
                v = RIGHT * math.cos(a) * 1.0 + NEAR * math.sin(a) * 0.84
                rr = r * (1.0 + 0.10 * math.sin(k * 2.7) * (r > 50.0))
                nrm = UP if i == 0 else W.unit(v)
                al = W.unit(v) if i == 0 else UP
                f.plate(floe + v * rr - UP * 12.0 * i, nrm, al, (19.0 if r else 21.0, 8.0, 19.0 if i == 0 else 10.8), "ice")
    sl = floe + P(-14.0, 7.0)                                     # the seal: head up, turned to the whale
    body(f, [sl + P(-48.0, 5.0), sl + P(-34.0, 9.0), sl + P(-8.0, 17.0), sl + P(14.0, 25.0), sl + P(24.0, 42.0), sl + P(27.0, 54.0)], [4.0, 9.0, 17.0, 17.0, 12.0, 9.0], [4.0, 10.0, 18.0, 18.0, 12.0, 9.0], 14, 14, "seal", thick=3.0)
    hd = sl + P(31.0, 61.0)
    shell(f, hd, RIGHT, UP, NEAR, 13.0, 11.0, 11.0, 8, 13, "head", thick=2.8, skip=lambda p: math.hypot(float((p - hd) @ RIGHT) - 4.0, float((p - hd) @ UP) - 2.0) < 3.6)
    shell(f, hd + P(12.0, -3.0), RIGHT, UP, NEAR, 6.0, 5.0, 6.4, 4, 9, "head", thick=2.4)
    for e in (-1.0, 1.0):
        for i in range(3):
            f.plate(sl + P(6.0 - 5.0 * i, 9.0 - 3.4 * i, (17.0 + 6.0 * i) * e), UP, W.unit(NEAR * e - RIGHT * 0.6), (9.0, 4.0, 8.4), "seal")
            f.plate(sl + P(-52.0 - 6.4 * i, 5.0 + 3.0 * i, (3.0 + 3.4 * i) * e), W.unit(NEAR * 0.3 + UP), W.unit(-RIGHT + NEAR * 0.5 * e), (6.4, 3.6, 7.4), "seal")
    for i, r in enumerate((76.0, 96.0)):                          # swell round whale and floe
        m = int(TAU * r / 27.0)
        for k in range(m):
            a = TAU * (k + 0.5 * i) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a)
            p = P(112.0, sea - 6.0) + v * r
            if float(np.linalg.norm(p - floe)) < 86.0 or float(p @ RIGHT) > 178.0:
                continue
            f.plate(p, UP, W.unit(np.cross(UP, v)), (8.0, 4.0, 22.0), "swell")
    lit(f, far=120.0)
    return f.finish(38.0, heart=ROOM)


def snake_stamp():
    """A secretary bird stamping on a snake: a hawk's head and body on a crane's long legs, a spray of quills standing out behind the head, wings half open for balance, one foot drawn right up to strike and the snake rearing at it from the grass."""
    f = Figure()
    foot = -128.0
    way = [P(86.0, 28.0), P(74.0, 32.0), P(48.0, 42.0), P(18.0, 58.0), P(0.0, 80.0), P(-10.0, 102.0)]
    body(f, way, [7.0, 17.0, 25.0, 23.0, 14.0, 11.0], [7.0, 15.0, 22.0, 20.0, 13.0, 10.0], 17, 18, "body", thick=3.2)
    d = W.unit(P(-0.86, -0.50))
    o = W.unit(P(-0.50, 0.86))
    h = P(-18.0, 114.0)
    e0 = h + d * 4.0 + o * 2.0
    shell(f, h, d, o, NEAR, 17.0, 14.0, 13.0, 9, 14, "head", thick=2.8, skip=lambda p: math.hypot(float((p - e0) @ d), float((p - e0) @ o)) < 4.4)
    for i in range(5):                                           # a hawk's bill
        q = (i + 0.5) / 5
        p = h + d * (15.0 + 19.0 * q) + o * (2.0 - 13.0 * q ** 2.2)
        for e in (-1.0, 1.0):
            f.plate(p + NEAR * e * (1.4 + 3.4 * (1.0 - q)), W.unit(NEAR * e + d * 0.3), W.unit(o + d * 0.5 * q), (4.4, 3.2, 10.0 * (1.0 - q) + 4.0), "bill")
    for k in range(8):                                           # the quills
        v = W.unit(P(math.cos(1.45 - 0.30 * k), math.sin(1.45 - 0.30 * k)) + NEAR * 0.20 * (1 if k % 2 else -1))
        L = 38.0 - 1.6 * abs(k - 3)
        string(f, [h - d * 11.0 + v * 7.0, h - d * 11.0 + v * L * 0.7], [2.6, 3.0], 0.95, "quill", step=8.0)
        f.plate(h - d * 11.0 + v * (L * 0.7 + 7.0), W.unit(np.cross(NEAR, v)), v, (3.4, 6.4, 13.0), "quill")
        f.plate(h - d * 11.0 + v * (L * 0.7 + 7.0) + NEAR * 0.1, NEAR, v, (6.4, 3.0, 13.0), "quill")
    for e in (-1.0, 1.0):                                        # wings half open
        out = W.unit(P(0.50, 0.62) + NEAR * 0.72 * e)
        back = W.unit(P(0.86, -0.42))
        nn = W.unit(np.cross(out, back))
        for i in range(8):
            q = (i + 0.5) / 8
            for g in range(4):
                L = 12.0 if g < 3 else 21.0
                f.plate(P(30.0, 58.0) + NEAR * 19.0 * e + out * 70.0 * q + back * (12.0 * (g - 0.7) + (4.0 if g == 3 else 0.0) + 8.0 * q * q), nn, back, (8.0 if g < 3 else 6.6, 3.4, L * 0.92), "wing")
    for g in (-1.0, 0.0, 1.0):                                   # two long tail feathers and a short
        v = W.unit(P(0.93, -0.36) + NEAR * 0.18 * g)
        for i in range(6 if g else 3):
            f.plate(P(88.0, 28.0) + v * (6.0 + 11.4 * i), W.unit(P(0.4, 0.9)), v, (7.0, 3.4, 10.6), "tail")
    hip = P(48.0, 30.0)
    hose(f, [hip + NEAR * 13.0, P(54.0, -4.0, 16.0), P(58.0, -30.0, 16.0)], 14.0, 6.0, 8, "leg", around=9)      # the leg it stands on
    string(f, [P(58.0, -30.0, 16.0), P(64.0, -58.0, 16.0), P(56.0, -92.0, 16.0), P(52.0, foot + 5.0, 16.0)], [8.0, 8.4, 6.4, 6.4], 0.95, "leg", step=8.0)
    hose(f, [hip - NEAR * 11.0, P(40.0, -12.0, -20.0), P(34.0, -46.0, -20.0)], 13.0, 6.0, 9, "leg", around=9)      # and the one it stamps with
    string(f, [P(34.0, -46.0, -20.0), P(2.0, -54.0, -16.0), P(-32.0, -66.0, -10.0)], [8.0, 7.4, 6.4], 0.95, "leg", step=8.0)
    for c, dirn, dn in ((P(52.0, foot + 4.0, 16.0), -RIGHT, UP), (P(-36.0, -68.0, -9.0), W.unit(P(-0.80, -0.60)), W.unit(P(0.6, -0.8)))):
        sd = W.unit(np.cross(dirn, dn))
        for a in (-0.55, 0.0, 0.55, math.pi):
            v = W.unit(dirn * math.cos(a) + sd * math.sin(a))
            string(f, [c, c + v * (22.0 if a < 3.0 else 12.0)], [5.4, 3.4], 0.95, "toe", step=7.0)
    sn = [P(-16.0, foot + 7.0, 40.0), P(-46.0, foot + 7.0, 52.0), P(-74.0, foot + 7.0, 32.0), P(-60.0, foot + 7.0, 4.0), P(-86.0, foot + 7.0, -18.0), P(-118.0, foot + 9.0, -6.0),
          P(-124.0, foot + 26.0, 4.0), P(-108.0, foot + 44.0, 4.0), P(-92.0, foot + 56.0, 0.0)]
    hose(f, sn, 4.4, 8.0, 38, "snake", around=7)
    sh = P(-84.0, foot + 60.0, -2.0)
    sd = W.unit(P(0.86, 0.50))
    so = W.unit(P(-0.50, 0.86))
    for u in (1.0, -1.0):                                        # its jaws wide open
        v = W.unit(sd + so * 0.55 * u)
        for i in range(3):
            f.plate(sh + v * (4.0 + 7.4 * i) + so * 3.0 * u, W.unit(so * u - sd * 0.3), v, (13.0 - 2.6 * i, 5.0, 7.0), "snake")
        f.plate(sh + sd * 17.0 + so * 7.0 * u, NEAR, so, (2.6, 2.6, 7.0), "snake")
    for k in range(50):                                          # ground, and dry grass
        a = k * 2.39996
        dd = 15.6 * math.sqrt(k + 0.5)
        f.plate(P(-14.0, foot - 5.0) + RIGHT * math.cos(a) * dd * 1.15 + NEAR * math.sin(a) * dd * 0.72, UP, W.unit(RIGHT * math.cos(k * 0.7) + NEAR * math.sin(k * 0.7)), (18.0, 5.0, 19.0), "ground")
    for x, z in ((100.0, 24.0), (84.0, -46.0), (-128.0, 34.0), (-62.0, -62.0), (16.0, 66.0)):
        for g in range(5):
            v = W.unit(UP + RIGHT * 0.18 * (g - 2) + NEAR * 0.10 * math.sin(g * 2.0))
            string(f, [P(x + 3.4 * (g - 2), foot, z), P(x + 3.4 * (g - 2), foot, z) + v * (28.0 - 3.0 * abs(g - 2))], [3.2, 2.6], 0.95, "grass", step=9.0)
    lit(f, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "ArcherShot": (archer_shot, "a striped fish tilted up at the skin of the water, a string of drops going straight up from its mouth, and a small thing on a leaf that is about to fall",
        "It allows for the bend in the light. Each element is its own plant."),
    "OrcaFloe": (orca_floe, "a small raft of ice with someone soft at the far edge of it, and at the near edge a great blunt head and a tall fin coming up out of the sea",
        "Only looking. Each element is its own plant."),
    "SnakeStamp": (snake_stamp, "dry grass, a hawk's body on a crane's legs with quills behind its ears, one foot drawn right up, and something long with its mouth open",
        "Five times its own weight. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
