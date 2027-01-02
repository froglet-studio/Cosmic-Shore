#!/usr/bin/env python3
"""Lessons on a wall: four grains, four teeth, four spiders' webs."""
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


def cut(f, side, part, deep=8.0, step=4.7, holes=(), thin=2.8):
    """A shape filled with square tiles on both faces, fatter in the middle, open wherever one of holes(x, y) says so."""
    def within(x, y):
        c, j = False, len(side) - 1
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                c = not c
            j = i
        return c
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = (max(xs) - min(xs)) / 2 + step, (max(ys) - min(ys)) / 2 + step
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (k + 0.5)
            if not within(x, y) or any(h(x, y) for h in holes):
                continue
            z = thin + deep * max(0.0, 1.0 - ((x - mx) / rx) ** 2) * max(0.0, 1.0 - ((y - my) / ry) ** 2)
            for g in (-1.0, 1.0):
                f.plate(at(x, y, z * g), W.unit(NEAR * g + RIGHT * (x - mx) * 0.006 + UP * (y - my) * 0.006), UP, (step * 0.94, 2.6, step * 0.94), part)


def edge(f, side, part, wide=5.0, deep=7.0):
    """A bright bar along every side of an outline, so that a tiled shape has a clean edge."""
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 9.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(at(x1 - x0, y1 - y0)), (wide, deep, L / n * 0.94), part)


def inner(side, by):
    """The outline drawn in by a little, towards the middle of what is near it."""
    out = []
    n = len(side)
    turn = 1.0 if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1])) > 0 else -1.0
    for i in range(n):
        (a, b), (c, d), (e, g) = side[i - 1], side[i], side[(i + 1) % n]
        u = (c - a, d - b), (e - c, g - d)
        v = [(-q * turn / math.hypot(p, q), p * turn / math.hypot(p, q)) for p, q in u]
        m = (v[0][0] + v[1][0], v[0][1] + v[1][1])
        k = max(0.6, 1.0 + v[0][0] * v[1][0] + v[0][1] * v[1][1])
        out.append((c + m[0] / k * by, d + m[1] / k * by))
    return out


def four_grains():
    """Four ears of grain side by side: wheat with fat bare kernels packed four square, barley with a sheaf of hairs twice its own length, a cob of maize with its husks peeled down, and rice bowed over in loose hanging strings."""
    f = Figure()

    def grain(o, d, L, r, part):
        """One kernel: a small closed almond along d."""
        e = W.unit(np.cross(d, NEAR + RIGHT * 0.01))
        shell(f, o, d, e, np.cross(d, e), L / 2, r, r, 3, 5, part, thick=2.4)

    def straw(way, wide=5.0):
        string(f, way, [wide] * len(way), 0.95, "straw", step=8.0)

    def blade(way, wide):
        string(f, way, [wide * k for k in (0.7, 1.0, 0.8, 0.3)], 0.3, "blade", step=7.0)
    # wheat
    x = -92.0
    straw([at(x, -112.0), at(x + 2.0, -60.0), at(x, -6.0)])
    blade([at(x, -84.0), at(x - 14.0, -58.0, 4.0), at(x - 25.0, -58.0, 6.0), at(x - 34.0, -78.0, 6.0)], 9.0)
    for i in range(8):
        for g in (-1.0, 1.0):
            for h in (-1.0, 1.0):
                k = 1.0 - 0.05 * max(0, i - 4) ** 1.5
                y = 2.0 + 13.6 * i + (6.6 if h > 0 else 0.0)
                grain(at(x + g * 9.0 * k, y, h * 6.4), W.unit(UP + RIGHT * g * 0.44), 17.0, 5.6 * k, "wheat")
        for h in (-1.0, 1.0):
            grain(at(x, 5.0 + 13.6 * i, h * 9.6), W.unit(UP + NEAR * h * 0.3), 14.0, 4.6, "wheat")
    grain(at(x, 114.0), UP, 16.0, 5.0, "wheat")
    # barley
    x = -33.0
    straw([at(x, -112.0), at(x - 3.0, -66.0), at(x, -30.0)])
    blade([at(x, -90.0), at(x + 12.0, -66.0, 4.0), at(x + 21.0, -66.0, 6.0), at(x + 28.0, -84.0, 6.0)], 8.0)
    for i in range(7):
        for g in (-1.0, 1.0):
            y = -26.0 + 11.4 * i + 5.4 * (g > 0)
            d = W.unit(UP + RIGHT * g * 0.30)
            grain(at(x + g * 6.4, y), d, 15.0, 4.8, "barley")
            r = at(x + g * 8.0, y + 9.0)
            u = W.unit(UP + RIGHT * g * (0.30 - 0.026 * i))
            string(f, [r, r + u * 34.0, r + u * 70.0], [2.6, 2.2, 1.6], 0.9, "hair", step=11.0)
        for h in (-1.0, 1.0):
            grain(at(x, -22.0 + 11.4 * i, h * 7.0), W.unit(UP + NEAR * h * 0.2), 12.0, 4.0, "barley")
    # maize
    x = 32.0
    straw([at(x, -112.0), at(x, -84.0)], 9.0)
    m = 12
    for i in range(20):
        y = -46.0 + 7.8 * i
        r = 17.0 * math.sqrt(max(0.05, 1.0 - max(0.0, (y - 20.0) / 88.0) ** 2))
        n = m if i < 17 else 8
        for k in range(n):
            a = TAU * k / n
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(x, y) + u * r, W.unit(u + UP * (0.0 if i < 14 else 0.3)), UP, (TAU * r / n * 0.70, 6.0, 5.4), "maize")
    for a, w in ((0.15, 1.0), (math.pi - 0.15, 1.0), (1.35, 0.9), (4.6, 0.9)):
        u = RIGHT * math.cos(a) + NEAR * math.sin(a)
        way = [at(x, -84.0) + u * 6.0, at(x, -58.0) + u * 19.0, at(x, -34.0) + u * 27.0, at(x, -44.0) + u * 38.0, at(x, -70.0) + u * 42.0]
        e = W.unit(np.cross(u, UP))
        for s in (-1.0, 1.0):
            string(f, [p + e * s * 5.4 * k for p, k in zip(way, (0.6, 1.0, 1.0, 0.8, 0.4))], [8.0 * w, 10.0 * w, 10.0 * w, 8.0 * w, 4.0], 0.26, "husk", step=7.4)
    # rice
    x = 86.0
    arch = [at(x - 4.0, -112.0), at(x - 6.0, -50.0), at(x - 4.0, 20.0), at(x + 4.0, 66.0), at(x + 20.0, 82.0), at(x + 38.0, 66.0), at(x + 46.0, 30.0)]
    straw(arch, 4.4)
    blade([at(x - 5.0, -80.0), at(x - 18.0, -40.0, 4.0), at(x - 20.0, 0.0, 6.0), at(x - 16.0, 34.0, 6.0)], 8.0)
    for j, (px, py, L) in enumerate(((6.0, 70.0, 4), (20.0, 82.0, 6), (33.0, 72.0, 7), (46.0, 30.0, 5))):
        z = (-9.0, 9.0)[j % 2]
        top = at(x + px, py)
        foot = at(x + px + 3.0, py - 16.0 * L, z * 0.6)
        string(f, [top, (top + foot) / 2 + RIGHT * 3.0 + NEAR * z * 0.4, foot], [2.4, 2.2, 1.8], 0.9, "thread", step=8.0)
        for i in range(L):
            q = (i + 0.7) / L
            p = top + (foot - top) * q + RIGHT * 3.0 * math.sin(math.pi * q)
            for g in (-1.0, 1.0):
                grain(p + RIGHT * g * 5.4 - UP * 3.0 * g, W.unit(-UP + RIGHT * g * 0.5), 12.5, 3.4, "rice")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_teeth():
    """Four teeth, two above two: a shark's saw-edged triangle on its forked root, a snake's long hollow fang with a drop at its tip, a man's own grinder with four low points and two roots, and an elephant's great slab ridged across like a washboard."""
    f = Figure()
    # shark's
    side = [(-104.0, 78.0), (-108.0, 98.0), (-96.0, 108.0), (-76.0, 98.0), (-62.0, 95.0), (-48.0, 98.0), (-28.0, 108.0), (-16.0, 98.0), (-20.0, 78.0), (-28.0, 66.0), (-38.0, 46.0), (-52.0, 20.0), (-60.0, 6.0), (-64.0, 6.0), (-74.0, 20.0), (-88.0, 46.0), (-96.0, 66.0)]
    edge(f, side, "edge")
    cut(f, inner(side, 4.6), "shark", deep=8.0, step=4.7, holes=(lambda x, y: abs(y - 78.0 - 7.0 * (1.0 - ((x + 62.0) / 40.0) ** 2)) < 2.6,))
    for g in (-1.0, 1.0):                                        # its saw
        for k in range(9):
            q = (k + 0.5) / 9
            p = at(-62.0 + g * (10.0 + 36.0 * q), 11.0 + 66.0 * q)
            f.plate(p, NEAR, W.unit(RIGHT * g * 0.9 + UP * 0.5), (4.0, 4.0, 7.4), "saw")
    # snake's fang
    way = [at(32.0, 108.0), at(50.0, 94.0), at(64.0, 72.0), at(68.0, 48.0), at(62.0, 28.0)]
    hose(f, way, 14.0, 2.6, 17, "fang", around=11)
    shell(f, at(30.0, 108.0), W.unit(RIGHT * -0.7 + UP * 0.7), W.unit(RIGHT + UP), NEAR, 12.0, 20.0, 18.0, 6, 14, "gum", thick=3.0)
    shell(f, at(59.0, 9.0), UP, RIGHT, NEAR, 7.4, 5.4, 5.4, 4, 8, "drop", thick=2.6, skip=None)
    for k in range(3):
        f.plate(at(60.0, 19.6 + 2.6 * k), NEAR, UP, (2.4 + 0.2 * k, 2.4, 2.2), "drop")
    # a man's
    side = [(-94.0, -20.0), (-88.0, -10.0), (-80.0, -9.0), (-72.0, -15.0), (-64.0, -9.0), (-56.0, -9.0), (-48.0, -15.0), (-40.0, -9.0), (-32.0, -10.0), (-26.0, -20.0), (-26.0, -38.0), (-34.0, -56.0), (-34.0, -78.0), (-40.0, -104.0), (-47.0, -106.0), (-52.0, -84.0), (-60.0, -66.0), (-68.0, -84.0), (-73.0, -106.0), (-80.0, -104.0), (-86.0, -78.0), (-86.0, -56.0), (-94.0, -38.0)]
    edge(f, side, "edge")
    cut(f, inner(side, 4.6), "grinder", deep=12.0, step=4.7, holes=(lambda x, y: abs(y + 52.0 - 5.0 * math.cos((x + 60.0) / 11.0)) < 2.6,))
    # an elephant's: a long solid block tipped towards you, its top crossed by standing loops, its roots below
    up = W.unit(UP * 0.80 + NEAR * 0.60)
    out = W.unit(np.cross(RIGHT, up))
    if float(out @ NEAR) < 0:
        out = -out
    o = at(62.0, -58.0)
    A, B = 47.0, 21.0                                            # half its length and its breadth
    rim = lambda x: B * math.sqrt(max(0.0, 1.0 - (abs(x) / (A + 2.0)) ** 3.2))
    for i in range(9):
        x = -40.0 + 10.0 * i
        b = rim(x) - 2.0
        n = max(2, int(b * 2 / 6.6))
        for s in (-1.0, 1.0):
            for k in range(n):
                w = -b + 2 * b * (k + 0.5) / n
                f.plate(o + RIGHT * (x + s * 2.5 + 1.3 * math.sin(w * 0.35)) + out * w + up * 3.4, up, out, (2.6, 7.0, 2 * b / n * 0.94), "ridge")
    n = 30
    for j in range(5):                                           # its sides
        for k in range(n):
            a = TAU * (k + 0.5 * (j % 2)) / n
            c, s = math.cos(a), math.sin(a)
            x, w = A * abs(c) ** 0.7 * (1 if c > 0 else -1), B * abs(s) ** 0.7 * (1 if s > 0 else -1)
            g = 1.0 - 0.03 * j * j
            f.plate(o + RIGHT * x * g + out * w * g - up * (4.0 + 6.6 * j), W.unit(RIGHT * x / A ** 1.6 * 3 + out * w / B ** 1.6 * 3), up, (6.8, 3.0, 6.2), "slab")
    for x in (-32.0, -12.0, 10.0, 32.0):
        for s in (-1.0, 1.0):
            r0 = o + RIGHT * x + out * 7.0 * s - up * 37.0
            string(f, [r0, r0 - up * 8.0 - RIGHT * 2.0, r0 - up * 17.0 - RIGHT * 5.0], [9.0, 7.0, 4.0], 0.8, "root", step=6.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_webs():
    """Four spiders' webs, two above two, the maker on each: a wheel, a funnel with a dark mouth on a sheet, a three-cornered kite pulled tight from one corner, and a hammock slung under a tangle of threads."""
    f = Figure()

    def line(p, q, w=2.2, part="silk", step=9.0):
        string(f, [p, (p + q) / 2, q], [w, w, w], 0.95, part, step=step)

    def spider(o, d, r, face=NEAR):
        """o its middle, d the way its head points, on a face."""
        e = W.unit(np.cross(face, d))
        n = np.cross(d, e)
        shell(f, o - d * r * 0.9, d, e, n, r * 1.15, r * 0.9, r * 0.8, 6, 11, "belly", thick=2.6)
        shell(f, o + d * r * 0.7, d, e, n, r * 0.62, r * 0.56, r * 0.5, 4, 8, "spider", thick=2.6)
        for g in (-1.0, 1.0):
            for k, a in enumerate((0.5, 1.15, 1.95, 2.6)):
                v = d * math.cos(a) + e * g * math.sin(a)
                L = r * (2.6, 2.0, 2.0, 2.7)[k]
                string(f, [o + d * r * 0.5 + v * r * 0.5, o + v * L * 0.62 + n * r * 0.9, o + v * L + n * 1.0], [3.4, 3.0, 2.2], 0.9, "leg", step=5.4)
    # the wheel
    c = at(-60.0, 58.0)
    ends = []
    m = 16
    for k in range(m):
        a = TAU * k / m + 0.1
        R = 48.0 + 5.0 * math.cos(3 * a)
        u = RIGHT * math.cos(a) + UP * math.sin(a)
        ends.append((u, R))
        line(c + u * 11.0, c + u * R, 2.0, "spoke", 9.4)
    for j in range(6):
        r = 0.34 + 0.115 * j
        for k in range(m):
            (u, R), (v, S) = ends[k], ends[(k + 1) % m]
            p, q = c + u * R * r, c + v * S * r
            mid = (p + q) / 2 - W.unit((p + q) / 2 - c) * 1.2
            f.plate(mid, NEAR, W.unit(q - p), (2.0, 2.0, float(np.linalg.norm(q - p)) * 0.86), "round")
    spider(c + NEAR * 5.0, -UP, 8.6)
    # the funnel: a sheet that runs down into a tube, seen from in front and above
    c = at(58.0, 56.0)
    ax = W.unit(NEAR * 0.86 + UP * 0.24 - RIGHT * 0.2)
    e = W.unit(np.cross(UP, ax))
    n = np.cross(ax, e)
    for k in range(14):
        a = TAU * k / 14
        u = e * math.cos(a) + n * math.sin(a)
        pts = [c + u * (13.0 + 38.0 * q ** 1.7) + ax * (-33.0 + 40.0 * q ** 0.55) for q in (0.0, 0.2, 0.45, 0.7, 1.0)]
        string(f, pts, [2.2] * 5, 0.9, "spoke", step=8.4)
    for i in range(9):
        q = i / 8.0
        r = 13.0 + 38.0 * q ** 1.7
        z = -34.0 + 40.0 * q ** 0.55
        k2 = 14
        for k in range(k2):
            a = TAU * (k + 0.5) / k2
            u = e * math.cos(a) + n * math.sin(a)
            f.plate(c + u * r + ax * z, W.unit(ax * (0.2 + q) - u * (1.2 - q)), W.unit(np.cross(ax, u)), (2.2, 2.0, max(2.4, TAU * r / k2 - 3.4)), "round")
    spider(c + ax * -6.0 - n * 4.0, W.unit(ax - n * 0.4), 7.6, face=W.unit(n + ax * 0.5))
    # the kite
    tip = at(-104.0, -58.0)
    rays = [at(-16.0, -14.0), at(-12.0, -42.0), at(-12.0, -72.0), at(-16.0, -100.0)]
    for r in rays:
        line(tip + (r - tip) * 0.16, r, 2.4, "spoke", 9.4)
    line(tip - RIGHT * 14.0, tip + RIGHT * 10.0, 3.0, "spoke", 6.0)
    for j in range(9):
        q = 0.30 + 0.083 * j
        for a, b in zip(rays, rays[1:]):
            p, s = tip + (a - tip) * q, tip + (b - tip) * q
            L = float(np.linalg.norm(s - p))
            k2 = max(1, int(L / 13.0))
            for k in range(k2):
                f.plate(p + (s - p) * (k + 0.5) / k2, NEAR, W.unit(s - p), (2.2, 2.0, L / k2 * 0.84), "round")
    spider(tip + RIGHT * 4.0 + NEAR * 4.0, RIGHT, 6.8)
    # the hammock
    c = at(58.0, -74.0)
    for i in range(8):
        r = 7.0 + 6.4 * i
        k2 = max(6, int(TAU * r / 11.0))
        for k in range(k2):
            a = TAU * (k + 0.5 * (i % 2)) / k2
            u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.62
            f.plate(c + u * r + UP * (0.0066 * r * r), UP, W.unit(-RIGHT * math.sin(a) + NEAR * math.cos(a) * 0.62), (2.4, 2.0, TAU * r / k2 * 0.72), "sheet")
    for k in range(12):
        a = TAU * k / 12 + 0.2
        u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.62
        string(f, [c + u * r + UP * 0.0066 * r * r for r in (8.0, 24.0, 38.0, 52.0)], [2.0] * 4, 0.9, "spoke", step=9.0)
        line(c + u * 50.0 + UP * 17.0, c + u * (22.0 + 12.0 * (k % 3)) + UP * (52.0 + 7.0 * (k % 2)), 2.0, "tangle", 9.0)
        line(c + u * (24.0 + 6.0 * (k % 2)) + UP * 6.0, c + (RIGHT * math.cos(a + 1.3) + NEAR * math.sin(a + 1.3) * 0.62) * 36.0 + UP * 50.0, 2.0, "tangle", 9.0)
    spider(c - UP * 5.0, RIGHT, 7.6, face=-UP)
    for x in (2.0, 114.0):                                       # what the webs hang on
        string(f, [at(x, 114.0), at(x + 2.0, 40.0), at(x - 2.0, -40.0), at(x, -112.0)], [5.0, 6.0, 6.0, 5.0], 0.9, "twig", step=8.0)
    string(f, [at(-118.0, 114.0), at(-115.0, 40.0), at(-119.0, -40.0), at(-116.0, -112.0)], [5.0, 6.0, 6.0, 5.0], 0.9, "twig", step=8.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourGrains": (four_grains, "Four ears of grain: wheat, barley with its long hairs, a cob of maize with the husk peeled down, and rice bowed over", "Four grasses that talked people into carrying them round the world. Each element is its own plant."),
    "FourTeeth": (four_teeth, "Four teeth: a shark's saw, a snake's hollow fang with its drop, a man's grinder and an elephant's ridged slab", "One to slice, one to sting, one to chew and one to mill. None of them is yours, you hope. Each element is its own plant."),
    "FourWebs": (four_webs, "Four spiders' webs with the maker on each: a wheel, a funnel, a kite and a hammock", "Four ways to wait for supper. The wheel gets all the pictures. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
