#!/usr/bin/env python3
"""The skeleton of a crocodile from above: half of it jaws, half of it tail."""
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




def ribs(f, spine, first, n, long, wide, lean=2.0, z0=4.0, w=2.6, taper=0.8):
    """A cage of ribs hung from the points of a backbone, both sides, longest a third of the way back."""
    for i in range(n):
        x, y = spine[first + i]
        L = long * (1.0 - taper * ((i - 0.35 * n) / n) ** 2)
        for g in (-1.0, 1.0):
            chain(f, ((x, y - 4, z0), (x - lean, y - 0.4 * L, z0 + wide * g), (x + lean, y - 0.8 * L, z0 + 0.8 * wide * g), (x + 2.5 * lean, y - L, z0 + 0.3 * wide * g)), w, w * 0.8, "rib", 2.8, step=5.4)


def backbone(f, pts, w0, w1, step=6.4, spike=None, z=4.0):
    """Bead after bead along a line of points; spike(q) is how long the spine on top of each bead is. Gives the beads."""
    out, carry = [], 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        s = carry
        while s < L:
            out.append((a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L, (b[0] - a[0]) / L, (b[1] - a[1]) / L))
            s += step
        carry = s - L
    for i, (x, y, dx, dy) in enumerate(out):
        q = i / max(1.0, len(out) - 1.0)
        w = w0 + (w1 - w0) * q
        f.plate(at(x, y, z), NEAR, at(dx, dy), (w, w, step * 0.86), "backbone")
        L = spike(q) if spike else 0.0
        if L > 2.0:
            ox, oy = (-dy, dx) if dx > 0 else (dy, -dx)
            bar(f, at(x + ox * w / 2, y + oy * w / 2, z), at(x + ox * (w / 2 + L) + (-0.3 * L if dx > 0 else 0.3 * L) * -1.0, y + oy * (w / 2 + L), z), 2.6, 2.8, "spine", 5.2)
    return [(x, y) for x, y, _, _ in out]


def armour_too(seed=0):
    """A crocodile's skeleton seen from above, lying in a slight bend: a very long flat skull with small eye holes near
    the back and teeth all down both sides, a neck, a backbone with ribs bowed out to both sides, four short sprawled legs
    with fingers, and a tail as long as all the rest with a stub on each side of every bead."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.95 * p + RIGHT * -38, n, a, tuple(0.95 * v for v in s), part)
    skull = ((0, 116), (6, 113), (8, 98), (9, 84), (14, 70), (18, 58), (16, 46), (-16, 46), (-18, 58), (-14, 70), (-9, 84), (-8, 98), (-6, 113))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 3.0, 3.5, holes=((8, 66, 3.6), (-8, 66, 3.6), (9, 53, 2.8), (-9, 53, 2.8)))
    for i in range(10):
        y = 111.0 - 4.6 * i
        w = 8.6 if y > 84 else 9.6 + (84 - y) * 0.36
        for s in (-1.0, 1.0):
            f.plate(at(s * (w + 2.6), y), NEAR, RIGHT, (2.4, 2.6, 5.0), "tooth")
    pts = [(0.0, 42.0), (0.0, 20.0), (0.0, -14.0), (4.0, -38.0), (14.0, -62.0), (30.0, -84.0), (52.0, -100.0), (78.0, -108.0)]
    line, carry = [], 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        s = carry
        while s < L:
            line.append((a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L, (b[0] - a[0]) / L, (b[1] - a[1]) / L))
            s += 5.8
        carry = s - L
    n = len(line)
    for i, (x, y, dx, dy) in enumerate(line):
        d, o = at(dx, dy), at(-dy, dx)
        c = at(x, y, 4.0)
        q = i / (n - 1.0)
        w = 7.6 * (1.0 - 0.62 * q)
        if True:
            f.plate(c, NEAR, d, (w, 6.0, 4.8), "backbone")
        for g in (-1.0, 1.0):
            if 3 <= i <= 11:                                              # the ribs
                L = 27.0 - 0.6 * (i - 6.5) ** 2
                bar(f, c + o * g * 5.0, c + o * g * L * 0.66 + d * 2.0, 2.6, 3.0, "rib", 5.4)
                bar(f, c + o * g * L * 0.68 + d * 2.0, c + o * g * L + d * 10.0 - NEAR * 6.0, 2.4, 2.8, "rib", 5.4)
            else:
                L = (9.0 if i < 3 else 14.0 * (1.0 - q) + 2.0)
                bar(f, c + o * g * w * 0.6, c + o * g * (w * 0.6 + L), 2.6, 3.0, "side stub", 5.4)
    for s in (-1.0, 1.0):
        for (x0, y0), (x1, y1), (x2, y2), k in (((16, 30), (44, 38), (50, 62), 1.0), ((15, -32), (48, -28), (56, -56), -1.0)):
            ox = 3.0 if k < 0 else 0.0
            chain(f, ((s * x0 + ox, y0), (s * x1 + ox, y1)), 6.0, 5.0, "upper leg", 5.4, step=5.0)
            orb(f, s * (x1 + 2) + ox, y1 + k, 0.0, 4.4, "joint")
            for g in (-2.2, 2.2):
                chain(f, ((s * (x1 + 2 + g) + ox, y1 + 5 * k), (s * (x2 + g) + ox, y2)), 3.0, 2.8, "lower leg", 3.4, step=5.0)
            for a in (-0.8, -0.35, 0.1, 0.55, 1.0)[: 5 if k > 0 else 4]:
                u = a + 0.15
                bar(f, at(s * (x2 + 2 * math.sin(u)) + ox, y2 + 4 * k), at(s * (x2 + 20 * math.sin(u)) + ox, y2 + k * (4 + 18 * math.cos(u))), 2.4, 2.8, "toe", 5.0)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NothingToImprove": (armour_too, "The skeleton of a crocodile from above: half of it jaws, half of it tail.", "Drawn once, two hundred million years ago, and hardly corrected since. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
