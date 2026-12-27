#!/usr/bin/env python3
"""Things that live in the ground or come out of it: a rabbit warren cut open, an acorn sprouting, a bowerbird's bower (FigureFlora).

    python3 Tools/Build/homely_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def turn(a):
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def shell(f, c, x, y, z, a, b, d, rows, m, part, thick=2.6, lo=0.0, hi=1.0, skip=None):
    """A closed skin round an egg: half sizes a along x, b along y, d along z; tiled in rows down the y axis."""
    for i in range(rows):
        t = math.pi * (lo + (hi - lo) * (i + 0.5) / rows)
        s, u = math.sin(t), math.cos(t)
        n = max(4, int(round(m * s ** 0.8)))
        for k in range(n):
            g = TAU * (k + 0.5 * (i % 2)) / n
            e = x * math.cos(g) * s * a + z * math.sin(g) * s * d
            p = c + e + y * u * b
            if skip and skip(p):
                continue
            o = W.unit(x * math.cos(g) * s / a + z * math.sin(g) * s / d + y * u / b)
            w = W.unit(z * math.cos(g) * d - x * math.sin(g) * a)
            wide = TAU / n * s * math.hypot(z.dot(w) * d, x.dot(w) * a)
            f.plate(p, o, np.cross(o, w), (max(2.0, wide * 0.94), thick, math.pi * (hi - lo) / rows * math.hypot(a * u, b * s) * 0.94), part)


def warren():
    """A rabbit warren cut open: a thick slab of earth with its front sliced clean, two holes at the top among the grass, tunnels running down from them to three rooms and joining up again, the crystal in the biggest room, a rabbit asleep in another, and a second one sitting up on the grass above."""
    f = Figure()
    n = W.unit(NEAR)
    P = lambda x, y, z=0.0: RIGHT * x + UP * y + n * z
    rooms = ((0.0, 0.0, 41.0, 33.0), (-84.0, -62.0, 40.0, 25.0), (82.0, -46.0, 33.0, 25.0))
    runs = (((-92.0, 92.0), (-78.0, 58.0), (-44.0, 36.0), (-22.0, 14.0)), ((62.0, 92.0), (64.0, 54.0), (46.0, 24.0), (22.0, 8.0)),
            ((-24.0, -12.0), (-46.0, -34.0), (-70.0, -52.0)), ((26.0, -10.0), (54.0, -28.0), (74.0, -42.0)),
            ((-62.0, -72.0), (-20.0, -84.0), (24.0, -80.0), (66.0, -54.0)))
    segs = [(np.array(a), np.array(b)) for r in runs for a, b in zip(r, r[1:])]

    def open_at(x, y):                                           # how far outside the dug part (negative inside)
        d = min((math.hypot(x - cx, y - cy) / math.hypot((x - cx) / rx, (y - cy) / ry) * (math.hypot((x - cx) / rx, (y - cy) / ry) - 1.0) if math.hypot(x - cx, y - cy) > 1 else -30.0) for cx, cy, rx, ry in rooms)
        q = np.array((x, y))
        for a, b in segs:
            t = min(1.0, max(0.0, float(np.dot(q - a, b - a) / np.dot(b - a, b - a))))
            d = min(d, float(np.linalg.norm(q - a - (b - a) * t)) - 12.0)
        return d
    top = lambda x: 78.0 + 5.0 * math.sin(x * 0.045 + 0.6)
    h = 11.6
    first = True
    for j in range(17):
        y = -108.0 + h * j
        for i in range(24):
            x = (i - 11.5) * h + (h * 0.5 if j % 2 else 0.0)
            if abs(x) > 136.0 + 4.0 * math.sin(j * 1.7) or y > top(x) or open_at(x, y) < h * 0.42:
                continue
            f.plate(P(x, y, 14.0 + 1.5 * math.sin(i * 2.1 + j)), n, UP, (h * 0.93, 5.0, h * 0.93), "earth", root=False)
    for y in np.arange(-108.0, 100.0, 7.0):                       # the walls of the dug part, going back into the ground
        for x in np.arange(-132.0, 133.0, 7.0):
            d = open_at(x, y)
            if -7.0 < d <= 0.0 and y < top(x) - 2.0:
                e = 2.0
                g = np.array((open_at(x + e, y) - open_at(x - e, y), open_at(x, y + e) - open_at(x, y - e)))
                m = float(np.linalg.norm(g))
                if m < 1.0:
                    continue
                g /= m
                near_heart = math.hypot(x, y) < 42.0
                f.plate(P(x - g[0] * d, y - g[1] * d, -7.0), RIGHT * g[0] + UP * g[1], n, (7.4, 2.6, 27.0), "wall", root=(near_heart and first))
                first = first and not near_heart
    for k in range(26):                                          # the turf along the top
        x = -140.0 + 280.0 * (k + 0.5) / 26
        if open_at(x, top(x)) > 1.0:
            f.plate(P(x, top(x) + 5.0, 6.0), W.unit(UP - RIGHT * 0.22 * math.cos(x * 0.045 + 0.6)), RIGHT, (30.0, 5.0, 10.2), "turf")
    for k in range(30):                                          # grass
        x = -134.0 + 268.0 * (k + 0.5) / 30
        if min(abs(x + 92.0), abs(x - 62.0)) < 15.0 or 0.0 < x < 38.0:
            continue
        for e in (-0.35, 0.0, 0.35):
            f.plate(P(x + e * 8.0, top(x) + 14.0, 4.0 + 8.0 * math.sin(k * 2.0)), n, W.unit(UP + RIGHT * (e + 0.12 * math.sin(k))), (3.0, 2.4, 15.0 + 4.0 * math.sin(k * 1.7)), "grass")

    def rabbit(at, s, e, up_ears):                                 # sitting, facing e
        shell(f, at, RIGHT, UP, n, 15.0 * s, 14.0 * s, 11.0 * s, 5, 10, "rabbit", thick=2.8)
        head = at + RIGHT * e * (15.0 if up_ears else 19.0) * s + UP * (14.0 if up_ears else -3.0) * s
        shell(f, head, RIGHT, UP, n, 8.6 * s, 7.4 * s, 7.0 * s, 4, 8, "rabbit", thick=2.6)
        for q in (-0.10, 0.30):
            o = W.unit(UP - RIGHT * e * (0.12 + q)) if up_ears else W.unit(-RIGHT * e + UP * (0.62 - q))
            for i, w in enumerate((4.2, 5.6, 4.6)):
                f.plate(head + o * (7.4 + 7.2 * i) * s + n * (q * 10.0 + (0.0 if up_ears else 9.0)), n, o, (w * s, 2.6, 7.6 * s), "ear")
        f.plate(at - RIGHT * e * 16.0 * s - UP * 4.0 * s, n, UP, (7.0 * s, 6.0, 7.0 * s), "scut")
        if up_ears:
            f.plate(at + RIGHT * e * 9.0 * s - UP * 12.0 * s, n, RIGHT, (4.6, 5.0, 14.0 * s), "paw")
    rabbit(P(16.0, top(16.0) + 21.0, 4.0), 1.15, 1.0, True)
    rabbit(P(-90.0, -72.0, 6.0), 1.0, 1.0, False)
    return f.finish(32.0, heart=ROOM)


def sprouting_acorn():
    """An acorn coming up: the nut standing in its scaly cup and split open down the front with the light inside, a long root out of the bottom of it with side roots, and out of the split a red-stemmed shoot with the first oak leaves, lobed all round."""
    f = Figure()
    n = W.unit(NEAR)
    lean = W.unit(UP + RIGHT * 0.55)                                 # from the point of the nut to the cup
    x = W.unit(np.cross(lean, n)); z = np.cross(x, lean)
    c = np.zeros(3)
    rows, m = 10, 18
    for i in range(rows):                                        # the nut
        u = -0.98 + 1.34 * (i + 0.5) / rows
        r = math.sqrt(max(0.02, 1.0 - u * u))
        k_ = max(5, int(round(m * r)))
        for k in range(k_):
            a = TAU * (k + 0.5 * (i % 2)) / k_
            d = x * math.cos(a) + z * math.sin(a)
            if abs(math.atan2(math.sin(a - 1.9), math.cos(a - 1.9))) < 0.30 * (1.0 - abs(u + 0.3)) + 0.05:
                continue                                         # the split
            p = c + d * r * 45.0 + lean * u * 62.0
            f.plate(p, W.unit(d * r / 45.0 + lean * u / 62.0), W.unit(lean * r - d * u), (TAU * r * 45.0 / k_ * 0.94, 3.4, 62.0 * 1.34 / rows / max(0.45, r) * 0.93), "nut", root=(i == 5 and k == 0))
    f.plate(c - lean * 66.0, n, lean, (5.0, 5.0, 12.0), "nut")
    for i in range(6):                                           # the cup, scales overlapping
        u = 0.30 + 0.70 * i / 5.6
        r = math.sqrt(max(0.0, 1.0 - (u * 0.97) ** 2))
        k_ = max(5, int(round(20 * r + 1)))
        for k in range(k_):
            a = TAU * (k + 0.5 * (i % 2)) / k_
            d = x * math.cos(a) + z * math.sin(a)
            nn = W.unit(d * r + lean * u)
            f.plate(c + d * r * 53.0 + lean * (4.0 + u * 58.0), W.unit(nn - lean * 0.35), W.unit(lean * r - d * u), (TAU * r * 53.0 / k_ * 0.86, 5.2, 13.0), "cup")
    string(f, [c + lean * 60.0, c + lean * 84.0 + RIGHT * 3.0], [8.0, 7.0], 0.95, "stalk")
    tip = c - lean * 62.0
    root = string(f, [tip, tip - UP * 26.0 - RIGHT * 4.0, tip - UP * 64.0 + RIGHT * 6.0, tip - UP * 112.0 - RIGHT * 2.0], [10.0, 9.0, 6.4, 3.4], 0.95, "root")
    for i, e, L in ((3, -1, 40.0), (5, 1, 46.0), (7, -1, 34.0), (9, 1, 28.0)):
        if i < len(root):
            o = W.unit(RIGHT * e - UP * 0.5 + NEAR * 0.2 * e)
            string(f, [root[i], root[i] + o * L * 0.5, root[i] + o * L - UP * 9.0], [4.4, 3.6, 2.6], 0.9, "root")
    s0 = tip + RIGHT * -4.0 + UP * 4.0
    shoot = string(f, [s0, s0 - RIGHT * 28.0 + UP * 14.0, s0 - RIGHT * 48.0 + UP * 62.0, s0 - RIGHT * 44.0 + UP * 128.0, s0 - RIGHT * 36.0 + UP * 176.0], [9.0, 8.0, 7.0, 6.0, 5.0], 0.95, "shoot")

    def leaf(b, o, L, wide, face):
        o = W.unit(o)
        nn = W.unit(face - o * float(np.dot(face, o)))
        w = np.cross(nn, o)
        string(f, [b, b + o * 9.0], [4.0, 4.0], 0.9, "stem", step=7.0)
        R = 13
        for r in range(R):
            q = (r + 0.5) / R
            body = math.sin(math.pi * (0.10 + 0.84 * q)) ** 0.8 * (0.62 + 0.5 * q)
            half = wide * body * (1.0 if math.sin(q * TAU * 3.4 - 0.6) > -0.1 else 0.56)
            bend = o * (9.0 + L * q) - nn * 16.0 * q * q
            f.plate(b + bend, W.unit(nn + o * 0.25 * q), o, (3.6, 4.2, L / R * 0.97), "rib")
            for e in (-1.0, 1.0):
                kk = max(1, int(round(half / 11.0)))
                for k in range(kk):
                    X = (k + 0.5) / kk * half + 2.0
                    f.plate(b + bend + w * e * X + o * X * 0.22 + nn * X * 0.18, W.unit(nn - w * e * 0.22), W.unit(o + w * e * 0.2), (half / kk * 0.94, 2.6, L / R * 0.95), "leaf")
    t = shoot[-1]
    leaf(t, UP * 0.55 + RIGHT * 1.0, 86.0, 32.0, NEAR * 0.85 + UP * 0.5)
    leaf(shoot[-3], UP * 0.45 - RIGHT * 1.0, 80.0, 30.0, NEAR * 0.85 + UP * 0.5)
    leaf(t, UP * 1.0 - RIGHT * 0.16, 74.0, 27.0, NEAR)
    return f.finish(32.0, heart=ROOM)


def bower():
    """A bowerbird's bower: two walls of thin upright sticks that lean in and nearly meet overhead, an avenue between them just wide enough for a bird, a mat of sticks under it, and in front of the door his collection, round berries, shells and flower heads laid out on the ground, with the bird himself bowing to it, one berry in his bill."""
    f = Figure()
    ax = W.unit(NEAR * 0.97 + RIGHT * 0.24)                          # along the avenue, toward the door
    s = W.unit(np.cross(UP, ax)); s = s if float(np.dot(s, RIGHT)) > 0 else -s
    g = -62.0
    c = ax * -12.0
    for e in (-1.0, 1.0):
        for j in range(2):
            for i in range(15):
                q = (i + 0.5 * (j % 2)) / 14.5 * 2.0 - 1.0
                b = c + ax * q * 62.0 + s * e * (43.0 + 8.0 * j) + UP * g
                H = 150.0 - 11.0 * j + 12.0 * math.sin(i * 2.3 + j + e)
                sway = 0.10 * math.sin(i * 1.7 + j * 2.0 + e)
                pts = [b, b + UP * H * 0.36 + s * e * 5.0 + ax * sway * 20.0, b + UP * H * 0.72 - s * e * 6.0 + ax * sway * 60.0, b + UP * H - s * e * (31.0 + 5.0 * j) + ax * sway * 110.0]
                string(f, pts, [5.0, 4.8, 4.4, 3.2], 0.95, "stick", step=25.0, root=(i == 7 and j == 0 and e < 0))
    for k in range(56):                                          # the mat
        a = k * W.GOLDEN
        r = math.sqrt((k + 0.5) / 56)
        p = c + ax * (r * math.cos(a) * 112.0 + 20.0) + s * r * math.sin(a) * (82.0 if math.cos(a) < 0.3 else 62.0) + UP * (g - 3.0 + (k % 3))
        o = W.unit(ax * math.cos(k * 1.9) + s * math.sin(k * 1.9))
        f.plate(p, UP, o, (4.4, 4.0, 27.0), "mat")
    front = c + ax * 104.0 + s * 22.0 + UP * g
    for k in range(8):                                          # the collection
        a = k * W.GOLDEN
        r = 46.0 * math.sqrt((k + 0.6) / 8)
        p = front + ax * r * math.cos(a) * 0.7 + s * (r * math.sin(a) * 1.15) + UP * 6.0
        if k % 3 == 2:
            for i in range(5):
                o = s * math.cos(TAU * i / 5) + ax * math.sin(TAU * i / 5)
                f.plate(p + o * 6.0 - UP * 2.0, W.unit(UP - o * 0.4), o, (6.0, 2.6, 8.0), "blossom")
        else:
            shell(f, p, s, UP, ax, 8.0, 7.4, 8.0, 3, 6, "berry", thick=2.4)
    b = front - s * 160.0 - ax * 44.0 + UP * 34.0                    # the bird, facing the hoard
    d = W.unit(s + UP * 0.25)
    shell(f, b, d, np.cross(ax, d) * (1.0 if np.cross(ax, d)[1] > 0 else -1.0), ax, 25.0, 13.0, 12.0, 5, 11, "bird", thick=3.0)
    h = b + d * 27.0 + UP * 7.0
    shell(f, h, d, UP, ax, 10.0, 9.0, 8.6, 4, 8, "bird", thick=2.6)
    f.plate(h + d * 14.0 - UP * 2.0, ax, W.unit(d - UP * 0.2), (5.0, 5.0, 10.0), "bill")
    shell(f, h + d * 23.0 - UP * 4.0, s, UP, ax, 5.4, 5.4, 5.4, 3, 6, "berry", thick=2.4)
    for k in (-1, 0, 1):
        for i in range(3):
            f.plate(b - d * (26.0 + 9.0 * i) + UP * (5.0 + 3.6 * i) + ax * k * (3.0 + 2.0 * i), W.unit(UP + d * 0.4), W.unit(-d + UP * 0.4 + ax * k * 0.25), (6.0, 2.8, 10.0), "tail")
    for k in (-1.0, 1.0):
        string(f, [b - UP * 12.0 + ax * k * 5.0, b - UP * 32.0 + ax * k * 5.0 + s * 2.0], [3.4, 3.2], 0.9, "leg", step=6.0)
    return f.finish(32.0, heart=ROOM)


SPECIES = {
    "Warren": (warren, "a slab of earth sliced open to show the tunnels and rooms of a rabbit warren, one rabbit asleep below and one up on the grass",
        "There is always a second way out. Each element is its own plant."),
    "SproutingAcorn": (sprouting_acorn, "an acorn split open, a root going down and a shoot with the first oak leaves going up",
        "Give it three hundred years. Each element is its own plant."),
    "Bower": (bower, "two leaning walls of upright sticks with an avenue between, a hoard of berries at the door and a bird bowing to it",
        "Swept twice this morning. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
