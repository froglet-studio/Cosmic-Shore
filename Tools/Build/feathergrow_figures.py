#!/usr/bin/env python3
"""How a feather grows: a bump, a pin in its sheath, the sheath splitting, and the open blade."""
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


def vane(f, x, y0, y1, w, part="open blade"):
    """The open blade of a feather from y0 up to y1: a shaft and slanting barbs on both sides, w long at the widest."""
    n = max(3, round((y1 - y0) / 5.2))
    chain(f, ((x, y0, 0), (x, y1, 0)), 3.0, 2.0, "shaft", 4.0, step=5.0)
    for i in range(n):
        u = (i + 0.5) / n
        L = w * math.sin(math.pi * min(1.0, 0.22 + 0.78 * (1 - u) ** 0.8)) if u > 0.5 else w * min(1.0, 0.55 + u)
        L = max(4.0, w * (1 - u ** 3.2) if u > 0.4 else w * (0.7 + 0.72 * u))
        y = y0 + (y1 - y0) * u
        for s in (-1, 1):
            d = W.unit(RIGHT * s + UP * 0.75)
            f.plate(at(x + s * 2.0, y) + d * (L / 2), NEAR, d, (4.0, 2.4, L), part)


def unpacks_itself():
    """How a feather grows, in four steps side by side, each standing in a strip of skin cut open: first only a bump with a small cone under it; then a pin, a smooth closed sheath standing up out of its pit with blood in its core; then the sheath split at the tip and the first tuft of barbs spreading out of it; last the whole feather, a shaft with its blade open on both sides and only the bare quill left in the skin; at the upper left the bird it belongs to, small, standing."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 24, *a, **k)
    top = -46.0
    xs = (-88, -48, 0, 62)
    for i in range(34):
        x = -106 + 6.0 * i
        if min(abs(x - q) for q in xs) < 8.5:
            continue
        for j in range(4):
            f.plate(at(x, top - 3 - 5.6 * j), NEAR, UP, (5.6, 12.0, 5.2), "skin")
    for i in range(34):
        f.plate(at(-106 + 6.0 * i, top - 27), NEAR, RIGHT, (4.0, 12.0, 5.8), "under the skin")
    for q in xs:
        for s in (-1, 1):
            chain(f, ((q + 7.5 * s, top, 0), (q + 7.5 * s, top - 18, 0), (q + 3 * s, top - 23, 0)), 2.6, 2.6, "pit", 9.0, step=4.8)
    # bump
    shape(f, [(-94, top - 1), (-92, top + 6), (-88, top + 9), (-84, top + 6), (-82, top - 1)], 0, 0, 1.0, "bump", 4.0, 3.2)
    chain(f, ((-88, top - 19, 0), (-88, top - 6, 0)), 7.0, 3.0, "cone", 6.0, step=4.0)
    # pin
    P = [(-53, top - 20), (-54, top + 8), (-53, top + 32), (-48, top + 44), (-43, top + 32), (-42, top + 8), (-43, top - 20)]
    rim(f, [(x, y) for x, y in P], "closed sheath", 3.4, 8.0, step=5.0)
    chain(f, ((-48, top - 17, 0), (-48, top + 26, 0)), 3.0, 2.0, "blood in the core", 3.4, step=5.0)
    # half open
    for s in (-1, 1):
        chain(f, ((s * 5, top - 20, 0), (s * 6, top + 8, 0), (s * 6.5, top + 36, 0)), 3.4, 3.0, "split sheath", 8.0, step=5.0)
        chain(f, ((s * 8, top + 38, 3), (s * 13, top + 34, 5)), 3.4, 2.4, "flake of the sheath", 3.0, step=4.0)
    chain(f, ((0, top - 17, 0), (0, top + 30, 0)), 3.0, 3.0, "shaft", 3.4, step=5.0)
    vane(f, 0, top + 33, top + 80, 21, "tuft")
    # whole
    chain(f, ((62, top - 20, 0), (62, top + 26, 0)), 6.0, 4.4, "quill", 6.0, step=5.0)
    vane(f, 62, top + 28, top + 148, 26)
    # whose skin it is
    bx, by = -74.0, 26.0
    D = [(-26, 8), (-22, 20), (-8, 27), (8, 28), (14, 40), (24, 46), (34, 42), (37, 33), (32, 22), (28, 8), (16, -2), (0, -6), (-16, -3)]
    beast(f, bx, by, D, "bird", (28, 37), 2.8, 3.4, 1.0)
    chain(f, ((bx + 38, by + 36, 0), (bx + 49, by + 32, 0)), 6.0, 2.4, "beak", 4.0, step=3.6)
    for i in range(3):
        chain(f, ((bx - 25, by + 12 - 2 * i, 0), (bx - 46, by + 10 - 6 * i, 0)), 4.0, 4.4, "tail feather", 3.0, step=5.0)
    for i in range(4):
        f.plate(at(bx - 12 + 6.5 * i, by + 11 + 0.8 * i, 6), NEAR, W.unit(RIGHT + UP * 0.35), (3.4, 2.4, 17.0 - 2 * i), "wing feather")
    for x in (2, 10):
        chain(f, ((bx + x, by - 6, 0), (bx + x + 1, by - 16, 0)), 2.0, 2.0, "leg", 2.4, step=4.0)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UnpacksItself": (unpacks_itself, "How a feather grows: a bump, a pin in its sheath, the sheath splitting, and the open blade.", "It came folded, with no instructions. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
