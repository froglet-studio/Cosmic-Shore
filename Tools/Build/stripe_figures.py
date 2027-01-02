#!/usr/bin/env python3
"""Stripes, legs and a fan: a zebra in the open, a centipede curled about its eggs, and a turkey showing off."""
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


def zebra_stand():
    """A zebra standing in the open: a barrel body cut into upright stripes that slant over the rump, a stiff brush of a mane, round ears, dark muzzles."""
    f = Figure()
    foot = -132.0

    def zebra(g, cx, z, name):
        q0 = lambda x, y, w=0.0: P(cx + g * x, y, z + w)

        def gap(p):                                              # stripes are strips left out, both sides at once
            x = (float(p @ RIGHT) - cx) * g
            y = float(p @ UP)
            s = x + (0.75 * (y - 10.0) if x < -34.0 else 0.0) - (0.10 * y if x > 20.0 else 0.0)
            if float(p @ NEAR) - z < -9.0 and -30.0 < y < 34.0:
                return True                                      # one striped wall, seen from both sides: a second one fills the stripes
            return (s + 400.0) % 19.0 < 7.0 and y > -31.0
        body(f, [q0(-88, 4), q0(-76, 8), q0(-44, 4), q0(-4, -2), q0(34, 4), q0(56, 14)], [15.0, 31.0, 36.0, 36.0, 34.0, 23.0], [12.0, 24.0, 30.0, 30.0, 25.0, 16.0], 33, 25, name, skip=gap, thick=3.2)
        a, b = q0(46, 20), q0(86, 78)
        v = W.unit(b - a)
        w = W.unit(np.cross(NEAR, v))
        L = float(np.linalg.norm(b - a))
        for i in range(12):                                      # neck, banded
            q = (i + 0.5) / 12
            if i % 3 == 1:
                continue
            r = 25.0 - 12.0 * q
            for k in range(13):
                t_ = math.tau * (k + 0.5 * (i % 2)) / 13
                f.plate(a + v * L * q + w * r * math.cos(t_) + NEAR * r * 0.68 * math.sin(t_), W.unit(w * math.cos(t_) * 0.68 + NEAR * math.sin(t_)), v, (math.tau * r * 0.84 / 13 * 0.94, 3.0, L / 12 * 0.94), name)
        back = -w if (w @ RIGHT) * g > 0 else w
        for i in range(13):                                      # the brush
            if i % 3 == 2:
                continue
            q = i / 12
            p = a + v * (L * 1.05 * q + 6.0) + back * (24.0 - 11.0 * q)
            f.plate(p + back * 8.0, NEAR, back, (6.0, 5.0, 15.0), "mane")
        h = b + P(g * 16.0, -6.0)
        d = W.unit(P(g * 0.74, -0.67))
        o = W.unit(P(g * 0.67, 0.74))
        shell(f, h, d, o, NEAR, 34.0, 14.4, 12.0, 17, 16, name, thick=2.9, skip=lambda p: math.hypot(float((p - h) @ d) + 9.0, float((p - h) @ o) - 4.0) < 3.6 or (-2.0 < float((p - h) @ d) < 16.0 and (float((p - h) @ d) + 20.0) % 9.0 < 3.6))
        shell(f, h + d * 31.0, d, o, NEAR, 11.0, 10.4, 10.0, 5, 13, "muzzle", thick=3.2)
        for s in (-1.0, 1.0):
            e = h - d * 23.0 + o * 9.0 + NEAR * 8.0 * s
            u = W.unit(UP + NEAR * 0.4 * s - RIGHT * 0.2 * g)
            string(f, [e, e + u * 10.0, e + u * 21.0], [7.0, 9.4, 4.0], 0.5, "ear", step=6.0)
        for s, x, fx, hind in ((1.0, 40.0, 6.0, 0), (-1.0, 30.0, -6.0, 0), (1.0, -72.0, -12.0, 1), (-1.0, -60.0, 8.0, 1)):
            pts = [q0(x, -10.0, 15.0 * s), q0(x + fx * 0.2, -44.0, 15.0 * s), q0(x + (-8.0 if hind else 2.0) + fx * 0.5, -78.0, 14.0 * s), q0(x + fx, foot + 8.0, 14.0 * s)]
            rs = [17.0 if hind else 13.0, 10.4, 7.0, 5.4]
            m = 21
            for i in range(m):
                q = (i + 0.5) / m * 3
                k0 = min(int(q), 2)
                if i % 3 == 1 and i < 18:
                    continue
                p = pts[k0] * (1 - q + k0) + pts[k0 + 1] * (q - k0)
                r = rs[k0] * (1 - q + k0) + rs[k0 + 1] * (q - k0)
                vv = W.unit(pts[k0 + 1] - pts[k0])
                ww = W.unit(np.cross(NEAR, vv))
                n = 8
                for k in range(n):
                    t_ = math.tau * (k + 0.5 * (i % 2)) / n
                    f.plate(p + ww * r * math.cos(t_) + NEAR * r * math.sin(t_), W.unit(ww * math.cos(t_) + NEAR * math.sin(t_)), vv, (math.tau * r / n * 0.92, 3.0, 5.6), "leg")
            shell(f, q0(x + fx + 1.0, foot + 4.0, 14.0 * s), UP, RIGHT, NEAR, 5.0, 8.0, 7.4, 3, 9, "hoof", thick=3.2)
        string(f, [q0(-90, 12), q0(-104, -4), q0(-106, -34)], [5.4, 5.0, 5.0], 0.95, "tail", step=7.0)
        string(f, [q0(-106, -34), q0(-105, -62)], [7.4, 4.0], 0.9, "tail", step=7.0)
    zebra(1.0, 8.0, 0.0, "zebra")
    for k in range(88):
        a = k * 2.39996
        r = 15.6 * math.sqrt(k + 0.5)
        p = P(0.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.02 + NEAR * math.sin(a) * r * 0.72
        f.plate(p, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 16.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def centipede_clutch():
    """A centipede guarding her eggs: seen from above, a long flat body of broad plates curled one and a half times about a heap of round eggs, a pair of legs to every plate, two long feelers, a red-hot pair of fangs under a round head."""
    f = Figure()
    n = 27
    pts = []
    for i in range(n * 4):                                       # an open coil, evenly stepped along its length
        a = math.radians(205.0) - 1.52 * math.tau * i / (n * 4 - 1)
        r = 62.0 + 74.0 * (i / (n * 4 - 1)) ** 1.0
        pts.append(P(r * math.cos(a), r * math.sin(a) * 0.98))
    pts = pts[::-1]                                               # tail outside first, head comes to rest inside
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + float(np.linalg.norm(b - a)))
    pos = lambda s: P(float(np.interp(s, acc, [float(p @ RIGHT) for p in pts])), float(np.interp(s, acc, [float(p @ UP) for p in pts])))
    T = acc[-1]
    for i in range(n):
        s = T * (i + 0.5) / n
        p = pos(s)
        v = W.unit(pos(min(T, s + 3.0)) - pos(max(0.0, s - 3.0)))
        w = W.unit(np.cross(NEAR, v))
        step = T / n
        wide = 24.0 * (0.74 + 0.26 * math.sin(math.pi * min(1.0, 0.15 + 0.8 * i / n)))
        for k in range(3):                                       # a plate: three tiles across, edges turned down; and a belly
            b = (k - 1) * wide / 3
            f.plate(p + w * b + NEAR * (7.0 - 2.6 * abs(k - 1)), W.unit(NEAR + w * 0.45 * (k - 1)), v, (wide / 3 * 0.94, 4.0, step * 0.84), "plate")
        f.plate(p - NEAR * 5.0, -NEAR, v, (wide * 0.7, 3.4, step * 0.80), "plate")
        for g in (-1.0, 1.0):
            L = 21.0 if i > 0 else 40.0
            back = 0.45 if i > 0 else 1.6
            u = W.unit(w * g - v * back)
            string(f, [p + w * g * wide * 0.5, p + w * g * wide * 0.5 + u * L * 0.55 + NEAR * 5.0, p + w * g * wide * 0.5 + W.unit(u - v * 0.5) * L - NEAR * 5.0], [5.4, 4.6, 2.6], 0.95, "leg", step=7.0)
    e = pos(T)
    v = W.unit(pos(T) - pos(T - 5.0))
    w = W.unit(np.cross(NEAR, v))
    h = e + v * 9.0 + NEAR * 2.0
    shell(f, h, v, w, NEAR, 13.0, 15.0, 9.0, 7, 15, "head", thick=3.0)
    for g in (-1.0, 1.0):
        string(f, [h + v * 10.0 + w * 6.0 * g, h + v * 26.0 + w * 16.0 * g, h + v * 36.0 + w * 34.0 * g + NEAR * 8.0, h + v * 34.0 + w * 54.0 * g + NEAR * 12.0], [4.6, 4.0, 3.4, 2.4], 0.95, "feeler", step=7.0)
        string(f, [h + w * 15.0 * g - v * 5.0, h + w * 19.0 * g + v * 9.0, h + w * 6.0 * g + v * 19.0], [7.0, 6.0, 3.0], 0.9, "fang", step=6.0)
    R = 11.0                                                      # the eggs, in a ring about the crystal
    eggs = [(27.0 * math.cos(math.tau * k / 7), 27.0 * math.sin(math.tau * k / 7)) for k in range(7)]
    for x, y in eggs:
        shell(f, P(x, y, -4.0), UP, RIGHT, NEAR, R, R, R, 6, 11, "egg", thick=2.6)
    lit(f, clear=8.0, far=140.0)
    return f.finish(38.0, heart=9.0)


def turkey_fan():
    """A wild turkey showing off, from in front: the tail a great half wheel of square-ended feathers with a pale band near the rim, wings let down to scrape the ground, a puffed breast of scales with a beard hanging from it, and a small bare head with a wattle over the beak."""
    f = Figure()
    c = P(0.0, -46.0)
    hub = P(0.0, -58.0, -34.0)
    for k in range(17):                                          # the wheel
        a = math.radians(6.0 + 10.5 * k)
        v = P(math.cos(a), math.sin(a))
        for i in range(9):
            r = 62.0 + 13.4 * i
            if i == 7 or (6 <= k <= 10 and i < 4):
                continue                                         # the band, and a dark place behind the head
            f.plate(hub + v * r - NEAR * (5.0 * (k % 2) + 0.10 * r), W.unit(NEAR + v * 0.12), v, (math.radians(10.5) * r * 0.90, 3.2, 12.2), "tail")
    for k in range(13):                                          # a ring of coverts, clear in front of it
        a = math.radians(15.0 * k)
        v = P(math.cos(a), math.sin(a))
        for i in range(2 if abs(k - 6) > 1 else 1):
            f.plate(hub + v * (48.0 + 13.0 * i) + NEAR * (22.0 - 8.0 * i), W.unit(NEAR + v * 0.5), v, (13.0, 3.4, 12.0), "covert")
    rows = 13                                                    # breast: a puffed ball of scales
    for i in range(rows):
        th = math.pi * (i + 0.6) / (rows + 0.2)
        n = max(5, int(round(24 * math.sin(th))))
        for k in range(n):
            b = math.tau * (k + 0.5 * (i % 2)) / n
            u = UP * math.cos(th) + (RIGHT * math.cos(b) + NEAR * math.sin(b)) * math.sin(th)
            p = c + RIGHT * 47.0 * float(u @ RIGHT) + UP * 50.0 * float(u @ UP) + NEAR * (6.0 + 46.0 * float(u @ NEAR))
            down = -UP - u * float(-UP @ u)
            f.plate(p, W.unit(u + W.unit(down + RIGHT * 1e-3) * -0.25), W.unit(down + RIGHT * 1e-3), (12.4, 3.4, 12.4), "breast")
    string(f, [P(0.0, -44.0, 55.0), P(0.0, -70.0, 60.0), P(0.0, -98.0, 58.0)], [7.0, 6.0, 4.0], 0.7, "beard", step=8.0)
    hose(f, [P(0.0, -4.0, 40.0), P(0.0, 20.0, 54.0), P(0.0, 40.0, 56.0)], 13.0, 8.4, 7, "neck", around=10)
    h = P(0.0, 50.0, 58.0)
    shell(f, h, UP, RIGHT, NEAR, 13.0, 11.4, 13.0, 9, 13, "head", thick=2.8, skip=lambda p: math.hypot(abs(float((p - h) @ RIGHT)) - 7.0, float((p - h) @ UP) - 3.0) < 3.2 and float((p - h) @ NEAR) > 0)
    string(f, [h + NEAR * 13.0 + UP * 3.0, h + NEAR * 23.0 - UP * 4.0], [8.0, 4.0], 0.8, "beak", step=6.0)
    string(f, [h + NEAR * 15.0 + UP * 7.0, h + NEAR * 21.0 + RIGHT * 6.0 + UP * 1.0, h + NEAR * 21.0 + RIGHT * 8.0 - UP * 18.0], [5.0, 5.0, 4.0], 0.8, "wattle", step=6.0)
    for g in (-1.0, 1.0):
        string(f, [h - UP * 11.0 + NEAR * 9.0 + RIGHT * 3.6 * g, h - UP * 30.0 + NEAR * 11.0 + RIGHT * 4.0 * g], [6.4, 4.4], 0.8, "wattle", step=6.0)
        for k in range(8):                                       # wings let down: long barred quills, tips on the ground
            x0, x1 = 46.0 + 2.0 * k, 62.0 + 6.4 * k
            a, b = P(x0 * g, -34.0 + 2.0 * k, 14.0 - 6.0 * k), P(x1 * g, -132.0 + 4.0 * k, 22.0 - 8.0 * k)
            v = W.unit(b - a)
            for i in range(9):
                if i % 3 == 2:
                    continue
                f.plate(a + (b - a) * (i + 0.5) / 9, W.unit(NEAR + RIGHT * 0.5 * g), v, (7.6, 3.2, 10.4), "wing")
        hose(f, [P(17.0 * g, -90.0, 8.0), P(18.0 * g, -116.0, 4.0), P(18.0 * g, -134.0, 8.0)], 9.4, 5.4, 6, "leg", around=7)
        for a in (-0.6, 0.0, 0.6):
            e = P(18.0 * g, -136.0, 8.0)
            string(f, [e, e + NEAR * 24.0 * math.cos(a) + RIGHT * 24.0 * math.sin(a)], [6.0, 4.0], 0.95, "leg", step=7.0)
    for k in range(60):
        a = k * 2.39996
        r = 14.6 * math.sqrt(k + 0.5)
        f.plate(P(0.0, -143.0) + RIGHT * math.cos(a) * r * 1.12 + NEAR * (14.0 + math.sin(a) * r * 0.66), UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 15.0), "ground")
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "ZebraStand": (zebra_stand, "bare ground, and on it a barrel body cut into stripes, with a stiff brush down its neck",
        "The flies cannot make it out either. Each element is its own plant."),
    "CentipedeClutch": (centipede_clutch, "a long plated thing with a pair of legs to every plate, curled about a ring of round eggs",
        "A hundred feet, and none of them leaves. Each element is its own plant."),
    "TurkeyFan": (turkey_fan, "a half wheel of square feathers with a band near the rim, and before it a puffed breast and a small bare head",
        "He has been practising. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
