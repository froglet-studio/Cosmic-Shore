#!/usr/bin/env python3
"""Known by the nose: a spoonbill sweeping the shallows, a bison in the grass, and a tapir with its striped calf."""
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


def spoonbill_sweep():
    """A spoonbill feeding: long legs in ringed water, neck let down in a curve, and a long flat bill that ends in a round spoon, held just over the water, a loose crest blowing off the back of its head."""
    f = Figure()
    foot = -134.0
    way = [P(-124.0, 26.0), P(-98.0, 30.0), P(-62.0, 34.0), P(-26.0, 36.0), P(2.0, 42.0)]
    body(f, way, [5.0, 20.0, 31.0, 28.0, 13.0], [6.0, 18.0, 27.0, 24.0, 12.0], 19, 23, "spoonbill", thick=3.0)
    neck = [P(0.0, 42.0), P(28.0, 62.0), P(56.0, 66.0), P(78.0, 48.0), P(84.0, 20.0)]
    hose(f, neck, 12.0, 7.6, 19, "neck", around=9)
    h = P(88.0, 8.0)
    d = W.unit(P(0.42, -0.91))
    o = W.unit(P(0.91, 0.42))
    shell(f, h, d, o, NEAR, 17.0, 11.0, 10.0, 9, 15, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 3.0, float((p - h) @ o)) < 3.6)
    for g, spread in ((1.0, 0.0), (-1.0, 0.03)):                  # the bill: a long blade turned flat to the eye, ending in a round spoon, and the lower one close behind it
        v = W.unit(d - o * spread)
        w = W.unit(np.cross(NEAR, v))
        root = h + d * 14.0 + NEAR * 3.4 * g
        rows, L = 14, 98.0
        for i in range(rows):
            q = (i + 0.5) / rows
            s = L * q
            wide = max(13.0 - 5.0 * min(1.0, q / 0.45), 8.0) if s < L - 34.0 else 2.0 * math.sqrt(max(0.0, 17.5 ** 2 - (s - (L - 17.0)) ** 2))
            m = max(1, int(round(wide / 8.0)))
            for j in range(m):
                f.plate(root + v * s + w * wide * ((j + 0.5) / m - 0.5), NEAR * g, v, (wide / m * 0.92, 3.2, L / rows * 0.92), "bill")
    for k in range(6):                                           # the loose crest
        v = W.unit(P(0.75 - 0.16 * k, 0.42 + 0.10 * k, 0.12 * (k - 2.5)))
        r0 = h - d * 9.0 + o * 5.0
        string(f, [r0, r0 + v * 18.0, r0 + v * 38.0 - UP * 8.0], [4.4, 4.0, 2.4], 0.5, "crest", step=8.0)
    for g in (-1.0, 1.0):                                        # folded wing
        for i in range(12):
            q = (i + 0.5) / 12
            for j in range(4):
                u = (j + 0.5) / 4
                p = P(-12.0 - 116.0 * q, 50.0 - 26.0 * u - 6.0 * q) + NEAR * g * (28.0 - 15.0 * q - 6.0 * (1 - u))
                f.plate(p, W.unit(NEAR * g + UP * (0.7 - u)), W.unit(P(-1.0, -0.07)), (6.2, 3.2, 9.2), "wing")
    for g, x, lift in ((1.0, -44.0, 18.0), (-1.0, -66.0, -16.0)):
        kn = P(x - 10.0, -46.0, 12.0 * g)
        hose(f, [P(x, 8.0, 12.0 * g), kn, P(x + lift, foot + 4.0, 12.0 * g)], 6.4, 4.4, 17, "leg", around=6)
        shell(f, kn, UP, RIGHT, NEAR, 8.0, 6.4, 6.4, 5, 9, "leg", thick=2.4)
        for a in (-0.7, 0.0, 0.7):
            e = P(x + lift, foot + 3.0, 12.0 * g)
            string(f, [e, e + RIGHT * 22.0 * math.cos(a) + NEAR * 22.0 * math.sin(a)], [4.4, 3.0], 0.95, "leg", step=7.0)
    for cx, cz, rs in ((-40.0, 6.0, (30.0, 54.0, 82.0, 114.0)), (128.0, 0.0, (16.0, 34.0))):     # rings on the water
        for r in rs:
            n = int(math.tau * r / 15.0)
            for k in range(n):
                a = math.tau * k / n
                if cx < 0 and math.hypot(cx + r * math.cos(a) - 128.0, r * math.sin(a) * 0.6) < 40.0:
                    continue
                f.plate(P(cx, foot - 3.0) + RIGHT * r * math.cos(a) + NEAR * (cz + r * 0.62 * math.sin(a)), UP, W.unit(-RIGHT * math.sin(a) + NEAR * math.cos(a) * 0.62), (4.6, 3.0, 11.0), "water")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def bison_grass():
    """A bison in the grass: side on, a mountain of a hump over the shoulders running down to a low heavy head, a shaggy beard and apron, short curved horns, thin hind quarters and a tufted tail."""
    f = Figure()
    foot = -112.0
    way = [P(-122.0, 0.0), P(-104.0, 4.0), P(-66.0, 4.0), P(-26.0, 14.0), P(14.0, 26.0), P(46.0, 18.0), P(68.0, 0.0)]
    body(f, way, [13.0, 32.0, 38.0, 50.0, 66.0, 56.0, 32.0], [10.0, 25.0, 30.0, 34.0, 37.0, 33.0, 23.0], 23, 31, "bison", thick=3.4)
    for i in range(9):                                           # the woolly cape: long hair laid down over the front half
        x = -14.0 + 9.6 * i
        cy, hi, wi = 20.0 - 0.012 * (x - 14.0) ** 2, 66.0 - 0.010 * (x - 14.0) ** 2, 38.0
        for j in range(17):
            a = -2.2 + 4.4 * (j + 0.5 * (i % 2)) / 16
            p = P(x, cy + (hi + 4.0) * math.cos(a)) + NEAR * (wi + 4.0) * math.sin(a)
            nn = W.unit(UP * math.cos(a) / hi + NEAR * math.sin(a) / wi)
            down = -UP - RIGHT * 0.35
            along = down - nn * float(down @ nn)
            along = W.unit(along) if np.linalg.norm(along) > 0.2 else -RIGHT
            f.plate(p, nn, along, (8.0, 4.4, 14.0), "wool")
    h = P(96.0, -26.0)
    d = W.unit(P(0.50, -0.87))
    o = W.unit(P(0.87, 0.50))
    shell(f, h, d, o, NEAR, 40.0, 25.0, 23.0, 17, 25, "head", thick=3.2, skip=lambda p: math.hypot(float((p - h) @ d) - 6.0, float((p - h) @ o) - 6.0) < 5.0)
    shell(f, h + d * 40.0, d, o, NEAR, 13.0, 14.0, 14.0, 6, 15, "head", thick=3.0)
    for k in range(9):                                           # a mop between the horns
        for j in range(3):
            a = -1.2 + 2.4 * k / 8
            f.plate(h - d * (30.0 - 13.0 * j) + o * (24.0 * math.cos(a) + 2.0) + NEAR * 24.0 * math.sin(a), W.unit(o * math.cos(a) + NEAR * math.sin(a)), d, (7.4, 5.0, 12.4), "wool")
    for g in (-1.0, 1.0):                                        # horns, up and in
        r = h - d * 22.0 + NEAR * 21.0 * g
        string(f, [r, r + NEAR * 15.0 * g + UP * 2.0, r + NEAR * 21.0 * g + UP * 19.0 + RIGHT * 4.0, r + NEAR * 14.0 * g + UP * 37.0 + RIGHT * 6.0], [10.4, 9.4, 7.4, 3.4], 0.95, "horn", step=6.0)
        e = r - d * 2.0 - o * 10.0
        string(f, [e, e + NEAR * 16.0 * g - o * 6.0], [9.0, 5.0], 0.4, "ear", step=7.0)
    for k in range(13):                                          # beard and apron
        q = k / 12
        p = h + d * (34.0 - 52.0 * q) - o * (19.0 + 7.0 * q)
        L = 34.0 - 14.0 * abs(q - 0.3)
        for z in (-9.0, 9.0):
            string(f, [p + NEAR * z * (1 + q), p + NEAR * z * 0.6 - UP * L], [8.0, 4.0], 0.5, "wool", step=9.0)
    for g, x, fx, front in ((1.0, 30.0, 10.0, 1), (-1.0, 14.0, -12.0, 1), (1.0, -98.0, 8.0, 0), (-1.0, -84.0, 20.0, 0)):
        top = P(x, -22.0 if front else -10.0, 21.0 * g)
        kn = P(x + (2.0 if front else -13.0) + fx * 0.3, -64.0, 20.0 * g)
        ft = P(x + fx, foot + 5.0, 20.0 * g)
        hose(f, [top, kn, ft], 16.0 if front else 17.0, 6.4, 12, "leg", around=9)
        shell(f, ft, UP, RIGHT, NEAR, 6.0, 10.0, 9.0, 3, 11, "leg", thick=3.4)
        if front:                                                # pantaloons
            for k in range(9):
                a = math.tau * k / 9
                string(f, [P(x + 15.0 * math.cos(a), -46.0, 21.0 * g + 13.0 * math.sin(a)), P(x + fx * 0.3 + 13.0 * math.cos(a), -72.0, 21.0 * g + 12.0 * math.sin(a))], [8.0, 5.0], 0.5, "wool", step=9.0)
    string(f, [P(-128.0, 18.0), P(-146.0, 8.0), P(-148.0, -20.0), P(-142.0, -40.0)], [6.0, 5.0, 5.0, 5.0], 0.95, "tail", step=8.0)
    for a in (-0.3, 0.0, 0.3):
        string(f, [P(-142.0, -40.0), P(-142.0 + 22.0 * a, -62.0)], [5.4, 3.6], 0.8, "tail", step=7.0)
    for k in range(74):                                          # grass
        a = k * 2.39996
        r = 17.0 * math.sqrt(k + 0.5)
        p = P(-8.0, foot - 4.0) + RIGHT * math.cos(a) * r * 1.1 + NEAR * math.sin(a) * r * 0.55
        f.plate(p, UP, W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (12.0, 4.0, 15.0), "ground")
        if k % 3 == 0:
            string(f, [p + UP * 3.0, p + P(4.0 * math.sin(k * 2.1), 24.0 + 7.0 * math.sin(k))], [5.0, 2.6], 0.4, "grass", step=9.0)
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def tapir_calf():
    """A tapir with its calf: a smooth heavy body high behind, a short thick neck with a low stiff mane, round ears with a rim, and a nose that hangs over the mouth in a little trunk; behind it a small one cut into stripes and spots like a melon."""
    f = Figure()
    foot = -112.0

    def beast(cx, z, s, base, calf):
        q0 = lambda x, y, w=0.0: P(cx + x * s, base + (y + 112.0) * s, z + w * s)
        way = [q0(-96, 0), q0(-82, 6), q0(-48, 8), q0(-8, 2), q0(30, 4), q0(58, 14)]
        cut = None
        if calf:                                                 # stripes: strips left out along the flank, broken into dashes
            def cut(p):
                side = float(p @ NEAR) - z
                y = (float(p @ UP) - base) / s - 112.0
                x = (float(p @ RIGHT) - cx) / s
                return abs(side) > 12.0 * s and any(abs(y - v) < 5.4 for v in (24.0, 2.0, -20.0)) and (x + 200.0) % 34.0 > 9.0
        body(f, way, [14.0, 34.0, 41.0, 37.0, 31.0, 23.0], [12.0, 28.0, 34.0, 32.0, 26.0, 19.0], 17 if calf else 20, 25 if calf else 25, "calf" if calf else "tapir", skip=cut, thick=3.4 * max(s, 0.8))
        h = q0(86.0, 22.0)
        d = W.unit(P(0.93, -0.37))
        o = W.unit(P(0.37, 0.93))
        shell(f, h, d, o, NEAR, 36.0 * s, 20.0 * s, 17.0 * s, 13, 19, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ d) - 2.0 * s, float((p - h) @ o) - 6.0 * s) < 4.4 * s)
        hose(f, [h + d * 26.0 * s + o * 5.0 * s, h + d * 44.0 * s + o * 3.0 * s, h + d * 56.0 * s - UP * 9.0 * s, h + d * 56.0 * s - UP * 27.0 * s], 13.0 * s, 7.0 * s, 9, "trunk", around=9)
        string(f, [h + d * 20.0 * s - o * 14.0 * s, h + d * 38.0 * s - o * 14.0 * s], [15.0 * s, 9.0 * s], 0.6, "head", step=7.0)
        for g in (-1.0, 1.0):
            e = h - d * 18.0 * s + o * 17.0 * s + NEAR * 13.0 * s * g
            v = W.unit(UP + NEAR * 0.45 * g - RIGHT * 0.25)
            w = W.unit(np.cross(NEAR, v))
            f.plate(e + v * 12.0 * s, W.unit(NEAR * g), v, (9.0 * s, 3.0, 11.0 * s), "ear")
            for k in range(8):
                a = math.tau * k / 8
                f.plate(e + v * (12.0 + 10.0 * math.cos(a)) * s + w * 8.0 * s * math.sin(a), W.unit(NEAR * g), W.unit(-v * math.sin(a) + w * math.cos(a)), (5.0 * s + 1.0, 3.0, 7.4 * s), "ear")
        if not calf:
            for k in range(9):                                   # mane
                p = q0(28.0 + 7.4 * k, 40.0 + 0.4 * k)
                f.plate(p, NEAR, UP, (6.4, 4.0, 12.0), "mane")
        for g, x, fx, hind in ((1.0, 34.0, 12.0, 0), (-1.0, 22.0, -10.0, 0), (1.0, -76.0, -6.0, 1), (-1.0, -64.0, 14.0, 1)):
            ft = q0(x + fx, -106.0, 18.0 * g)
            hose(f, [q0(x, -16.0, 18.0 * g), q0(x + (-9.0 if hind else 3.0) + fx * 0.3, -62.0, 18.0 * g), ft], (17.0 if hind else 14.0) * s, 8.0 * s, 9 if calf else 11, "calf" if calf else "leg", around=9)
            for a in (-0.6, 0.0, 0.6):
                string(f, [ft, ft + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 14.0 * s], [8.0 * s, 5.0 * s], 0.95, "leg", step=7.0)
        string(f, [q0(-94.0, 12.0), q0(-106.0, 2.0)], [7.0 * s, 4.0 * s], 0.95, "tail", step=6.0)
    beast(52.0, -22.0, 1.0, foot, False)
    beast(-146.0, 34.0, 0.56, foot, True)
    for k in range(92):                                          # the forest floor
        a = k * 2.39996
        r = 15.6 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.30 + NEAR * math.sin(a) * r * 0.60, W.unit(UP + RIGHT * 0.15 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.4, 17.0), "ground")
    for x, zz, hgt in ((-40.0, -74.0, 84.0), (170.0, -10.0, 66.0)):      # two broad-leaved shoots at the edges
        b = P(x, foot, zz)
        for k in range(5):
            a = math.radians(40.0 + 25.0 * k)
            v = P(math.cos(a), math.sin(a))
            w = W.unit(np.cross(NEAR, v))
            for i in range(7):
                q = (i + 0.5) / 7
                wide = 17.0 * math.sin(math.pi * (0.10 + 0.84 * q))
                f.plate(b + v * hgt * q - UP * 16.0 * q * q, NEAR, v, (wide, 3.0, hgt / 7 * 0.92), "leaf")
    lit(f, clear=26.0, far=160.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "SpoonbillSweep": (spoonbill_sweep, "rings on the water, and a long-legged bird over them with its neck let down and a flat bill with a round end just over them",
        "Side to side, and shut. Each element is its own plant."),
    "BisonGrass": (bison_grass, "grass, and a dark hill standing in it with a beard, two short horns and a low heavy head",
        "The ground shook, once, for days. Each element is its own plant."),
    "TapirCalf": (tapir_calf, "a forest floor, a smooth heavy beast with a little trunk, and a small one behind it cut in stripes like a melon",
        "It will lose the stripes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
