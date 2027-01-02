#!/usr/bin/env python3
"""Lessons on a wall: plant cell or animal cell, jellyfish or anemone, ant or termite."""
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
    return RIGHT * x + UP * y + NEAR * z


def wall_or_none():
    """A plant cell and an animal cell side by side, as on a classroom wall, each cut open to be looked into: the plant's a box with a double wall, one great empty bubble in the middle, the nucleus pushed into a corner and green beans of chloroplast round the edge, the animal's a soft round bag with its nucleus in the middle and little striped mitochondria all about."""
    f = Figure()

    def ball(c, r, part, m=11):
        shell(f, c, UP, RIGHT, NEAR, r, r, r * 0.8, max(4, m // 2 + 1), m, part, thick=2.6)

    def nucleus(c, r):
        """A ball with its front cut away and a smaller ball in it."""
        shell(f, c, UP, RIGHT, NEAR, r, r, r * 0.86, 8, 15, "nucleus", thick=2.8, skip=lambda p: float((p - c) @ NEAR) > r * 0.42)
        ball(c + at(1.5, -1.0, 1.0), r * 0.34, "nucleolus", 7)

    def bean(c, a, L, w, stripes, part):
        d, e = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
        n = 14                                                   # an oval rim, and folds or stacks across it
        for i in range(n):
            b = TAU * (i + 0.5) / n
            p = c + d * L * math.cos(b) + e * w * math.sin(b)
            t = W.unit(-d * L * math.sin(b) + e * w * math.cos(b))
            f.plate(p, W.unit(np.cross(t, NEAR)), t, (8.0, 2.8, TAU * math.hypot(L * math.sin(b), w * math.cos(b)) / n * 0.92), part)
        if part == "chloroplast":                                # stacks of coins
            for u in (-0.52, 0.0, 0.52):
                for j in range(3):
                    f.plate(c + d * L * u + e * 3.1 * (j - 1), e, d, (6.4, 2.2, 4.4), part)
            return
        for i in range(stripes):
            q = (i + 0.5) / stripes * 2.0 - 1.0
            h = w * math.sqrt(1.0 - (q * 0.86) ** 2)
            g = 1.0 if i % 2 else -1.0
            f.plate(c + d * L * 0.82 * q + e * g * h * 0.16, d, e, (6.0, 2.4, h * 1.20), part)

    # the plant's: a box with rounded corners, two walls
    ox = -65.0
    for r, (A, B) in enumerate(((45.0, 76.0), (37.0, 68.0))):
        pts = []
        for i in range(120):
            b = TAU * i / 120
            c, s = math.cos(b), math.sin(b)
            pts.append(at(ox + A * math.copysign(abs(c) ** 0.30, c), B * math.copysign(abs(s) ** 0.30, s)))
        way = [0.0]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            way.append(way[-1] + float(np.linalg.norm(q - p)))
        n = round(way[-1] / 8.6)
        for i in range(n):
            u = (i + 0.5) / n * way[-1]
            j = max(k for k in range(120) if way[k] <= u)
            p, q = pts[j], pts[(j + 1) % 120]
            c = p + (q - p) * (u - way[j]) / max(1e-6, way[j + 1] - way[j])
            t = W.unit(q - p)
            for z in ((-9.0, 0.0, 9.0) if r == 0 else (-6.0, 4.0)):
                f.plate(c + NEAR * z, W.unit(np.cross(t, NEAR)), t, (8.2 if r == 0 else 9.0, 4.4 if r == 0 else 2.8, way[-1] / n * 0.93), "wall" if r == 0 else "skin")
    for i in range(34):                                          # the great bubble in the middle
        b = TAU * (i + 0.5) / 34
        r = 1.0 + 0.06 * math.sin(3.0 * b)
        for z in (-7.0, 2.0):
            f.plate(at(ox + 4.0 + 18.0 * r * math.cos(b), -8.0 + 38.0 * r * math.sin(b), z), W.unit(at(math.cos(b) / 21.0, math.sin(b) / 38.0)), W.unit(at(-21.0 * math.sin(b), 38.0 * math.cos(b))), (8.0, 2.8, TAU * math.hypot(21.0 * math.sin(b), 38.0 * math.cos(b)) / 34 * 0.92), "vacuole")
    nucleus(at(ox - 14.0, 47.0), 15.0)
    for x, y, a in ((20.0, 52.0, 0.2), (28.0, 24.0, 1.5), (28.0, -14.0, 1.6), (21.0, -54.0, 2.6), (-9.0, -57.0, 0.1), (-26.0, -32.0, 1.5), (-25.0, 6.0, 1.7)):
        bean(at(ox + x, y, 2.0), a, 12.0, 6.4, 5, "chloroplast")
    # the animal's: a soft bag
    ox = 64.0
    n = 50
    for i in range(n):
        b = TAU * (i + 0.5) / n
        def rim(b):
            r = 1.0 + 0.045 * math.sin(3.0 * b + 0.6) + 0.03 * math.sin(5.0 * b)
            return at(ox + 45.0 * r * math.cos(b), 56.0 * r * math.sin(b))
        t = rim(b + 0.03) - rim(b - 0.03)
        L = float(np.linalg.norm(t)) / 0.06 * TAU / n
        t = W.unit(t)
        for z in (-8.0, 1.0):
            f.plate(rim(b) + NEAR * z, W.unit(np.cross(t, NEAR)), t, (8.2, 3.4, L * 0.93), "skin")
    nucleus(at(ox - 4.0, 5.0), 19.0)
    for x, y, a in ((24.0, 30.0, 2.4), (-22.0, 37.0, 0.7), (29.0, -6.0, 1.4), (-26.0, -30.0, 2.3), (18.0, -37.0, 0.5)):
        bean(at(ox + x, y, 2.0), a, 12.6, 5.8, 6, "mitochondrion")
    for j in range(4):                                           # the stack that packs and posts
        way = [at(ox - 34.0 + 4.4 * j + 5.0 * q * q, 4.0 + 13.0 * q, 2.0) for q in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        string(f, way, [2.4] * 5, 2.4, "golgi", step=5.6)
    for x, y in ((4.0, 40.0), (-6.0, -44.0), (33.0, 14.0)):
        ball(at(ox + x, y), 3.6, "bubble", 7)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def bell_or_cup():
    """A jellyfish and a sea anemone side by side, the same animal both ways up: the jellyfish a bell with its arms and long threads streaming down, the anemone a stout column stuck to a rock with its mouth on top and a crown of fat arms streaming up."""
    f = Figure()
    # the bell
    ox, oy = -48.0, 44.0
    rows = 9
    for i in range(rows):
        a = math.radians(6.0 + 88.0 * (i + 0.5) / rows)
        r, y = 40.0 * math.sin(a), 38.0 * math.cos(a)
        m = max(5, round(TAU * r / 8.0))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            u = W.unit(at(math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)))
            d = W.unit(at(math.cos(a) * math.cos(b), -math.sin(a), math.cos(a) * math.sin(b)))
            f.plate(at(ox + r * math.cos(b), oy + y, r * math.sin(b)), u, d, (TAU * r / m * 0.88, 3.2, 6.8), "bell")
    for k in range(20):                                          # a scalloped hem, a thread from every notch
        b = TAU * k / 20
        c = at(ox + 41.0 * math.cos(b), oy - 5.0, 41.0 * math.sin(b))
        f.plate(c, at(math.cos(b), 0.0, math.sin(b)), UP, (9.0, 3.2, 6.0), "hem")
        L = 72.0 + 18.0 * math.sin(2.4 * k)
        way = [c - UP * 6.0 + at(5.0 * math.sin(0.09 * s * L + k) - 0.10 * s * L, -s * L, 3.0 * math.cos(0.08 * s * L + k)) for s in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        string(f, way, [2.6, 2.4, 2.2, 2.0, 1.8, 1.4], 0.9, "thread", step=7.4)
    for k in range(4):                                           # four frilled arms from the middle
        b = TAU * k / 4 + 0.5
        for q in range(11):
            r = 6.0 + 1.2 * q
            c = at(ox + r * math.cos(b + 0.10 * q) - 0.5 * q, oy + 2.0 - 7.2 * q, r * math.sin(b + 0.10 * q))
            f.plate(c, W.unit(at(-math.sin(b), 0.3 * math.sin(2.0 * q), math.cos(b))), UP, (13.0 - 0.7 * q + 2.4 * math.sin(2.3 * q), 3.0, 6.6), "arm")
    # the cup
    ox, oy = 48.0, -66.0
    for i in range(8):
        q = i / 7
        r = 25.0 - 9.0 * math.sin(math.pi * min(1.0, q * 1.15)) + 3.0 * q
        m = max(8, round(TAU * r / 8.0))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            u = at(math.cos(b), 0.0, math.sin(b))
            f.plate(at(ox, oy + 7.4 * i, 0.0) + u * r, u, UP, (TAU * r / m * 0.88, 3.4, 6.9), "column")
    top = oy + 58.0
    for i, r in enumerate((21.0, 14.0, 7.6)):                    # the face, and a slit of a mouth
        m = max(5, round(TAU * r / 7.4))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            f.plate(at(ox + r * math.cos(b), top + 1.4 * i, r * math.sin(b)), UP, at(math.cos(b), 0.0, math.sin(b)), (TAU * r / m * 0.86, 3.0, 6.2), "face")
    for ring, (r, L, m, lean) in enumerate(((23.0, 58.0, 10, 1.25), (15.0, 62.0, 7, 0.62), (4.0, 58.0, 3, 0.25))):
        for k in range(m):                                       # fat arms, each swaying its own way
            b = TAU * (k + 0.5 * (ring % 2)) / m
            u = at(math.cos(b), 0.0, math.sin(b))
            v = at(-math.sin(b), 0.0, math.cos(b))
            c = at(ox, top + 3.0, 0.0) + u * r
            w = 6.0 * math.sin(2.7 * k + ring)
            way = [c, c + u * L * 0.34 * lean + UP * L * 0.24, c + u * L * 0.52 * lean + UP * L * 0.58 + v * w, c + u * L * 0.40 * lean + UP * L * (0.98 - 0.16 * lean) - v * w + RIGHT * 4.0]
            hose(f, way, 4.6, 2.2, 9, "tentacle", around=5)
    for i in range(8):                                           # the rock it holds
        for j in range(6):
            x, z = -42.0 + 12.0 * i, -30.0 + 12.0 * j
            if (x / 48.0) ** 2 + (z / 36.0) ** 2 < 1.0:
                f.plate(at(ox + x, oy - 9.0 - 0.006 * x * x - 0.008 * z * z + 1.4 * math.sin(2.0 * i + j), z), W.unit(UP + RIGHT * 0.012 * x + NEAR * 0.016 * z), RIGHT, (11.4, 6.0, 11.2), "rock")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def waist_or_none():
    """An ant and a termite side by side, seen from above, heads up: the ant in three beads on a waist like a thread, with elbowed feelers, the termite all one width from its collar to its tail, with feelers like straight strings of beads and short legs."""
    f = Figure()

    def oval(c, a, b, rows, m, part, deep=0.8, skip=None):
        shell(f, c, UP, RIGHT, NEAR, a, b, a * deep if a < b else b * deep, rows, m, part, thick=3.0, skip=skip)
    # the ant
    ox = -50.0
    oval(at(ox, 58.0), 19.0, 18.0, 9, 17, "head", 0.7, lambda p: any(math.hypot(float(p @ RIGHT) - ox - 11.0 * g, float(p @ UP) - 60.0) < 3.8 for g in (-1.0, 1.0)))
    oval(at(ox, 16.0), 21.0, 11.5, 9, 13, "chest")
    oval(at(ox, -15.0), 5.4, 5.0, 4, 8, "waist")
    oval(at(ox, -52.0), 30.0, 23.0, 13, 21, "tail", 0.85)
    for g in (-1.0, 1.0):
        for a, b in (((6.0, 75.0), (13.0, 86.0)), ((13.0, 86.0), (3.0, 93.0))):
            f.plate(at(ox + g * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), NEAR, W.unit(at(g * (b[0] - a[0]), b[1] - a[1])), (6.0, 4.0, math.dist(a, b) * 0.9), "jaw")
        hose(f, [at(ox + 14.0 * g, 72.0, 3.0), at(ox + 35.0 * g, 86.0, 5.0)], 2.4, 2.2, 4, "feeler", around=5)
        string(f, [at(ox + 36.0 * g, 88.0, 5.0), at(ox + 31.0 * g, 103.0, 5.0), at(ox + 22.0 * g, 116.0, 5.0)], [4.0, 4.0, 3.4], 0.95, "feeler", step=6.0)
        for y, (kx, ky), (tx, ty) in ((25.0, (27.0, 40.0), (43.0, 50.0)), (15.0, (30.0, 14.0), (49.0, -2.0)), (5.0, (27.0, -10.0), (44.0, -44.0))):
            if g > 0:
                kx, tx = kx * 0.94, tx * 0.84
            hose(f, [at(ox + 10.0 * g, y), at(ox + kx * g, ky, 12.0)], 3.8, 3.0, 4, "leg", around=6)
            hose(f, [at(ox + kx * g, ky, 12.0), at(ox + tx * g, ty, -7.0)], 2.8, 1.8, 6, "leg", around=5)
    # the termite
    ox = 48.0
    oval(at(ox, 62.0), 17.0, 16.0, 8, 15, "head", 0.8)
    for i in range(3):                                           # collar and chest, plates as wide as the rest
        for k in range(12):
            b = TAU * (k + 0.5 * (i % 2)) / 12
            r = 15.0 + 1.0 * i
            f.plate(at(ox + r * math.cos(b), 38.0 - 9.0 * i, 10.0 * math.sin(b)), W.unit(at(math.cos(b), 0.0, 1.5 * math.sin(b))), UP, (7.0, 3.2, 8.0), "chest")
    for i in range(11):                                          # and on down, ring after ring
        q = (i + 0.5) / 11
        r = 18.0 + 6.0 * math.sin(math.pi * q) - 9.0 * (max(0.0, q - 0.72) / 0.28) ** 1.6
        m = max(8, round(TAU * r / 8.4))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            f.plate(at(ox + r * math.cos(b), 11.0 - 9.0 * i, 0.72 * r * math.sin(b)), W.unit(at(math.cos(b), 0.0, 1.4 * math.sin(b))), UP, (TAU * r * 0.86 / m * 0.9, 3.2, 6.8), "tail")
    oval(at(ox, -90.0), 6.0, 10.0, 3, 9, "tail")
    for g in (-1.0, 1.0):
        for a, b in (((5.0, 78.0), (9.0, 86.0)), ((9.0, 86.0), (3.0, 90.0))):
            f.plate(at(ox + g * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), NEAR, W.unit(at(g * (b[0] - a[0]), b[1] - a[1])), (4.4, 3.6, math.dist(a, b) * 0.9), "jaw")
        for i in range(9):                                       # beads on a straight string
            f.plate(at(ox + g * (13.0 + 3.6 * i), 74.0 + 5.2 * i, 3.0), NEAR, W.unit(at(0.57 * g, 0.82)), (4.6, 4.4, 4.8), "feeler")
        for y, (kx, ky), (tx, ty) in ((33.0, (25.0, 42.0), (34.0, 52.0)), (24.0, (28.0, 22.0), (39.0, 14.0)), (15.0, (28.0, 6.0), (39.0, -10.0))):
            hose(f, [at(ox + 14.0 * g, y), at(ox + kx * g, ky, 7.0)], 3.8, 3.0, 3, "leg", around=6)
            hose(f, [at(ox + kx * g, ky, 7.0), at(ox + tx * g, ty, -6.0)], 2.8, 2.0, 4, "leg", around=5)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WallOrNone": (wall_or_none, "A plant cell beside an animal cell, cut open: a box with a wall, a great bubble and green beans, a soft bag round a nucleus", "One was given walls and learned to live on light. The other had to go out. Each element is its own plant."),
    "BellOrCup": (bell_or_cup, "A jellyfish beside a sea anemone: a bell with its threads streaming down, a stout column with its arms streaming up", "Turn either one over and you have the other. Each element is its own plant."),
    "WaistOrNone": (waist_or_none, "An ant beside a termite, from above: three beads on a thread with bent feelers, one long body with feelers of straight beads", "They have been at war for longer than there have been flowers. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
