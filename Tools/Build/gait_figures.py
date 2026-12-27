#!/usr/bin/env python3
"""How they get by: a warthog down on its knees, a flying fish clear of the waves, and a gharial among its young."""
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


def warthog_kneel():
    """A warthog grazing on its knees: rump high, shoulders down, a long flat face with knobs under the eyes and two pairs of tusks that curl up over the snout, a mane of long hair flopped along the back and the tail up like a flag."""
    f = Figure()
    foot = -104.0
    way = [P(-88.0, 4.0), P(-74.0, 10.0), P(-38.0, 2.0), P(2.0, -14.0), P(32.0, -28.0), P(50.0, -36.0)]
    body(f, way, [14.0, 32.0, 35.0, 35.0, 29.0, 20.0], [11.0, 25.0, 28.0, 28.0, 23.0, 17.0], 19, 25, "hog", thick=3.3)
    h = P(94.0, -44.0, 6.0)
    d = W.unit(P(0.84, -0.50, 0.22))
    o = W.unit(P(0.50, 0.86, 0.02))
    side = W.unit(np.cross(d, o))
    n = 15
    for i in range(n):                                           # a long flat face, broad at the end
        q = (i + 0.5) / n
        a = -46.0 + 108.0 * q
        hh = float(np.interp(q, [0, 0.3, 0.7, 1.0], [24.0, 24.0, 16.0, 14.0]))
        ww = float(np.interp(q, [0, 0.3, 0.7, 1.0], [20.0, 24.0, 15.0, 18.0]))
        m = max(8, int(round((hh + ww) * 0.5)))
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            if i in (4, 5) and 0.35 < math.cos(b) < 0.85:
                continue                                         # eye
            f.plate(h + d * a + o * hh * math.cos(b) + side * ww * math.sin(b), W.unit(o * math.cos(b) / hh + side * math.sin(b) / ww), d, (math.pi * (hh + ww) / m * 0.92, 3.2, 6.8), "head")
    for b in range(8):                                           # snout disc
        a = math.tau * b / 8
        f.plate(h + d * 64.0 + o * 7.0 * math.cos(a) + side * 8.0 * math.sin(a), d, W.unit(o * math.cos(a) + side * math.sin(a)), (6.0, 4.0, 7.4), "snout")
    for g in (-1.0, 1.0):
        w0 = h + d * 9.0 + side * 20.0 * g - o * 2.0
        string(f, [w0, w0 + side * 12.0 * g + UP * 1.0], [14.0, 10.0], 0.95, "wart", step=6.0)
        t0 = h + d * 42.0 + side * 13.0 * g - o * 4.0
        string(f, [t0, t0 + side * 10.0 * g + d * 13.0 + o * 6.0, t0 + side * 12.0 * g + d * 15.0 + o * 30.0, t0 + side * 6.0 * g + d * 1.0 + o * 52.0], [12.0, 12.0, 10.0, 4.0], 0.95, "tusk", step=6.0)
        string(f, [t0 - o * 6.0 - d * 2.0, t0 - o * 5.0 + side * 9.0 * g, t0 + o * 7.0 + side * 14.0 * g - d * 5.0], [5.4, 5.0, 2.6], 0.95, "tusk", step=5.0)
        e = h - d * 24.0 + o * 18.0 + side * 13.0 * g
        string(f, [e, e + UP * 13.0 + side * 7.0 * g - RIGHT * 4.0, e + UP * 27.0 + side * 9.0 * g - RIGHT * 9.0], [9.0, 12.0, 4.0], 0.4, "ear", step=6.0)
        # forelegs folded: it stands on its wrists, the hooves tucked back
        x = 34.0 + 7.0 * g
        kn = P(x + 8.0, foot + 6.0, 21.0 * g)
        hose(f, [P(x - 4.0, -44.0, 20.0 * g), kn], 13.0, 8.4, 7, "leg", around=9)
        string(f, [kn, kn + P(-20.0, 1.0), kn + P(-38.0, 5.0)], [11.0, 9.0, 8.0], 0.9, "leg", step=7.0)
        x = -62.0 - 8.0 * g
        hose(f, [P(x + 2.0, -4.0, 18.0 * g), P(x + 12.0, -40.0, 19.0 * g), P(x - 7.0, -68.0, 18.0 * g), P(x + 1.0, foot + 6.0, 18.0 * g)], 18.0, 6.0, 13, "leg", around=9)
        shell(f, P(x + 2.0, foot + 4.0, 18.0 * g), UP, RIGHT, NEAR, 5.0, 8.0, 7.0, 3, 9, "leg", thick=3.2)
    for k in range(16):                                          # the mane, flopped to the near side
        q = k / 15
        p = P(-30.0 + 84.0 * q, 38.0 - 48.0 * q * (0.5 + 0.5 * q), 3.0)
        L = 30.0 - 16.0 * abs(q - 0.55)
        string(f, [p, p + NEAR * 12.0 + UP * 15.0 - RIGHT * 8.0, p + NEAR * 27.0 + UP * (16.0 - L * 0.4) - RIGHT * 20.0], [9.0, 8.4, 4.4], 0.5, "mane", step=8.0)
    string(f, [P(-94.0, 16.0), P(-102.0, 38.0), P(-101.0, 74.0)], [6.0, 5.0, 4.6], 0.95, "tail", step=7.0)
    string(f, [P(-101.0, 74.0), P(-96.0, 90.0), P(-88.0, 97.0)], [7.4, 7.0, 4.0], 0.8, "tail", step=6.0)
    for k in range(88):
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        p = P(6.0, foot - 4.0) + RIGHT * math.cos(a) * r * 1.10 + NEAR * math.sin(a) * r * 0.66
        f.plate(p, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 15.0), "ground")
        if k % 4 == 1:
            string(f, [p + UP * 3.0, p + P(4.0 * math.sin(k), 17.0)], [4.6, 2.6], 0.4, "grass", step=8.0)
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def flyingfish_waves():
    """A flying fish clear of the waves: a slim fish with a big eye held level over the water on two pairs of ribbed wings spread wide, the long lower half of its tail just leaving a zigzag of splashes behind it."""
    f = Figure()
    sea = -64.0
    d = W.unit(P(0.95, 0.24) + NEAR * 0.18)
    w = W.unit(np.cross(d, UP))
    w = w if w @ NEAR > 0 else -w
    o = W.unit(np.cross(w, d))
    o = o if o @ UP > 0 else -o
    w, o = W.unit(w * 0.74 - o * 0.67), W.unit(o * 0.74 + w * 0.67)      # banked, so both wings show
    c = P(14.0, 40.0)
    at = lambda a, b, z=0.0: c + d * a + o * b + w * z
    A, H = [-104, -70, -20, 30, 70, 88], [6.0, 11.0, 18.0, 20.0, 15.0, 5.0]
    n = 29
    for i in range(n):
        a = -104.0 + 192.0 * (i + 0.5) / n
        r = float(np.interp(a, A, H))
        m = max(7, int(round(r * 0.86)))
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            if math.hypot(a - 66.0, r * math.cos(b) - 3.0) < 6.4 and abs(math.sin(b)) > 0.4:
                continue                                         # a big eye
            f.plate(at(a, r * math.cos(b), r * 0.80 * math.sin(b)), W.unit(o * math.cos(b) * 0.8 + w * math.sin(b)), d, (math.tau * r * 0.9 / m * 0.92, 3.0, 192.0 / n * 0.92), "fish")
    for g in (-1.0, 1.0):
        for root, span, m, first, step, fin in ((38.0, 112.0, 9, 0.30, 0.135, "wing"), (-46.0, 52.0, 6, 0.55, 0.17, "wing")):
            for k in range(m):                                   # rays, with skin between them drawn as short tiles
                a = first + step * k
                v = W.unit(w * g * math.cos(a) - d * math.sin(a) + o * (0.34 - 0.03 * k))
                L = span * (1.0 - 0.055 * k)
                r0 = at(root - 3.4 * k, 4.0, 13.0 * g if span > 60 else 9.0 * g)
                j = max(3, int(L / 11.0))
                for i in range(j):
                    q = (i + 0.5) / j
                    f.plate(r0 + v * L * q, W.unit(o + v * -0.2), v, (3.4 + (span * step * 0.80) * q, 3.0, L / j * 0.90), fin)
    for g, L, b in ((1.0, 34.0, 0.75), (-1.0, 66.0, 0.62)):      # tail: the lower half is the long one
        v = W.unit(-d + o * g * b)
        for i in range(6):
            q = (i + 0.5) / 6
            f.plate(at(-102.0, 0.0) + v * L * q, w, v, (11.0 - 6.0 * q, 3.4, L / 6 * 0.92), "tail")
    for i in range(4):
        f.plate(at(-48.0 - 7.0 * i, 16.0 + 3.0 * i), w, W.unit(o - d * 0.8), (6.0, 3.0, 17.0 - 3.0 * i), "tail")
    for j in range(9):                                           # waves: long crests, each a row of tiles that lean
        z = -96.0 + 24.0 * j
        half = math.sqrt(max(0.0, 150.0 ** 2 - z * z))
        m = int(2 * half / 15.0)
        for i in range(m):
            x = -half + 2 * half * (i + 0.5) / m
            y = 9.0 * math.sin(x * 0.055 + 0.9 * j)
            f.plate(P(x, sea + y, z), W.unit(UP - RIGHT * 0.5 * math.cos(x * 0.055 + 0.9 * j)), RIGHT, (8.0, 4.0, 13.0), "sea")
    for k in range(5):                                           # the zigzag its tail has drawn
        p = P(-142.0 + 25.0 * k, sea + 10.0, 12.0 * (1 if k % 2 else -1))
        for e in range(4):
            a = math.radians(50.0 + 27.0 * e)
            string(f, [p, p + P(math.cos(a), math.sin(a)) * (24.0 - 3.0 * k)], [5.0, 3.0], 0.9, "spray", step=7.0)
    lit(f, clear=24.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


P0 = P


def gharial_young():
    """A gharial with its young about it, seen from above: a long low crocodile afloat, its jaws a thin straight pair of tongs full of teeth with a knob at the end, and a school of tiny ones, each with the same thin nose, on both sides of it and one on its head."""
    f = Figure()
    u0, n0 = P0(0.0, 1.0), P0(0.0, 0.0, 1.0)
    UP, NEAR = W.unit(u0 * 0.45 + n0 * 0.89), W.unit(n0 * 0.45 - u0 * 0.89)      # tipped toward the eye: its back is the picture
    P = lambda x, y, z=0.0: RIGHT * x + UP * y + NEAR * z
    foot = -52.0
    A = [-150, -120, -80, -40, 0, 34, 56]
    R = [3.4, 8.0, 15.0, 27.0, 29.0, 21.0, 17.0]
    turn = lambda x: 26.0 * math.sin((x + 150.0) * 0.016) if x < -20 else 26.0 * math.sin(130.0 * 0.016) + 0.0 * x
    n = 31
    for i in range(n):
        x = -150.0 + 206.0 * (i + 0.5) / n
        r = float(np.interp(x, A, R))
        m = max(6, int(round(r * 0.72)))
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            if math.cos(b) < -0.75:
                continue
            f.plate(P(x, foot + 4.0 + r * 0.42 + r * 0.62 * math.cos(b)) + NEAR * (turn(x) - 20.0 + r * math.sin(b)), W.unit(UP * math.cos(b) + NEAR * math.sin(b) * 0.62), RIGHT, (math.tau * r * 0.82 / m * 0.92, 3.4, 6.2), "gharial")
        if i % 2 == 0 and x < 30:                                # crest of scutes
            f.plate(P(x, foot + 9.0 + r * 1.06) + NEAR * (turn(x) - 20.0), NEAR, UP, (6.0, 4.0, 9.0 if x > -90 else 13.0), "scute")
    z0 = turn(0) - 20.0
    hx = P(68.0, foot + 19.0) + NEAR * z0
    d = W.unit(P(0.99, 0.10))
    o = W.unit(P(-0.10, 0.99))
    shell(f, hx, d, o, NEAR, 22.0, 12.0, 17.0, 9, 17, "head", thick=3.0)
    for g in (-1.0, 1.0):
        shell(f, hx + o * 13.0 + NEAR * 9.0 * g + d * 2.0, UP, d, NEAR, 6.0, 6.0, 5.0, 4, 8, "eye", thick=2.8)
    for g, open_ in ((1.0, 0.10), (-1.0, -0.07)):                # the tongs
        v = W.unit(d + o * open_)
        L = 88.0
        for i in range(13):
            q = (i + 0.5) / 13
            wide = 13.0 - 6.0 * min(1.0, q * 2.2)
            for z in (-0.5, 0.5):
                f.plate(hx + d * 16.0 + o * 3.4 * g + v * L * q + NEAR * wide * z * 0.6, W.unit(o * g + NEAR * z * 0.9), v, (wide * 0.62, 4.0, L / 13 * 0.92), "jaw")
            if i > 0:
                for z in (-1.0, 1.0):
                    f.plate(hx + d * 16.0 + o * (3.4 * g - 4.6 * g) + v * L * q + NEAR * (wide * 0.55 + 1.6) * z, NEAR * z, o, (2.8, 2.8, 5.4), "tooth")
        if g > 0:
            shell(f, hx + d * 16.0 + o * 9.0 + v * (L - 2.0), d, o, NEAR, 8.0, 7.4, 8.0, 5, 10, "jaw", thick=3.0)
    for x, s in ((26.0, 1.0), (26.0, -1.0), (-52.0, 1.0), (-52.0, -1.0)):
        zc = turn(x) - 20.0
        r0, el, ft = P(x, foot + 12.0) + NEAR * (zc + 23.0 * s), P(x - 9.0, foot + 13.0) + NEAR * (zc + 43.0 * s), P(x + 6.0, foot + 3.0) + NEAR * (zc + 53.0 * s)
        string(f, [r0, el, ft], [11.0, 9.0, 7.4], 0.8, "leg", step=7.0)
        for a in (-0.6, 0.0, 0.6):
            string(f, [ft, ft + RIGHT * 14.0 * math.cos(a) + NEAR * 14.0 * math.sin(a) * s], [5.0, 3.0], 0.8, "leg", step=6.0)

    def young(p, ang, lift):
        v = W.unit(RIGHT * math.cos(ang) + NEAR * math.sin(ang) + UP * lift)
        w = W.unit(np.cross(UP, v))
        for i in range(7):
            wd = [3.4, 5.4, 8.4, 10.4, 10.0, 7.0, 8.4][i]
            f.plate(p + v * (-21.0 + 6.0 * i) + UP * 2.0, UP, v, (wd, 4.6, 5.6), "young")
        for i in range(3):
            f.plate(p + v * (21.0 + 6.0 * i) + UP * 2.4, UP, v, (2.8, 3.0, 5.6), "young")
        for a in (-7.0, 6.0):
            for g in (-1.0, 1.0):
                f.plate(p + v * a + w * 9.4 * g, UP, W.unit(w * g + v * 0.5), (3.4, 2.6, 7.0), "young")
    for x, z, a in ((-84.0, 46.0, 0.35), (-28.0, 74.0, -0.15), (34.0, 78.0, 0.25), (88.0, 46.0, -0.35), (-88.0, -46.0, -0.25), (-26.0, -76.0, 0.25), (36.0, -80.0, -0.20), (92.0, -44.0, 0.40)):
        young(P(x, foot + 3.0) + NEAR * z, a, 0.0)               # a school about her, all going her way
    young(hx + UP * 21.0 - RIGHT * 6.0, 0.15, 0.35)
    lit(f, clear=14.0, far=140.0)
    return f.finish(38.0, heart=12.0)


SPECIES = {
    "WarthogKneel": (warthog_kneel, "short grass, and something with its rump in the air, down on its knees, with tusks curled over its long flat face",
        "Knees were a good idea. Each element is its own plant."),
    "FlyingFishWaves": (flyingfish_waves, "rows of waves with a zigzag of splashes on them, and over them a slim fish on four ribbed wings",
        "Forty seconds, if it is careful with its tail. Each element is its own plant."),
    "GharialYoung": (gharial_young, "a long low back with a crest, seen from above, jaws like tongs, and a school of small ones going its way",
        "A hundred children, and that nose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
