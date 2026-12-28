#!/usr/bin/env python3
"""Lessons on a wall: how a cell swallows, a leaf's mouths, a chain of islands."""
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


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def rod(f, a, b, w, part):
    n = max(1, round(float(np.linalg.norm(b - a)) / 6.0))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, w, float(np.linalg.norm(d)) * 0.93), part)


def arrow(f, a, b, part="arrow", w=3.4):
    d = W.unit(b - a)
    e = W.unit(np.cross(NEAR, d))
    rod(f, a, b - d * 1.0, w, part)
    for s in (-1.0, 1.0):
        rod(f, b + d * 2.0 + e * s * 1.4, b - d * 6.0 + e * s * 9.0, w * 0.92, part)


def curve(pts, n=8):
    """A smooth line through the points."""
    pts = [np.array(p, float) for p in pts]
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for q in np.linspace(0.0, 1.0, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q ** 3))
    return out + [pts[-1]]


def rim(f, pts, part, deep=8.0, thick=3.0, step=7.0):
    """A closed wall round a list of (x, y)."""
    way = [0.0]
    pts = [at(*p) for p in pts]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        way.append(way[-1] + float(np.linalg.norm(q - p)))
    n = round(way[-1] / step)
    for i in range(n):
        u = (i + 0.5) / n * way[-1]
        j = max(k for k in range(len(pts)) if way[k] <= u)
        p, q = pts[j], pts[(j + 1) % len(pts)]
        t = W.unit(q - p)
        f.plate(p + (q - p) * (u - way[j]) / max(1e-6, way[j + 1] - way[j]), W.unit(np.cross(t, NEAR)), t, (deep, thick, way[-1] / n * 0.93), part)


def taken_in():
    """How a cell swallows, in three steps from left to right: its skin, two rows of round heads with their tails turned in to each other, dents where a few grains touch it, the dent deepens to a bag with a narrow neck and the grains inside it, and the bag pinches off as a round bubble within, the grains shut in and the skin whole again."""
    f = Figure()

    def grain(x, y, r=4.6):
        c = at(x, y)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for z in (-1, 0, 1):
                    g = abs(a) + abs(b) + abs(z)
                    if g not in (1, 2) or (g == 2 and z < 0):
                        continue
                    n = W.unit(at(a, b, z))
                    d = W.unit(np.cross(n, UP)) if abs(b) != 1 else RIGHT if a == 0 else NEAR
                    f.plate(c + n * (r - 0.8), n, d, (0.80 * r if g == 1 else 0.58 * r, 1.6, 0.80 * r), "grain")

    def skin(way, part, closed=False):
        """Two rows of heads and the tails between them."""
        if closed:
            way = way + [way[0]]
        L = [0.0]
        for p, q in zip(way, way[1:]):
            L.append(L[-1] + float(np.linalg.norm(q - p)))
        n = round(L[-1] / 5.8)
        for i in range(n):
            u = (i + 0.5) / n * L[-1]
            j = max(k for k in range(len(way) - 1) if L[k] <= u)
            p = way[j] + (way[j + 1] - way[j]) * (u - L[j]) / max(1e-6, L[j + 1] - L[j])
            d = way[min(len(way) - 1, j + 2)] - way[max(0, j - 1)]
            if closed and j + 2 > len(way) - 1:
                d = way[j + 1] - way[j]
            t = W.unit(at(*d))
            e = W.unit(np.cross(t, NEAR))
            c = at(p[0], p[1])
            for s in (-1.0, 1.0):
                f.plate(c + e * s * 6.6, NEAR, t, (4.6, 6.6, 4.7), part)
                f.plate(c + e * s * 2.1, NEAR, e, (1.8, 1.8, 3.4), "tail")
    x0 = -84.0
    skin(curve([(x0, 92.0), (x0, 50.0), (x0 + 4.0, 30.0), (x0 + 17.0, 14.0), (x0 + 21.0, 0.0), (x0 + 17.0, -14.0), (x0 + 4.0, -30.0), (x0, -50.0), (x0, -92.0)]), "skin")
    for x, y in ((-4.0, 9.0), (3.0, -5.0), (-9.0, -8.0)):
        grain(x0 + x, y)
    x0 = -23.0
    way = [(x0, 92.0), (x0, 58.0), (x0 + 0.0, 40.0), (x0 + 3.0, 24.0), (x0 + 12.0, 19.0), (x0 + 21.0, 27.0), (x0 + 34.0, 31.0), (x0 + 47.0, 22.0), (x0 + 53.0, 0.0)]
    skin(curve(way + [(x, -y) for x, y in way[-2::-1]]), "skin")
    for x, y in ((40.0, 6.0), (30.0, -10.0), (33.0, 14.0)):
        grain(x0 + x, y)
    x0 = 58.0
    skin(curve([(x0, 92.0), (x0, 40.0), (x0, 0.0), (x0, -40.0), (x0, -92.0)]), "skin")
    skin([np.array((x0 + 45.0 + 21.0 * math.cos(TAU * i / 48), 21.0 * math.sin(TAU * i / 48))) for i in range(48)], "bag", closed=True)
    for x, y in ((50.0, 6.0), (40.0, 5.0), (46.0, -7.0)):
        grain(x0 + x, y, 4.0)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def open_or_shut():
    """The mouths a leaf breathes through, much enlarged, two side by side: each made of two cells like lips; left they are full and bowed, with an open slot between them, right they are slack and straight and the slot is closed; round both the jigsaw pieces of the leaf's skin."""
    f = Figure()
    for ox, bow, w in ((-53.0, 22.0, 9.8), (53.0, 10.2, 9.6)):
        for s in (-1.0, 1.0):
            way = [at(ox + s * (4.5 + (bow - 4.5) * math.sin(math.pi * q) ** 0.9), 46.0 * math.cos(math.pi * q)) for q in np.linspace(0.02, 0.98, 17)]
            h = [w * (0.42 + 0.58 * math.sin(math.pi * q) ** 0.6) for q in np.linspace(0.02, 0.98, 17)]
            body(f, way, h, h, 15, 12, "lip", thick=2.8)
        N = 6                                                    # the jigsaw round them
        ring = [(ox + (45.0 + 3.0 * math.sin(9.0 * a)) * math.cos(a), (84.0 + 4.0 * math.sin(9.0 * a)) * math.sin(a)) for a in (TAU * i / 90 for i in range(90))]
        rim(f, ring, "skin", 7.0, 3.4)
        for k in range(N):
            a = TAU * (k + 0.5) / N
            p0 = np.array((ox + (bow + w + 4.0) * math.cos(a) * 1.05, 58.0 * math.sin(a)))
            p1 = np.array((ox + 42.0 * math.cos(a), 80.0 * math.sin(a)))
            d = p1 - p0
            e = np.array((-d[1], d[0])) / np.linalg.norm(d)
            way = [p0 + d * q + e * 1.6 * math.sin(TAU * q) for q in np.linspace(0.0, 1.0, 4)]
            for p, q in zip(way, way[1:]):
                v = at(*(q - p))
                f.plate(at(*((p + q) / 2.0)), W.unit(np.cross(W.unit(v), NEAR)), W.unit(v), (7.0, 3.4, float(np.linalg.norm(v)) * 0.93), "skin")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def moving_floor():
    """How a chain of islands is made: the floor of the sea sliding slowly to the left over one hot place that never moves; a plume of melted rock rises from below, over it stands a tall smoking volcano, and beyond it in a row the older ones it made before, each lower and more worn than the last."""
    f = Figure()

    def slab(x0, x1, y, z0, z1, part, dip=None, lift=None):
        """A plate two beds thick: top, front and the end that shows."""
        nx, nz = max(2, round((x1 - x0) / 8.4)), max(2, round((z1 - z0) / 9.0))
        for i in range(nx):
            x = x0 + (x1 - x0) * (i + 0.5) / nx
            g = (dip or lift or (lambda v: 0.0))
            y0 = y + g(x)
            t = W.unit(at(1.0, (g(x + 0.5) - g(x - 0.5))))
            n = W.unit(np.cross(NEAR, t)); n = n if float(n @ UP) > 0.0 else -n
            L = (x1 - x0) / nx * 0.93 / max(0.5, float(t @ RIGHT))
            for k in range(nz):
                f.plate(at(x, y0, z0 + (z1 - z0) * (k + 0.5) / nz), n, t, ((z1 - z0) / nz * 0.93, 3.0, L), part)
            for j in range(2):
                f.plate(at(x, y0, z1 - 2.0) - n * (6.4 + 8.2 * j), NEAR, t, (7.4, 3.0, L), part)
    Y = 16.0
    slab(-92.0, 92.0, Y, -23.0, 23.0, "floor")

    def cone(cx, r, h, hole):
        L = math.hypot(r - hole, h)
        n = max(1, round(L / 6.6))
        for i in range(n):
            q = (i + 0.5) / n
            R = r + (hole - r) * q
            y = h * q ** 1.25
            m = max(5, round(TAU * R / 7.6))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = at(math.cos(a), 0.0, math.sin(a))
                t = W.unit(-u * (r - hole) + UP * h * 1.25 * q ** 0.25)
                f.plate(at(cx, Y + 3.0 + y) + u * R, W.unit(np.cross(np.cross(u, UP), t)), t, (TAU * R / m * 0.92, 3.2, L / n * 0.93), "island")
    cone(50.0, 30.0, 52.0, 6.0)
    cone(-2.0, 21.0, 27.0, 6.0)
    cone(-40.0, 16.0, 14.0, 7.0)
    cone(-72.0, 12.0, 6.0, 6.0)
    for k in range(6):                                           # smoke
        shell(f, at(52.0 + 3.0 * k + 1.0 * k * k, Y + 63.0 + 8.0 * k, 2.0 * math.sin(2.0 * k)), UP, RIGHT, NEAR, 4.0 + 1.0 * k, 4.6 + 1.3 * k, 4.0 + 1.0 * k, 4, 8, "smoke", thick=2.2)
    body(f, [at(50.0, Y - 104.0), at(50.0, Y - 86.0), at(50.0, Y - 66.0), at(50.0, Y - 52.0), at(50.0, Y - 42.0), at(50.0, Y - 34.0), at(50.0, Y - 27.0)], [6.0, 7.0, 7.6, 10.0, 20.0, 25.0, 15.0], [6.0, 7.0, 7.6, 10.0, 18.0, 21.0, 13.0], 14, 14, "plume", thick=3.0)
    arrow(f, at(6.0, Y - 34.0, 20.0), at(-62.0, Y - 34.0, 20.0), w=4.4)
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TakenIn": (taken_in, "How a cell swallows, in three steps: its double skin dents round a few grains, closes on them as a bag, and pinches off a bubble within", "It has no mouth, so it uses all of itself. Each element is its own plant."),
    "OpenOrShut": (open_or_shut, "The mouths of a leaf: two lip cells bowed open round a slot, and two slack ones shut, with the skin's jigsaw round them", "A leaf is all mouths, and it knows when to keep them closed. Each element is its own plant."),
    "MovingFloor": (moving_floor, "A chain of volcanic islands over a hot spot: a rising plume, a tall smoking volcano and older ones worn lower in a row", "The fire stays put. It is the floor that leaves. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
