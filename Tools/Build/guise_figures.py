#!/usr/bin/env python3
"""What they wear: a reindeer under its antlers, an echidna in its spines at an ant heap, and a cicada beside the skin it came out of."""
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


def reindeer_snow():
    """A reindeer digging in the snow: side on, head low, a deep white-maned neck, spreading hooves, and over it all two huge antlers that sweep back, up and forward in a bow, with flat many-fingered tops and a shovel over the brow."""
    f = Figure()
    foot = -128.0
    way = [P(-124.0, 0.0), P(-106.0, 4.0), P(-68.0, 2.0), P(-28.0, -2.0), P(8.0, 2.0), P(32.0, 10.0)]
    body(f, way, [12.0, 28.0, 32.0, 32.0, 31.0, 22.0], [10.0, 22.0, 26.0, 26.0, 23.0, 16.0], 19, 24, "deer", thick=3.2)
    hose(f, [P(20.0, 10.0), P(46.0, 12.0), P(70.0, 6.0)], 24.0, 13.0, 8, "neck", around=15)
    for i in range(6):                                           # the mane under the throat
        for z in (-8.0, 0.0, 8.0):
            q = i / 5
            p = P(26.0 + 40.0 * q, -12.0 + 6.0 * q, z)
            string(f, [p, p - UP * (27.0 - 9.0 * q) - RIGHT * 4.0], [8.0, 4.0], 0.5, "mane", step=8.0)
    h = P(88.0, -4.0)
    d = W.unit(P(0.80, -0.60))
    o = W.unit(P(0.60, 0.80))
    shell(f, h, d, o, NEAR, 30.0, 14.0, 12.4, 14, 18, "head", thick=2.9, skip=lambda p: math.hypot(float((p - h) @ d) + 6.0, float((p - h) @ o) - 3.0) < 3.8)
    shell(f, h + d * 28.0, d, o, NEAR, 11.0, 9.4, 9.0, 5, 12, "head", thick=2.9)
    for g in (-1.0, 1.0):
        e = h - d * 21.0 + o * 9.0 + NEAR * 9.0 * g
        string(f, [e, e - d * 9.0 + NEAR * 13.0 * g, e - d * 15.0 + NEAR * 20.0 * g], [7.0, 8.0, 3.6], 0.5, "ear", step=6.0)
        b = h - d * 15.0 + o * 13.0 + NEAR * 7.0 * g             # the antler
        S = lambda x, y, z: b + P(x, y) + NEAR * z * g
        beam = [S(0, 0, 0), S(-26, 26, 12), S(-40, 62, 24), S(-28, 100, 32), S(4, 126, 34)]
        string(f, beam, [9.4, 8.4, 7.6, 7.4, 8.6], 0.95, "antler", step=8.0)
        for root, tip, bend in ((S(4, 126, 34), S(38, 128, 30), 8.0), (S(0, 124, 34), S(28, 152, 32), 6.0), (S(-8, 119, 33), S(6, 166, 34), 0.0), (S(-18, 110, 33), S(-22, 156, 36), -4.0), (S(6, 126, 34), S(40, 106, 26), 10.0)):
            m = (root + tip) * 0.5 + UP * bend
            string(f, [root, m, tip], [8.4, 7.0, 3.6], 0.6, "antler", step=8.0)
        string(f, [S(-40, 64, 24), S(-60, 78, 26), S(-66, 96, 28)], [6.0, 5.0, 3.0], 0.95, "antler", step=7.0)
        v = S(2, 6, 2)                                           # the second branch, forward, with its own fingers
        hand = S(38, 40, 8 + 8 * (g > 0))
        string(f, [v, S(18, 22, 5), hand], [7.0, 7.0, 9.4], 0.8, "antler", step=7.0)
        for a in (0.1, 0.7, 1.3):
            string(f, [hand, hand + P(math.cos(a), math.sin(a)) * 25.0], [7.0, 3.4], 0.7, "antler", step=7.0)
        if g > 0:                                                # the shovel over the brow, on one side only
            for i in range(4):
                for k in (-0.5, 0.5):
                    f.plate(h + o * 14.0 + d * (2.0 + 9.0 * i) + o * (7.0 + 7.0 * k * (1 + 0.4 * i) + 2.4 * i), NEAR, d, (7.4, 3.2, 8.4), "antler")
    for g, x, fx, front in ((1.0, 14.0, 26.0, 1), (-1.0, 4.0, -10.0, 1), (1.0, -100.0, -14.0, 0), (-1.0, -88.0, 12.0, 0)):
        kn = P(x + (6.0 if front else -14.0) + fx * 0.4, -74.0, 14.0 * g)
        ft = P(x + fx, foot + 7.0, 14.0 * g)
        hose(f, [P(x, -14.0, 14.0 * g), P(x + fx * 0.2, -44.0, 14.0 * g), kn, ft], 13.0 if front else 16.0, 5.4, 15, "leg", around=8)
        for s in (-1.0, 1.0):
            string(f, [ft, ft - UP * 5.0 + NEAR * 8.0 * s + RIGHT * 12.0], [8.0, 6.0], 0.9, "hoof", step=6.0)
    string(f, [P(-126.0, 6.0), P(-138.0, -6.0), P(-138.0, -20.0)], [11.0, 11.0, 6.0], 0.7, "tail", step=7.0)
    for k in range(96):                                          # snow, scraped open under the muzzle
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.10, math.sin(a) * r * 0.58
        if math.hypot(x - 116.0, z * 1.4) < 24.0:
            continue
        f.plate(P(x, foot - 5.0 + 3.0 * math.sin(x * 0.045)) + NEAR * z, UP, RIGHT, (14.0, 4.0, 14.0), "snow")
    for k in range(7):                                           # moss in the hole
        a = math.tau * k / 7
        p = P(116.0 + 10.0 * math.cos(a), foot - 7.0) + NEAR * 8.0 * math.sin(a)
        string(f, [p, p + UP * 12.0 + RIGHT * 6.0 * math.cos(a)], [4.0, 2.6], 0.95, "moss", step=6.0)
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def echidna_heap():
    """An echidna at an ant heap: a low dome bristling with long stout spines that all lean back, short digging feet with long claws turned out, a small smooth head, and a nose like a drinking straw poked at the heap with a thread of a tongue."""
    f = Figure()
    foot = -92.0
    c = P(-66.0, -36.0)
    hx, hy, hz = 82.0, 50.0, 50.0
    rows = 17
    for i in range(rows):                                        # the dome, and on it the spines
        th = math.pi * (i + 0.5) / rows
        n = max(6, int(round(27 * math.sin(th))))
        for k in range(n):
            b = math.tau * (k + 0.5 * (i % 2)) / n
            u = RIGHT * math.cos(th) + (UP * math.cos(b) + NEAR * math.sin(b)) * math.sin(th)
            if u @ UP < -0.45:
                continue
            p = c + RIGHT * hx * float(u @ RIGHT) + UP * hy * float(u @ UP) + NEAR * hz * float(u @ NEAR)
            nn = W.unit(RIGHT * float(u @ RIGHT) / hx + UP * float(u @ UP) / hy + NEAR * float(u @ NEAR) / hz)
            f.plate(p, nn, W.unit(RIGHT - nn * float(RIGHT @ nn) + UP * 0.001), (11.0, 3.4, 14.4), "fur")
            if math.cos(th) < 0.90 and u @ UP > -0.10 and i % 3 != 2 and k % 2 == (i // 2) % 2:
                v = W.unit(nn * 0.70 - RIGHT * 0.80 + UP * 0.12)
                L = 32.0 + 8.0 * math.sin(k * 2.3 + i)
                string(f, [p + nn * 3.0, p + nn * 3.0 + v * L * 0.6, p + nn * 3.0 + v * L], [6.4, 5.4, 2.4], 0.95, "spine", step=11.0)
    h = P(26.0, -40.0)
    d = W.unit(P(0.985, -0.17))
    o = W.unit(P(0.17, 0.985))
    shell(f, h, d, o, NEAR, 25.0, 19.0, 18.0, 11, 17, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ d) - 10.0, float((p - h) @ o) - 5.0) < 3.8)
    hose(f, [h + d * 21.0 - o * 2.0, h + d * 48.0 - o * 3.0, h + d * 78.0 - o * 1.0], 8.4, 4.4, 9, "snout", around=7)
    string(f, [h + d * 79.0 - o * 1.0, h + d * 90.0 - o * 5.0, h + d * 104.0 - o * 3.0], [2.8, 2.4, 2.0], 0.95, "tongue", step=6.0)
    for x, z, out, L in ((-12.0, 40.0, 0.5, 26.0), (-112.0, 40.0, 2.5, 32.0), (-12.0, -40.0, 0.5, 26.0), (-112.0, -40.0, 2.5, 32.0)):
        s = 1.0 if z > 0 else -1.0
        ft = P(x, foot + 6.0, z + 12.0 * s)
        hose(f, [P(x, -58.0, z * 0.8), ft], 14.0, 12.0, 4, "leg", around=10)
        for a in (-0.45, 0.0, 0.45):
            v = W.unit(RIGHT * math.cos(out + a) + NEAR * s * math.sin(out + a))
            string(f, [ft + v * 8.0, ft + v * (8.0 + L * 0.6) + UP * 2.0, ft + v * (8.0 + L) - UP * 5.0], [6.4, 5.4, 2.6], 0.95, "claw", step=7.0)
    m = P(150.0, foot)                                           # the ant heap, with a door
    for i in range(8):
        q = (i + 0.5) / 8
        r = 32.0 * (1.0 - q) ** 0.75 + 5.0
        n = max(5, int(round(math.tau * r / 12.0)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (i % 2)) / n
            p = m + UP * 62.0 * q + RIGHT * r * math.cos(a) * 0.85 + NEAR * r * math.sin(a)
            if math.cos(a) < -0.72 and 0.12 < q < 0.42:
                continue
            f.plate(p, W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a) + UP * 0.6), W.unit(np.cross(UP, RIGHT * math.cos(a) + NEAR * math.sin(a))), (8.0, 4.6, 11.0), "heap")
    for k in range(84):                                          # bare ground, and ants on it
        a = k * 2.39996
        r = 15.6 * math.sqrt(k + 0.5)
        f.plate(P(6.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.22 + NEAR * math.sin(a) * r * 0.66, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (13.0, 4.0, 16.0), "ground")
    for k in range(9):
        p = P(66.0 + 9.0 * k, foot + 2.0, 50.0 - 2.0 * k + 6.0 * math.sin(k * 1.3))
        f.plate(p, UP, W.unit(RIGHT + NEAR * 0.3 * math.cos(k)), (4.0, 3.4, 6.4), "ant")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def cicada_skin():
    """A cicada out of its skin: seen from above on a stem, a broad blunt body with an eye at each corner of its wide head and four long clear wings laid like a roof past its tail, their veins drawn and their panes empty; under it on the stem its old hollow skin, split down the back."""
    f = Figure()
    hose(f, [P(-8.0, -166.0), P(0.0, -60.0), P(-4.0, 50.0), P(6.0, 160.0)], 8.0, 6.4, 34, "stem", around=8)
    c = P(0.0, 62.0, 24.0)
    at = lambda x, y, z=0.0: c + P(x, y) + NEAR * z
    prof = [(-82.0, 11.0), (-60.0, 21.0), (-30.0, 26.0), (-4.0, 26.0), (20.0, 29.0), (40.0, 30.0), (52.0, 26.0)]
    ys = np.linspace(-82.0, 52.0, 19)
    for i, y in enumerate(ys):
        w = float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
        hh = w * 0.72
        n = max(7, int(round(w * 0.86)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (i % 2)) / n
            f.plate(at(w * math.sin(a), y, hh * math.cos(a)), W.unit(RIGHT * math.sin(a) / w + NEAR * math.cos(a) / hh), UP, (math.tau * w * 0.86 / n * 0.92, 3.2, 7.0 if y > -30 else 5.8), "cicada")
    for x in np.linspace(-25.0, 25.0, 7):                        # the wide head
        for z in (-9.0, 9.0):
            f.plate(at(x, 61.0 + 5.0 * math.cos(x * 0.04), z), W.unit(NEAR * (1.0 if z > 0 else -1.0) + UP * 0.4), UP, (7.4, 3.6, 12.0), "head")
    for g in (-1.0, 1.0):
        e = at(33.0 * g, 60.0)
        shell(f, e, UP, RIGHT, NEAR, 10.4, 10.4, 10.4, 7, 13, "eye", thick=2.8)
        string(f, [at(10.0 * g, 69.0, 6.0), at(17.0 * g, 86.0, 10.0)], [3.0, 2.0], 0.95, "head", step=6.0)
        # wings: a frame of veins, cross veins, and empty panes
        root = at(28.0 * g, 30.0, 14.0)
        out = [root, at(58.0 * g, -4.0, 13.0), at(82.0 * g, -56.0, 8.0), at(84.0 * g, -112.0, 2.0), at(62.0 * g, -148.0, -2.0)]
        inn = [root - UP * 12.0, at(27.0 * g, -30.0, 22.0), at(26.0 * g, -74.0, 20.0), at(36.0 * g, -122.0, 8.0), at(62.0 * g, -148.0, -2.0)]
        mid = [(a * 0.45 + b * 0.55) for a, b in zip(out, inn)]
        string(f, out, [8.4, 8.0, 7.0, 6.0, 5.0], 0.5, "wing", step=9.0)
        string(f, inn, [5.4] * 5, 0.6, "wing", step=9.0)
        string(f, mid, [4.6] * 5, 0.6, "wing", step=9.0)
        for q in (0.9, 1.5, 2.1, 2.7, 3.3):
            k = int(q)
            e_ = q - k
            A, B, M = [s[k] * (1 - e_) + s[min(k + 1, 4)] * e_ for s in (out, inn, mid)]
            string(f, [A, M - UP * 6.0], [4.4, 4.4], 0.6, "wing", step=8.0)
            string(f, [M, B + UP * 4.0], [4.4, 4.4], 0.6, "wing", step=8.0)
        for y, dy, ln in ((44.0, 26.0, 1.0), (22.0, 2.0, 1.1), (6.0, -30.0, 1.0)):       # legs, holding the stem
            string(f, [at(24.0 * g, y, -8.0), at(56.0 * g * ln, y + dy * 0.6, -14.0), at(46.0 * g * ln, y + dy, -24.0), at(9.0 * g, y + dy * 1.1, -22.0)], [6.4, 5.4, 4.6, 3.6], 0.95, "leg", step=7.0)
    s = P(-2.0, -120.0, 32.0)                                      # the skin: only ribs, open down the back
    for i in range(9):
        q = i / 8
        y = -26.0 + 56.0 * q
        w = 25.0 * math.sin(math.pi * (0.14 + 0.66 * q)) + 2.0
        n = 11
        for k in range(n):
            a = math.radians(38.0) + (math.tau - math.radians(76.0)) * k / (n - 1)
            f.plate(s + P(w * math.sin(a), y) + NEAR * w * 0.9 * math.cos(a), W.unit(RIGHT * math.sin(a) + NEAR * math.cos(a)), UP, (math.tau * w / n * 0.72, 2.6, 6.0), "skin")
    for g in (-1.0, 1.0):
        shell(f, s + P(19.0 * g, 37.0), UP, RIGHT, NEAR, 6.0, 6.0, 6.0, 4, 8, "skin", thick=2.4)
        for y, dy, big in ((24.0, 22.0, 1), (8.0, 0.0, 0), (-6.0, -20.0, 0)):
            string(f, [s + P(20.0 * g, y), s + P(44.0 * g, y + dy * 0.5) - NEAR * 6.0, s + P(36.0 * g, y + dy) - NEAR * 14.0, s + P(8.0 * g, y + dy * 1.2) - NEAR * 16.0], [7.4 if big else 4.6, 6.4 if big else 4.0, 4.0, 3.0], 0.95, "skin", step=7.0)
    lit(f, clear=24.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "ReindeerSnow": (reindeer_snow, "snow with one hole scraped in it, and over the hole a maned grey beast under two great bows full of fingers",
        "The ladies keep theirs all winter. Each element is its own plant."),
    "EchidnaHeap": (echidna_heap, "a small heap with a door, and a low dome of leaning spines with a straw for a nose reaching to it",
        "It lays eggs, and will not discuss it. Each element is its own plant."),
    "CicadaSkin": (cicada_skin, "a stem with an empty skin on it, split down the back, and above it the one who left, with wings like leaded windows",
        "Seventeen years, then this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
