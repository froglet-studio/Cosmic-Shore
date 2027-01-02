#!/usr/bin/env python3
"""The skeleton of a flamingo standing on one leg, the other folded up beneath it."""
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


def knee_is_an_ankle(seed=0):
    """A flamingo's skeleton asleep on one leg, from the side, facing right: a very long thin neck in a tall S, a small skull
    with a great bent bill like a boomerang, a small deep body with a keeled breastbone and a folded wing of long bones,
    one endless thin leg straight down to a webbed foot in the water, the other folded up under the body."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.92 * p + RIGHT * -56.0 + UP * 2.0, n, a, tuple(0.95 * v for v in s), part)
    skull = ((38, 108), (44, 117), (56, 118), (68, 113), (82, 104), (87, 90), (80, 82), (76, 92), (66, 100), (50, 102))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 2.0, 3.3, holes=((55, 110, 4.4),))
    chain(f, ((56, 97, 0), (66, 94, 0), (72, 86, 0), (76, 78, 0)), 4.0, 2.6, "lower bill", 4.0, step=4.6)
    S = backbone(f, ((38, 110), (28, 108), (20, 96), (22, 80), (34, 66), (46, 52), (48, 38), (38, 26), (22, 22), (4, 22), (-16, 20), (-36, 12), (-50, 2)), 4.6, 6.6, 6.0)
    ribs(f, S, 20, 6, 32.0, 12.0, 2.0, w=2.4)
    shape(f, ((40, 14), (46, 2), (40, -16), (24, -24), (12, -22), (26, -8)), 0.0, 0.0, 1.0, "breastbone", 0.0, 3.4)
    shape(f, ((-8, 18), (-30, 14), (-48, 0), (-44, -6), (-26, 0), (-10, 6)), 0.0, 0.0, 1.0, "hip", 5.0, 3.5)
    chain(f, ((28, 18, 15), (-8, 10, 17)), 4.4, 4.0, "wing's arm", 4.4, step=5.0)
    for g in (-2.2, 2.2):
        chain(f, ((-8, 5 + g, 18), (34, -4 + g, 18)), 2.8, 2.6, "wing's forearm", 3.4, step=5.0)
    chain(f, ((35, -8, 18), (8, -18, 18), (-16, -24, 17)), 3.6, 2.2, "wing's hand", 3.6, step=5.0)
    chain(f, ((-20, 0, 8), (4, -18, 8)), 6.0, 5.4, "thigh", 5.4, step=5.0)
    f.plate(at(6.0, -21.0, 8.0), NEAR, UP, (7.4, 7.0, 7.0), "knee")
    chain(f, ((5, -26, 8), (-2, -62, 6)), 4.6, 4.0, "shin", 4.6, step=5.2)
    orb(f, -2.5, -66.0, 6.0, 4.6, "ankle")
    chain(f, ((-2, -71, 6), (2, -112, 6)), 3.8, 3.6, "foot bone", 4.4, step=5.2)
    for x, y in ((24, -118), (20, -124), (8, -127), (-8, -118)):
        bar(f, at(3.0, -115.0, 6.0), at(x, y, 6.0 + (y + 118) * -1.0), 3.0, 3.2, "toe", 5.0)
    chain(f, ((-24, -2, -8), (-6, -24, -9)), 5.4, 5.0, "thigh", 5.0, step=5.0)
    chain(f, ((-8, -28, -9), (-44, -30, -9)), 4.2, 3.8, "shin", 4.4, step=5.0)
    orb(f, -48.0, -31.0, -8.0, 4.2, "ankle")
    chain(f, ((-46, -36, -8), (-14, -46, -8)), 3.4, 3.2, "foot bone", 4.0, step=5.0)
    for x, y in ((0, -56), (-6, -60), (-14, -60)):
        bar(f, at(-12.0, -47.0, -8.0), at(x, y, -8.0), 2.6, 3.0, "toe", 5.0)
    for i in range(3):                                                    # rings on the water
        R = 12.0 + 9.0 * i
        n = 16 + 6 * i
        for k in range(n):
            a = TAU * k / n
            f.plate(at(4.0 + 1.35 * R * math.cos(a), -119.0, 1.35 * R * math.sin(a)), UP, at(-math.sin(a), 0.0, math.cos(a)), (3.2, 2.4, TAU * 1.35 * R / n * 0.86), "ring on the water")
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThatIsNotAKnee": (knee_is_an_ankle, "The skeleton of a flamingo standing on one leg, the other folded up beneath it.", "The knee is up under the feathers. What bends backward halfway down is its ankle. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
