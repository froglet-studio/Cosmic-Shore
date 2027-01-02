#!/usr/bin/env python3
"""A river in loops with a cut-off lake, the eye in section, a backbone and one plate of the earth diving under another (FigureFlora).

    python3 Tools/Build/atlas_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from small_figures import cord
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def block_axes(lean):
    """Across, up and toward you, for a block of land tipped so that its top shows."""
    ahead = W.unit(B * 0.94 + UP * lean)
    x = W.unit(A - ahead * float(A @ ahead))
    up = np.cross(ahead, x)
    return x, up if float(up @ UP) > 0 else -up, ahead


def upright():
    """Right, up and toward you, for a flat picture that faces you."""
    F = W.unit(NEAR * 0.97 + UP * 0.10)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    return X, Y if float(Y @ UP) > 0 else -Y, F


def river_loops():
    """A river that has all day: a flat square of land with one broad river swinging across it in great loops, and beside one of them a bent lake where the river used to go before it cut the corner. The crystal hangs over the inside of the middle loop."""
    f = Figure()
    x, up, ahead = block_axes(-0.72)
    ground = -21.0

    def way(v):          # a river's own curve: its heading swings evenly
        return v
    pts, a0 = [], 1.92
    p = np.array([0.0, 0.0])
    n = 1400
    for i in range(n):
        th = a0 * math.cos(TAU * (i / n) * 2.0 - math.pi / 2)
        p = p + np.array([math.cos(th), math.sin(th)]) * 0.42
        pts.append(p.copy())
    pts = np.array(pts)
    pts -= (pts.max(0) + pts.min(0)) / 2
    pts *= np.array([150.0 / (pts[:, 0].max() - pts[:, 0].min()), 78.0 / (pts[:, 1].max() - pts[:, 1].min())])
    ends = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    lake_c, lake_r = np.array([53.0, 45.0]), 16.0
    lake = np.array([lake_c + lake_r * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(math.radians(-35), math.radians(215), 200)])

    def lay(line, wide, part):
        e = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        m = round(e[-1] / 9.0)
        for i in range(m):
            k0, k, k1 = (min(len(line) - 1, int(np.searchsorted(e, e[-1] * (i + q) / m))) for q in (0.05, 0.5, 0.95))
            d = line[k1] - line[k0]
            d = d / np.linalg.norm(d)
            al = x * d[0] + ahead * d[1]
            for s in (-0.5, 0.5):
                o = np.array([-d[1], d[0]]) * wide * s
                f.plate(x * (line[k][0] + o[0]) + ahead * (line[k][1] + o[1]) + up * (ground - 3.0), up, al, (wide * 0.82, 2.4, e[-1] / m * 0.92), part)
    s = 6.4
    first = True
    dry = {}
    for i in range(27):
        for j in range(21):
            q = np.array([-86.0 + s * (i + 0.5), -62.0 + s * (j + 0.5)])
            if np.linalg.norm(pts - q, axis=1).min() >= 9.4 and np.linalg.norm(lake - q, axis=1).min() >= 6.6:
                dry[i, j] = q
    for (i, j), q in dry.items():
        if sum((i + a, j + b) in dry for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2:          # no lone tiles
            c = x * q[0] + ahead * q[1] + up * (ground + 1.6)
            near = first and float(np.linalg.norm(c)) < 38.0
            f.plate(c, up, x, (s * 0.94, 5.0, s * 0.94), "land", root=near)
            first = first and not near

    def tree(u, v, tall):
        foot = x * u + ahead * v + up * (ground + 4.0)
        f.plate(foot + up * 3.2, x, up, (2.4, 2.4, 5.6), "trunk")
        for k, w in enumerate((9.6, 6.8, 3.8)):
            f.plate(foot + up * (7.6 + 4.4 * k) * tall, up, x, (w, 3.6 * tall, w), "pine")
    for u, v, tall in ((-79, 40, 1.0), (-71, 53, 1.2), (-80, -20, 1.1), (-52, 24, 1.0), (-28, 55, 1.2), (-15, 50, 0.9), (-2, 58, 1.1), (-3, -14, 1.0), (24, -52, 1.1),
                       (45, 12, 1.0), (54, 4, 0.9), (78, -6, 1.1), (72, 10, 1.2), (80, 30, 1.0), (-28, -52, 1.0), (82, 56, 1.1)):
        q = np.array([float(u), float(v)])
        if np.linalg.norm(pts - q, axis=1).min() > 11.0 and np.linalg.norm(lake - q, axis=1).min() > 8.0:
            tree(u, v, tall)
    lay(pts, 7.4, "river")
    lay(lake, 5.0, "old river")
    return f.finish(13.0, heart=ROOM)


def cut_eye():
    """The eye, cut through and seen from the side: a round wall, a clear bulge at the front, a lens like a lentil hung behind the gap in a dark ring, and a thick cord leaving at the back. The back half of the ball stands behind it in thin hoops. The crystal is in the middle, where everything is upside down."""
    f = Figure()
    X, Y, F = upright()
    r = 66.0

    def arc(c, rr, a, b, wide, thick, part, z=0.0, step=8.6, squash=1.0):
        m = max(2, round(abs(b - a) * rr / step))
        for i in range(m):
            t = a + (b - a) * (i + 0.5) / m
            o = X * math.cos(t) * squash + Y * math.sin(t)
            d = W.unit(-X * math.sin(t) * squash + Y * math.cos(t))
            p = c + o * rr + F * z
            f.plate(p, F, d, (wide, thick, abs(b - a) * rr / m * 0.96), part)
    gap = 0.50          # half the opening at the front, which looks left
    arc(X * 0.0, r, -math.pi + gap, math.pi - gap, 6.6, 7.0, "white")
    arc(X * 0.0, r - 8.4, -math.pi + gap + 0.55, math.pi - gap - 0.55, 4.0, 5.0, "retina", step=8.0)
    arc(X * -45.0, 38.0, math.pi - 1.14, math.pi + 1.14, 5.0, 6.0, "cornea", step=8.0)
    for s in (1.0, -1.0):          # the coloured ring, seen as two short bars with the pupil between them
        for k in range(2):
            f.plate(X * -53.0 + Y * s * (15.0 + 8.6 * k), F, Y, (4.6, 9.0, 8.2), "iris")
    lens = X * -37.0
    for i in range(18):
        a = (i + 0.5) * TAU / 18
        p = lens + X * 10.5 * math.cos(a) + Y * 24.0 * math.sin(a)
        d = W.unit(-X * 10.5 * math.sin(a) + Y * 24.0 * math.cos(a))
        f.plate(p, F, d, (3.6, 6.0, 7.6), "lens", root=(i == 0))
    for s in (1.0, -1.0):
        for k in range(3):
            f.plate(lens + Y * s * (28.0 + 7.4 * k) + X * (-1.5 * k), F, Y, (2.6, 2.6, 6.6), "threads")
    for i in range(5):          # the cord
        for s in (1.0, -1.0):
            f.plate(X * (r + 7.0 + 9.0 * i) + Y * (s * 5.4 - 6.0 - 1.4 * i * i * 0.5), F, W.unit(X - Y * 0.10 * (i + 1)), (7.0, 9.0, 8.8), "cord")
    for z in (0.33, 0.62, 0.86):          # the far half of the ball, in hoops
        rr = r * math.sqrt(1 - z * z)
        arc(X * 0.0, rr, -math.pi + gap * r / rr if z < 0.6 else -math.pi, math.pi - gap * r / rr if z < 0.6 else math.pi, 3.4, 3.0, "far wall", z=-r * z, step=9.4)
    for t in (0.0, 0.9, -0.9, 1.9, -1.9):          # and the ribs that tie them
        o = X * math.cos(t) + Y * math.sin(t)
        for k in range(1, 11):
            b = math.radians(8.2 * k)
            f.plate((o * math.cos(b) - F * math.sin(b)) * r, W.unit(o * math.cos(b) - F * math.sin(b)), W.unit(-o * math.sin(b) - F * math.cos(b)), (3.0, 3.0, 8.0), "far wall")
    return f.finish(13.0, heart=ROOM)


def back_bone():
    """A backbone from the side: two dozen bones one on another in a long easy S, small at the neck and large at the hips, each a drum with a blade pointing back and two arms at the sides, pale cushions between, and a wedge and a little tail at the bottom. The crystal lies in the hollow of the back."""
    f = Figure()
    X, Y, F = upright()

    def way(v):          # v from the tail to the head
        y = -88.0 + 178.0 * v
        bend = 14.0 * math.sin((v - 0.14) * TAU * 0.98) * (1.0 - 0.25 * v)
        return X * (-20.0 - bend) + Y * y
    n = 20
    for i in range(n):
        v = 0.17 + 0.83 * (i + 0.5) / n
        c = way(v)
        e = W.unit(way(v + 0.01) - way(v - 0.01))
        back = W.unit(np.cross(e, F))
        back = back if float(back @ X) > 0 else -back
        s = 1.0 - 0.52 * (i / (n - 1)) ** 1.1
        h = 0.83 * 178.0 / n
        for z in (-1.0, 1.0):          # the drum
            f.plate(c + F * z * 5.2 * s, F, e, (17.0 * s, 10.0 * s, h * 0.70), "drum", root=(i == 6 and z > 0))
        f.plate(c + e * h * 0.5, F, back, (2.2, 15.0 * s, 14.0 * s), "cushion")
        droop = 0.10 + 0.50 * math.exp(-((i - 10.0) / 4.5) ** 2)
        d = W.unit(back - e * droop)
        for k in range(2):          # the blade
            f.plate(c + back * 9.0 * s + d * (6.0 + 8.0 * k) * s, F, d, (min(h * 0.52, 7.0 * s), 3.4, 7.8 * s), "blade")
        for z in (-1.0, 1.0):          # the arms
            q = W.unit(F * z + back * 0.45)
            f.plate(c + back * 5.0 * s + q * 15.0 * s, e, q, (5.6 * s, 4.0, 12.0 * s), "arm")
    for i in range(5):          # the wedge at the bottom
        c = way(0.145 - 0.034 * i) + X * 2.2 * i
        w = 24.0 - 4.6 * i
        for z in (-1.0, 1.0):
            f.plate(c + F * z * w * 0.28, F, W.unit(Y - X * 0.35), (15.0 - 2.4 * i, w * 0.52, 5.6), "wedge")
    for i in range(3):
        f.plate(way(0.0) + X * (13.0 + 4.0 * i) - Y * (6.0 + 5.0 * i) + Y * 4.0, F, W.unit(-Y + X * 0.7), (4.6 - 0.8 * i, 4.6 - 0.8 * i, 5.4), "tail")
    return f.finish(13.0, heart=ROOM)


def diving_plate():
    """One plate of the earth diving under another: from the left the floor of the sea, a long flat slab that bends and slides down on a slant to the right; over it the thick edge of a continent with a row of mountains and one open volcano; drops of melted rock climbing from the slab to the volcano. The crystal hangs in the volcano's throat of smoke."""
    f = Figure()
    x, up, ahead = block_axes(0.32)
    deep = 4
    first = True

    def rows(p, nrm, along, wide, thick, long, part, only=None, root=False):
        nonlocal first
        for q in range(deep):
            if only is not None and q not in only:
                continue
            c = p + ahead * (17.0 - 11.4 * q)
            near = root and first and float(np.linalg.norm(c)) < 58.0
            f.plate(c, nrm, along, (10.8, thick, long), part, root=near)
            first = first and not near
    # the sea floor and the slab: one line that bends
    line = [np.array([-98.0, -34.0])]
    for i in range(1600):
        s = i / 1600 * 200.0
        a = -math.radians(44.0) * min(1.0, max(0.0, (s - 62.0) / 52.0))
        line.append(line[-1] + np.array([math.cos(a), math.sin(a)]) * 0.125)
    line = np.array(line)
    m = 20
    for lay, (off, thick, part) in enumerate(((0.0, 7.0, "sea floor"), (-9.6, 9.0, "slab"))):
        for i in range(m):
            k = int((i + 0.5) / m * 1600)
            d = line[min(1600, k + 5)] - line[max(0, k - 5)]
            d = d / np.linalg.norm(d)
            e = x * d[0] + up * d[1]
            nr = up * d[0] - x * d[1]
            rows(x * line[k][0] + up * line[k][1] + nr * off, nr, e, 10.8, thick, 200.0 / m * 0.95, part, only=None if lay == 0 else (0, 3))
    # the continent: a wedge whose under side follows the slab
    def under(u):
        k = int(np.argmin(np.abs(line[:, 0] - u)))
        return line[k][1] + 9.0

    def top(u):
        return -23.0 + 6.0 * min(1.0, max(0.0, (u + 34.0) / 24.0)) + (8.0 * abs(math.sin((u - 2.0) / 13.0)) if u > 42 else 0.0)
    for i in range(14):
        u = -30.0 + 9.4 * i
        t = top(u)
        b = max(under(u), -62.0)
        k = max(1, round((t - b) / 10.0))
        for j in range(k):
            y = b + (t - b) * (j + 0.5) / k
            f.plate(x * u + up * y + ahead * 20.0, ahead, x, ((t - b) / k * 0.94, 5.0, 9.0), "continent")
        rows(x * u + up * (t + 1.6), up, x, 10.8, 4.0, 9.0, "land", only=(0, 1, 2, 3))
    # the volcano
    c = x * 14.0 + up * (top(14.0) + 2.0)
    for i in range(4):
        rr, y = 25.0 - 5.2 * i, 3.0 + 7.4 * i
        g = max(6, round(TAU * rr / 9.4))
        for q in range(g):
            a = (q + 0.5 * (i % 2)) * TAU / g
            o = x * math.cos(a) + ahead * math.sin(a)
            p = c + o * rr + up * y
            near = first and i == 3
            f.plate(p, W.unit(o + up * 0.62), W.unit(up - o * 0.62), (TAU * rr / g * 0.93, 4.0, 8.6), "volcano", root=near)
            first = first and not near
    # melted rock on its way up
    for i, (u, y) in enumerate(((20.0, -47.0), (16.0, -38.0), (22.0, -29.0), (15.0, -56.0))):
        f.plate(x * u + up * y + ahead * 26.0, ahead, up, (6.6, 5.0, 7.4), "melt")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "RiverLoops": (river_loops, "a flat square of land with one broad river swinging across it in great loops, and a bent lake where it used to go",
        "It is not lost. It has never been in a hurry. Each element is its own plant."),
    "CutEye": (cut_eye, "a round wall cut through and seen from the side, a clear bulge in front, a lens hung behind the gap and a thick cord leaving at the back",
        "In here you are upside down, and it has decided not to mention it. Each element is its own plant."),
    "BackBone": (back_bone, "two dozen bones one on another in a long easy S, small at the top and large at the bottom, each with a blade pointing back",
        "Stand up straight. Each element is its own plant."),
    "DivingPlate": (diving_plate, "the floor of the sea bending down under the edge of a continent, with a volcano standing over the place where it melts",
        "An inch a year, and it wins every time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
