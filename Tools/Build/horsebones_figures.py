#!/usr/bin/env python3
"""The skeleton of a horse at full gallop, each leg ending in one single toe."""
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


def on_twelve_nails(seed=0):
    """A horse's skeleton at the gallop, from the side, facing right: a long wedge of a skull with a row of cheek teeth, an
    arched neck of seven bones, high spines at the withers, a deep ribcage, front legs reaching far forward and back legs
    driving behind, each leg ending in one single hoof, and a tail flying."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.92 * p + RIGHT * 5.0 + UP * 2.0, n, a, tuple(0.9 * v for v in s), part)
    skull = ((50, 78), (57, 89), (70, 90), (88, 76), (108, 57), (113, 48), (108, 41), (97, 44), (78, 55), (60, 62))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 2.0, 3.4, holes=((70, 79, 4.8), (100, 53, 2.6)))
    chain(f, ((57, 60, 0), (64, 51, 0), (78, 48, 0), (92, 40, 0), (105, 37, 0)), 8.0, 3.6, "jaw", 5.0, step=4.8)
    neck = [(51.0, 78.0), (43.0, 72.0), (37.0, 64.0), (33.0, 54.0), (30.0, 44.0), (25.0, 34.0), (18.0, 26.0), (9.0, 21.0)]
    for (x0, y0), (x1, y1) in zip(neck, neck[1:]):
        a, b = at(x0, y0, 4.0), at(x1, y1, 4.0)
        d = W.unit(b - a)
        f.plate((a + b) / 2, NEAR, d, (10.0, 8.0, float(np.linalg.norm(b - a)) * 0.84), "neck bone")
        f.plate((a + b) / 2 + W.unit(np.cross(NEAR, d)) * 8.0, NEAR, d, (3.4, 4.0, 4.4), "neck bone's crest")
    S = backbone(f, ((4, 20), (-16, 20), (-40, 23), (-60, 24), (-76, 18)), 6.4, 5.6, 5.6, lambda q: 17.0 * math.exp(-((q - 0.12) / 0.22) ** 2) + 5.0)
    ribs(f, S, 0, 11, 42.0, 15.0, -2.0, w=2.6, taper=0.9)
    shape(f, ((4, 22), (12, 20), (26, -6), (20, -10), (8, 4)), 0.0, 0.0, 1.0, "shoulder blade", 11.0, 3.5)
    shape(f, ((-56, 28), (-48, 18), (-60, 8), (-78, 4), (-82, 12), (-70, 22)), 0.0, 0.0, 1.0, "hip", 8.0, 3.5)
    legs = (((22, -10), (12, -26), (46, -36), (78, -34), (90, -44), 14.0), ((18, -10), (8, -28), (36, -52), (60, -66), (66, -78), -9.0),
            ((-66, 6), (-50, -16), (-74, -40), (-90, -70), (-97, -85), 14.0), ((-68, 6), (-58, -20), (-82, -32), (-104, -52), (-113, -65), -9.0))
    for a, b, c, d, e, z in legs:
        for (p, q, w0, w1, nm) in ((a, b, 6.6, 6.0, "upper leg"), (b, c, 6.0, 5.0, "lower leg"), (c, d, 4.4, 4.0, "cannon bone"), (d, e, 4.0, 4.0, "pastern")):
            u = np.array(q, float) - np.array(p, float)
            u = u / float(np.linalg.norm(u))
            chain(f, ((p[0] + 3 * u[0], p[1] + 3 * u[1], z), (q[0] - 3 * u[0], q[1] - 3 * u[1], z)), w0, w1, nm, 5.0, step=5.2)
        for p in (b, c, d):
            f.plate(at(p[0], p[1], z), NEAR, UP, (6.8, 7.0, 6.8), "joint")
        u = np.array(e, float) - np.array(d, float)
        f.plate(at(e[0] + 0.12 * u[0], e[1] + 0.12 * u[1], z), NEAR, at(*u), (9.0, 7.4, 6.4), "hoof")
    chain(f, ((-80, 16, 4), (-94, 22, 4), (-106, 16, 4), (-112, 4, 4)), 3.6, 2.0, "tail", 3.6, step=5.0)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OnFourNails": (on_twelve_nails, "The skeleton of a horse at full gallop, each leg ending in one single toe.", "All that thunder is four fingernails. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
