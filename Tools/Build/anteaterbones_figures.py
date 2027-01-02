#!/usr/bin/env python3
"""The skeleton of a giant anteater at an ant heap: a long tube of a skull with no teeth in it at all."""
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


def no_teeth(seed=0):
    """A giant anteater's skeleton from the side, facing right, nose to an ant heap: a skull drawn out into one long
    toothless tube that points down, a thin tongue running from its tip into the heap, a thick neck, a high back, broad
    ribs, stout front legs that walk on their knuckles with great claws folded back, and a long heavy tail of bones."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.92 * p + RIGHT * 6.0 + UP * 6.0, n, a, tuple(0.92 * v for v in s), part)
    skull = ((36, 34), (42, 46), (52, 46), (62, 36), (76, 14), (90, -12), (98, -30), (92, -32), (80, -14), (64, 8), (50, 24))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 3.0, 3.4, holes=((53, 37, 3.8),))
    chain(f, ((42, 22, 0), (56, 4, 0), (72, -16, 0), (86, -36, 0)), 2.8, 2.4, "jaw", 3.4, step=5.0)
    chain(f, ((94, -36, 0), (96, -52, 0), (92, -66, 0), (95, -78, 0)), 2.6, 2.2, "tongue", 2.8, step=5.0)
    for k in range(5):                                                    # the heap, a round one
        a0 = math.pi / 2 * (k + 0.5) / 5.4
        R, y = 27.0 * math.cos(a0), -112.0 + 32.0 * math.sin(a0)
        n = max(4, round(TAU * R / 8.6))
        for i in range(n):
            a = TAU * (i + 0.5 * (k % 2)) / n
            u = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(90.0, y, 0.0) + u * R, W.unit(u * math.cos(a0) + UP * math.sin(a0)), at(-math.sin(a), 0.0, math.cos(a)), (7.0, 3.6, TAU * R / n * 0.86), "ant heap")
    pts = ((36, 38), (22, 34), (4, 36), (-20, 34), (-42, 24), (-58, 6), (-72, -20), (-86, -48), (-100, -70), (-114, -84))
    S = backbone(f, pts, 8.0, 4.0, 6.2, lambda q: 11.0 * math.sin(math.pi * min(1.0, 0.25 + q)) if q < 0.72 else 0.0)
    ribs(f, S, 4, 11, 50.0, 16.0, -1.0, w=3.8, taper=0.9)
    for i in range(18, len(S) - 1):
        x, y = S[i]
        bar(f, at(x - 1.5, y - 4.0, 4.0), at(x - 7.0, y - 13.0 + 0.4 * (i - 18), 4.0), 2.6, 3.0, "tail's underbone", 5.0)
    shape(f, ((14, 34), (26, 30), (30, 2), (20, -6), (10, 10)), 0.0, 0.0, 1.0, "shoulder blade", 11.0, 3.6)
    shape(f, ((-54, 14), (-40, 18), (-32, 4), (-42, -8), (-56, -2)), 0.0, 0.0, 1.0, "hip", 9.0, 3.6)
    for x, m, n2, z in ((26, 14, 28, 15.0), (18, 4, 8, -11.0)):
        chain(f, ((x, -8, z), (m, -44, z)), 7.8, 7.0, "upper arm", 7.0, step=5.4)
        f.plate(at(m, -49, z), NEAR, UP, (9.4, 9.0, 6.4), "elbow")
        for g in (-2.2, 2.2):
            chain(f, ((m + g, -54, z), (n2 + g, -94, z)), 3.6, 3.4, "forearm", 5.0, step=5.2)
        f.plate(at(n2, -99.0, z), NEAR, UP, (9.0, 8.0, 6.4), "wrist")
        f.plate(at(n2 + 1, -107.0, z), NEAR, UP, (8.0, 8.0, 7.0), "knuckles")
        for k in range(2):
            chain(f, ((n2 - 4, -108 + 5 * k, z + 2 * k), (n2 - 13, -110 + 6 * k, z + 2 * k), (n2 - 22, -106 + 7 * k, z + 2 * k)), 4.4, 2.2, "great claw", 4.4, step=5.0)
    for x, m, n2, z in ((-42, -28, -40, 15.0), (-50, -40, -54, -11.0)):
        chain(f, ((x, -8, z), (m, -48, z)), 7.4, 6.8, "thigh", 6.6, step=5.4)
        f.plate(at(m, -53, z), NEAR, UP, (9.0, 8.6, 6.4), "knee")
        chain(f, ((m, -58, z), (n2, -100, z)), 6.0, 5.4, "shin", 6.0, step=5.2)
        chain(f, ((n2 - 4, -107, z), (n2 + 14, -110, z)), 6.0, 4.0, "foot", 5.4, step=5.0)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotOneTooth": (no_teeth, "The skeleton of a giant anteater at an ant heap: a long tube of a skull with no teeth in it at all.", "Thirty thousand a day, and never chewed one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
