#!/usr/bin/env python3
"""Up among the leaves: a koala asleep in a gum tree, a sloth under its branch, a squirrel at an acorn (FigureFlora).

    python3 Tools/Build/leafy_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell
from waterside_figures import P
from wild_figures import ROOM, UP
import world as W

np = W.np


def sickles(f, at, way, n, size, part="leaf"):
    """A spray of long curved gum leaves hanging from a twig's end."""
    for k in range(n):
        a = -0.9 + 1.8 * k / max(1, n - 1)
        side = W.unit(np.cross(NEAR, way))
        v = W.unit(way * math.cos(a) + side * math.sin(a) - UP * 0.55 + NEAR * 0.25 * math.sin(k * 2.4))
        p = at
        for i in range(5):
            q = (i + 0.5) / 5
            v = W.unit(v - UP * 0.16)
            p = p + v * size / 5
            f.plate(p, W.unit(NEAR - v * float(NEAR @ v)), v, (size * 0.25 * math.sin(math.pi * (0.12 + 0.80 * q)), 2.8, size / 5 * 0.95), part)


def koala_fork():
    """A koala in the fork of a gum tree: a smooth trunk parting in two, the round body sat in the fork with its arms about one limb, two great fluffy ears, a spoon of a nose, and sickle leaves hanging round."""
    f = Figure()
    string(f, [P(34.0, -170.0), P(30.0, -110.0), P(22.0, -66.0)], [44.0, 40.0, 40.0], 0.95, "trunk", step=11.0)
    limb = [P(26.0, -62.0, -4.0), P(46.0, -10.0, -6.0), P(50.0, 60.0, -8.0), P(74.0, 138.0, -6.0)]
    string(f, limb, [30.0, 25.0, 21.0, 13.0], 0.95, "limb", step=10.6)
    string(f, [P(12.0, -70.0, -6.0), P(-54.0, -62.0, -14.0), P(-118.0, -20.0, -18.0), P(-140.0, 60.0, -14.0)], [27.0, 22.0, 17.0, 9.0], 0.95, "limb", step=10.6)
    b = P(-24.0, -30.0, 14.0)
    shell(f, b, RIGHT, UP, NEAR, 34.0, 38.0, 29.0, 9, 15, "body", thick=3.0)
    h = P(-26.0, 38.0, 26.0)

    def face(p):
        q = p - h
        x, y, z = float(q @ RIGHT), float(q @ UP), float(q @ NEAR)
        return math.hypot(abs(x) - 17.0, y - 5.0) < 6.6 or (abs(x) < 9.6 and -20.0 < y < 9.0)   # cut right through, so they stay dark
    shell(f, h, RIGHT, UP, NEAR, 37.0, 30.0, 26.0, 15, 30, "head", thick=2.8, skip=face)
    for i in range(4):                                           # the nose, a spoon
        f.plate(h + P(0.0, 4.0 - 5.6 * i, 25.0), NEAR, UP, ((7.0, 9.6, 11.4, 9.0)[i], 7.0, 5.4), "nose")
    for e in (-1.0, 1.0):                                        # ears like two flowers
        c = h + P(43.0 * e, 21.0, -4.0)
        for r, m, s in ((4.6, 4, 9.0), (14.6, 10, 11.4)):
            for k in range(m):
                a = TAU * k / m
                o = RIGHT * math.cos(a) + UP * math.sin(a)
                f.plate(c + o * r - NEAR * r * 0.1, NEAR, o, (s * 0.96, 3.0, 11.4), "ear")
        for k in range(11):
            a = (0.0 if e > 0 else math.pi) + (k - 5) * 0.36 + 0.35 * e
            o = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(c + o * 26.4, NEAR, o, (8.4, 3.0, 11.0), "fluff")
    for y, z, w in ((-6.0, 26.0, 14.0), (-58.0, 18.0, 18.0)):       # an arm and a leg round the limb
        string(f, [b + P(20.0, y + 30.0, 14.0), P(22.0, y, 32.0), P(46.0, y + 10.0, 24.0)], [w + 3.0, w, w - 3.0], 0.95, "arm", step=8.0)
        for t in range(3):
            f.plate(P(56.0, y + 4.0 + 7.0 * t, 22.0), W.unit(NEAR + RIGHT * 0.5), W.unit(RIGHT - NEAR * 0.6), (4.8, 3.4, 12.0), "claw")
    string(f, [b + P(-20.0, -22.0, 16.0), b + P(-34.0, -30.0, 30.0), b + P(-14.0, -38.0, 38.0)], [21.0, 18.0, 13.0], 0.95, "arm", step=8.0)
    for at, way in ((P(74.0, 138.0), UP + RIGHT * 0.5), (P(60.0, 100.0), RIGHT), (P(-140.0, 60.0, -10.0), UP - RIGHT * 0.6), (P(-126.0, 10.0, -14.0), -RIGHT)):
        sickles(f, at, W.unit(way), 5, 58.0)
    lit(f)
    return f.finish(36.0, heart=ROOM)


def sloth_bough():
    """A sloth slung under its branch: a bough from side to side, a long shaggy body hanging below it from four long arms with hooked claws, its small round face turned to look with a stripe by each eye."""
    f = Figure()
    bough = [P(-150.0, 66.0), P(-60.0, 80.0), P(40.0, 78.0), P(148.0, 98.0)]
    string(f, bough, [24.0, 22.0, 20.0, 12.0], 0.95, "bough", step=10.6)
    c = P(4.0, -46.0, 0.0)
    n = 13
    for i in range(n):                                           # the body, a sagging hammock
        q = (i + 0.5) / n
        x = 66.0 - 132.0 * q
        y = -18.0 * (1.0 - (x / 66.0) ** 2)
        d = W.unit(-RIGHT - UP * (36.0 * x / 66.0 ** 2))
        o = W.unit(np.cross(NEAR, d))
        half = 31.0 * math.sin(math.pi * (0.10 + 0.80 * q)) ** 0.6
        m = 13
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            s = o * math.cos(a) + NEAR * math.sin(a) * 0.88
            f.plate(c + RIGHT * x + UP * y + s * half, W.unit(s), W.unit(d + UP * -0.5 * abs(math.sin(a))), (TAU * half / m * 0.80, 3.0, 11.6), "fur")
    for x, bx, z in ((-58.0, -88.0, 13.0), (-44.0, -46.0, -13.0), (50.0, 44.0, 13.0), (60.0, 88.0, -13.0)):
        top = 78.0 + 0.06 * bx
        string(f, [c + P(x, 0.0, z), P((x + bx) * 0.5 + (9.0 if x > 0 else -9.0), 20.0, z * 1.3), P(bx, top - 14.0, z * 1.3)], [18.0, 14.0, 11.0], 0.95, "arm", step=9.0)
        for t in (-7.0, 0.0, 7.0):                                # three hooks over the bough
            for i in range(4):
                a = -0.5 + 1.05 * i
                f.plate(P(bx + t, top + 14.0 * math.sin(a), z / abs(z) * 14.0 * math.cos(a)), W.unit(UP * math.sin(a) + NEAR * z / abs(z) * math.cos(a)), W.unit(UP * math.cos(a) - NEAR * z / abs(z) * math.sin(a)), (4.0, 3.4, 13.4), "claw")
    string(f, [c + P(-60.0, 4.0, 4.0), P(-88.0, -36.0, 14.0)], [25.0, 22.0], 1.0, "neck", step=8.0)
    h = P(-104.0, -30.0, 22.0)

    def face(p):
        q = p - h
        x, y, z = float(q @ RIGHT), float(q @ UP), float(q @ NEAR)
        eye = abs(abs(x) - 12.0 - 0.75 * (5.0 - y)) < 6.4 and -6.0 < y < 9.0       # the dark stripe through each eye, right through the head
        return eye or (abs(y + 15.0 - 0.02 * x * x) < 2.6 and abs(x) < 12.0)
    shell(f, h, RIGHT, UP, NEAR, 31.0, 29.0, 22.0, 17, 30, "head", thick=2.6, skip=face)
    f.plate(h + P(0.0, -4.0, 24.0), NEAR, UP, (11.0, 7.0, 8.0), "nose")
    for e in (-1.0, 1.0):
        f.plate(h + P(12.0 * e, 4.0, 18.0), NEAR, UP, (4.6, 5.0, 4.6), "eye")
    for at, way in ((P(-128.0, 72.0), 1.0), (P(-14.0, 82.0), 1.0), (P(14.0, 82.0), -1.0), (P(118.0, 92.0), 1.0), (P(146.0, 98.0), 0.4)):
        for k in (-1.0, 1.0):                                    # broad leaves
            v = W.unit(UP * 0.9 + RIGHT * 0.75 * k * way)
            s = np.cross(NEAR, v)
            for i in range(5):
                q = (i + 0.5) / 5
                for e in (-1.0, 1.0):
                    w = 13.0 * math.sin(math.pi * (0.10 + 0.82 * q))
                    f.plate(at + v * (10.0 + 50.0 * q) + s * e * w * 0.52, W.unit(NEAR - s * e * 0.3), v, (w, 2.8, 9.4), "leaf")
    lit(f)
    return f.finish(36.0, heart=ROOM)


def squirrel_oak():
    """A squirrel on an oak bough with an acorn: sat up on its haunches, tufted ears, the acorn held in both hands at its mouth, and the great tail up its back and curled over at the top."""
    f = Figure()
    string(f, [P(-140.0, -84.0), P(-40.0, -92.0), P(60.0, -88.0), P(146.0, -66.0)], [32.0, 29.0, 24.0, 13.0], 0.95, "bough", step=11.0)
    b = P(8.0, -40.0) + RIGHT * 14.0
    way = W.unit(UP - RIGHT * 0.20)
    side = W.unit(np.cross(way, NEAR))
    shell(f, b, side, way, NEAR, 24.0, 38.0, 22.0, 9, 13, "body", thick=3.0)
    shell(f, b + P(6.0, -18.0, 14.0), RIGHT, UP, NEAR, 24.0, 20.0, 12.0, 6, 11, "haunch", thick=2.8)
    string(f, [b + P(4.0, -36.0, 16.0), b + P(-28.0, -38.0, 18.0)], [9.0, 7.0], 0.95, "foot", step=8.0)
    h = b + P(-22.0, 50.0)
    shell(f, h, W.unit(RIGHT + UP * 0.1), UP, NEAR, 20.0, 17.0, 15.0, 8, 15, "head", thick=2.6,
          skip=lambda p: math.hypot(float((p - h) @ RIGHT) + 5.0, float((p - h) @ UP) - 4.0) < 5.0)
    shell(f, h + P(-18.0, -6.0), RIGHT, UP, NEAR, 9.0, 8.0, 8.0, 4, 8, "snout", thick=2.6)
    for x, z in ((-3.0, 9.0), (13.0, -5.0)):                      # tufted ears
        for i in range(4):
            f.plate(h + P(x + 1.6 * i, (16.0 if x < 0 else 13.0) + 6.4 * i, z), NEAR, W.unit(UP + RIGHT * 0.24), ((11.0, 9.0, 5.0, 3.0)[i], 3.0, 7.0), "ear")
    for z in (-8.0, 10.0):                                       # both hands to the acorn
        string(f, [b + P(-16.0, 20.0, z), b + P(-34.0, 6.0, z * 1.2), b + P(-48.0, 18.0, z)], [10.0, 8.0, 6.0], 0.95, "arm", step=7.0)
    a = h + P(-34.0, -26.0)
    shell(f, a - UP * 7.0, RIGHT, UP, NEAR, 9.6, 14.0, 9.6, 5, 9, "acorn", thick=2.6)
    shell(f, a + UP * 4.0, RIGHT, UP, NEAR, 13.0, 9.0, 13.0, 4, 10, "cup", thick=3.6, lo=0.0, hi=0.55)
    f.plate(a + UP * 16.0, NEAR, UP, (4.0, 4.0, 8.0), "stalk")
    pts = [P(34.0, -70.0), P(70.0, -60.0), P(88.0, -4.0), P(76.0, 50.0), P(86.0, 92.0), P(118.0, 100.0), P(128.0, 76.0)]   # the tail
    m = 22
    for i in range(m):
        q = (i + 0.5) / m * (len(pts) - 1)
        j = min(len(pts) - 2, int(q))
        u = q - j
        g = [pts[max(0, j - 1)], pts[j], pts[j + 1], pts[min(len(pts) - 1, j + 2)]]
        p = 0.5 * (2 * g[1] + (g[2] - g[0]) * u + (2 * g[0] - 5 * g[1] + 4 * g[2] - g[3]) * u * u + (3 * g[1] - g[0] - 3 * g[2] + g[3]) * u ** 3)
        d = W.unit((g[2] - g[0]) * (1 - u) + (g[3] - g[1]) * u)
        o = np.cross(NEAR, d)
        half = 27.0 * math.sin(math.pi * (0.16 + 0.70 * (i + 0.5) / m)) ** 0.7
        for k in range(10):
            t = TAU * k / 10
            s = o * math.cos(t) + NEAR * math.sin(t) * 0.55
            f.plate(p + s * half * 0.72, W.unit(NEAR * (1.0 if math.sin(t) >= 0 else -1.0) + s * 0.4), W.unit(d + s * 0.85), (6.6, 3.0, half * 0.64), "tail")
    for at, v in ((P(-128.0, -80.0), UP * 0.8 - RIGHT * 0.5), (P(-96.0, -88.0), -UP + RIGHT * 0.1), (P(132.0, -70.0), -UP * 0.8 + RIGHT * 0.4)):
        v = W.unit(v)                                            # oak leaves, waisted three times
        s = np.cross(NEAR, v)
        for i in range(9):
            w = (5.0, 9.0, 6.0, 13.0, 8.0, 17.0, 10.0, 14.0, 7.0)[i]
            for e in (-1.0, 1.0):
                f.plate(at + v * (14.0 + 7.4 * i) + s * e * w * 0.52, W.unit(NEAR - s * e * 0.25), v, (w, 2.8, 6.9), "leaf")
    lit(f)
    return f.finish(36.0, heart=ROOM)


SPECIES = {
    "KoalaFork": (koala_fork, "a smooth trunk parting in two with a round big-eared animal asleep in the fork, and sickle leaves hanging about it",
        "Twenty hours a day, and still tired. Each element is its own plant."),
    "SlothBough": (sloth_bough, "a bough with a long shaggy animal slung under it by four long arms, turning a small face to look",
        "It will get there by Thursday. Each element is its own plant."),
    "SquirrelOak": (squirrel_oak, "an oak bough with a squirrel sat up on it, an acorn in both hands and its tail curled up its back",
        "It has already forgotten where the others are. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
