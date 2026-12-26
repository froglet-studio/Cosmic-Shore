"""The forecast said light airs. The forecast was made indoors.
"""
import math

import numpy as np

import land
import world as W

KEY = "yachts"
SEED = 2179
NAME = "It Was Flat Calm When We Left"
DESCRIPTION = "Nine yachts are racing round the inside of the sea with everything up. Three have their great round sails out in front, four are leaning so far over that the crew are standing on the side, and one has gone right over and is having a rest. Go along between the sails, inside a balloon of cloth, under a boom and round the buoy, and do mind your head."
ORIGIN = {
    "maker": "four people who told their families they would be back for lunch",
    "today": "there is always a wind here, and nobody has ever hung a sheet up in it",
    "needs": "a sheet, a stick, and something heavy a long way underneath",
}
RW = 1040.0
G0 = 452.0
H = W.frame([0.24, 0.92, 0.30], [0.94, -0.26, 0.04])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def at(e, lat=0.0, h=0.0):
    """(place, up, forward, right). Up is toward the core, and the sea is on the inside of a barrel."""
    g = X * math.cos(e) + Z * math.sin(e)
    f = Z * math.cos(e) - X * math.sin(e)
    return g * (RW - h) + Y * lat, -g, f, np.cross(-g, f)


def cloth(w, grid, hue, stripe=None, thick=6):
    """A sail through a grid of points, rows from the foot up."""
    for i in range(len(grid) - 1):
        for j in range(len(grid[0]) - 1):
            a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j], grid[i + 1][j + 1]
            t = (b + d - a - c) / 2
            v = (c + d - a - b) / 2
            wide, tall = np.linalg.norm(t), np.linalg.norm(v)
            if wide < 5 or tall < 5:
                continue
            n = np.cross(t, v)
            v = np.cross(n, t)
            w.plate((a + b + c + d) / 4, W.unit(n), W.unit(v), (wide * 0.94, thick, tall * 0.94), stripe if stripe is not None and i % 3 == 1 else hue)


def person(w, c, u, f, hue, K=1.0, arms=1.2):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 18), f, u, (20 * K, 14 * K, 34 * K), W.BLUE)
    w.plate(P(0, 0, 50), f, u, (27 * K, 16 * K, 27 * K), hue)
    w.plate(P(0, 1, 75), f, u, (17 * K, 17 * K, 18 * K), W.BLUE)
    for z in (-1, 1):
        v = W.unit(-u * math.cos(arms) + f * math.sin(arms) + s * z * 0.2)
        w.plate(P(z * 17, 0, 58) + v * 16 * K, s, v, (8 * K, 8 * K, 30 * K), hue)


def yacht(w, e, lat, heel, hue, trim, chute, K=1.0, k=0):
    """heel is how far it leans to the right, in radians."""
    p, u0, f, s0 = at(e, lat, 0)
    s = s0 * math.cos(heel) - u0 * math.sin(heel)
    u = u0 * math.cos(heel) + s0 * math.sin(heel)
    P = lambda x, y, z: p + (s * x + f * y + u * z) * K
    w.part = "hull"
    n = 12
    beam = lambda t: 43 * math.sin(math.pi * min(1, 0.16 + 0.84 * t)) ** 0.75 if t < 1 else 0
    for i in range(n):
        t = (i + 0.5) / n
        y = (t - 0.45) * 330
        b = beam(t)
        for z in (-1, 1):
            w.plate(P(z * b, y, 16), W.unit(s * z - u * 0.45), f, (33 * K, 7, 330 / n * 0.95 * K), hue)
            w.plate(P(z * b * 0.48, y, -5), W.unit(s * z * 0.45 - u), f, (b * 0.9 * K, 7, 330 / n * 0.95 * K), hue)
        if not 0.10 < t < 0.42:
            w.plate(P(0, y, 32), u, f, (b * 1.75 * K, 6, 330 / n * 0.95 * K), W.BLUE)
    for z in (-1, 1):
        w.plate(P(z * 20, 30, 41), s, f, (17 * K, 6, 78 * K), trim)
    w.plate(P(0, 30, 51), u, f, (40 * K, 6, 82 * K), trim)
    for i in range(3):                                           # the keel, which is the heavy thing
        w.plate(P(0, -8, -26 - 22 * i), s, f, (21 * K, 9, (74 - 10 * i) * K), trim)
    w.part = "mast"
    M, boom = 400.0, 40.0
    for i in range(9):
        w.plate(P(0, 42, 40 + (M - 30) * (i + 0.5) / 9), f, u, (9 * K, 9 * K, (M - 30) / 9 * 0.95 * K), W.BLUE)
    out = 1.15 if chute else 0.30                                # how far the boom is let off
    q = lambda y, x=0.0: (math.sin(out) * y + math.cos(out) * x, 42 - math.cos(out) * y + math.sin(out) * x)
    for i in range(4):
        x, y = q(20 + 40 * i)
        w.plate(P(x, y, 62), u, W.unit(s * math.sin(out) - f * math.cos(out)), (9 * K, 9 * K, 38 * K), W.BLUE)
    w.part = "sail"
    rows, cols = 10, 5
    grid = []
    for i in range(rows + 1):
        t = i / rows
        z = 72 + (M - 84) * t
        L = 168 * (1 - t) ** 0.8 + 6
        grid.append([P(*q(10 + L * c / cols, 24 * math.sin(math.pi * c / cols) * (1 - 0.5 * t)), z) for c in range(cols + 1)])
    cloth(w, grid, trim, W.BLUE)
    if chute:                                                    # the great balloon, out in front
        rows, cols = 9, 8
        grid = []
        for i in range(rows + 1):
            t = i / rows
            a = math.pi * (0.10 + 0.84 * t)
            wide = 138 * math.sin(a) ** 0.55 * (1.05 - 0.35 * t)
            row = []
            for c in range(cols + 1):
                b = (c / cols - 0.5) * 2.5
                row.append(P(-18 + math.sin(b) * wide, 104 + math.cos(b) * wide * 0.85 + 26 * math.sin(a), 74 + (M - 108) * t))
            grid.append(row)
        cloth(w, grid, C, hue)
    else:                                                        # the jib
        rows, cols = 9, 3
        grid = []
        for i in range(rows + 1):
            t = i / rows
            tack, head = np.array((0, 176, 42)), np.array((0, 52, M * 0.90))
            clew = np.array((40, 34, 66))
            a, b = tack + (head - tack) * t, clew + (head - clew) * t
            grid.append([P(*(a + (b - a) * c / cols + np.array((19 * math.sin(math.pi * c / cols) * (1 - t), 0, 0)))) for c in range(cols + 1)])
        cloth(w, grid, C)
    w.part = "crew"
    if abs(heel) > 1.2:
        for i in range(3):
            person(w, P(-52, -60 + 70 * i, 20) , W.unit(-s), f, hue, 0.72, 0.4 + 0.9 * i)
        return
    side = -1 if heel > 0 else 1
    for i in range(3 if abs(heel) > 0.3 else 2):                 # out on the high side
        if abs(heel) > 0.3:
            person(w, P(side * 47, -55 + 44 * i, 30), W.unit(s * side * 0.85 + u * 0.6), -s * side, hue, 0.70, 1.5)
        else:
            person(w, P((i - 0.5) * 36, -80 + 20 * i, 32), u, f, hue, 0.70, 1.3)
    person(w, P(side * 18, -118, 30), u, f, trim, 0.70, 1.1)
    w.part = "wake"
    for z in (-1, 1):
        for i in range(8):
            c, uu, ff, ss = at(e - (150 + 34 * i) * K / RW, lat + 0, 5)
            c = c + ss * z * (36 + 13 * i) * K
            w.plate(c, W.unit(uu + ss * z * 0.7), W.unit(-ff + ss * z * 0.38), (25 * K, 6, 33 * K), A)


#         where, across, heel, chute
FLEET = ((0.30, -130, 0.10, True), (0.95, 150, 0.58, False), (1.60, -60, 0.50, False), (2.30, 120, -0.08, True), (2.95, -150, 0.62, False), (3.62, 90, 0.30, False), (4.28, -100, 0.12, True), (5.00, 130, 1.62, False), (5.62, -40, 0.44, False))


def sea(w):
    w.part = "sea"
    n = 104
    for i in range(n):
        for j in range(-6, 7):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            swell = 13 * math.sin(9 * e + 0.55 * j) + 7 * math.sin(17 * e - 0.8 * j)
            p, u, f, s = at(e, 0, -34 + swell)
            slope = (9 * 13 * math.cos(9 * e + 0.55 * j) + 17 * 7 * math.cos(17 * e - 0.8 * j)) / RW
            w.plate(p + s * j * 62, W.unit(u - f * slope), W.unit(f + u * slope), (58, 8, math.tau * RW / n * 0.95), A if swell > 14.5 else W.BLUE)
            if abs(j) == 6 and i % 4 == 0:
                w.sow(p + s * j * 62 + u * 8, u, (W.BED, W.CLIMB, W.LEDGE)[(i // 4 + (j > 0)) % 3])
    w.part = "buoy"
    for k in range(3):
        p, u, f, s = at(0.62 + math.tau * k / 3, (-40, 30, -10)[k], -10)
        for h in range(4):
            r = (44, 44, 33, 17)[h]
            for i in range(8):
                t = math.tau * (i + 0.5) / 8
                o = f * math.cos(t) + s * math.sin(t)
                w.plate(p + o * r + u * (18 + 34 * h), W.unit(o + u * (0, 0, 0.45, 0.6)[h]), np.cross(u, o), (32, 7, math.tau * r / 8 * 0.92), B if h % 2 == 0 else W.BLUE)
        w.plate(p + u * 172, f, u, (8, 8, 60), W.BLUE)
        w.plate(p + u * 184 + f * 26, s, f, (30, 5, 48), C)


def island(w):
    """The core: a small round island with a club house, where they were all going to have lunch."""
    w.part = "house"
    for k, d in enumerate((Y, -Y)):
        a, b = X, Z
        for q in range(4):
            m = a * math.cos(q * math.pi / 2) + b * math.sin(q * math.pi / 2)
            t = np.cross(d, m)
            for i in (-1, 0, 1):
                w.plate(d * (G0 + 50) + m * 104 + t * i * 68, m, d, (62, 9, 104 if i else 34), B if i else W.BLUE)
            for h in range(4):
                w.plate(d * (G0 + 116 + 25 * h) + m * (102 - 27 * h), W.unit(m + d), t, (34, 8, 208 - 54 * h), C)
        for h in range(5):
            w.plate(d * (G0 + 226 + 34 * h), a, d, (10, 10, 32), W.BLUE)
        w.plate(d * (G0 + 368) + a * 44, b, a, (46, 6, 78), A)
    n = 0
    for i, d in enumerate(W.fibonacci(90)):
        if not 0.10 < abs(d @ Y) < 0.80:
            continue
        flat = W.unit(d - Y * (d @ Y))
        n += 1
        w.part = "watcher"
        if n % 3 == 0:                                           # a table, laid, going cold
            w.plate(d * (G0 + 30), d, flat, (52, 7, 52), W.BLUE)
            w.plate(d * (G0 + 10), flat, d, (9, 9, 34), W.BLUE)
            w.plate(d * (G0 + 38), d, flat, (18, 8, 18), C)
        else:
            person(w, d * (G0 - 5), d, flat, W.TEAMS[n % 3], 0.85, 2.0)
    w.part = "island"
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 48))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), C if abs(j - 19.5) < 1.2 and i % 2 else W.BLUE)
            if (3 * i + 5 * j) % 17 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k, (e, lat, heel, chute) in enumerate(FLEET):
        yacht(w, e, lat, heel, (A, B)[k % 2], (B, A)[k % 2], chute, 1.12, k)
    sea(w)
    island(w)
    land.first(w, "crew", "sail", "hull", "mast", "buoy", "wake", "house", "watcher", "sea", "island")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


def near(k, ahead, side, h, th=190, fov=88):
    e, lat, _, _ = FLEET[k]
    p, u, f, s = at(e + ahead, 0, h)
    return look(p + s * side, at(e, lat, th)[0], fov, u)


SHOTS = {
    "whole": look(Y * 960 + X * 420, Y * 60 - X * 60, 86, Z),
    "chute": near(0, 0.52, 40, 260),
    "heel": near(1, 0.36, -230, 250),
    "fleet": near(3, -0.62, -40, 400, 170, 96),
    "over": near(7, 0.40, -190, 280, 60),
    "buoy": look(at(0.30, 190, 170)[0], at(0.66, -20, 130)[0], 92, at(0.45)[1]),
}
PARTS = {"nucleus": "Meander", "membrane": "Contours", "cytoplasm": ("Drop", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Ray", "Mass", 3), ("Firefly", "Charge", 4), ("Silkmoth", "Time", 4))]
HIVES = []
