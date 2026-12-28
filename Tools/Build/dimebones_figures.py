#!/usr/bin/env python3
"""The skeleton of a dimetrodon: a sail of bones as tall as the beast is long."""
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


def sail_first(seed=0):
    """A dimetrodon's skeleton from the side, facing right: a deep skull with a big hole behind the eye and long front
    teeth, a low body on four short sprawling legs, and out of the backbone a tall sail of long thin spines like a fan,
    joined near their tips by a thin edge; a tapering tail."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.94 * p + RIGHT * 4.0 + UP * 16.0, n, a, tuple(0.94 * v for v in s), part)
    skull = ((44, -34), (46, -18), (58, -10), (74, -12), (92, -22), (96, -32), (88, -38), (78, -34), (64, -38), (52, -42))
    shape(f, skull, 0.0, -4.0, 1.0, "skull", 2.0, 3.5, holes=((68, -20, 5.0), (55, -23, 4.4)))
    chain(f, ((46, -50, 0), (62, -56, 0), (80, -56, 0), (94, -52, 0)), 6.4, 4.6, "jaw", 5.4, step=5.0)
    for i in range(8):
        x = 62.0 + 4.4 * i
        L = 8.6 if i in (5, 6) else 5.0
        f.plate(at(x, -43.5 - 0.3 * L, 3.0), NEAR, UP, (2.2, 2.6, L), "tooth")
    pts = ((44, -28), (30, -34), (6, -34), (-22, -34), (-46, -38), (-64, -48), (-84, -62), (-104, -72))
    S = backbone(f, pts, 7.0, 2.6, 6.0)
    tips = []
    for i in range(1, 20):
        x, y = S[i]
        q = (i - 1) / 18.0
        L = 14.0 + 104.0 * math.sin(math.pi * (0.08 + 0.86 * q)) ** 0.9
        a = 0.36 - 0.86 * q
        tip = at(x + L * math.sin(a), y + 5.0 + L * math.cos(a), 4.0)
        bar(f, at(x, y + 5.0, 4.0), tip, 2.8, 3.0, "sail spine", 6.4)
        tips.append(tip)
        for r in (0.36, 0.62, 0.86):
            if i > 1:
                a0, a1 = pre[r], at(x + r * L * math.sin(a), y + 5.0 + r * L * math.cos(a), 4.0)
                f.plate((a0 + a1) / 2, NEAR, W.unit(a1 - a0), (1.8, 1.8, float(np.linalg.norm(a1 - a0)) * 0.62), "sail")
        pre = {r: at(x + r * L * math.sin(a), y + 5.0 + r * L * math.cos(a), 4.0) for r in (0.36, 0.62, 0.86)}
    ribs(f, S, 3, 12, 36.0, 16.0, -1.0, w=2.6, taper=0.9)
    for x, m, h, n2, z in ((26, 38, -56, 32, 16.0), (20, 30, -56, 40, -12.0), (-48, -34, -58, -42, 16.0), (-54, -40, -58, -28, -12.0)):
        chain(f, ((x, -46, z * 0.7), (m, h - 4, z)), 7.0, 6.0, "upper leg", 6.0, step=5.0)
        f.plate(at(m, h - 9, z), NEAR, UP, (8.0, 8.0, 6.4), "joint")
        for g in (-2.0, 2.0):
            chain(f, ((m + g, h - 14, z), (n2 + g, -94, z)), 3.0, 2.8, "lower leg", 4.0, step=5.0)
        for g in (-1.5, -0.5, 0.5, 1.5):
            bar(f, at(n2 + 2 * g + 1, -97.0, z), at(n2 + 5 * g + 8, -106.0 + 1.4 * abs(g), z), 2.6, 3.0, "toe", 5.0)
    del f.plate
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SailFirst": (sail_first, "The skeleton of a dimetrodon: a sail of bones as tall as the beast is long.", "It is nearer kin to you than to any dinosaur, and it never lets that show. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
