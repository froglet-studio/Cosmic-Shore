#!/usr/bin/env python3
"""The skeleton of a hummingbird hovering at a flower: a needle, a wing that is all hand, and a great keel."""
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


def two_grams(seed=0):
    """A hummingbird's skeleton hovering at a flower, from the side, facing right: a bill like a needle, longer than its head,
    reaching into a trumpet flower, a round skull that is mostly eye hole, a neck in an S, an enormous keeled breastbone,
    wings thrown up and back that are nearly all hand and finger with the long quills on them, tiny feet and a short tail."""
    f = Figure()
    skull = ((14, 52), (18, 60), (17, 70), (8, 77), (-4, 76), (-11, 67), (-9, 56), (2, 50))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 2.0, 3.0, holes=((5, 64, 6.6),))
    chain(f, ((20, 64, 0), (58, 70, 0)), 4.0, 2.2, "bill", 3.6, step=5.2)
    chain(f, ((19, 58, 0), (58, 66, 0)), 3.0, 1.8, "bill", 3.4, step=5.2)
    for i in range(5):                                                    # the flower, its mouth to the left
        q = i / 4.0
        r = 17.0 - 12.5 * q ** 0.7
        n = max(5, round(TAU * r / 7.0))
        for k in range(n):
            a = TAU * (k + 0.5 * (i % 2)) / n
            u = UP * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(62.0 + 24.0 * q, 70.0 + 5.0 * q) + u * r, W.unit(u + RIGHT * 0.4), RIGHT, (TAU * r / n * 0.84, 2.6, 6.0), "flower")
    chain(f, ((88, 76, 0), (91, 60, 0), (88, 30, 0), (90, -10, 0)), 3.6, 4.4, "stalk", 4.0, step=5.6)
    S = backbone(f, ((-6, 53), (-16, 47), (-18, 38), (-12, 30), (-14, 18), (-24, 0), (-34, -20), (-40, -34)), 5.6, 6.0, 5.4, None)
    ribs(f, S, 7, 6, 27.0, 11.0, 3.0, w=2.4, taper=0.6)
    keel = ((-6, 24), (10, 22), (27, 8), (33, -12), (26, -32), (8, -46), (-10, -50), (-6, -38), (6, -24), (8, -6), (2, 10))
    shape(f, keel, 0.0, 0.0, 1.0, "keel", 0.0, 3.6)
    for z, k in ((12.0, 0.0), (-12.0, 1.0)):                              # wings up and back, one behind the other
        sh = np.array([-14.0, 27.0])
        tilt = math.radians(118.0 - 40.0 * k)
        u = np.array([math.cos(tilt), math.sin(tilt)])
        v = np.array([-u[1], u[0]])
        e = sh + u * 13.0
        w = e + u * 15.0
        chain(f, ((*(sh + u * 3), z), (*e, z)), 6.0, 5.6, "upper arm", 5.0, step=4.8)
        for g in (-2.4, 2.4):
            chain(f, ((*(e + u * 3 + v * g), z), (*(w + v * g), z)), 3.2, 3.0, "forearm", 4.0, step=4.8)
        tip = w + u * 32.0
        chain(f, ((*(w + u * 3), z), (*tip, z)), 5.4, 3.2, "hand", 4.4, step=5.0)
        for j in range(8):
            q = j / 7.0
            p = e + (tip - e) * q
            d = v * (1.0 - 0.8 * q) + u * (0.25 + 1.0 * q)
            d = d / np.linalg.norm(d)
            chain(f, ((*(p + d * 5), z), (*(p + d * (24.0 + 13.0 * q)), z)), 2.4, 1.6, "quill", 2.6, step=5.6)
    chain(f, ((-42, -38, 2), (-48, -50, 2)), 6.0, 5.4, "tail bone", 5.0, step=5.0)
    for k in range(5):
        a = math.radians(-128 + 11 * k)
        p = np.array([-50.0, -54.0])
        u = np.array([math.cos(a), math.sin(a)])
        chain(f, ((*(p + u * 3), 2), (*(p + u * 42), 2)), 2.8, 2.0, "tail quill", 3.0, step=5.6)
    shape(f, ((-30, -20), (-20, -32), (-28, -44), (-40, -42), (-42, -32)), 0.0, 0.0, 1.0, "hip", 4.0, 3.3)
    for g in (0.0, 9.0):
        chain(f, ((-26 + g, -45, 8 - g), (-18 + g, -54, 8 - g), (-24 + g, -64, 8 - g)), 3.6, 3.0, "leg", 3.6, step=4.6)
        for j in (-1.0, 0.0, 1.0):
            bar(f, at(-24 + g, -66, 8 - g), at(-20 + g + 5 * j, -76, 8 - g), 2.2, 2.6, "toe", 4.6)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllEngine": (two_grams, "The skeleton of a hummingbird hovering at a flower: a needle, a wing that is all hand, and a great keel.", "Mostly engine. The rest is a straw. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
