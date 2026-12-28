#!/usr/bin/env python3
"""A drop of pond water under a microscope: a paramecium, an amoeba, a hydra, a bell animal and a diatom."""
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


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def quiet_in_there():
    """A drop of pond water under a microscope: a big round field with a thick edge, and in it a slipper-shaped paramecium with hairs all round, an amoeba reaching out with blunt arms, a hydra on a stalk of
    weed with its thin arms spread, a bell animal on a coiled stalk and a boat-shaped diatom."""
    f = Figure()
    R0 = 100.0
    N = 82
    for i in range(N):
        q = TAU * i / N
        f.plate(at(R0 * math.cos(q), R0 * math.sin(q)), W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (13.0, 5.0, TAU * R0 / N * 0.92), "edge of the field")
    def oval(cx, cy, a, b, ang, part, w=3.6, z=0.0, notch=0.0):
        c, s = math.cos(ang), math.sin(ang)
        pts = []
        for i in range(30):
            q = TAU * i / 30
            u, v = a * math.cos(q), b * math.sin(q) * (1 + 0.18 * math.cos(q))
            if notch and 0.9 < q < 1.9:
                v -= notch * math.sin((q - 0.9) * math.pi)
            pts.append((cx + u * c - v * s, cy + u * s + v * c))
        rim(f, pts, part, w, 7.0, z, 5.0)
        return pts
    # paramecium
    cx, cy, ang = -42.0, 46.0, math.radians(24)
    P = oval(cx, cy, 34, 14, ang, "slipper animal", 3.6, notch=5.0)
    for i, (x, y) in enumerate(P):
        d = np.array([x - cx, y - cy])
        u = d @ (math.cos(ang), math.sin(ang)) / 34 ** 2
        v = d @ (-math.sin(ang), math.cos(ang)) / 14 ** 2
        n = np.array([u * math.cos(ang) - v * math.sin(ang), u * math.sin(ang) + v * math.cos(ang)])
        n = n / np.linalg.norm(n)
        f.plate(at(x + n[0] * 5.4, y + n[1] * 5.4), NEAR, W.unit(RIGHT * (n[0] - 0.4) + UP * (n[1] - 0.2)), (1.3, 1.3, 6.4), "hair it swims with")
    orb(f, cx - 4, cy - 3, 0, 5.6, "nucleus", 3.0)
    for u in (-20, 19):
        f.plate(at(cx + u * math.cos(ang), cy + u * math.sin(ang), 1), NEAR, UP, (5.0, 4.0, 5.0), "star-shaped bubble")
    # amoeba
    cx, cy = 48.0, 40.0
    pts = []
    for i in range(60):
        q = TAU * i / 60
        r = 19 + 14 * max(0, math.cos(2.5 * (q - 0.5))) ** 2 * (1 if q < 5.4 else 0.7) + 4 * math.sin(3 * q + 1)
        pts.append((cx + r * math.cos(q), cy + r * math.sin(q)))
    rim(f, pts, "blunt arm of the amoeba", 3.8, 7.0, 0.0, 5.0)
    orb(f, cx + 3, cy - 2, 0, 5.4, "nucleus", 3.0)
    for x, y in ((-10, 5), (-4, -11), (12, 7), (13, -8), (0, 12)):
        f.plate(at(cx + x, cy + y), NEAR, UP, (4.0, 4.0, 4.0), "food inside it")
    # hydra on weed
    chain(f, ((-84, -44, 0), (-62, -36, 0), (-36, -40, 0), (-10, -56, 0)), 6.0, 5.0, "stalk of weed", 5.0, step=5.6)
    chain(f, ((-54, -36, 0), (-52, -18, 0), (-46, 0, 0)), 7.0, 8.0, "body of the hydra", 7.0, step=5.0)
    for a, L in ((158, 28), (128, 26), (100, 26), (66, 30), (38, 30), (14, 28)):
        q = math.radians(a)
        b = 5 if a > 90 else -5
        chain(f, ((-46 + 3 * math.cos(q), 3 + 3 * math.sin(q), 0), (-46 + 0.55 * L * math.cos(q), 3 + 0.5 * L * math.sin(q) + 3, 0), (-46 + L * math.cos(q) + b, 3 + 0.72 * L * math.sin(q), 0)), 2.2, 1.6, "stinging arm", 2.2, step=4.8)
    # bell animal
    Q = [(26 + 5 * math.sin(1.25 * i), -86 + 4.6 * i, 4 * math.cos(1.25 * i)) for i in range(10)]
    chain(f, Q, 2.4, 2.2, "coiled stalk", 2.4, step=4.4)
    for s in (-1, 1):
        chain(f, ((26 + s * 3, -42, 0), (26 + s * 11, -34, 0), (26 + s * 11, -22, 0), (26 + s * 15, -18, 0)), 3.8, 3.4, "side of the bell", 6.0, step=4.8)
    for i in range(7):
        f.plate(at(12 + 4.7 * i, -16), NEAR, W.unit(UP + RIGHT * (i - 3) * 0.16), (1.6, 1.6, 7.4), "hair round the mouth")
    f.plate(at(26, -29), NEAR, RIGHT, (4.0, 4.0, 7.0), "nucleus")
    # diatom
    cx, cy, ang = 66.0, -46.0, math.radians(62)
    c, s = math.cos(ang), math.sin(ang)
    T = lambda u, v: (cx + u * c - v * s, cy + u * s + v * c)
    rim(f, [T(u, v) for u, v in ((-30, 0), (-18, 6.4), (0, 9), (18, 6.4), (30, 0), (18, -6.4), (0, -9), (-18, -6.4))], "glass boat", 3.0, 7.0, 0.0, 5.0)
    for u in range(-20, 21, 5):
        x, y = T(u, 0)
        f.plate(at(x, y), NEAR, W.unit(RIGHT * -s + UP * c), (1.8, 4.0, 11 - 0.2 * abs(u)), "rib of the glass")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "QuietInThere": (quiet_in_there, "A drop of pond water under a microscope: a paramecium, an amoeba, a hydra, a bell animal and a diatom.", "Five meals and one diner, and they are still deciding which. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
