#!/usr/bin/env python3
"""The skeleton of a stegosaur: a row of standing plates, four spikes on the tail, and a very small head."""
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


def plates_and_spikes(seed=0):
    """A stegosaur's skeleton from the side, facing right: a very small narrow skull held low, a back that rises in a high
    arch over the hips, two rows of great upright kite-shaped plates along it from neck to tail, ribs, short front legs
    and long back ones, and a tail with four long spikes at its end."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.92 * p + RIGHT * 13.0 + UP * -6.0, n, a, tuple(0.94 * v for v in s), part)
    skull = ((78, -18), (84, -8), (94, -8), (108, -20), (114, -30), (108, -32), (92, -28))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 1.0, 3.2, holes=((92, -15, 3.6),))
    chain(f, ((86, -31, 0), (100, -36, 0), (110, -36, 0)), 3.0, 2.6, "jaw", 3.6, step=4.6)
    arc = ((80, -14), (64, -8), (48, 6), (28, 24), (4, 38), (-22, 42), (-44, 34), (-64, 18), (-84, 6), (-106, 4))
    S = backbone(f, arc, 7.6, 3.2, 6.2, lambda q: 5.0 if q < 0.9 else 0.0)
    ribs(f, S, 7, 10, 48.0, 16.0, -1.0, w=2.8, taper=1.0)
    sizes = (9, 13, 17, 22, 27, 32, 35, 33, 26, 18, 12)
    for k, h in enumerate(sizes):
        i = 1 + int(round(k * 2.62))
        x, y = S[min(i, len(S) - 1)]
        a = S[max(0, i - 1)]
        b = S[min(len(S) - 1, i + 1)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        L = math.hypot(dx, dy)
        ox, oy = -dy / L, dx / L
        z = 9.0 if k % 2 else -3.0
        base = at(x + ox * 11.0, y + oy * 11.0, z)
        U, V = at(ox, oy), at(dx / L, dy / L)
        n = max(3, round(h * 1.15 / 5.0))
        for r in range(n):
            q = (r + 0.5) / n
            w = h * 0.86 * (0.55 + 0.9 * q if q < 0.42 else (0.93 * (1.0 - q) / 0.58 + 0.08))
            m = max(1, round(w / 6.0))
            for j in range(m):
                f.plate(base + U * h * 1.15 * q + V * (-w / 2 + w * (j + 0.5) / m), NEAR, U, (w / m * 0.93, 4.4, h * 1.15 / n * 0.93), "plate")
    for i, (x0, y0) in enumerate(((-92, 6), (-103, 5))):
        for z, dx in ((9.0, 0.0), (-6.0, -5.0)):
            chain(f, ((x0, y0 + 4, z), (x0 - 6 + dx, y0 + 22, 1.6 * z), (x0 - 7 + dx, y0 + 38, 2.2 * z)), 4.6, 2.0, "tail spike", 4.6, step=5.0)
    shape(f, ((44, 0), (54, -2), (52, -22), (44, -30), (38, -16)), 0.0, 0.0, 1.0, "shoulder blade", 11.0, 3.6)
    shape(f, ((-42, 28), (-18, 34), (-12, 22), (-24, 12), (-40, 14)), 0.0, 0.0, 1.0, "hip", 13.0, 3.7)
    chain(f, ((-36, 10, 6), (-50, -6, 6), (-56, -20, 6)), 4.2, 3.2, "hip's back bone", 5.0, step=5.0)
    for x, y, m, h, n, z in ((47, -28, 38, -52, 44, 14.0), (40, -28, 30, -52, 34, -10.0), (-26, 10, -18, -46, -26, 14.0), (-34, 10, -27, -46, -36, -10.0)):
        chain(f, ((x, y, z), (m, h + 6, z)), 7.8, 7.0, "upper leg", 7.0, step=5.4)
        f.plate(at(m, h + 1, z), NEAR, UP, (9.4, 9.0, 6.4), "knee")
        chain(f, ((m, h - 5, z), (n, -82, z)), 6.4, 6.0, "lower leg", 6.4, step=5.4)
        for g in (-1.0, 0.0, 1.0):
            f.plate(at(n + 4.6 * g + 2.0, -89.0, z), NEAR, UP, (4.0, 7.0, 7.0), "toe")
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PlatesAndSpikes": (plates_and_spikes, "The skeleton of a stegosaur: a row of standing plates, four spikes on the tail, and a very small head.", "The thinking was done at one end and the talking at the other. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
