#!/usr/bin/env python3
"""More of what was left behind: a sea chest standing open, a ship's wheel and a broken archway under ivy (FigureFlora).

    python3 Tools/Build/relic_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from arbor_figures import flower
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe, string, turned
from market_figures import bent
from nook_figures import boards
from openwork_figures import bar
from wild_figures import ROOM, UP
from wreck_figures import anemone, branch, ring, tufts
import world as W

np = W.np
A, B = W.unit(RIGHT * 0.94 + NEAR * 0.34), W.unit(NEAR * 0.94 - RIGHT * 0.34)


def chest():
    """A sea chest standing open: iron-bound planks, a round-backed lid thrown back on its hinges, a hasp hanging in front, ring handles at the ends, and coral, anemones and weed crowding up out of it where the treasure was."""
    f = Figure()
    low, high, w, d = -70.0, 58.0, 84.0, 50.0
    base = UP * low
    for e in (-1.0, 1.0):
        boards(f, -A * w + B * e * d + base, A * w + B * e * d + base, UP, high, B * e, "plank")
        boards(f, A * e * w - B * d + base, A * e * w + B * d + base, UP, high, A * e, "plank")
    for i in range(19):
        for j in range(11):
            f.plate(A * ((i + 0.5) / 19 * 2.0 - 1.0) * w + B * ((j + 0.5) / 11 * 2.0 - 1.0) * d + base, UP, A, (8.4, 3.4, 8.2), "plank", root=(i == 9 and j == 5))
    hinge = -B * d + base + UP * (high + 3.0)
    back = W.unit(-B * 0.42 + UP * 0.91)          # the way the open lid stands
    face = W.unit(np.cross(A, back))
    face = face if float(face @ B) > 0 else -face
    lidc = hinge + back * d
    for i in range(12):          # the lid, half a barrel
        a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12
        for k in range(19):
            x = A * ((k + 0.5) / 19 * 2.0 - 1.0) * w
            p, q = (lidc + x - back * math.cos(a) * d - face * math.sin(a) * d * 0.66 for a in (a0, a1))
            bar(f, p, q, W.unit(-back * math.cos((a0 + a1) / 2) - face * math.sin((a0 + a1) / 2)), 8.3, 3.2, "plank")
    for e in (-1.0, 1.0):          # its ends
        for i in range(-5, 6):
            for j in range(5):
                u, v = i * 8.8, 3.0 + j * 7.4
                if (u / d) ** 2 + (v / (d * 0.66)) ** 2 < 0.94:
                    f.plate(lidc + A * e * w + back * u - face * v, A, back, (7.0, 3.2, 8.3), "plank")
    for x in (-0.62, 0.0, 0.62):          # the iron straps
        for k in range(7):
            f.plate(A * x * w + B * (d + 3.6) + base + UP * (4.0 + 8.4 * k), B, UP, (9.0, 3.4, 8.0), "iron")
        for i in range(12):
            a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12
            p, q = (lidc + A * x * w - back * math.cos(a) * (d + 4.0) - face * math.sin(a) * (d * 0.66 + 4.0) for a in (a0, a1))
            bar(f, p, q, W.unit(-back * math.cos((a0 + a1) / 2) - face * math.sin((a0 + a1) / 2)), 9.0, 3.4, "iron")
    for i in range(22):          # the rims
        x = A * ((i + 0.5) / 22 * 2.0 - 1.0) * (w + 3.0)
        f.plate(x + B * (d + 1.0) + base + UP * (high + 2.0), UP, A, (7.0, 5.0, 7.6), "iron")
        f.plate(x + lidc + back * (d + 1.0) + face * 2.0, face, A, (7.0, 5.0, 7.6), "iron")
    ring(f, B * (d + 9.0) + base + UP * (high - 12.0), A, UP, 9.0, 10, 5.0, 5.0, "hasp", face=B)
    f.plate(B * (d + 8.0) + base + UP * (high - 25.0), B, UP, (13.0, 6.0, 13.0), "hasp")
    for e in (-1.0, 1.0):
        ring(f, A * e * (w + 6.0) + base + UP * 34.0, B, UP, 12.0, 11, 4.6, 4.6, "hasp")
    for i in range(16):          # what fills it
        for j in range(9):
            x, y = ((i + 0.5) / 16 * 2.0 - 1.0) * (w - 6.0), ((j + 0.5) / 9 * 2.0 - 1.0) * (d - 5.0)
            f.plate(A * x + B * y + base + UP * (high - 24.0 + 5.0 * math.sin(i * 1.3 + j * 2.1)), W.unit(UP + turned(i * 3 + j) * 0.35), A, (9.0, 3.4, 9.4), "sand")
    bed = base + UP * (high - 22.0)
    for k, (x, y, size, kind) in enumerate(((-58.0, 8.0, 60.0, "b"), (56.0, 14.0, 54.0, "b"), (-20.0, 24.0, 34.0, "a"), (22.0, 26.0, 38.0, "a"), (30.0, -18.0, 62.0, "w"), (-30.0, -18.0, 70.0, "w"), (66.0, -20.0, 30.0, "a"))):
        c = bed + A * x + B * y
        lean = W.unit(UP + A * x * 0.005 + B * 0.18)
        if kind == "b":
            branch(f, c, lean, size, k)
        elif kind == "a":
            anemone(f, c, lean, size, k)
        else:
            tufts(f, c, lean, 7, size, k)
    return f.finish(13.0, heart=ROOM)


def ship_wheel():
    """A ship's wheel still on its stand: eight turned spokes running out through the rim to handles, a brass hub, two posts under it, and bindweed wound up the stand and in and out of the spokes."""
    f = Figure()
    hub = UP * 26.0 + A * 30.0
    look = B
    U, V = A, UP
    for r, n, w in ((58.0, 40, 8.6), (50.0, 34, 6.0)):
        for s in ((-3.4, 3.4) if r > 55 else (0.0,)):
            ring(f, hub + look * s, U, V, r, n, w, 6.6, "rim")
    for i in range(8):          # the spokes
        g = U * math.cos((i + 0.5) * TAU / 8) + V * math.sin((i + 0.5) * TAU / 8)
        P, r = bent([hub + g * 13.0, hub + g * 24.0, hub + g * 35.0, hub + g * 47.0], [4.4, 6.0, 4.4, 5.4], 7.6)
        lathe(f, P, r, 6, 2.6, "spoke")
        P, r = bent([hub + g * 63.0, hub + g * 74.0, hub + g * 88.0, hub + g * 95.0], [4.0, 6.0, 6.4, 4.0], 7.8)
        lathe(f, P, r, 6, 2.6, "handle")
    ring(f, hub, U, V, 13.0, 11, 14.0, 5.0, "hub")
    for s in (-1.0, 1.0):
        for i in range(6):
            g = U * math.cos(i * TAU / 6) + V * math.sin(i * TAU / 6)
            f.plate(hub + g * 6.4 + look * s * 7.6, look, g, (7.0, 3.4, 7.4), "hub")
    for h in range(4):          # the axle, back to the stand
        f.plate(hub - look * (14.0 + 8.0 * h), UP, look, (10.0, 10.0, 7.6), "axle")
    c = hub - look * 32.0
    low = -112.0
    for e in (-1.0, 1.0):
        string(f, [c + A * e * 5.0 + UP * 13.0, c + A * e * 12.0 - UP * 60.0, c + A * e * 26.0 - UP * (26.0 - low - 6.0)], [11.0, 11.0, 12.0], 0.9, "stand", root=(e < 0))
    string(f, [c - UP * 92.0 - A * 18.0, c - UP * 92.0 + A * 18.0], [7.0, 7.0], 0.8, "stand", step=7.4)
    for i in range(-5, 6):
        for j in range(-2, 3):
            f.plate(c * np.array([1.0, 0.0, 1.0]) + A * i * 8.8 + B * j * 8.8 + UP * (low - 3.0), UP, A, (8.4, 5.0, 8.4), "stand")
    vine = [c + A * 34.0 + UP * (low - 24.0), c + A * 38.0 + B * 8.0 + UP * (low - 2.0), c + A * 22.0 + B * 12.0 - UP * 88.0, c + A * 34.0 + B * 2.0 - UP * 66.0, c + A * 14.0 + B * 13.0 - UP * 44.0, c + A * 16.0 + B * 14.0 - UP * 16.0]
    vine[0] = c * np.array([1.0, 0.0, 1.0]) + A * 40.0 + B * 12.0 + UP * low
    vine[1] = c * np.array([1.0, 0.0, 1.0]) + A * 38.0 + B * 10.0 + UP * (low + 16.0)
    for i in range(13):          # in and out of the wheel
        a = -1.3 + i * 0.36
        g = U * math.cos(a) + V * math.sin(a)
        vine.append(hub + g * (54.0 + 9.0 * math.sin(i * 1.5)) + look * 10.0 * math.cos(i * 1.57))
    way = string(f, vine, [5.0] * (len(vine) - 2) + [3.8, 2.8], 0.9, "vine", step=8.2)
    for i in range(1, len(way)):
        o = W.unit(turned(i) * 0.7 + UP * 0.3 + B * 0.6)
        s = W.unit(np.cross(o, UP + A * 0.1))
        for e in (-1.0, 0.0, 1.0):
            g = W.unit(o * (0.45 if e else 1.0) + s * e * 0.8)
            f.plate(way[i] + g * (6.0 if e else 8.0), W.unit(np.cross(s, o)), g, (5.0, 1.6, 9.0 if e else 13.0), "leaf")
        if i % 4 == 2:
            look2 = W.unit(o + B * 0.9)
            string(f, [way[i], way[i] + look2 * 8.0], [3.0, 3.0], 0.9, "vine")
            flower(f, way[i] + look2 * 12.0, look2, 11.0, 7, cup=0.8, turn=i)
    return f.finish(13.0, heart=ROOM)


def ruin_arch():
    """A broken archway: two piers of dressed stone, one whole arch ring of wedge stones with a second one snapped off short above it, blocks lying where they fell and ivy climbing one side and hanging through the opening."""
    f = Figure()
    low, spring, R = -112.0, -8.0, 58.0

    def block(c, along, up, size, k):
        """A stone: its six faces are one thick prism, set a hair crooked."""
        t = 0.03 * math.sin(k * 2.7)
        f.plate(c, W.unit(np.cross(along, up)), W.unit(along + up * t), (size[1], size[2], size[0]), "stone", root=(k == 0))
    k = 0
    for e, tall in ((-1.0, 13), (1.0, 13)):
        for j in range(tall):          # the piers
            y = low + 4.6 + 9.2 * j
            if y > spring + 3.0:
                break
            for i in range(3):
                for z in range(3):
                    x = (i - 1.0) * 11.6 + (2.6 if j % 2 else -2.6)
                    if i == 1 and z == 1:
                        continue
                    block(A * (e * (R + 17.0) + x) + B * (z - 1.0) * 11.4 + UP * y, A, UP, (11.0, 8.6, 10.6), k)
                    k += 1
        for i in range(5):          # the cap each arch stands on
            for z in range(4):
                block(A * (e * (R + 17.0) + (i - 2.0) * 9.6) + B * (z - 1.5) * 10.4 + UP * (spring + 7.0), A, UP, (9.0, 6.0, 9.8), k)
                k += 1
    n = 21
    crown = UP * (spring + 11.0)
    for ringk, (r, deep, stop) in enumerate(((R + 8.0, 15.0, n), (R + 23.0, 12.0, 8))):          # the arch rings
        for i in range(n):
            if i >= stop and not (ringk == 1 and i > n - 4):
                continue
            a = math.pi * (i + 0.5) / n
            g = -A * math.cos(a) + UP * math.sin(a)
            s = A * math.sin(a) + UP * math.cos(a)
            for z in range(3):
                f.plate(crown + g * r + B * (z - 1.0) * 11.0, g, s, (10.4, deep, math.pi * r / n * 0.92), "stone")
    for i in range(6):          # the wall broken off above the whole side
        for j in range(4 - i // 2):
            c = -A * (R + 32.0 - 11.0 * i) + UP * (spring + 26.0 + 9.2 * (j + 0.55 * i) - 5.0)
            if float(np.linalg.norm(c - crown)) > R + 30.0:
                for z in range(2):
                    block(c + B * (z - 0.5) * 12.0, A, UP, (10.6, 8.6, 11.0), k)
                    k += 1
    for i, (x, y, t) in enumerate(((R - 5.0, 9.0, 0.5), (R - 15.0, 15.0, -0.4), (R - 4.0, 20.5, 0.2), (R - 15.0, 27.0, 0.9), (R + 7.0, 25.0, -0.7), (R - 26.0, 20.0, 0.1))):          # fallen
        d = W.unit(A + B * t)
        f.plate(A * x + B * y + UP * (low + 5.0), W.unit(UP + d * 0.12), d, (11.0, 9.0, 12.0), "stone")
    for s0, dz in ((0.0, 1.0), (1.3, 1.0), (2.2, -1.0)):          # the ivy
        vine = [-A * (R + 22.0 - 12.0 * math.sin(s0)) + B * dz * 23.0 + UP * low]
        for i in range(1, 8):
            vine.append(-A * (R + 17.0 + 13.0 * math.sin(s0 + i * 0.9)) + B * dz * 20.0 + UP * (low + (spring - low + 6.0) * i / 7))
        for i in range(1, 9 if dz > 0 else 6):
            a = math.pi * (0.03 + 0.062 * i)
            vine.append(crown + (-A * math.cos(a) + UP * math.sin(a)) * (R + 14.0 + 9.0 * math.sin(s0 * 2.0 + i)) + B * dz * 20.0)
        way = string(f, vine, [4.6] * (len(vine) - 2) + [3.6, 2.6], 0.8, "vine", step=8.4)
        for i in range(1, len(way)):
            for e in (-1.0, 1.0):
                o = W.unit(turned(i) * 0.6 + B * dz * 0.5 + (UP * math.sin(i * 2.4) + A * math.cos(i * 2.4)) * e)
                nrm = W.unit(B * dz + o * 0.2)
                u = W.unit(np.cross(nrm, o))
                c = way[i] + B * dz * 3.0 + o * 9.0
                f.plate(c, nrm, o, (6.4, 1.8, 13.0), "leaf")
                for q in (-1.0, 1.0):
                    f.plate(c + u * q * 4.0 - o * 2.0, nrm, W.unit(o + u * q * 0.9), (5.4, 1.8, 9.4), "leaf")
    for i, a in enumerate((0.9, 1.25, 1.6, 2.0)):          # strands hanging through the opening
        c = crown + (-A * math.cos(a) + UP * math.sin(a)) * (R + 0.0)
        t = (54.0, 30.0, 42.0, 24.0)[i]
        way = string(f, [c, c - UP * t * 0.5 + A * 2.0, c - UP * t], [3.4, 3.0, 2.2], 0.9, "vine", step=8.0)
        for j in range(1, len(way)):
            for e in (-1.0, 1.0):
                g = W.unit(A * e + turned(j) * 0.4 - UP * 0.5)
                f.plate(way[j] + g * 6.0, W.unit(np.cross(g, UP) + g * 0.1), g, (6.0, 1.7, 10.0), "leaf")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "ChestReef": (chest, "an iron-bound sea chest standing open, its round lid thrown back, and coral, anemones and weed crowding up out of it",
        "The gold went long ago. This moved in the same afternoon. Each element is its own plant."),
    "ShipWheel": (ship_wheel, "a ship's wheel on its stand, eight turned spokes with handles beyond the rim, and bindweed wound up the stand and in and out of the spokes",
        "Steady as she grows. Each element is its own plant."),
    "RuinArch": (ruin_arch, "a broken stone archway: two piers, a ring of wedge stones with a second snapped off above it, fallen blocks, and ivy climbing one side and hanging through",
        "The wall has gone. The way through it has not. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
