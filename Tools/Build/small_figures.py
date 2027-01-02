#!/usr/bin/env python3
"""The smallest and the furthest: a chromosome, a shell cut in half and two stars, one robbing the other (FigureFlora).

    python3 Tools/Build/small_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from orbit_figures import globe
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def cord(f, fine, wide, thick, part, step=9.4, toward=None, fill=0.94, root=False):
    """A line laid through closely spaced points, one flat piece to a step."""
    pts = [fine[0]]
    for p in fine[1:]:
        if float(np.linalg.norm(p - pts[-1])) >= step:
            pts.append(p)
    for p, q in zip(pts, pts[1:]):
        d = W.unit(q - p)
        v = B if toward is None else toward((p + q) / 2)
        if abs(float(v @ d)) > 0.95:
            v = UP
        f.plate((p + q) / 2, W.unit(v - d * float(v @ d)), d, (wide, thick, float(np.linalg.norm(q - p)) * fill), part, root=root)
        root = False


def chromosome():
    """A chromosome: two fat sausages of tightly wound cord lying side by side, pinched together at one narrow waist so that the four round-ended arms spread like an X, the crystal at the waist."""
    f = Figure()
    first = True
    for side in (-1, 1):
        fine = []
        for v in np.linspace(-1, 1, 600):
            y = v * 88.0 + 4.0
            out = 15.5 + 28.0 * (1 - math.exp(-(y / 36.0) ** 2)) + 5.0 * abs(v) ** 2
            fine.append((A * side * out + UP * y * (1.0 if y > 0 else 1.18), v))
        run, last, turn = 0.0, fine[0][0], 0
        long = sum(float(np.linalg.norm(b[0] - a[0])) for a, b in zip(fine, fine[1:]))
        for (p, v), (q, _) in zip(fine, fine[1:]):
            run += float(np.linalg.norm(q - p))
            if float(np.linalg.norm(q - last)) < 6.4:
                continue
            last = q
            d = W.unit(q - p)
            e = min(run, long - run)          # rounded at the ends
            r = 17.5 * math.sqrt(min(1.0, max(0.12, 1 - (1 - min(1.0, e / 17.5)) ** 2)))
            y = float(q @ UP)
            r *= 1 - 0.42 * math.exp(-(y / 13.0) ** 2)
            o1 = W.unit(B - d * float(B @ d))
            o2 = np.cross(d, o1)
            m = max(4, round(TAU * r / 9.0))
            for i in range(m):          # each turn of the winding leans
                a = (i + 0.5 * (turn % 2)) * TAU / m
                s = o1 * math.cos(a) + o2 * math.sin(a)
                f.plate(q + s * r, s, W.unit(np.cross(d, s) + d * 0.16), (5.4, 4.2, TAU * r / m * 0.93), "winding", root=first)
                first = False
            turn += 1
    return f.finish(13.0, heart=ROOM)


def cut_shell():
    """A nautilus shell cut in half: one smooth spiral wall that widens as it turns, closed off behind by curved walls into more than twenty rooms, each bigger than the last, the biggest left open, with a little bead of a pipe through every wall."""
    f = Figure()
    grow = math.log(2.6) / TAU          # two and a half times wider every turn
    turns = 2.65

    def at(a):
        r = 101.0 * math.exp(grow * (a - turns * TAU))
        return A * r * math.cos(-a + 0.9) + UP * r * math.sin(-a + 0.9)
    lo = 0.84 * TAU
    fine = [at(a) for a in np.linspace(lo, turns * TAU, 3000)]
    for deep, part in ((0.0, "wall"), (9.6, "wall"), (-9.6, "wall")):
        cord(f, [p + B * deep * min(1.0, float(np.linalg.norm(p)) / 40.0) for p in fine], 8.8, 4.2, part, step=8.4, toward=lambda p: W.unit(p + B * 0.001), root=deep == 0.0)
    a = turns * TAU - 0.31 * TAU          # the open room in front, then wall after wall
    while a > 1.12 * TAU:
        p, q = at(a), at(a - TAU)
        if a - TAU < lo:          # the first rooms stand on the crystal
            q = W.unit(q) * float(np.linalg.norm(at(lo)))
        d = q - p
        back = W.unit(np.cross(d, B))
        if float(back @ (at(a - 0.05) - p)) < 0:
            back = -back
        long = float(np.linalg.norm(d))
        arc = [p + d * v + back * long * 0.30 * math.sin(math.pi * v) for v in np.linspace(0.07, 0.93, 120)]
        m = max(1, round(long / 9.6))          # real walls, set across the shell from side to side
        for g in range(m):
            c0, c1 = arc[round(g * (len(arc) - 1) / m)], arc[round((g + 1) * (len(arc) - 1) / m)]
            e = W.unit(c1 - c0)
            for side in (-1, 1):
                f.plate((c0 + c1) / 2 + B * side * 6.0, W.unit(np.cross(e, B)), e, (11.4, 3.2, float(np.linalg.norm(c1 - c0)) * 0.94), "room")
        a -= 0.34
    return f.finish(13.0, heart=ROOM)


def robber_star():
    """Two stars, one robbing the other: a big soft star drawn out to a point on one side, a stream of its stuff curling away from the point, and a broad thin whirling disc round a tiny bright star. The crystal rides in the stream between them."""
    f = Figure()
    n = W.unit(UP * 0.90 + B * 0.42)
    x = W.unit(A - n * float(A @ n))
    z = np.cross(n, x)
    small = x * -53.0
    for c in range(6):          # the stream, a tube of cords round the crystal, narrowing as it curls into the rim of the disc
        o = c * TAU / 6
        fine = []
        for v in np.linspace(0, 1, 300):
            a = -1.25 * max(0.0, v * 1.15 - 0.15) ** 1.5
            wide = 16.0 - 12.0 * min(1.0, v * 1.5)
            r = 68.0 - 21.0 * v + wide * math.cos(o)
            fine.append(small + x * r * math.cos(a) + z * r * math.sin(a) + n * wide * math.sin(o) * 0.9)
        cord(f, fine, 5.0, 3.2, "stream", step=8.8, toward=lambda p: n if abs(math.sin(o)) > 0.5 else z, root=c == 0)
    globe(f, small, 14.0, "small", up=n)
    for k, r in enumerate((23.0, 32.0, 41.0)):
        m = round(TAU * r / 9.6)
        for i in range(m):
            a = (i + 0.37 * k) * TAU / m
            s = x * math.cos(a) + z * math.sin(a)
            f.plate(small + s * r, n, np.cross(n, s), (7.6, 3.0, TAU * r / m * 0.92), "disc")
    big = x * 62.0
    rows = 13
    for g in range(rows):          # the big star, a ball drawn out towards the small one
        v = (g + 0.5) / rows
        th = math.pi * v
        along = math.cos(th)
        r = 35.0 * math.sin(th)
        q = -35.0 * along
        if q < 0:
            q *= 1.0 + 0.50 * (-q / 35.0) ** 3
            r *= 1.0 - 0.14 * (-q / 52.0) ** 2
        m = max(3, round(TAU * r / 9.2))
        for i in range(m):
            a = (i + 0.5 * (g % 2)) * TAU / m
            s = n * math.cos(a) + z * math.sin(a)
            f.plate(big + x * q + s * r, W.unit(s * math.sin(th) + x * -along), W.unit(x * math.sin(th) + s * along), (TAU * r / m * 0.92, 3.4, 8.6), "big")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Chromosome": (chromosome, "two fat rods of tightly wound cord pinched together at one waist, four round-ended arms spread like an X",
        "Instructions, folded very small. Each element is its own plant."),
    "CutShell": (cut_shell, "one spiral wall that widens as it turns, closed off behind by curved walls into rooms, each bigger than the last",
        "It moved out of every room but one. Each element is its own plant."),
    "RobberStar": (robber_star, "a big star drawn out to a point, a stream curling away from it, and a thin whirling disc round a tiny one",
        "The small one is eating. It has been for some time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
