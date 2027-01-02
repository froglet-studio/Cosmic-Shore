#!/usr/bin/env python3
"""The skeleton of a platypus from above: tongs for a bill, paddles, spurs and a flat tail."""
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


def made_of_leftovers(seed=0):
    """A platypus's skeleton from above: a skull whose front opens into two long flat bones that curve round like a pair of
    tongs, with the edge of the broad bill they carry drawn round them; a narrow ribcage, four short legs held straight out to the sides, wide five-fingered front
    feet, a spur on each back ankle and a long flat tail of broad bones."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p + RIGHT * 15.0 + UP * 11.0, n, a, tuple(0.9 * v for v in s), part)
    skull = ((10, 62), (15, 70), (12, 82), (9, 88), (-9, 88), (-12, 82), (-15, 70), (-10, 62))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 3.0, 3.4)
    for s in (-1.0, 1.0):
        chain(f, ((10 * s, 91, 3), (20 * s, 100, 3), (24 * s, 111, 3), (20 * s, 121, 3), (9 * s, 126, 3)), 6.4, 4.0, "bill bone", 5.0, step=4.8)
        chain(f, ((13 * s, 66, 3), (22 * s, 76, 3), (18 * s, 90, 3)), 3.0, 3.0, "cheek bone", 4.0, step=4.8)
        chain(f, ((13 * s, 90, 0), (28 * s, 100, 0), (34 * s, 113, 0), (30 * s, 126, 0), (17 * s, 133, 0), (0, 135, 0)), 2.6, 2.6, "bill's edge", 3.0, step=4.2)
    chain(f, ((0, 91, 3), (0, 106, 3)), 5.0, 3.4, "bill bone", 4.6, step=5.0)
    for i in range(30):
        y = 57.0 - 5.8 * i
        if y < -114:
            continue
        w = 6.4 if y > -52 else 7.6
        f.plate(at(0.0, y, 0.0), NEAR, UP, (w, 6.0, 4.9), "backbone")
        if 38 > y > 4:
            L = 25.0 - 0.02 * (y - 18.0) ** 2
            for s in (-1.0, 1.0):
                bar(f, at(4.8 * s, y), at(0.68 * L * s, y - 2.0), 2.6, 3.0, "rib", 5.4)
                bar(f, at(0.70 * L * s, y - 2.0), at(L * s, y - 10.0, -7.0), 2.4, 2.8, "rib", 5.4)
        elif y < -54:
            L = 21.0 * math.sin(math.pi * min(1.0, max(0.14, (y + 122.0) / 74.0))) ** 0.6
            for s in (-1.0, 1.0):
                bar(f, at(5.4 * s, y), at(L * s, y - 3.0), 4.4, 3.4, "tail plate", 6.0)
    for s in (-1.0, 1.0):
        for x0, y0, x1, y1, x2, y2, k, long in ((14, 44, 25, 40, 39, 28, 1.0, 31.0), (12, -44, 24, -44, 38, -56, -1.0, 20.0)):
            chain(f, ((3 * s, y0, 4), (x0 * s, y0, 4)), 7.0, 6.6, "girdle", 5.0, step=5.0)
            chain(f, (((x0 + 3) * s, y0 + k, 4), (x1 * s, y1, 4)), 7.0, 6.6, "upper leg", 5.4, step=5.2)
            f.plate(at((x1 + 4) * s, y1 + k, 4), NEAR, UP, (7.4, 7.0, 8.0), "joint")
            for g in (-2.6, 2.6):
                chain(f, (((x1 + 7 - g * 0.4 * k) * s, y1 - 1 + g, 4), ((x2 - g * 0.4 * k) * s, y2 + g, 4)), 3.6, 3.4, "lower leg", 4.4, step=5.0)
            base = 2.0 if k > 0 else -40.0
            for j in range(5):
                a = math.radians(base + (j - 2) * 24.0)
                u = np.array([math.cos(a), math.sin(a)])
                p = np.array([x2 + 5.0, y2 - 1.5])
                q, r, e = p + u * 5.0, p + u * long * 0.75, p + u * (long + 5.0)
                chain(f, ((q[0] * s, q[1], 4), (r[0] * s, r[1], 4)), 4.0, 3.4, "toe", 4.0, step=4.8)
                chain(f, (((r + u)[0] * s, (r + u)[1], 4), (e[0] * s, e[1], 4)), 3.0, 1.8, "claw", 3.4, step=4.6)
            if k < 0:
                chain(f, (((x2 - 6) * s, y2 - 6, 4), ((x2 - 10) * s, y2 - 16, 4), ((x2 - 6) * s, y2 - 24, 4)), 4.4, 2.0, "spur", 4.0, step=4.6)
    del f.plate
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MadeOfLeftovers": (made_of_leftovers, "The skeleton of a platypus from above: tongs for a bill, paddles, spurs and a flat tail.", "Someone emptied the spare parts drawer. It swims beautifully. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
