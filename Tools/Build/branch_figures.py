#!/usr/bin/env python3
"""A tree built of squares, a nerve cell, an atoll and a raft of soap bubbles (FigureFlora).

    python3 Tools/Build/branch_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from orbit_figures import globe
from small_figures import cord
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def tree_of_squares():
    """A tree of squares: one great open square, two smaller ones standing on its top edge leaning apart with a three-cornered gap between, two more on each of those, and so on until the last ones curl over in leaves. The crystal is in the bottom square."""
    f = Figure()
    F = W.unit(NEAR * 0.98 + UP * 0.10)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    if float(Y @ UP) < 0:
        Y = -Y
    first = True
    lean = math.radians(41)

    def square(p, d, size, deep):
        nonlocal first
        n = np.cross(F, d)          # across the square, from its left foot
        n = n if float(n @ (X * float(d @ Y) - Y * float(d @ X))) > 0 else -n
        wide = max(3.0, size * 0.15)
        if size > 12.2:          # an open frame
            for a, e in ((p, d), (p + n * size, d), (p, n), (p + d * size, n)):
                inward = (n if float(e @ d) > 0.9 and np.allclose(a, p) else -n if float(e @ d) > 0.9 else d if np.allclose(a, p) else -d)
                m = max(1, round((size - wide) / 8.4))
                short = float(e @ d) > 0.9
                lo, hi = (0.0, size) if short else (wide, size - wide)
                for i in range(m):
                    c = a + e * (lo + (hi - lo) * (i + 0.5) / m) + inward * wide / 2
                    f.plate(c + F * (deep % 2 * 3.0), F, e, (wide * 0.95, 5.0, (hi - lo) / m * 0.94), "square", root=first)
                    first = False
        else:          # the small ones are whole
            f.plate(p + (d + n) * size / 2 + F * (deep % 2 * 3.0), F, d, (size * 0.90, 4.0, size * 0.90), "leaf")
        if deep == 0:
            return
        top = p + d * size
        l0 = size * math.cos(lean)
        d0 = d * math.cos(lean) - n * math.sin(lean)
        square(top, d0, l0, deep - 1)
        l1 = size * math.sin(lean)
        apex = top + (n * math.cos(lean) + d * math.sin(lean)) * l0
        d1 = d * math.sin(lean) + n * math.cos(lean)
        square(apex, d1, l1, deep - 1)
    side = 39.0
    square(X * -side / 2 - Y * side * 0.5, Y, side, 6)
    return f.finish(13.0, heart=ROOM)


def nerve_cell():
    """A nerve cell: a small round body with the crystal in it, forking arms reaching out of one side of it, and out of the other one long line wearing its sheath in beads, which splays at its far end into little feet."""
    f = Figure()
    rng = np.random.default_rng(5)
    globe(f, A * 0.0, 15.5, "body", root=True)
    line = W.unit(A * 0.84 - UP * 0.52 + B * 0.16)

    def arm(p, d, long, wide, forks):
        """One forking arm: short straight steps, each turned a little, thinner all the way out."""
        n = max(2, round(long / 11.0))
        for i in range(n):
            q = p + d * long / n
            e = W.unit(q - p)
            w = max(2.4, wide * (1 - 0.5 * i / n))
            s = W.unit(np.cross(e, B + UP * 0.2))
            for k in range(2):
                f.plate(p + (q - p) * (k + 0.5) / 2, s, e, (w, w * 0.75, long / n / 2 * 0.98), "arm")
            p = q
            d = W.unit(d + (A * rng.uniform(-1, 1) + UP * rng.uniform(-1, 1) + B * rng.uniform(-1, 1)) * 0.20)
        if forks:
            s = W.unit(np.cross(d, A * rng.uniform(-1, 1) + UP * rng.uniform(-1, 1) + B * rng.uniform(-1, 1)))
            for z in (0.52, -0.52):
                arm(p, W.unit(d + s * z), long * 0.80, wide * 0.68, forks - 1)
    for k in range(9):          # the arms, all on the side away from the long line
        y = 1 - 2 * (k + 0.5) / 11
        a = k * W.GOLDEN
        s1 = W.unit(np.cross(line, UP))
        s2 = np.cross(line, s1)
        d = W.unit(-line * y + (s1 * math.cos(a) + s2 * math.sin(a)) * math.sqrt(max(0.0, 1 - y * y)))
        arm(d * 17.5, d, 28.0, 6.4, 2)

    def way(v):
        return line * (17.0 + 98.0 * v) + UP * (15.0 * math.sin(v * 5.4)) + B * (7.0 * math.sin(v * 4.0))
    fine = [way(v) for v in np.linspace(0, 1, 500)]
    cord(f, fine, 2.6, 2.6, "line", step=7.4)
    beads = 4
    for b in range(beads):          # the sheath: long beads with a bare gap between each two
        lo, hi = (b + 0.32) / (beads + 0.3), (b + 1.12) / (beads + 0.3)
        for i in range(2):
            v = lo + (hi - lo) * (i + 0.5) / 2
            c, e = way(v), W.unit(way(v + 0.01) - way(v - 0.01))
            s1 = W.unit(np.cross(e, B))
            s2 = np.cross(e, s1)
            for k in range(6):
                a = (k + 0.5) * TAU / 6
                o = s1 * math.cos(a) + s2 * math.sin(a)
                f.plate(c + o * 6.6, o, e, (6.6, 2.6, (hi - lo) * 52.0 * 0.95), "sheath")
    end, e = way(1.0), W.unit(way(1.0) - way(0.98))
    s1 = W.unit(np.cross(e, B))
    s2 = np.cross(e, s1)
    for k in range(5):          # little feet at the far end
        a = k * TAU / 5
        o = s1 * math.cos(a) + s2 * math.sin(a)
        d = W.unit(e + o * 0.75)
        for i in range(3):
            f.plate(end + d * (4.5 + 7.6 * i), W.unit(np.cross(d, s1 + s2 * 0.3)), d, (2.6, 2.2, 7.4), "foot")
        f.plate(end + d * 27.0, d, o, (6.4, 4.0, 6.4), "foot")
    return f.finish(13.0, heart=ROOM)


def atoll():
    """An atoll: a low broken ring of sand and palm trees standing round a still lagoon with the crystal in it, a skirt of reef stepping down outside it, and one gap where the sea comes in."""
    f = Figure()
    n = W.unit(UP * 0.93 + B * 0.36)
    x = W.unit(A - n * float(A @ n))
    z = np.cross(n, x)
    if float(z @ NEAR) < 0:
        z = -z

    def at(a, r, h=0.0):
        r *= 1.0 + 0.07 * math.sin(2 * a + 0.6) + 0.04 * math.sin(3 * a)
        return (x * math.cos(a) * 1.12 + z * math.sin(a)) * r + n * h
    for ring, (r, h, part, wide) in enumerate(((52.0, 1.0, "sand", 9.0), (61.0, 3.4, "sand", 9.6), (70.5, 1.0, "sand", 9.0), (81.0, -7.0, "reef", 9.4), (91.0, -15.0, "reef", 9.0))):
        m = round(TAU * r * 1.06 / 9.6)
        for i in range(m):
            a = (i + 0.5 * (ring % 2)) * TAU / m
            if 0.85 < a < 1.16 + 0.003 * r and part == "sand":
                continue
            p, q = at(a - 0.04, r, h), at(a + 0.04, r, h)
            f.plate(at(a, r, h + 1.1 * math.sin(i * 2.4 + ring)), n, W.unit(q - p), (wide * 0.94, 3.6, TAU * r * 1.06 / m * 0.93), part, root=(ring == 0 and i == 0))
    for r in (20.0, 31.0, 41.5):          # still water: three fine ripples round the crystal
        m = round(TAU * r / 10.4)
        for i in range(m):
            a = i * TAU / m
            f.plate(at(a, r, -5.0), n, np.cross(n, W.unit(x * math.cos(a) + z * math.sin(a))), (3.0, 2.4, 8.4), "water")
    for i, a in enumerate((0.25, 1.75, 2.15, 2.95, 3.55, 3.95, 4.75, 5.25, 5.65)):          # palms, leaning out over the water
        foot = at(a, 61.0, 6.0)
        out = W.unit(foot - n * float(foot @ n)) * (1 if i % 3 else -1)
        tall = 34.0 + 9.0 * math.sin(i * 2.2)
        stem = [foot + UP * tall * v + out * 13.0 * v * v for v in np.linspace(0, 1, 60)]
        cord(f, stem, 3.4, 3.4, "palm", step=7.6)
        top = stem[-1] + UP * 1.5
        for k in range(6):
            b = k * TAU / 6 + i
            d = A * math.cos(b) + B * math.sin(b)
            f.plate(top + d * 5.6 + UP * 1.6, W.unit(UP - d * 0.1), W.unit(d + UP * 0.25), (3.6, 1.8, 8.4), "frond")
            f.plate(top + d * 13.4 - UP * 0.4, W.unit(UP + d * 0.6), W.unit(d - UP * 0.65), (3.0, 1.8, 8.0), "frond")
    return f.finish(13.0, heart=ROOM)


def bubble_raft():
    """A raft of soap bubbles: a big one with the crystal in it and seven others pressed against it and one another, each a round cage of fine hoops, flattened where they meet."""
    f = Figure()
    balls = [(np.zeros(3), 40.0), (A * 57 + UP * 16, 30.0), (A * -50 + UP * 30 + B * 8, 28.0), (A * 22 + UP * -52 + B * 8, 27.0), (A * -40 + UP * -36 + B * 16, 23.0), (A * 14 + UP * 60 + B * 4, 24.0), (A * 78 + UP * -30, 21.0), (A * -84 + UP * -4, 17.0), (A * 49 + UP * 62 + B * 6, 13.0)]
    for i, (c, r) in enumerate(balls):
        others = [(q, s) for j, (q, s) in enumerate(balls) if j != i]
        ax = W.unit(UP + A * 0.5 * math.sin(i * 2.0) + B * 0.4)
        s1 = W.unit(np.cross(ax, B + A * 0.2))
        s2 = np.cross(ax, s1)
        hoops = [("m", k * math.pi / 4) for k in range(4)] + [("p", v) for v in ((-0.5, 0.0, 0.5) if r > 25 else (0.0,))]
        for kind, v in hoops:
            if kind == "m":
                u = s1 * math.cos(v) + s2 * math.sin(v)
                pts = lambda t, u=u: c + (ax * math.cos(t) + u * math.sin(t)) * r
                rr = r
            else:
                rr = r * math.sqrt(1 - v * v)
                pts = lambda t, v=v, rr=rr: c + ax * v * r + (s1 * math.cos(t) + s2 * math.sin(t)) * rr
            m = max(6, round(TAU * rr / 9.2))
            for k in range(m):
                t = (k + 0.5) * TAU / m
                p = pts(t)
                if any(float(np.linalg.norm(p - q)) < s for q, s in others):
                    continue
                f.plate(p, W.unit(p - c), W.unit(pts(t + 0.05) - pts(t - 0.05)), (3.2, 2.4, TAU * rr / m * 0.94), "film", root=(i == 0 and kind == "p" and v == 0.0 and k == 0))
        for q, s in others:          # the flat round wall where two of them meet
            d = float(np.linalg.norm(q - c))
            if d >= r + s or r < s or (r == s and i > 0):
                continue
            h = (d * d + r * r - s * s) / (2 * d)
            w = math.sqrt(max(0.0, r * r - h * h))
            u = (q - c) / d
            e1 = W.unit(np.cross(u, UP + B * 0.3))
            e2 = np.cross(u, e1)
            m = max(5, round(TAU * w / 9.0))
            for k in range(m):
                a = k * TAU / m
                o = e1 * math.cos(a) + e2 * math.sin(a)
                f.plate(c + u * h + o * w, o, np.cross(u, o), (4.4, 3.0, TAU * w / m * 0.93), "wall")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SquareTree": (tree_of_squares, "a great open square with two smaller ones leaning apart on its top, two more on each of those, and so on until they curl over in leaves",
        "One rule, followed all the way out. Each element is its own plant."),
    "NerveCell": (nerve_cell, "a small round body with forking arms on one side, and one long line on the other wearing a sheath in beads and ending in little feet",
        "It has one thing to say and has been waiting to say it. Each element is its own plant."),
    "Atoll": (atoll, "a low broken ring of sand and palm trees round a still lagoon, a skirt of reef stepping down outside it",
        "There was a mountain in the middle once. Each element is its own plant."),
    "BubbleRaft": (bubble_raft, "a big soap bubble and eight others pressed against it and one another, flattened where they meet",
        "Nobody breathe. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
