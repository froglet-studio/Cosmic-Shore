#!/usr/bin/env python3
"""The skeleton of a seahorse: square rings of bone from its neck to the curl of its tail."""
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


def a_suit_of_rings(seed=0):
    """A seahorse's skeleton from the side, facing left: a horse's head with a long tube of a snout, a round eye hole and a
    spiky crown, and below it a curved body that is nothing but square rings of bone joined at the corners, fat at the
    belly, smaller and smaller down a tail that curls up in a spiral."""
    f = Figure()
    skull = ((-22, 74), (-24, 84), (-10, 98), (6, 104), (18, 98), (24, 84), (20, 68), (8, 60), (-10, 62))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 4.0, 3.6, holes=((-1, 85, 5.6),))
    f.plate(at(-1.0, 85.0, 5.0), NEAR, UP, (3.0, 2.6, 3.0), "eye")
    for g in (-1.0, 1.0):
        chain(f, ((-24, 78 + 3.6 * g), (-60, 70 + 3.4 * g)), 3.4, 3.0, "snout", 7.0, step=5.0)
    f.plate(at(-64.0, 69.0), NEAR, UP, (4.0, 8.4, 14.0), "mouth")
    for a in (-0.5, 0.0, 0.5, 1.0):
        bar(f, at(8.0 + 10.0 * math.sin(a), 104.0 + 2.0 * math.cos(a)), at(8.0 + 22.0 * math.sin(a), 104.0 + 17.0 * math.cos(a)), 3.4, 3.8, "crown", 5.0)
    key = [(18.0, 74.0), (27.0, 58.0), (26.0, 40.0), (16.0, 22.0), (8.0, 4.0), (8.0, -14.0), (16.0, -32.0), (26.0, -50.0), (28.0, -70.0), (18.0, -88.0), (0.0, -98.0), (-20.0, -96.0), (-32.0, -82.0), (-30.0, -66.0), (-16.0, -60.0), (-6.0, -68.0), (-10.0, -78.0), (-16.0, -77.0)]
    P = [(12.0, 86.0)] + key + [(-18.0, -74.0)]
    line = []
    for i in range(1, len(P) - 2):
        a, b, c, d = (np.array(P[i + k]) for k in (-1, 0, 1, 2))
        for j in range(20):
            t = j / 20.0
            line.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    cum = [0.0]
    for a, b in zip(line, line[1:]):
        cum.append(cum[-1] + float(np.linalg.norm(b - a)))
    s, T = 0.0, cum[-1]
    prev = None
    while s < T:
        i = min(len(line) - 2, int(np.searchsorted(cum, s)))
        q = s / T
        p, d2 = line[i], line[i + 1] - line[i]
        d2 = d2 / float(np.linalg.norm(d2))
        D, O = at(*d2), at(-d2[1], d2[0])
        r = 9.0 + 15.0 * math.exp(-((q - 0.2) / 0.1) ** 2) if q < 0.34 else max(2.4, 11.0 * (1.0 - (q - 0.34) / 0.66) ** 0.8)
        off = O * (-0.35 * (r - 9.0) if q < 0.34 else 0.0)
        c = at(p[0], p[1], 0.0) + off
        dz = min(r, 15.0) * 0.8
        for g in (-1.0, 1.0):                                             # one square ring
            f.plate(c + NEAR * dz * g, NEAR * g, O, (2.8, 2.4, 2.0 * r * 0.9), "ring")
            f.plate(c + O * r * g, O * g, NEAR, (2.8, 2.4, 2.0 * dz * 0.9), "ring")
        cs = [c + O * r * g + NEAR * dz * h for g in (-1.0, 1.0) for h in (-1.0, 1.0)]
        if prev is not None:
            for a, b in zip(prev, cs):
                f.plate((a + b) / 2, NEAR, W.unit(b - a), (2.6, 2.6, float(np.linalg.norm(b - a)) * 0.72), "corner")
        prev = cs
        s += max(4.4, min(8.4, 3.6 + 0.42 * r))
    for i in range(6):
        y = 22.0 - 6.0 * i
        bar(f, at(20.0, y), at(36.0 - 0.6 * (i - 2.5) ** 2, y + 6.0), 2.4, 2.8, "back fin", 5.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SuitOfRings": (a_suit_of_rings, "The skeleton of a seahorse: square rings of bone from its neck to the curl of its tail.", "A fish that would rather be hard to swallow than quick. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
