#!/usr/bin/env python3
"""Round things: a planet cut open, the moon's month in one arch, and a sun in a temper (FigureFlora).

    python3 Tools/Build/sphere_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from orbit_figures import globe
from small_figures import cord
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def cut_planet():
    """A planet cut open: a great ball of crust with one quarter of it taken away, and in the opening the layers standing one inside another, each a thinner ball than the last, down to a small bright core with the crystal in it."""
    f = Figure()
    up = W.unit(UP * 0.95 + A * 0.24)
    e1 = W.unit(B - up * float(B @ up))
    e2 = np.cross(up, e1)
    mid = W.unit(e1 * 0.92 + e2 * 0.10 + up * 0.46)          # the quarter that is gone faces the viewer, from above the waist

    def gone(d):
        x, y = float(d @ e1), float(d @ e2)
        a = math.atan2(y, x)
        return -0.62 < a < 0.92 and float(d @ up) > -0.10
    globe(f, mid * 0.0, 23.0, "core", up=up, root=True)
    globe(f, mid * 0.0, 71.0, "crust", up=up, skip=gone, thick=5.4)
    # the cut faces: every layer an arc of its own, on the two upright walls and on the floor
    rings = ((34.2, 9.8, 0.0), (46.6, 10.4, 2.2), (59.0, 12.0, 0.6))          # how far out, how broad, and how far it stands proud
    for a in (-0.62, 0.92):
        o = e1 * math.cos(a) + e2 * math.sin(a)
        n = np.cross(o, up)
        for r, wide, proud in rings:
            m = max(3, round(r * 1.62 / 9.4))
            for i in range(m):
                t = (i + 0.5) / m * 1.62 - 0.06
                d = o * math.cos(t) + up * math.sin(t)
                f.plate(d * r + n * proud * (1.0 if a < 0 else -1.0), n, W.unit(up * math.cos(t) - o * math.sin(t)), (wide, 3.4, r * 1.62 / m * 0.93), "layer")
    for r, wide, proud in rings:
        m = max(3, round(r * 1.44 / 9.4))
        for i in range(m):
            a = -0.57 + (i + 0.5) / m * 1.44
            d = e1 * math.cos(a) + e2 * math.sin(a)
            f.plate(d * r + up * (proud - 6.0), up, W.unit(np.cross(up, d)), (wide, 3.4, r * 1.44 / m * 0.93), "layer")
    return f.finish(13.0, heart=ROOM)


def month_of_moons():
    """The moon's month: seven moons in an arch, a thin sliver at one foot, filling to a full round moon at the top and thinning to a sliver again at the other, with the crystal below the full one."""
    f = Figure()
    F = W.unit(NEAR * 0.98 + UP * 0.10)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(F, X)
    if float(Y @ UP) < 0:
        Y = -Y
    n = 7
    for i in range(n):
        th = math.pi * (1.0 - (i + 0.35) / (n - 0.3))
        c = X * 96.0 * math.cos(th) + Y * (96.0 * math.sin(th) - 42.0)
        r = 20.0 + (4.5 if i == n // 2 else 0.0)
        lit = 1.0 - abs(i - n // 2) / (n // 2 + 0.55)          # how much of the face is lit
        side = 1 if i <= n // 2 else -1
        m = 24          # the round of it, all the way for the full moon and thin where it is dark
        for k in range(m):
            a = k * TAU / m
            s = X * math.cos(a) + Y * math.sin(a)
            bright = i == n // 2 or math.cos(a) * side > -0.05
            f.plate(c + s * r, s, np.cross(F, s), ((8.0 if bright else 2.2), (3.4 if bright else 2.0), TAU * r / m * 0.94), "limb" if bright else "dark", root=(i == n // 2 and k == 18))
        g = 7.2
        for iy in range(-3, 4):          # the lit part of the face
            y = iy * g
            if abs(y) > r - 4.0:
                continue
            half = math.sqrt(r * r - y * y) - 3.0
            inner = half * (1.0 - 2.0 * lit)          # where the shadow's edge crosses this row
            w = half - inner
            if w < 3.0:
                continue
            q = max(1, round(w / 8.4))
            for k in range(q):
                x = (inner + w * (k + 0.5) / q) * side
                f.plate(c + X * x + Y * y + F * 2.0, F, X, (g * 0.92, 3.0, w / q * 0.92), "face")
    for i in range(n - 1):          # a fine thread strings them together
        ths = [math.pi * (1.0 - (j + 0.35) / (n - 0.3)) for j in (i, i + 1)]
        ps = [X * 96.0 * math.cos(t) + Y * (96.0 * math.sin(t) - 42.0) for t in ths]
        d = W.unit(ps[1] - ps[0])
        cord(f, [ps[0] + (ps[1] - ps[0]) * v for v in np.linspace(0.40, 0.60, 60)], 2.4, 2.2, "thread", step=4.5, toward=lambda p: F)
    return f.finish(13.0, heart=ROOM)


def angry_sun():
    """A sun in a temper: a round tiled ball with tall loops of fire standing on its rim, one great one arching right over a gap, and a torn tongue flung off to one side."""
    f = Figure()
    globe(f, UP * 0.0, 46.0, "sun", up=W.unit(UP + A * 0.2), root=True, skip=lambda d: float(d @ B) > 0.90)
    F = B
    for k, (a, span, high) in enumerate(((0.55, 0.62, 52.0), (1.75, 0.34, 26.0), (2.75, 0.46, 38.0), (3.95, 0.30, 22.0), (4.85, 0.52, 44.0), (5.75, 0.26, 20.0))):
        for ply, (sw, sh) in enumerate(((1.0, 1.0), (0.66, 0.70))):
            fine = []
            for v in np.linspace(0, 1, 300):
                t = a + (v - 0.5) * span * 2 * sw
                r = 46.0 + high * sh * math.sin(math.pi * v) ** 0.75
                s = A * math.cos(t) + UP * math.sin(t)
                fine.append(s * r + F * (6.0 * math.sin(k * 2.1) + 7.0 * ply))
            cord(f, fine, 5.6 - 1.2 * ply, 3.4, "loop", toward=lambda p: F)
    n = 40          # short flames all round the rim between the loops
    for i in range(n):
        t = i * TAU / n
        s = A * math.cos(t) + UP * math.sin(t)
        lean = W.unit(s + np.cross(F, s) * 0.5 * math.sin(i * 1.7))
        long = 7.0 + 5.0 * abs(math.sin(i * 2.3))
        f.plate(s * (49.0 + long / 2) + F * 3.0 * math.sin(i * 1.3), F, lean, (4.4, 3.0, long), "flame")
    fine = []          # the tongue
    for v in np.linspace(0, 1, 300):
        t = 2.25 + 0.55 * v + 0.10 * math.sin(v * 7)
        s = A * math.cos(t) + UP * math.sin(t)
        fine.append(s * (50.0 + 72.0 * v) - F * 8.0)
    cord(f, fine, 7.6, 3.6, "tongue", toward=lambda p: F)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "CutPlanet": (cut_planet, "a great ball of crust with a quarter of it taken away, and the layers standing one inside another down to a small bright core",
        "Now you know what was holding it up. Each element is its own plant."),
    "MonthOfMoons": (month_of_moons, "seven moons in an arch, a sliver at one foot, filling to a full round one at the top and thinning to a sliver again",
        "It does this whether or not anybody is looking. Each element is its own plant."),
    "AngrySun": (angry_sun, "a round tiled sun with tall loops of fire standing on its rim, short flames between them and one torn tongue flung off",
        "It will calm down in eleven years or so. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
