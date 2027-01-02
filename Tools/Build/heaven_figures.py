#!/usr/bin/env python3
"""Things from overhead: a sunrise over the sea, a ringed planet with a door in it and a comet (FigureFlora).

    python3 Tools/Build/heaven_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, turned
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def sunrise():
    """A sunrise: half a great ribbed sun standing out of the sea, open at the back, long and short rays fanned all round it, and a road of light laid on the waves toward you."""
    f = Figure()
    sea = -44.0
    R = 64.0
    first = True
    rows = 9
    for g in range(rows):          # the half sun, a shell
        th = (g + 0.5) / rows * math.pi / 2
        r = R * math.cos(th)
        n = max(4, round(TAU * r / 11.0))
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            o = A * math.cos(a) + B * math.sin(a)
            if float(o @ B) < -0.55 and g < 6:          # the way in, from behind
                continue
            q = W.unit(o * math.cos(th) + UP * math.sin(th))
            f.plate(q * R + UP * sea, q, W.unit(UP * math.cos(th) - o * math.sin(th)), (TAU * r / n * 0.94, 4.0, 10.4), "sun", root=first)
            first = False
    for i in range(17):          # the rays
        a = math.pi * (0.035 + 0.93 * i / 16)
        o = A * math.cos(a) + UP * math.sin(a)
        t = UP * math.cos(a) - A * math.sin(a)
        long = 78.0 if i % 2 == 0 else 44.0
        wide = 11.0 if i % 2 == 0 else 7.6
        m = round(long / 9.6)
        for s in range(m):
            v = (s + 0.5) / m
            w = wide * (1.0 - 0.82 * v)
            for e in ((-1, 1) if w > 6.4 else (0,)):
                f.plate(UP * sea + o * (R + 8.0 + long * v) + t * e * w * 0.44, W.unit(B + t * e * 0.5), o, (w * 0.86 if e else w, 3.0, 9.2), "ray")
    for i in range(-15, 16):          # the sea, cut away under the sun
        for k in range(-5, 13):
            x, z = i * 10.4, k * 10.4
            if (x / 160.0) ** 2 + ((z - 34.0) / 92.0) ** 2 > 1.0 or math.hypot(x, z) < R - 4.0:
                continue
            lit = z > 0 and abs(x) < 20.0 + 0.10 * z + 9.0 * math.sin(z * 0.6)
            h = 2.6 * math.sin(z * 0.30 + 0.9 * math.sin(x * 0.03))
            f.plate(A * x + B * z + UP * (sea - 2.0 + h + (4.6 if lit else 0.0)), W.unit(UP - B * 0.5 * math.cos(z * 0.30 + 0.9 * math.sin(x * 0.03))), A, (9.8, 4.0 if lit else 1.8, 9.6), "light" if lit else "water")
    f.c = [c + UP * 18.0 for c in f.c]
    return f.finish(13.0, heart=ROOM)


def ringed_planet():
    """A ringed planet: a banded globe tipped on its side, its bands standing proud one over the next, a round storm on the near face that is a way in, and three broad flat rings with a dark gap between them, carried on fine spokes."""
    f = Figure()
    axis = W.unit(UP * 0.88 + A * 0.34 + B * 0.33)
    u = W.unit(np.cross(axis, B))
    v = np.cross(axis, u)
    R = 62.0
    door = W.unit(B * 0.90 + UP * 0.30 + A * 0.30)
    first = True
    rows = 19
    for g in range(rows):
        th = ((g + 0.5) / rows - 0.5) * math.pi
        r = R * math.cos(th)
        n = max(4, round(TAU * r / 10.6))
        band = (0.0, 3.4, 3.4, 0.0, 1.6)[g % 5]
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            o = u * math.cos(a) + v * math.sin(a)
            q = W.unit(o * math.cos(th) + axis * math.sin(th))
            d = math.acos(max(-1.0, min(1.0, float(q @ door))))
            if d < 0.36:
                continue
            f.plate(q * (R + band + (4.0 if d < 0.52 else 0.0)), q, W.unit(axis * math.cos(th) - o * math.sin(th)), (TAU * r / n * 0.94, 4.0, 9.6), "globe", root=first)
            first = False
    for q, r in enumerate((86.0, 95.5, 105.0, 122.0, 131.5, 146.0)):          # the rings
        n = round(TAU * r / 10.2)
        for i in range(n):
            a = (i + 0.5 * (q % 2)) * TAU / n
            o = u * math.cos(a) + v * math.sin(a)
            t = v * math.cos(a) - u * math.sin(a)
            f.plate(o * r + axis * (1.2 if q % 2 else -1.2), axis, t, (8.8 if q < 5 else 5.0, 2.2, 9.8), "ring")
    for i in range(12):          # what carries them
        a = i * TAU / 12
        o = u * math.cos(a) + v * math.sin(a)
        for r0, r1 in ((65.0, 74.0), (74.0, 83.0), (109.0, 118.0), (135.5, 143.0)):
            bar(f, o * r0, o * r1, axis, 2.4, 2.2, "ring")
    for s, a in ((9.0, 0.7), (6.0, 3.4)):          # two small moons on the ring's edge
        c = (u * math.cos(a) + v * math.sin(a)) * (149.0 + s)
        n = round(4 * math.pi * s * s / 34.0)
        for i in range(n):
            z = 1.0 - 2.0 * (i + 0.5) / n
            g = UP * z + (A * math.cos(i * W.GOLDEN) + B * math.sin(i * W.GOLDEN)) * math.sqrt(1.0 - z * z)
            f.plate(c + g * s, g, W.unit(np.cross(g, UP + A * 0.01)), (5.8, 3.0, 5.8), "moon")
    return f.finish(13.0, heart=ROOM)


def comet():
    """A comet: a rough stone with a hollow in it, burning at the front, a bright bow of dust thrown round it, and two long tails streaming back, one straight and thin, one broad and curved, coming apart into sparks."""
    f = Figure()
    back = W.unit(-A * 0.80 + UP * 0.58 - B * 0.10)
    side = W.unit(np.cross(back, B))
    side = side if float(side @ UP) > 0 else -side
    out = W.unit(np.cross(back, side))
    first = True
    n = 150
    for i in range(n):          # the stone
        z = 1.0 - 2.0 * (i + 0.5) / n
        g = back * z + (side * math.cos(i * W.GOLDEN) + out * math.sin(i * W.GOLDEN)) * math.sqrt(1.0 - z * z)
        if z > 0.74:          # open behind
            continue
        r = 31.0 * (1.0 + 0.10 * math.sin(3.0 * z + 2.0 * math.atan2(float(g @ out), float(g @ side))) + 0.06 * math.sin(i * 1.7))
        f.plate(g * r, W.unit(g + turned(i) * 0.25), W.unit(np.cross(g, back + side * 0.01)), (9.6, 5.0, 9.6), "stone", root=first)
        first = False
    for q in range(15):          # the bow, swept back round the stone and on into strands
        a = q * TAU / 15
        o = side * math.cos(a) + out * math.sin(a)
        run = []
        for s in range(16):
            v = s / 15
            run.append(back * (-43.0 + 117.0 * v ** 1.25) + o * (6.0 + 52.0 * math.sqrt(v) * (1.0 - 0.22 * v)))
        for s in range(15):
            if s > 11 and (s + q) % 3 == 0:
                break
            for h in range(max(1, round(float(np.linalg.norm(run[s + 1] - run[s])) / 10.0))):
                m = max(1, round(float(np.linalg.norm(run[s + 1] - run[s])) / 10.0))
                d = run[s + 1] - run[s]
                bar(f, run[s] + d * h / m, run[s] + d * (h + 1) / m, W.unit(o - back * 0.4), 5.4 * (1.0 - 0.5 * s / 15), 2.4, "glow")
    for q in range(9):          # the broad tail, curving
        k = (q - 4) / 4.0
        p = back * 22.0 + side * 19.0 * k + out * 6.0 * math.sin(q * 2.0)
        d = W.unit(back + side * 0.24 * k)
        m = 17 - abs(q - 4) - 2 * (q % 3)
        for s in range(m):
            d = W.unit(d - side * 0.020 + side * 0.006 * k)
            e = p + d * 10.0
            bar(f, p, e, W.unit(out + side * 0.3 * math.sin(s * 0.7 + q)), 8.4 * (1.0 - 0.62 * s / m), 2.4, "tail", fill=0.94 if s < 9 else 0.34)
            p = e
    for q in range(3):          # the thin one, straight
        p = back * 26.0 + side * (24.0 + 3.4 * q) + out * (q - 1) * 6.0
        d = W.unit(back + side * 0.36)
        for s in range(14 - 2 * q):
            bar(f, p, p + d * 10.0, out, 3.4 - 0.10 * s, 2.4, "tail")
            p = p + d * 10.0
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Sunrise": (sunrise, "half a great ribbed sun standing out of the sea, long and short rays fanned round it and a road of light on the waves",
        "It has never once been late. You have. Each element is its own plant."),
    "RingedPlanet": (ringed_planet, "a banded globe tipped on its side with a round storm you can go in by, broad flat rings with a dark gap in them and two small moons",
        "The rings are mostly gaps. So is everything. Each element is its own plant."),
    "IceComet": (comet, "a rough hollow stone in a bow of glowing dust, with a straight thin tail and a broad curved one coming apart into sparks",
        "See you in seventy-six years. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
