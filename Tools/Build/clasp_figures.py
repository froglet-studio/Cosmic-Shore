#!/usr/bin/env python3
"""Coil, leap and bask: a python round its eggs, a marlin clear of the water, and a marine iguana on a sea rock."""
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


P0 = P


def python_eggs():
    """A python coiled about her eggs: three thick turns of a patterned body, one on another and each smaller, a clutch of pale eggs in the middle, and the flat broad head laid across the top coil."""
    f = Figure()
    ca, sa = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
    UP = P0(0.0, ca) + P0(0.0, 0.0, sa)                          # tipped to the eye, so the coils are seen from above
    NEAR = P0(0.0, -sa) + P0(0.0, 0.0, ca)
    P = lambda x, y=0.0, z=0.0: RIGHT * x + UP * y + NEAR * z
    foot = -44.0
    pts, n = [], 140
    for i in range(n):
        q = i / (n - 1)
        a = 0.15 + math.tau * 2.15 * q
        R = 126.0 - 56.0 * q
        y = foot + 21.0 + 46.0 * q
        pts.append(P(R * math.cos(a), y, R * 0.88 * math.sin(a)))
    pts = np.array(pts)
    for i in range(0, n, 1):
        q = i / (n - 1)
        v = W.unit(pts[min(n - 1, i + 1)] - pts[max(0, i - 1)])
        side = W.unit(np.cross(UP, v))
        up = W.unit(np.cross(v, side))
        r = float(np.interp(q, [0, 0.10, 0.45, 0.88, 1.0], [4.0, 9.0, 14.0, 13.0, 10.0]))
        m = 10
        s = i * 9.6
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            u = side * math.cos(b) + up * math.sin(b)
            if math.sin(b) < -0.55:
                continue                                         # what lies on the coil below is never seen
            out = abs(math.sin(b))
            if 0.15 < math.sin(b) < 0.97 and (s / 53.0 + (0.5 if math.cos(b) > 0 else 0.0)) % 1.0 < 0.33:
                continue                                         # the pattern: a row of dark blotches along each flank
            f.plate(pts[i] + u * r, u, v, (math.tau * r / m * 0.93, 3.6, 10.6), "coil")
    e = pts[-1]                                                  # the head, off the top coil and resting outward to the eye
    v = W.unit(pts[-1] - pts[-4])
    d = W.unit(NEAR * 0.52 - RIGHT * 0.85 + UP * 0.06)
    hose(f, [e, e + v * 20.0 + UP * 14.0, e + v * 34.0 + d * 18.0 + UP * 24.0], 11.0, 9.4, 6, "coil", around=11)
    h = e + v * 34.0 + d * 40.0 + UP * 25.0
    w = W.unit(np.cross(UP, d))
    o = W.unit(np.cross(d, w))
    for i in range(9):                                           # a flat wedge, broad at the jaw
        q = (i + 0.5) / 9
        ww = float(np.interp(q, [0, 0.28, 0.7, 1.0], [12.0, 19.0, 13.0, 8.0]))
        for k in range(13):
            b = math.tau * k / 13
            u = w * math.cos(b) * ww + o * math.sin(b) * ww * 0.55
            if 0.40 < q < 0.64 and 0.28 < math.sin(b) < 0.90:
                continue                                         # the eyes
            f.plate(h + d * (-20.0 + 44.0 * q) + u, W.unit(w * math.cos(b) * 0.55 + o * math.sin(b)), d, (math.tau * ww * 0.8 / 13 * 0.95, 3.2, 4.7), "head")
    for g in (-1.0, 1.0):
        t0 = h + d * 26.0 - o * 2.0
        string(f, [t0, t0 + d * 12.0, t0 + d * 24.0 + w * 8.0 * g - UP * 4.0], [3.0, 2.8, 2.0], 0.7, "tongue", step=6.0)
    for k, (x, y, z) in enumerate(((-24.0, 0.0, 16.0), (20.0, 0.0, 22.0), (26.0, 0.0, -20.0), (-20.0, 0.0, -24.0), (0.0, 22.0, 0.0))):
        ax = W.unit(P(0.25 * math.sin(k * 2.0), 1.0, 0.25 * math.cos(k * 2.0)))
        x1 = W.unit(np.cross(ax, NEAR))
        shell(f, P(x, y + 14.0, z), ax, x1, W.unit(np.cross(ax, x1)), 22.0, 16.5, 16.5, 8, 12, "egg", thick=2.8)
    lit(f, clear=24.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


def marlin_leap():
    """A marlin clear of the water: a long spear of a bill, a deep-shouldered body barred down its flank, a tall fin that falls away along the back, a great thin sickle of a tail, and spray under it."""
    f = Figure()
    a0 = math.radians(33.0)
    d = P(math.cos(a0), math.sin(a0))
    o = P(-math.sin(a0), math.cos(a0))
    c = P(4.0, 26.0)
    at = lambda x, y=0.0, z=0.0: c + d * x + o * (y - 0.0011 * x * x) + NEAR * z
    n = 40
    for i in range(n):
        q = (i + 0.5) / n
        x = 84.0 - 190.0 * q
        hh = float(np.interp(q, [0, 0.10, 0.28, 0.6, 0.88, 1.0], [7.0, 18.0, 29.0, 22.0, 9.0, 5.0]))
        zz = hh * 0.52
        m = max(9, int(round((hh + zz) * 0.46)))
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            y, z = math.sin(b), math.cos(b)
            if math.hypot(x - 64.0, hh * y - 4.0) < 5.0:
                continue                                         # the eye, right through
            if q > 0.24 and q < 0.86 and -0.25 < y < 0.75 and (x + 200.0) % 19.0 < 5.4:
                continue                                         # bars down the flank
            f.plate(at(x, hh * y, zz * z), W.unit(o * y / hh + NEAR * z / zz), d, (math.pi * (hh + zz) / m * 0.92, 3.0, 4.5), "marlin")
    hose(f, [at(82.0, 3.0), at(112.0, 6.0), at(158.0, 14.0)], 6.4, 1.8, 14, "bill", around=6)
    hose(f, [at(82.0, -5.0), at(102.0, -5.0)], 4.4, 2.4, 4, "bill", around=6)
    for k in range(23):                                          # the fin: tall in front, then low along the back
        q = k / 22
        x = 48.0 - 112.0 * q
        H = float(np.interp(q, [0, 0.08, 0.22, 0.5, 1.0], [26.0, 46.0, 25.0, 12.0, 7.0]))
        hh = float(np.interp((84.0 - x) / 190.0, [0, 0.10, 0.28, 0.6, 0.88, 1.0], [7.0, 18.0, 29.0, 22.0, 9.0, 5.0]))
        m = max(1, int(round(H / 9.0)))
        for i in range(m):
            f.plate(at(x - 9.0 * (i / max(1, m)), hh + 4.0 + H * (i + 0.5) / m), NEAR, W.unit(o - d * 0.35), (4.6, 1.8, H / m * 0.93), "fin")
    for g, L in ((1.0, 66.0), (-1.0, 64.0)):                     # the tail
        b0 = at(-106.0, 0.0)
        for k in range(4):
            q0 = k * 5.0
            string(f, [b0 + o * g * 3.0 - d * q0 * 0.3, b0 - d * (12.0 + q0) + o * g * L * 0.5, b0 - d * (40.0 + q0 * 0.3) + o * g * L * (1.0 - 0.05 * k)], [6.0, 6.0, 3.0], 0.3, "tail", step=8.0)
    for g in (-1.0, 1.0):                                        # side fins, thin and long, and the low pair
        r = at(42.0, -14.0, 13.0 * g)
        for k in range(3):
            string(f, [r - d * 5.0 * k, r - d * (22.0 + 4.0 * k) - o * 16.0 + NEAR * 12.0 * g, r - d * (50.0 - 4.0 * k) - o * 34.0 + NEAR * 18.0 * g], [5.4, 5.0, 2.6], 0.4, "fin", step=8.0)
    r = at(-44.0, -20.0)
    for k in range(4):
        string(f, [r - d * 5.0 * k, r - d * (12.0 + 5.0 * k) - o * (22.0 - 5.0 * k)], [5.4, 3.0], 0.3, "fin", step=7.0)
    sea = -112.0
    for ring in range(6):                                        # the sea, ringed where it broke
        R = 26.0 + 19.0 * ring
        m = max(8, int(math.tau * R / 17.0))
        for k in range(m):
            a = math.tau * (k + 0.5 * (ring % 2)) / m
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            y = 7.0 * math.cos(ring * 1.7)
            f.plate(P(-98.0, sea + y) + u * R * 1.0, W.unit(UP + u * 0.35 * math.sin(ring * 1.7)), W.unit(np.cross(UP, u)), (11.4, 4.0, 14.4), "sea")
    for k in range(22):                                          # spray
        a = k * 2.39996
        L = 16.0 + 18.0 * abs(math.sin(k * 1.9))
        u = W.unit(RIGHT * math.cos(a) * 0.62 + NEAR * math.sin(a) * 0.62 + UP)
        s0 = P(-98.0, sea + 5.0) + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 25.0
        string(f, [s0, s0 + u * L * 0.55, s0 + u * L + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 9.0 - UP * 4.0], [6.4, 5.4, 3.0], 0.9, "spray", step=12.0)
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def iguana_rock():
    """A marine iguana basking on a sea rock: a blunt square face held up, a crest of long spines from the head down the whole back, a heavy body on bent splayed legs with long claws, and a flat tail hanging down the rock into the surf."""
    f = Figure()
    way = [P(-150.0, -86.0, -8.0), P(-122.0, -46.0, -4.0), P(-88.0, -18.0), P(-50.0, -6.0), P(-6.0, 6.0), P(34.0, 24.0), P(56.0, 48.0)]
    body(f, way, [4.0, 8.0, 13.0, 23.0, 28.0, 21.0, 15.0], [2.6, 4.0, 9.0, 24.0, 29.0, 20.0, 14.0], 41, 17, "iguana", thick=3.2)
    h = P(70.0, 62.0)
    d = W.unit(P(0.92, 0.32))
    o = W.unit(P(-0.32, 0.92))
    for i in range(9):                                           # a short blunt box of a head
        q = (i + 0.5) / 9
        a = -18.0 + 42.0 * q
        hh = float(np.interp(q, [0, 0.4, 0.85, 1.0], [15.0, 18.0, 14.0, 9.0]))
        for k in range(15):
            b = math.tau * (k + 0.5 * (i % 2)) / 15
            y, z = math.sin(b), math.cos(b)
            u = o * hh * np.sign(y) * abs(y) ** 0.75 + NEAR * hh * 0.86 * np.sign(z) * abs(z) ** 0.75
            if math.hypot(a - 4.0, float(u @ o) - 6.0) < 5.6:
                continue
            if q > 0.30 and -0.62 < float(u @ o) / hh < -0.12:
                continue                                         # the mouth, a long shut line
            f.plate(h + d * a + u, W.unit(o * y + NEAR * z), d, (math.tau * hh / 15 * 0.95, 3.2, 4.5), "head")
    for k in range(6):
        b = math.tau * k / 6
        f.plate(h + d * 25.0 + o * 5.0 * math.sin(b) + NEAR * 5.0 * math.cos(b), d, o, (5.4, 3.4, 5.4), "head")
    way2 = way + [h + o * 0.0]
    tops = [5.0, 9.0, 14.0, 24.0, 29.0, 22.0, 17.0, 18.0]
    N = 31
    for k in range(N):                                           # the crest
        q = k / (N - 1) * 7
        i = min(int(q), 6)
        p = way2[i] * (1 - q + i) + way2[i + 1] * (q - i)
        v = W.unit(way2[min(i + 1, 7)] - way2[i])
        u = W.unit(np.cross(v, NEAR))
        u = u if float(u @ UP) > 0 else -u
        L = 11.0 + 15.0 * math.sin(math.pi * min(1.0, k / N * 1.05)) + 5.0 * (k > 22)
        top = tops[i] * (1 - q + i) + tops[i + 1] * (q - i)
        s0 = p + u * (top + 1.0)
        string(f, [s0, s0 + u * L * 0.55 - v * L * 0.2, s0 + u * L - v * L * 0.55], [5.4, 4.6, 2.2], 0.35, "crest", step=7.0)
    for g in (-1.0, 1.0):
        for x, y, fx in ((32.0, 14.0, 26.0), (-58.0, -14.0, -20.0)):
            sh = P(x, y, 16.0 * g)
            el = P(x + fx * 0.1 - (0 if fx > 0 else -14.0), y - 10.0, 46.0 * g)
            ft = P(x + fx, -42.0 if fx > 0 else -48.0, 52.0 * g)
            hose(f, [sh, el, ft], 11.0, 6.4, 9, "leg", around=9)
            for k in range(5):
                a = math.radians(-50.0 + 25.0 * k)
                v = W.unit(RIGHT * math.cos(a) + NEAR * g * (0.35 + math.sin(a)))
                string(f, [ft, ft + v * 13.0 + UP * 3.0, ft + v * 25.0 - UP * 3.0], [4.6, 4.0, 2.2], 0.95, "claw", step=6.0)
    for i in range(7):                                           # the rock: broken lava, its top flat, its sides falling to the sea
        q = i / 6
        y = -50.0 - 66.0 * q
        R = 70.0 + 34.0 * q
        m = int(math.tau * R / 21.0)
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            rr = R * (1.0 + 0.09 * math.sin(3 * a + i) + 0.05 * math.sin(7 * a + 2 * i))
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(P(-10.0, y) + RIGHT * rr * 1.18 * math.cos(a) + NEAR * rr * 0.80 * math.sin(a), W.unit(u + UP * 0.45), W.unit(np.cross(UP, u)), (13.6, 6.0, 18.4), "rock")
    for k in range(26):
        a = k * 2.39996
        r = 12.6 * math.sqrt(k + 0.5)
        f.plate(P(-10.0, -52.0) + RIGHT * r * 1.18 * math.cos(a) + NEAR * r * 0.80 * math.sin(a), W.unit(UP + RIGHT * 0.1 * math.sin(k * 1.9)), RIGHT, (14.0, 5.0, 16.0), "rock")
    for k in range(40):                                          # surf
        a = math.tau * k / 40
        r = 122.0 + 7.0 * math.sin(k * 2.6)
        u = RIGHT * math.cos(a) + NEAR * math.sin(a)
        f.plate(P(-10.0, -116.0 + 4.0 * math.sin(k * 1.9)) + RIGHT * r * 1.16 * math.cos(a) + NEAR * r * 0.80 * math.sin(a), W.unit(UP + u * 0.3), W.unit(np.cross(UP, u)), (9.0, 4.0, 15.0), "surf")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "PythonEggs": (python_eggs, "three thick turns of a blotched body, stacked and closing, a clutch of pale eggs in the middle, and a flat head laid over the top",
        "She shivers to keep them warm. Each element is its own plant."),
    "MarlinLeap": (marlin_leap, "a broken ring of sea, spray, and over it a barred body behind a long spear, with a thin sickle of a tail",
        "Only the sky slows it down. Each element is its own plant."),
    "IguanaRock": (iguana_rock, "a rock in the surf, and on it a heavy thing with a blunt face and a comb of spines down to the end of its tail",
        "It dives for its dinner and sneezes out the salt. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
