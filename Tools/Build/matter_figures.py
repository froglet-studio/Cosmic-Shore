#!/usr/bin/env python3
"""A salt crystal's lattice, a net of carbon rolled into a tube, the inner ear and ground split by a fault (FigureFlora).

    python3 Tools/Build/matter_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from small_figures import cord
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def salt_lattice():
    """Salt, as close as you can look: big and small balls taking turns at the corners of a stack of cubes, joined by thin rods, with the ball in the middle left out and the crystal in its place."""
    f = Figure()
    x = W.unit(A * 0.90 + B * 0.44)
    z = W.unit(np.cross(x, UP))
    z = z if float(z @ NEAR) > 0 else -z
    up = W.unit(UP * 0.97 + z * 0.24)
    z = W.unit(z - up * float(z @ up))
    x = W.unit(x - up * float(x @ up) - z * float(x @ z))
    gap, n = 31.0, 2
    first = True
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                p = (x * i + up * j + z * k) * gap
                if (i, j, k) != (0, 0, 0) and max(abs(i), abs(j), abs(k)) == n:          # only the outside is drawn, and the way in is open
                    big = (i + j + k) % 2 == 0
                    s = 6.6 if big else 9.0
                    if big:          # a ball: a block with a cap on every side
                        f.plate(p, z, up, (12.0, 12.0, 12.0), "big ball")
                    else:
                        f.plate(p, z, up, (s * 0.82, s * 0.82, s * 0.82), "small ball")
                for d, (a, b, c) in ((x, (1, 0, 0)), (up, (0, 1, 0)), (z, (0, 0, 1))):
                    q = (i + a, j + b, k + c)
                    if max(q) > n:
                        continue
                    on = sum(1 for u, v in zip((i, j, k), q) if abs(u) == n and abs(v) == n)
                    if on < 1:
                        continue
                    face = z if d is not z else up
                    for t in (0.36, 0.64):
                        c0 = p + d * gap * t
                        near = first and float(np.linalg.norm(c0)) < 69.0 and i == 0
                        f.plate(c0, face, d, (2.8, 2.8, gap * 0.25), "rod", root=near and float(np.linalg.norm(c0)) < 68)
                        first = first and not (near and float(np.linalg.norm(c0)) < 68)
    return f.finish(13.0, heart=ROOM)


def rolled_net():
    """One flat net of six-sided holes, as in soot and pencil lead, rolled up into a long open tube with a ball at every corner. The crystal is inside and you can fly right through from end to end."""
    f = Figure()
    axis = W.unit(A * 0.80 + B * 0.56 + UP * 0.22)
    s1 = W.unit(np.cross(axis, UP))
    s2 = np.cross(axis, s1)
    round_n, bond = 9, 15.4          # hexagons round the tube, and the length of a side
    r = round_n * bond * math.sqrt(3) / TAU
    long = 7

    def at(u, v):          # u round the tube in units of a hexagon's width, v along it
        a = u * TAU / round_n
        return (s1 * math.cos(a) + s2 * math.sin(a)) * r + axis * v
    first = True
    corners = {}
    for row in range(long + 1):
        y = (row - long / 2) * bond * 1.5
        for i in range(round_n):
            u = i + (0.5 if row % 2 else 0.0)
            corners[(row, i, 0)] = at(u, y - bond * 0.25)          # the lower corner of a zigzag
            corners[(row, i, 1)] = at(u + 0.5, y + bond * 0.25)          # and the upper one
    sides = []
    for row in range(long + 1):
        for i in range(round_n):
            sides.append((corners[(row, i, 0)], corners[(row, i, 1)]))
            sides.append((corners[(row, i, 1)], corners[(row, (i + 1) % round_n, 0)]))
            if row < long:          # straight up from an upper corner to the lower corner of the next row
                j = i if row % 2 == 0 else (i + 1) % round_n
                sides.append((corners[(row, i, 1)], corners[(row + 1, j, 0)]))
    for p, q in sides:
        e = W.unit(q - p)
        mid = (p + q) / 2
        o = W.unit(mid - axis * float(mid @ axis))
        near = first and float(np.linalg.norm(mid)) < 43.0
        f.plate(mid, o, e, (3.4, 3.4, float(np.linalg.norm(q - p)) - 7.6), "side", root=near)
        first = first and not near
    for p in corners.values():
        o = W.unit(p - axis * float(p @ axis))
        f.plate(p, o, axis, (7.0, 7.0, 7.0), "corner")
    return f.finish(13.0, heart=ROOM)


def inner_ear():
    """The inner ear: a pipe wound up like a snail shell, two and a half turns rising to a point, joined to three round hoops that stand square to one another, each with a swelling at its foot. The crystal is where the hoops and the snail meet."""
    f = Figure()
    F = W.unit(NEAR * 0.95 + UP * 0.12 - RIGHT * 0.10)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    Y = Y if float(Y @ UP) > 0 else -Y

    def pipe(pts, r0, r1, part, root=False, sides=6, step=9.0):
        pts = np.array(pts)
        ends = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        n = max(3, round(ends[-1] / step))
        s1 = None
        for i in range(n):
            k0, k, k1 = (min(len(pts) - 1, int(np.searchsorted(ends, ends[-1] * (i + e) / n))) for e in (0.05, 0.5, 0.95))
            e = W.unit(pts[k1] - pts[k0])
            s1 = W.unit(np.cross(e, F + X * 0.13)) if s1 is None else W.unit(s1 - e * float(s1 @ e))
            s2 = np.cross(e, s1)
            r = r0 + (r1 - r0) * (i + 0.5) / n
            for q in range(sides):
                a = (q + 0.5) * TAU / sides
                o = s1 * math.cos(a) + s2 * math.sin(a)
                f.plate(pts[k] + o * r, o, e, (TAU * r / sides * 0.94, 2.8, ends[-1] / n * 0.93), part, root=(root and i == 0 and q == 0))
    # the snail, lower right, its point toward you
    c = X * 50.0 - Y * 30.0
    turns = 2.6
    snail = []
    for v in np.linspace(0, 1, 700):
        a = math.pi * 0.86 - v * turns * TAU
        rr = 44.0 * (1 - v) ** 0.80 + 3.0
        snail.append(c + (X * math.cos(a) + Y * math.sin(a)) * rr + F * (34.0 * v - 10.0))
    pipe(snail, 9.4, 4.0, "snail", root=False, sides=6, step=8.8)
    # the hall between them
    hall = [X * (-32.0 + 41.0 * v) + Y * (24.0 - 30.0 * v - 12.0 * math.sin(v * math.pi)) - F * (20.0 - 6.0 * v) for v in np.linspace(0, 1, 200)]
    pipe(hall, 11.0, 11.0, "hall", root=True, sides=7, step=9.0)
    # three hoops, square to one another, upper left
    foot = X * -31.0 + Y * 23.0 - F * 12.0
    for k, (u, v) in enumerate(((X * -0.72 + F * 0.70, Y), (X * -0.70 - F * 0.72, Y), (X * -1.0, F))):
        v = W.unit(v)
        u = W.unit(u)
        mid = foot + (u * 14.0 + v * 30.0 if k < 2 else u * 32.0 + v * 4.0 - Y * 6.0)
        rr = 31.0
        start = math.atan2(*reversed([float((foot - mid) @ u), float((foot - mid) @ v)]))
        pts = [mid + (u * math.cos(a) + v * math.sin(a)) * rr for a in np.linspace(start + 0.10, start + TAU - 0.16, 400)]
        cord(f, pts, 5.6, 5.6, "hoop", step=8.4)
        f.plate(pts[0], W.unit(pts[0] - mid), W.unit(pts[8] - pts[0]), (9.6, 9.6, 9.6), "swelling")
    return f.finish(13.0, heart=ROOM)


def split_ground():
    """Ground split by a fault: a square block of land with its beds of rock showing on the front, snapped clean through on a slant, one half dropped a long step below the other so that no bed meets its own other half, the raw face of the break standing between them. The crystal is in the step."""
    f = Figure()
    ahead = W.unit(B * 0.92 + UP * 0.38)
    x = W.unit(A - ahead * float(A @ ahead))
    up = np.cross(ahead, x)
    up = up if float(up @ UP) > 0 else -up
    lean = 0.42          # how far the crack slants
    drop, crack, deep = 32.0, 3.4, 5
    beds = (13.0, 7.0, 11.0, 7.0, 15.0)
    first = True
    for side in (-1.0, 1.0):
        base = -39.0 if side < 0 else -39.0 - drop
        y = base
        for j, h in enumerate(beds):
            mid = y + h / 2
            inner = -24.0 + side * crack - mid * lean
            outer = side * 88.0
            n = max(2, round(abs(outer - inner) / (11.0 if j % 2 == 0 else 12.0)))
            for i in range(n):
                u = inner + (outer - inner) * (i + 0.5) / n
                f.plate(x * u + up * mid + ahead * 27.0, ahead, x, (h * 0.93, 5.0 if j % 2 == 0 else 3.0, abs(outer - inner) / n * 0.96), "hard bed" if j % 2 == 0 else "soft bed")
            for q in range(deep):          # the raw face of the crack
                z = 19.0 - 11.4 * q
                p = x * (inner + side * 2.0) + up * mid + ahead * z
                near = first and float(np.linalg.norm(p)) < 32.0
                f.plate(p, W.unit(x + up * lean), W.unit(up - x * lean), (10.8, 4.0, h * 1.02), "crack", root=near)
                first = first and not near
            y += h
        inner = -24.0 + side * crack - y * lean
        n = max(2, round(abs(side * 88.0 - inner) / 11.0))
        for i in range(n):          # the land on top
            for q in range(deep):
                f.plate(x * (inner + (side * 88.0 - inner) * (i + 0.5) / n) + up * (y + 1.4) + ahead * (21.0 - 11.4 * q), up, x, (10.8, 3.0, abs(side * 88.0 - inner) / n * 0.95), "land")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SaltLattice": (salt_lattice, "big and small balls taking turns at the corners of a stack of cubes, joined by thin rods, with the middle one missing",
        "Everybody has exactly six neighbours and nobody minds. Each element is its own plant."),
    "RolledNet": (rolled_net, "one flat net of six-sided holes rolled up into a long open tube, a ball at every corner",
        "It is only a pencil line with ideas. Each element is its own plant."),
    "InnerEar": (inner_ear, "a pipe wound up like a snail shell, joined to three round hoops standing square to one another",
        "It knows which way is up, and it will not tell you. Each element is its own plant."),
    "SplitGround": (split_ground, "a square block of land with its beds of rock showing, snapped through on a slant, one half dropped a long step below the other",
        "It took one second, after ten thousand years of nothing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
