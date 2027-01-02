#!/usr/bin/env python3
"""Trees and the company they keep: joined trees, a beaver's lodge, a termite mound, an owl, a caterpillar, a reflection (FigureFlora).

    python3 Tools/Build/company_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def turn(a):
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def kissing_trees():
    """Two trees that grew into one: two trunks standing apart, and halfway up a stout bough of the one runs level straight into the side of the other, with a swollen collar where they healed together, so that the pair makes a tall gateway under one shared crown."""
    f = Figure()
    foot = -122.0
    tops = []
    for e, w, bow in ((-1.0, 27.0, 10.0), (1.0, 23.0, 16.0)):
        x = RIGHT * e
        pts = [x * 74.0 + UP * foot, x * (70.0 - bow) + UP * -60.0, x * (66.0 - bow * 0.4) + UP * 0.0, x * 72.0 + UP * 70.0, x * 82.0 + UP * 128.0]
        ln = string(f, pts, [w * 1.25, w, w * 0.94, w * 0.8, w * 0.5], 0.95, "trunk", step=10.4, root=True)
        tops.append(ln)
        for k in range(5):
            o = turn(TAU * k / 5 + e)
            string(f, [pts[0] + UP * 13.0 + o * 9.0, pts[0] + o * 27.0 + UP * 1.0, pts[0] + o * 46.0 - UP * 5.0], [11.0, 9.0, 5.0], 0.9, "root")
    a, b = tops
    ia = min(range(len(a)), key=lambda i: abs(a[i][1] - 34.0)); ib = min(range(len(b)), key=lambda i: abs(b[i][1] - 52.0))
    string(f, [a[ia], a[ia] * 0.62 + b[ib] * 0.38 + UP * 9.0, a[ia] * 0.25 + b[ib] * 0.75 + UP * 6.0, b[ib]], [19.0, 16.0, 15.0, 17.0], 0.95, "bridge")
    for j, r in ((-1, 15.0), (0, 18.0), (1, 15.0)):                 # the healed collar, and the shoulder the bough leaves from
        for k in range(8):
            q = UP * math.cos(TAU * k / 8) + NEAR * math.sin(TAU * k / 8)
            f.plate(a[ia] + RIGHT * (20.0 + j * 7.0) + UP * 1.5 + q * (13.5 - j), W.unit(q + RIGHT * 0.3), RIGHT, (10.8, 5.0, 7.2), "collar")
        for k in range(8):
            q = UP * math.cos(TAU * k / 8) + NEAR * math.sin(TAU * k / 8)
            f.plate(b[ib] - RIGHT * (18.0 - j * 7.0) + UP * 1.0 + q * r, W.unit(q - RIGHT * 0.3 * j), RIGHT, (r * 0.76, 5.0, 7.2), "collar")
    for ln, e in ((a, -1.0), (b, 1.0)):
        n = len(ln)
        for i, ang, L in ((n - 9, (0.15 if e > 0 else 3.3), 58.0), (n - 7, 1.4, 44.0), (n - 5, (2.9 if e > 0 else 0.2), 46.0), (n - 4, 4.6, 44.0), (n - 2, (0.2 if e > 0 else 3.0), 48.0)):
            o = turn(ang)
            tip = ln[i] + o * L + UP * L * 0.62
            string(f, [ln[i], ln[i] + o * L * 0.5 + UP * L * 0.22, tip], [10.0, 7.6, 5.0], 0.92, "bough")
            cloud(f, tip, 31.0, 0.72, 22, size=12.0)
        cloud(f, ln[-1] + UP * 14.0, 36.0, 0.72, 28, size=12.0)
    return f.finish(30.0, heart=ROOM)


def beaver_lodge():
    """A beaver's lodge: a big dome of gnawed sticks laid every way, standing up out of still water, a dark doorway under it at the water line, sharpened ends sticking out all round, and rings of small waves round it with one stick being towed in."""
    f = Figure()
    level = -42.0
    n = 190
    for k in range(n):
        u = 1.0 - (k + 0.5) / n                                   # height on the dome
        a = k * W.GOLDEN
        r = math.sqrt(1.0 - u * u)
        o = turn(a)
        if u < 0.42 and abs(math.atan2(math.sin(a - 1.45), math.cos(a - 1.45))) < 0.36:
            continue                                             # the doorway
        rough = 1.0 + 0.07 * math.sin(k * 2.7)
        p = o * r * 96.0 * rough + UP * (level + u * 94.0 * rough)
        d = W.unit(o * r / 96.0 + UP * u / 94.0)
        s = W.unit(np.cross(UP + RIGHT * 0.01, d)); g = np.cross(d, s)
        b = k * 2.39 + 0.6 * math.sin(k)
        w = W.unit(s * math.cos(b) + g * math.sin(b) + d * 0.16)
        L = 29.0 + 10.0 * math.sin(k * 1.3)
        f.plate(p, W.unit(d - w * float(np.dot(d, w))), w, (7.0, 5.6, L), "stick", root=(k == n // 2))
        if k % 5 == 0:                                           # a sharpened end
            f.plate(p + w * (L * 0.5 + 6.0), W.unit(d - w * float(np.dot(d, w))), w, (4.0, 3.6, 11.0), "point")
    for e in (-1.0, 1.0):
        q = turn(1.45); s = turn(1.45 + math.pi / 2)
        string(f, [q * 90.0 + s * e * 37.0 + UP * (level - 4.0), q * 90.0 + s * e * 30.0 + UP * (level + 24.0), q * 84.0 + s * e * 8.0 + UP * (level + 42.0)], [9.0, 9.0, 9.0], 0.9, "door")
    for j, r in enumerate((112.0, 125.0, 139.0)):                  # the water
        m = 22 + 4 * j
        for k in range(m):
            a = TAU * (k + 0.5 * (j % 2)) / m
            if (k * 7 + j * 3) % 13 < 1:
                continue
            o = turn(a)
            f.plate(o * r + UP * (level - 3.0 + 1.6 * math.sin(k * 1.9)), W.unit(UP + o * 0.3 * (-1) ** k), np.cross(UP, o), (6.0 - j, 2.4, TAU * r / m * 0.86), "water")
    q = turn(0.55)
    string(f, [q * 102.0 + UP * (level + 4.0), q * 126.0 + turn(1.2) * 24.0 + UP * (level + 7.0), q * 140.0 + turn(1.4) * 52.0 + UP * (level + 12.0)], [8.0, 7.0, 5.0], 0.95, "stick")
    return f.finish(32.0, heart=ROOM)


def still_water():
    """A tree on a scrap of an island in still water, and the same tree again upside down beneath it: one leaning trunk with one long low bough, round waves going out over the water from the island, and hanging under them its reflection, true in every bough but with level slices missing where the surface moved."""
    f = Figure()

    def tree(sign):
        def put(v):
            return RIGHT * float(np.dot(v, RIGHT)) + NEAR * float(np.dot(v, NEAR)) + UP * (sign * v[1])
        whole = Figure()
        g = f if sign > 0 else whole
        T = [put(p) for p in (RIGHT * -26.0 + UP * 14.0, RIGHT * -14.0 + UP * 46.0, RIGHT * -20.0 + UP * 80.0, RIGHT * -4.0 + UP * 112.0)]
        string(g, T, [20.0, 15.0, 13.0, 9.0], 0.95, "trunk" if sign > 0 else "mirror", root=(sign > 0))
        for i, a, L, h, R in ((1, 0.05, 104.0, 26.0, 31.0), (2, 3.2, 56.0, 34.0, 35.0), (2, 1.6, 34.0, 46.0, 30.0), (3, 0.4, 44.0, 30.0, 37.0), (3, 2.6, 26.0, 44.0, 36.0), (3, 4.7, 34.0, 32.0, 31.0)):
            o = turn(a)
            base = T[i]
            tip = base + o * L + UP * sign * h
            string(g, [base, base + o * L * 0.5 + UP * sign * h * 0.35, tip], [9.0, 7.0, 5.0], 0.92, "bough" if sign > 0 else "mirror")
            n = int(R * R / 34.0)
            for k in range(n):
                u = 1.0 - 1.8 * (k + 0.5) / n
                d = turn(k * W.GOLDEN) * math.sqrt(max(0.0, 1.0 - u * u)) + UP * (u * sign)
                q = tip + UP * sign * 8.0 + (d - UP * d[1] * 0.18) * R
                g.plate(q, d, W.unit(np.cross(d, UP + RIGHT * 0.2)), (14.0, 2.6, 15.0), "leaf" if sign > 0 else "mirror")
        if sign < 0:
            for c, M, s, part in zip(whole.c, whole.R, whole.s, whole.part):
                y = -float(c[1])
                if (y + 3.0 * math.sin(float(np.dot(c, RIGHT)) * 0.05)) % 27.0 < 8.0:     # the surface moved
                    continue
                w = RIGHT * 4.0 * math.sin(y * 0.23)
                f.add(np.array(c) + w, M, s, part)
    tree(1.0)
    tree(-1.0)
    for k in range(17):                                          # the scrap of island
        a = k * W.GOLDEN
        r = 46.0 * math.sqrt((k + 0.5) / 17)
        o = turn(a)
        f.plate(RIGHT * -26.0 + o * r + UP * (9.0 - r * 0.10), W.unit(UP + o * 0.2), W.unit(np.cross(UP, o)), (17.0, 7.0, 18.0), "island")
    for j, r in enumerate((64.0, 84.0, 106.0, 130.0)):            # and the waves going out from it
        m = 16 + 5 * j
        for k in range(m):
            o = turn(TAU * (k + 0.5 * (j % 2)) / m)
            if (k * 5 + j * 3) % 11 < 1:
                continue
            f.plate(RIGHT * -20.0 + o * r, W.unit(UP + o * 0.35 * (-1) ** j), np.cross(UP, o), (8.0 - j, 2.4, TAU * r / m * 0.88), "water")
    return f.finish(32.0, heart=ROOM)


def along_line(pts, n):
    """n + 1 even points on the smooth line through pts."""
    p = [2 * pts[0] - pts[1]] + list(pts) + [2 * pts[-1] - pts[-2]]
    out = []
    for i in range(12 * n + 1):
        t = min(i / (12 * n) * (len(pts) - 1), len(pts) - 1 - 1e-6)
        k = int(t); t -= k
        a, b, c, d = p[k:k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    far = np.concatenate([[0.0], np.cumsum([float(np.linalg.norm(b - a)) for a, b in zip(out[:-1], out[1:])])])
    return [out[int(np.argmin(np.abs(far - far[-1] * i / n)))] for i in range(n + 1)]


def termite_mound():
    """A termite mound: a cathedral of hard earth taller than a house, one main spire and a crowd of lesser ones fused along its sides like buttresses, deep upright furrows between them, small round doorways low down, and tufts of dry grass at the foot."""
    f = Figure()
    foot = -116.0
    spires = ((0.0, 0.0, 292.0, 50.0), (-44.0, 14.0, 206.0, 34.0), (42.0, 10.0, 226.0, 34.0), (-14.0, 42.0, 170.0, 32.0), (18.0, -40.0, 236.0, 34.0), (-78.0, 4.0, 116.0, 25.0), (78.0, 14.0, 128.0, 26.0), (34.0, 50.0, 102.0, 24.0), (-52.0, 46.0, 84.0, 21.0), (-36.0, -38.0, 140.0, 28.0), (62.0, -34.0, 110.0, 25.0))
    cs = [(RIGHT * x + NEAR * z, H, R) for x, z, H, R in spires]

    def inside(p, skip):
        for j, (c, H, R) in enumerate(cs):
            if j == skip:
                continue
            h = (p[1] - foot) / H
            if 0 <= h < 1:
                d = p - c; d = d - UP * d[1]
                if float(np.linalg.norm(d)) < R * (1 - h) ** 0.62 * (1.0 + 0.25 * (1 - h) ** 6) * 0.93:
                    return True
        return False
    for j, (c, H, R) in enumerate(cs):
        rows = max(5, int(H / 14.0))
        for i in range(rows):
            h = (i + 0.5) / rows
            r = R * (1 - h) ** 0.40 * (0.92 + 0.10 * math.sin(h * H * 0.09 + j * 2.0) + 0.22 * (1 - h) ** 6)
            m = max(5, int(round(TAU * R / 14.5 * (1 - h * 0.5))))
            lean = R * 0.62 * (1 - h) ** -0.38 / H
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                o = turn(a)
                y = foot + H * h
                p = c + o * r * (1.0 + 0.13 * math.sin(3.0 * a + j * 1.7 + h * 2.0) + 0.07 * math.sin(7.0 * a + j)) + UP * y
                if inside(p, j) or float(np.linalg.norm(p)) < 27.0:
                    continue
                door = h * H > 12.0 and h < 0.8 and (i * 5 + k * 3 + j) % 13 == 0
                if door:
                    continue
                g = W.unit(UP - o * lean)
                f.plate(p, W.unit(o + UP * lean), g, (TAU * r / m * 0.95, 5.0, H / rows * 0.96), "earth", root=(i == 0 and j == 3 and k == m // 4))
        f.plate(c + UP * (foot + H + 1.0), RIGHT, UP, (R * 0.22, R * 0.22, 11.0), "earth")
    for k in range(15):                                          # dry grass
        a = TAU * k / 15 + 0.2
        b = turn(a) * (88.0 + 7.0 * math.sin(k * 2.7)) + UP * (foot + 2.0)
        for e in (-1.0, 0.0, 1.0):
            g = W.unit(UP + turn(a + 1.6) * 0.5 * e + turn(a) * 0.35)
            string(f, [b, b + g * 20.0, b + g * 36.0 + turn(a) * 11.0], [3.8, 3.2, 2.0], 0.8, "grass", step=12.0)
    return f.finish(34.0, heart=ROOM)


def owl_hollow():
    """An owl at home: an old thick trunk broken off above, with one round hole in it, and filling the hole the face of an owl, two great round eyes, a small hooked beak and two tufts, looking out."""
    f = Figure()
    low, high, m = -130.0, 150.0, 20
    rows = 22

    def rad(y):
        return 66.0 + 16.0 * math.exp(-(y - low) / 40.0) + 3.0 * math.sin(y * 0.05)
    cy = 14.0
    for i in range(rows):
        y = low + (high - low) * (i + 0.5) / rows
        r = rad(y)
        for k in range(m):
            a = TAU * (k + 0.5) / m
            o = turn(a)
            x = float(np.dot(o, RIGHT)) * r
            if math.hypot(x / (47.0 if float(np.dot(o, NEAR)) > 0 else 90.0), (y - cy) / (55.0 if float(np.dot(o, NEAR)) > 0 else 74.0)) < 1.0:   # the hole, and dark behind it
                continue
            if i >= rows - 4 and math.sin(a * 4.0 + 0.6) * 1.7 + 1.6 < i - (rows - 4):
                continue
            f.plate(o * (r + (3.4 if k % 2 else 0.0)) + UP * y, o, UP, (TAU * r / m * (0.80 if k % 2 else 0.95), 5.0, (high - low) / rows * 0.96), "bark", root=(i == 0 and k == 0))
    face = NEAR * 66.0
    for k in range(20):                                          # the healed lip of the hole
        a = TAU * k / 20
        o = RIGHT * math.cos(a) * 50.0 + UP * math.sin(a) * 58.0
        t = W.unit(-RIGHT * math.sin(a) * 50.0 + UP * math.cos(a) * 58.0)
        f.plate(NEAR * (rad(cy) - 10.0 + 13.0 * abs(math.sin(a))) + UP * cy + o, W.unit(NEAR + W.unit(o) * 0.5), t, (12.0, 9.0, 17.4), "lip")
    ey = NEAR * 75.0 + UP * (cy + 10.0)
    for e in (-1.0, 1.0):
        c = ey + RIGHT * e * 19.0
        for r, n, w in ((18.0, 14, 4.0), (13.0, 12, 4.4)):         # the disc round the eye
            for k in range(n):
                a = TAU * (k + 0.5) / n
                o = RIGHT * math.cos(a) + UP * math.sin(a)
                f.plate(c + o * r + NEAR * (18.0 - r) * 0.5, W.unit(NEAR + o * 0.4), o, (TAU * r / n * 0.88, 3.4, w), "eye")
        for k in (-1, 0, 1):                                     # and the eye, round and solid
            f.plate(c + UP * k * 4.6 + NEAR * 7.0, NEAR, RIGHT, (4.3, 5.0, 13.0 if k == 0 else 8.6), "pupil")
        for k in range(3):                                       # ear tufts
            b = ey + RIGHT * e * (20.0 + 5.0 * k) + UP * (17.0 - 1.5 * k)
            g = W.unit(UP + RIGHT * e * (0.35 + 0.12 * k))
            f.plate(b + g * (8.0 - k), NEAR, g, (7.0, 4.0, 24.0 - 4.0 * k), "tuft")
    f.plate(ey + NEAR * 7.0 - UP * 9.0, W.unit(NEAR + UP * 0.4), W.unit(UP - NEAR * 0.4), (6.6, 6.0, 12.0), "beak")
    for i in range(2, 4):                                        # breast feathers
        for k in range(5 + i % 2):
            x = (k - (4 + i % 2) / 2.0) * 13.0
            y = cy - 14.0 - 11.0 * i
            if math.hypot(x / 43.0, (y - cy) / 53.0) > 1.0:
                continue
            f.plate(NEAR * (71.0 - 2.0 * i) + RIGHT * x + UP * y, W.unit(NEAR + UP * 0.35), W.unit(UP - NEAR * 0.35), (9.6, 3.0, 9.4), "breast")
    for a, y, L in ((2.75, 74.0, 84.0), (0.15, -24.0, 74.0)):
        o = turn(a)
        ln = string(f, [o * 64.0 + UP * y, o * (64.0 + L * 0.5) + UP * (y + 16.0), o * (64.0 + L) + UP * (y + 48.0)], [19.0, 14.0, 7.0], 0.95, "bough")
        string(f, [ln[3], ln[3] + o * 20.0 - UP * 4.0, ln[3] + o * 40.0 + UP * 4.0], [8.0, 6.0, 4.0], 0.95, "bough")
    return f.finish(34.0, heart=ROOM)


def eaten_leaf():
    """A leaf with somebody on it: one big leaf on its stalk with a stout midrib and side veins, great curved bites gone out of one edge, two holes eaten right through, and a fat ringed caterpillar humped along the midrib."""
    f = Figure()
    n = W.unit(NEAR + UP * 0.18)
    up = W.unit(UP - n * float(np.dot(UP, n))); up = W.unit(up + RIGHT * 0.22)
    s = W.unit(np.cross(up, n))
    if float(np.dot(s, RIGHT)) < 0:
        s = -s
    low, L = -62.0, 226.0

    def half(q):
        return 112.0 * math.sin(math.pi * q ** 0.66) ** 0.80 * (1.0 - 0.10 * q)
    bites = tuple((e * (half(q) + 2.0), q + e * 0.0, r) for e, q, r in ((1.0, 0.47, 27.0), (1.0, 0.65, 29.0), (-1.0, 0.80, 23.0)))
    holes = ((-52.0, 0.46, 19.0), (46.0, 0.22, 15.0))
    cell = 13.0
    base = up * low
    for i in range(int(L / cell)):
        q = (i + 0.5) * cell / L
        w = half(q)
        for e in (-1.0, 1.0):
            m = int(w / cell)
            for k in range(m + 1):
                x = 7.5 + cell * k + cell * 0.5
                if x > w + 3.0:
                    continue
                y = L * q + x * 0.42                                # the tiles follow the side veins
                X = e * x
                if any(math.hypot(X - bx, y - by * L) < br for bx, by, br in bites + holes):
                    continue
                if y > L * 0.93 and x > 14.0 or y > L * 0.985:
                    continue
                cup = -0.0003 * x * x
                p = base + up * y + s * X + n * (cup * 6.0 + 2.0 * math.sin(k * 0.9 + i))
                g = W.unit(up + s * e * -0.0)
                f.plate(p, W.unit(n - s * e * 0.0006 * x * 6.0 * -1.0), W.unit(s * e + up * 0.42), (cell * 0.90 * (0.86 if i % 3 == 0 else 1.0), 2.6, cell * 1.0), "blade")
    line = string(f, [base - up * 96.0 - n * 4.0 - s * 10.0, base - up * 48.0 - n * 2.0, base, base + up * L * 0.5 + n * 1.0, base + up * L * 1.0], [10.0, 9.0, 9.0, 6.6, 3.0], 1.2, "rib", root=True)
    for i in range(1, 7):                                        # side veins
        q = 0.10 + 0.125 * i
        w = half(q + 0.05)
        for e in (-1.0, 1.0):
            a = base + up * L * q
            b = a + s * e * w * 0.86 + up * w * 0.40
            mid = (a + b) / 2
            y0 = q * L + w * 0.40
            if e > 0 and i in (3, 4, 5, 6):
                b = a + s * e * w * 0.42 + up * w * 0.19; mid = (a + b) / 2
            string(f, [a + n * 4.0, mid + n * 4.0, b + n * 1.0], [4.0, 3.4, 2.4], 1.0, "vein", step=10.0)
    body = [base - up * 100.0 - s * 34.0 + n * 4.0, base - up * 84.0 - s * 27.0 + n * 8.0, base - up * 62.0 - s * 30.0 + n * 14.0, base - up * 36.0 - s * 30.0 + n * 14.0, base - up * 10.0 - s * 21.0 + n * 16.0, base + up * 16.0 - s * 22.0 + n * 20.0]
    P = along_line(body, 11)
    for i in range(11):                                          # the caterpillar, ring by ring
        a, b = P[i], P[i + 1]
        g = W.unit(b - a)
        r = 13.0 if 0 < i < 10 else 11.0
        x = W.unit(np.cross(g, n)); z = np.cross(x, g)
        for k in range(8):
            o = x * math.cos(TAU * k / 8) + z * math.sin(TAU * k / 8)
            f.plate((a + b) / 2 + o * r, o, g, (r * 0.74, 3.4, float(np.linalg.norm(b - a)) * 0.80), "caterpillar")
        if i < 10:
            f.plate((a + b) / 2 + W.unit(np.cross(n, g)) * (r + 6.0), n, W.unit(np.cross(n, g) - g * 0.3), (2.6, 2.6, 9.0), "bristle")
    head = P[-1]
    for e in (-1.0, 1.0):
        f.plate(head + n * 7.0 + s * e * 6.0 + up * 5.0, W.unit(n + up), s, (7.0, 7.0, 7.0), "head")
        f.plate(head + n * 17.0 + s * e * 7.0 + up * 10.0, s, W.unit(n + s * e * 0.4 + up * 0.5), (2.4, 2.4, 14.0), "horn")
    return f.finish(34.0, heart=ROOM)


SPECIES = {
    "KissingTrees": (kissing_trees, "two trees joined halfway up by one level bough, like a gateway",
        "It took them forty years to touch. Each element is its own plant."),
    "BeaverLodge": (beaver_lodge, "a dome of gnawed sticks laid every way, standing up out of still water",
        "The front door is under water. That is the point. Each element is its own plant."),
    "TermiteMound": (termite_mound, "a cathedral of hard earth, one tall spire and a crowd of lesser ones fused to its sides",
        "It is cool inside, and nobody drew the plans. Each element is its own plant."),
    "OwlHollow": (owl_hollow, "an old broken trunk with a round hole in it, and an owl filling the hole",
        "You can come in when it has finished looking at you. Each element is its own plant."),
    "EatenLeaf": (eaten_leaf, "one big leaf with bites out of its edge, two holes and a fat ringed caterpillar",
        "It will have wings by the time you come back. Each element is its own plant."),
    "StillWater": (still_water, "a tree on a scrap of island, round waves, and its reflection hanging upside down beneath",
        "One of them is real. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
