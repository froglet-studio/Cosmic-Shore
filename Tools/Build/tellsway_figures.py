#!/usr/bin/env python3
"""A bee's directions and two giraffes with a difference of opinion."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def sun(f, x, y, r, rays=10):
    orb(f, x, y, 0.0, r, "sun", 3.4)
    for i in range(rays):
        u = at(math.cos(TAU * i / rays), math.sin(TAU * i / rays))
        bar(f, at(x, y) + u * (r + 4.0), at(x, y) + u * (r + 12.0), 3.0, 3.0, "sunray", 7.4)


def bee(f, x, y, a, k):
    """A bee from above, heading along a: a head with feelers, a round middle with wings held back, a striped tail."""
    d, e = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
    c = at(x, y)

    def spot(p, q, z=0.0):
        return c + d * p * k + e * q * k + NEAR * z
    for p, r in ((15.0, 5.4), (4.0, 7.6)):
        q = spot(p, 0.0)
        orb(f, float(q @ RIGHT), float(q @ UP), 0.0, r * k, "bee", 3.0)
    for i, w in enumerate((15.0, 16.0, 13.0, 8.0)):                       # stripes, with dark between
        f.plate(spot(-7.0 - 6.4 * i, 0.0, 4.0), NEAR, e, (4.2 * k, 6.0, w * k), "stripe")
    for s in (-1.0, 1.0):
        u = W.unit(-d * 0.45 + e * s)
        for i, w in enumerate((6.0, 9.0, 11.0, 8.0)):
            f.plate(spot(4.0, 6.0 * s, 6.0) + u * (3.0 + 5.6 * i) * k, NEAR, u, (w * k, 2.4, 5.4 * k), "wing")
        bar(f, spot(19.0, 3.0 * s), spot(26.0, 8.0 * s), 1.8, 1.8, "feeler", 6.0)


def tells_the_way():
    """How a bee says where the flowers are: a bee in the middle on a zigzag line that runs up and to the right, and from the end of the line two loops that go back round either side to its start, an arrow on each; outside, the sun straight above and a flower off along the way the zigzag points."""
    f = Figure()
    A = math.radians(66.0)                                                # the way the line leans
    d, e = at(math.cos(A), math.sin(A)), at(-math.sin(A), math.cos(A))
    c = at(-24.0, -32.0)
    H = 52.0
    Z = [c + d * (-H + 2 * H * i / 14) + e * (8.0 if i % 2 else -8.0) * (0.0 if i in (0, 14) else 1.0) for i in range(15)]
    for i, (a, b) in enumerate(zip(Z, Z[1:])):
        if 6 <= i <= 12:
            continue                                                      # the bee stands here
        bar(f, a, b, 4.2, 4.2, "waggle", 7.0)
    for s in (-1.0, 1.0):
        P = []
        for q in np.linspace(0.10, math.pi - 0.04, 17):
            P.append(c + d * H * math.cos(q) + e * s * 66.0 * math.sin(q) ** 0.9)
        for i, (a, b) in enumerate(zip(P, P[1:])):
            bar(f, a, b, 4.4, 4.4, "loop", 9.0)
        m, u = P[9], W.unit(P[9] - P[7])
        for g in (-1.0, 1.0):
            v = W.unit(np.cross(NEAR, u))
            bar(f, m + u * 6.0 + v * 3.0 * g, m - u * 7.0 + v * 14.0 * g, 5.0, 4.4, "arrow", 7.0)
    q = c + d * 18.0
    bee(f, float(q @ RIGHT), float(q @ UP), A, 1.0)
    sun(f, -56.0, 66.0, 11.0)
    for i in range(3):                                                   # the way there, in dashes
        bar(f, c + d * (H + 9.0 + 10.0 * i), c + d * (H + 15.0 + 10.0 * i), 2.6, 2.6, "way", 6.0)
    x, y = float((c + d * (H + 62.0)) @ RIGHT), float((c + d * (H + 62.0)) @ UP)                                                     # the flower
    orb(f, x, y, 0.0, 7.0, "flower", 3.0)
    for i in range(8):
        u = at(math.cos(TAU * i / 8), math.sin(TAU * i / 8))
        for j, w in enumerate((6.0, 9.0, 7.0)):
            f.plate(at(x, y) + u * (10.0 + 5.4 * j), W.unit(NEAR + u * 0.2), u, (w, 2.8, 5.2), "petal")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def neck_and_neck():
    """Two bull giraffes fighting with their necks: both stood side by side with legs braced wide, one neck swung out low like a hammer, the other leaning back away from it, patches showing all over them."""
    f = Figure()
    G = -92.0
    for i in range(24):
        for g in range(3):
            f.plate(at(-90.0 + 180.0 * (i + 0.5) / 24, G + 0.9 * math.sin(i + g), 14.0 - 14.0 * g), UP, RIGHT, (13.2, 3.6, 7.2), "ground")

    def giraffe(cx, s, neck, z):
        """Side on, chest towards +x times s."""
        body = ((-30, 62), (-31, 74), (-24, 80), (-6, 84), (8, 92), (18, 90), (21, 78), (17, 64), (6, 56), (-14, 56))
        shape(f, body, cx, G, 0.86, "giraffe", 13.0, 5.4, (), s)
        for x0, x1, x2 in ((-25.0, -29.0, -31.0), (-19.0, -18.0, -15.0), (11.0, 9.0, 4.0), (16.0, 22.0, 27.0)):
            z = 7.0 if x0 in (-25.0, 16.0) else -7.0
            chain(f, ((cx + s * 0.86 * x0, G + 52.0, z), (cx + s * 0.86 * x1, G + 28.0, z), (cx + s * 0.86 * x2, G + 3.0, z)), 6.4, 4.4, "leg", 5.4, 8.0)
        chain(f, ((cx - 27.0 * s, G + 64.0, 0.0), (cx - 32.0 * s, G + 50.0, 0.0), (cx - 32.0 * s, G + 40.0, 0.0)), 2.4, 4.4, "tail", 2.4, 6.0)
        P = [(cx + s * x, G + y, z * min(1.0, i / 2.0)) for i, (x, y) in enumerate(neck)]
        chain(f, P, 15.0, 9.0, "neck", 9.0, 6.4)
        a, b = at(*P[-2]), at(*P[-1])
        d = W.unit(b - a)
        h = W.unit(d * 0.25 + at(s, -0.3))
        q = b + d * 3.0
        for i, w in enumerate((10.0, 9.0, 7.0, 6.0)):
            f.plate(q + h * (5.4 * i), NEAR, h, (w, 8.0 - i, 5.2), "head")
        n = np.cross(NEAR, h) * s
        for g in (-1.0, 1.0):
            bar(f, q + n * 5.0 + NEAR * 3.0 * g, q + n * 13.0 + NEAR * 3.4 * g - h * 1.0, 2.6, 2.6, "horn", 4.4)
            f.plate(q + n * 5.0 - h * 6.0 + NEAR * 5.0 * g, NEAR, W.unit(n * 0.5 - h), (3.4, 2.4, 6.4), "ear")
    giraffe(-42.0, 1.0, ((13, 76), (18, 98), (30, 114), (48, 122), (66, 121)), 15.0)
    giraffe(44.0, -1.0, ((14, 76), (16, 100), (12, 124), (3, 143), (-8, 158)), -13.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TellsTheWay": (tells_the_way, "How a bee says where the flowers are: a zigzag run with a loop back on either side, the sun above and the flower off along the way it points.", "Up means towards the sun. Each element is its own plant."),
    "NeckAndNeck": (neck_and_neck, "Two bull giraffes fighting: one neck swung out low like a hammer, the other leaning back from it.", "Nobody ducks at that height. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
