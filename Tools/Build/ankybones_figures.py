#!/usr/bin/env python3
"""The skeleton of an ankylosaur from above: studs, spikes, and a club at the end of its tail."""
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


def door_and_hammer(seed=0):
    """An ankylosaur's skeleton from above: a broad three-cornered skull with a horn at each back corner, a wide flat body
    whose ribs spread out nearly straight, rows of round bony studs over the back, spikes along both sides, four short
    stout legs, and a stiff tail that ends in a great double club."""
    f = Figure()
    skull = ((0, 114), (10, 110), (20, 92), (34, 74), (20, 72), (10, 68), (-10, 68), (-20, 72), (-34, 74), (-20, 92), (-10, 110))
    shape(f, skull, 0.0, 2.0, 1.0, "skull", 4.0, 3.6, holes=((15, 85, 4.4), (-15, 85, 4.4)))
    for i in range(31):
        y = 66.0 - 5.6 * i
        if abs(y) < 9.0 or y < -92.0:
            continue
        f.plate(at(0.0, y, 0.0), NEAR, UP, (8.0 if y > -40 else 6.4, 6.0, 4.8), "backbone")
        if 48 > y > -40:
            L = 46.0 - 0.012 * (y - 4.0) ** 2
            for s in (-1.0, 1.0):
                bar(f, at(5.4 * s, y), at(L * 0.72 * s, y - 2.0), 2.6, 3.0, "rib", 5.6)
                bar(f, at(L * 0.74 * s, y - 2.0), at(L * s, y - 8.0, -8.0), 2.4, 2.8, "rib", 5.6)
        elif y < -40:
            for s in (-1.0, 1.0):
                bar(f, at(4.0 * s, y), at((11.0 - 0.07 * (-40 - y)) * s, y - 2.0), 2.4, 3.0, "side stub", 5.0)
    for s in (-1.0, 1.0):
        for i in range(5):                                                # studs
            for x in (13.0, 27.0):
                y = 42.0 - 18.0 * i - (4.0 if x > 20 else 0.0)
                f.plate(at(x * s, y, 11.0 - 0.1 * x), NEAR, UP, (8.6, 5.0, 8.6), "stud")
        for i in range(7):                                                # spikes on the sides
            y = 52.0 - 16.0 * i
            L = 49.0 - 0.011 * (y - 4.0) ** 2
            chain(f, ((L * s, y - 4, 0), ((L + 15) * s, y - 9, 0)), 7.4, 2.4, "side spike", 5.0, step=5.0)
        for x0, y0, x1, y1, x2, y2, k in ((30, 44, 58, 54, 66, 72, 1.0), (28, -46, 52, -58, 62, -76, -1.0)):
            chain(f, ((x0 * s, y0, -9), (x1 * s, y1, -9)), 8.0, 7.0, "upper leg", 6.0, step=5.2)
            f.plate(at((x1 + 3) * s, y1 + 3 * k, -9.0), NEAR, UP, (9.0, 8.0, 8.0), "joint")
            chain(f, (((x1 + 4) * s, y1 + 8 * k, -9), (x2 * s, y2, -9)), 6.4, 6.0, "lower leg", 5.6, step=5.0)
            for g in (-1.0, 0.0, 1.0):
                bar(f, at((x2 + 1 + 3.0 * g) * s, y2 + 3 * k, -9.0), at((x2 + 3 + 7.0 * g) * s, y2 + 13 * k, -9.0), 4.4, 4.6, "toe", 5.0)
    club = ((0, -90), (12, -92), (23, -100), (22, -112), (10, -119), (0, -116), (-10, -119), (-22, -112), (-23, -100), (-12, -92))
    shape(f, club, 0.0, 0.0, 1.0, "club", 9.0, 3.8)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DoorAndHammer": (door_and_hammer, "The skeleton of an ankylosaur from above: studs, spikes, and a club at the end of its tail.", "It never ran from anything. It turned round. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
