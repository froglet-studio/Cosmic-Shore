#!/usr/bin/env python3
"""The skeleton of a toucan on a branch, its huge bill hollow and braced inside."""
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


def light_lunchbox(seed=0):
    """A toucan's skeleton on a branch, from the side, facing right: a bill as big as the rest of the bird, hollow and braced
    inside with thin struts, a small round skull with a big eye hole, a short bent neck, a deep keeled breastbone, a folded
    wing, a tail of short bones cocked up and feet with two toes forward and two back."""
    f = Figure()
    top = [(10, 86), (26, 98), (46, 102), (64, 96), (78, 82), (84, 66), (80, 60)]
    mid = [(12, 70), (30, 74), (48, 74), (64, 69), (78, 60)]
    low = [(12, 64), (28, 58), (46, 57), (62, 60), (74, 60)]
    chain(f, [(*p, 0) for p in top], 6.4, 4.4, "upper bill", 6.0, step=5.2)
    chain(f, [(*p, 0) for p in mid], 4.6, 4.0, "upper bill", 6.0, step=5.2)
    chain(f, [(*(np.array(p) + (0, -6 if i in (0, 1, 2) else -5)), 0) for i, p in enumerate(mid[:-1])] , 4.2, 3.6, "lower bill", 6.0, step=5.2)
    chain(f, [(x, y - 4, 0) for x, y in low], 5.4, 3.6, "lower bill", 6.0, step=5.2)
    for x, y0, y1 in ((20, 76, 90), (30, 78, 95), (40, 78, 97), (50, 78, 97), (59, 75, 93), (68, 71, 86)):
        bar(f, at(x, y0), at(x + 5, y1), 1.7, 2.2, "strut", 5.6)
        bar(f, at(x + 6, y0), at(x - 2, y1), 1.7, 2.2, "strut", 5.6)
    skull = ((10, 60), (12, 88), (2, 94), (-10, 92), (-18, 82), (-17, 70), (-8, 60))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 2.0, 3.2, holes=((-2, 79, 6.6),))
    S = backbone(f, ((-12, 57), (-22, 50), (-26, 40), (-22, 30), (-24, 18), (-34, 0), (-44, -18), (-50, -30)), 6.4, 7.0, 5.8, None)
    ribs(f, S, 7, 5, 26.0, 11.0, 3.0, w=2.6, taper=0.7)
    keel = ((-8, 20), (6, 12), (14, -4), (10, -20), (-4, -34), (-16, -38), (-12, -20), (-10, -2))
    shape(f, keel, 0.0, 0.0, 1.0, "keel", 0.0, 3.6)
    chain(f, ((-20, 28, 6), (-8, 22, 6)), 4.4, 4.0, "collar bone", 4.6, step=5.0)
    for p, q, w, nm in (((-24, 28), (-52, 2), 6.6, "upper arm"), ((-52, 7), (-38, 34), 4.6, "forearm"), ((-58, 5), (-44, 33), 3.8, "forearm"), ((-43, 38), (-70, -8), 4.8, "hand"), ((-71, -12), (-80, -32), 3.4, "finger")):
        chain(f, ((*p, 15), (*q, 15)), w, w * 0.85, nm, 4.6, step=5.2)
    shape(f, ((-38, -16), (-30, -30), (-40, -44), (-54, -42), (-54, -30)), 0.0, 0.0, 1.0, "hip", 5.0, 3.5)
    chain(f, ((-52, -36, 2), (-62, -46, 2), (-76, -56, 2)), 6.4, 5.0, "tail bone", 5.0, step=5.2)
    for g, x, y in ((0, -84, -84), (1, -91, -78), (2, -96, -70)):
        chain(f, ((-77 - g, -58 + g, 2), (x, y, 2)), 2.8, 2.0, "tail quill", 3.0, step=5.4)
    for z, k in ((11.0, 0.0), (-6.0, 12.0)):
        chain(f, ((-40 + k * 0.4, -40, z), (-24 + k, -54, z)), 5.6, 5.0, "thigh", 5.0, step=5.2)
        f.plate(at(-23 + k, -56, z), NEAR, UP, (7.0, 6.4, 6.4), "joint")
        chain(f, ((-25 + k, -61, z), (-34 + k, -78, z)), 4.4, 4.0, "shin", 4.6, step=5.0)
        f.plate(at(-35 + k, -81, z), NEAR, UP, (5.6, 5.6, 5.0), "joint")
        chain(f, ((-34 + k, -85, z), (-27 + k, -95, z)), 4.0, 3.8, "foot", 4.4, step=5.0)
        for gx in (-1.0, 1.0):
            for gz in (-3.0, 3.0):
                chain(f, ((-27 + k + 3 * gx, -97, z + gz), (-27 + k + 12 * gx, -98, z + gz + 4), (-27 + k + 14 * gx, -106, z + gz + 5)), 3.4, 2.4, "toe", 3.6, step=4.6)
    chain(f, ((-86, -108, 0), (-30, -105, 0), (62, -99, 0)), 10.0, 7.6, "branch", 9.0, step=6.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MostlyBill": (light_lunchbox, "The skeleton of a toucan on a branch, its huge bill hollow and braced inside.", "It looks heavy. It is packing foam. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
