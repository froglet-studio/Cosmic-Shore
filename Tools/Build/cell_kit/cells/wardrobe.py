"""The inside of a wardrobe: coats, frocks and jackets hung on three rails round the core, boots and hat boxes on the floor."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "wardrobe"
SEED = 227
NAME = "Behind the Coats"
DESCRIPTION = "The inside of a wardrobe, for someone small enough to get lost in it. Coats, frocks and jackets hang on three rails right round the core, and every one is hollow, so you can fly up a skirt and out at the neck. Boots and hat boxes stand on the floor, moths have found the wool, and light comes in at the keyholes."
ORIGIN = {
    "maker": "put away: each thing was hung here by someone who meant to wear it again",
    "today": "moths live by the light of a cell; here they live on what is hanging in it",
    "needs": "a prism that a creature can eat a hole in, so that the wool gets thinner the longer the moths are left alone",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1118.0
AXIS = W.unit(np.array([-0.25, 0.93, 0.27]))
_x, _y = W.tangent_pair(AXIS)
RAIL = 1040.0


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


# The cut of a thing: its colour, its length, how wide and how deep it is at each part of the way down, how long its sleeves are, whether it opens down the front.
COAT = (RUBY, 350.0, ((0, 88, 40), (0.12, 98, 50), (0.45, 94, 52), (1, 122, 70)), 250.0, True)
FROCK = (GOLD, 372.0, ((0, 58, 30), (0.14, 64, 38), (0.36, 46, 34), (0.5, 74, 56), (1, 146, 92)), 62.0, False)
JACKET = (JADE, 232.0, ((0, 90, 40), (0.15, 100, 48), (0.6, 88, 46), (1, 96, 50)), 215.0, True)


def garment(w, d, go, cut):
    """One thing on its hanger. d is up, go the way the rail runs, and the shoulders lie across the rail."""
    team, long, shape, sleeve, opens = cut
    side = np.cross(d, go)
    top = d * 948
    S = np.array(shape, float)
    size = lambda t: (np.interp(t, S[:, 0], S[:, 1]), np.interp(t, S[:, 0], S[:, 2]))
    rows = int(round(long / 47))
    for a in range(rows):
        t0, t1 = a / rows, (a + 1) / rows
        (x0, y0), (x1, y1), (x, y) = size(t0), size(t1), size((t0 + t1) / 2)
        round_ = math.pi * (3 * (x + y) - math.sqrt((3 * x + y) * (x + 3 * y)))
        n = max(8, int(round(round_ / 52)))
        walk = np.linspace(0, math.tau, 181)
        P = np.stack([np.cos(walk) * x, np.sin(walk) * y], 1)
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for b in range(n):
            f = np.interp((b + 0.5) / n * run[-1] + run[45], np.concatenate([run, run[1:] + run[-1]]), np.concatenate([walk, walk[1:] + math.tau]))
            if opens and abs((f - math.pi / 2 + math.pi) % math.tau - math.pi) * x < 34:
                continue                                       # it hangs open down the front
            c, s = math.cos(f), math.sin(f)
            p0, p1 = side * c * x0 + go * s * y0 - d * long * t0, side * c * x1 + go * s * y1 - d * long * t1
            along = W.unit(p1 - p0)
            tang = W.unit(-side * s * x + go * c * y)
            hem = a == rows - 1 or (not opens and a == rows - 3)
            w.plate(top + (p0 + p1) / 2, np.cross(tang, along), along, (run[-1] / n * 0.90, 9, np.linalg.norm(p1 - p0) * 0.93), W.BLUE if hem else team)
    x, y = size(0)
    for e in (-1, 1):                                          # shoulders, a collar, and the wire that holds them up
        for g in (-1, 1):
            w.plate(top + side * e * (x * 0.62) + d * 19 + go * g * y * 0.5, W.unit(d + side * e * 0.55 + go * g * 0.35), side, (y * 0.9, 9, x * 0.72), team)
            w.plate(top + side * e * 21 + d * 42 + go * g * 20, W.unit(go * g + d * 0.5), W.unit(side + d * 0.35 * e * -1), (26, 8, 40), W.BLUE)
        if sleeve:
            m = 5
            k = int(round(sleeve / 50))
            for j in range(k):
                c = top + side * e * (x + 36 + j * 13) - d * (18 + sleeve * (j + 0.5) / k)
                for s in range(m):
                    f = math.tau * (s + 0.5) / m
                    o = side * math.cos(f) * e + go * math.sin(f)
                    w.plate(c + o * 23, o, d, (31, 8, sleeve / k * 0.92), W.BLUE if j == k - 1 and k > 1 else team)
    w.rod([top + d * 58, d * (RAIL - 8)], 8, 8, 30, W.BLUE, normal=go)
    if opens:
        for j in range(1, rows - 1, 2):                        # buttons
            x, y = size((j + 0.5) / rows)
            w.add(top - d * long * (j + 0.5) / rows + go * (y + 10) + side * 46, W.frame(d, go), (13, 9, 13), W.BLUE, W.SHIELDED)


def boot(w, d, go, tall, team):
    """A boot stood on the floor, open at the top."""
    side = np.cross(d, go)
    n = 8
    for j in range(int(tall / 44)):
        r = 38 + (6 if j == int(tall / 44) - 1 else 0)
        for b in range(n):
            f = math.tau * (b + 0.5) / n
            o = go * math.cos(f) + side * math.sin(f)
            w.plate(d * (490 + 44 * j) + o * r, o, d, (math.tau * r / n * 0.9, 9, 40), W.BLUE if j == int(tall / 44) - 1 else team)
    for j in range(3):                                         # the foot, lower towards the toe
        c = go * (52 + 38 * j)
        h, x = (44, 38, 26)[j], (34, 38, 30)[j]
        w.plate(d * (462 + h) + c, W.unit(d + go * 0.22), go, (x * 1.5, 9, 35), team)
        for e in (-1, 1):
            w.plate(d * (460 + h * 0.5) + c + side * e * x, side, go, (h * 0.9, 9, 35), team)
    w.plate(d * 466 + go * 158, go, side, (34, 9, 46), team)
    for j in range(5):
        w.plate(d * 449 + go * (-22 + 42 * j), d, go, (74, 10, 39), W.BLUE)


def box(w, d, R, H, team, open_):
    """A hat box in stripes, with its lid on or leaning beside it."""
    u, v = W.tangent_pair(d)
    n = 16
    for b in range(n):
        f = math.tau * b / n
        o = u * math.cos(f) + v * math.sin(f)
        for j in range(2):
            w.plate(d * (452 + H * (0.25 + 0.5 * j)) + o * R, o, d, (math.tau * R / n * 0.9, 9, H * 0.47), team if b % 2 else W.BLUE)
    if open_:
        o = W.unit(u + d * 0.45)
        c = d * (452 + R * 0.92) + u * (R * 1.45)
    else:
        o, c = d, d * (452 + H + 8)
    w.ring(c, o, R + 6, 30, 9, 14, team)
    a, b = W.tangent_pair(o)
    for x in range(-2, 3):
        for y in range(-2, 3):
            if math.hypot(x, y) * 41 < R - 16:
                w.plate(c + (a * x + b * y) * 41 + o * 12, o, b, (37, 8, 37), team)


def tophat(w, d, team):
    u, v = W.tangent_pair(d)
    for j in range(3):
        r = 54 + 4 * j
        for b in range(9):
            f = math.tau * (b + 0.5) / 9
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(d * (482 + 42 * j) + o * r, W.unit(o - d * 0.09), d, (math.tau * r / 9 * 0.9, 9, 38), W.BLUE if j == 0 else team)
    w.ring(d * 458, d, 82, 46, 9, 12, team, face="axis")
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            w.plate(d * 592 + (u * x + v * y) * 35, d, v, (32, 8, 32), team)


def scarf(w, d, go, team, long, phase):
    """A long striped scarf thrown over the rail, both ends hanging."""
    side = np.cross(d, go)
    for e in (-1, 1):
        P = [d * (RAIL + 14 - long * t * (1 if e > 0 else 0.8)) + go * (e * 22 + 26 * math.sin(phase + 7 * t) * t) + side * 20 * math.sin(5 * t + phase) for t in np.linspace(0, 1, 40)]
        w.rod(P, 74, 8, 34, lambda k, n: W.BLUE if k % 4 == 3 else team, normal=go, fill=0.93)
        for j in range(5):
            w.plate(P[-1] - d * 22 + side * (j - 2) * 15, go, d, (6, 6, 30), team)


RAILS = [(0.0, 20), (0.80, 13), (-0.80, 13)]
KEYHOLES = [at(1.571, 0), at(-1.571, 0), at(0.42, 0.52), at(-0.42, 2.62), at(0.42, 4.71)]


def hung():
    """[(up, along the rail, what hangs there)] over the three rails; gaps are where somebody took something out."""
    out, count = [], 0
    for r, (lat, many) in enumerate(RAILS):
        for i in range(many):
            lon = math.tau * (i + 0.5 * r) / many
            d = at(lat, lon)
            go = W.unit(-_x * math.sin(lon) + _y * math.cos(lon))
            if (i + 2 * r) % 6 == 4:
                out.append((d, go, None, i))
                continue
            out.append((d, go, (COAT, FROCK, JACKET)[count % 3], i))
            count += 1
    return out


HUNG = hung()


def keyhole(d, m):
    """How far direction d is outside the keyhole at m: a round top over a skirt. Below zero is inside."""
    up = AXIS if abs(m @ AXIS) < 0.9 else _x
    up = W.unit(up - m * (m @ up))
    if d @ m < 0.4:
        return 1.0
    x, y = d @ np.cross(up, m) / (d @ m), d @ up / (d @ m)
    skirt = max(abs(x) - (0.075 + 0.20 * max(0.0, 0.10 - y)), abs(y + 0.13) - 0.22)
    return min(math.hypot(x, y - 0.12) - 0.165, skirt)


def build(w):
    w.part = "clothes"
    for d, go, cut, i in HUNG:
        if cut:
            garment(w, d, go, cut)
    w.part = "scarf"
    for k, (d, go, cut, i) in enumerate(HUNG):
        if cut is None:
            scarf(w, d, go, W.TEAMS[(k // 5) % 3], 360, k * 1.3)
    w.part = "rail"
    for lat, many in RAILS:
        w.rod([at(lat, a) * RAIL for a in np.linspace(0, math.tau, 161)[:-1]], 20, 20, 74, W.BLUE, closed=True, normal=W.unit, fill=0.96)
    w.part = "floor things"
    spots = [d for d in W.fibonacci(24)]
    for i, d in enumerate(spots):
        u, v = W.tangent_pair(d)
        f = i * 2.1
        go = u * math.cos(f) + v * math.sin(f)
        side = np.cross(d, go)
        if i % 3 == 0:
            for e in (-1, 1):                                  # a pair
                boot(w, W.unit(d + side * e * 0.125 - go * 0.10), W.unit(go - d * (go @ d)), 176 if i % 2 else 132, (GOLD, JADE, RUBY)[i // 3 % 3])
        elif i % 3 == 1:
            box(w, d, 86, 104, (JADE, RUBY, GOLD)[i // 3 % 3], i % 2 == 0)
        else:
            tophat(w, d, (RUBY, GOLD, JADE)[i // 3 % 3])
    w.part = "keyhole"
    for m in KEYHOLES:                                         # a plate round every keyhole, edge on
        up = AXIS if abs(m @ AXIS) < 0.9 else _x
        up = W.unit(up - m * (m @ up))
        r = np.cross(up, m)
        half = lambda y: 0.075 + 0.20 * max(0.0, 0.10 - y)
        a0 = math.asin((half(-0.02)) / 0.165)
        P = [(math.sin(a) * 0.185, 0.12 + math.cos(a) * 0.185) for a in np.linspace(-(math.pi - a0), math.pi - a0, 16)]
        P += [(half(y) + 0.02, y) for y in np.linspace(-0.07, -0.35, 5)] + [(x, -0.37) for x in np.linspace(0.13, -0.13, 4)] + [(-half(y) - 0.02, y) for y in np.linspace(-0.35, -0.07, 5)]
        L = [W.unit(m + r * x + up * y) * (WALL - 12) for x, y in P]
        w.rod(L, 40, 30, 50, W.BLUE, closed=True, normal=W.unit, fill=0.9)
    w.part = "wood"                                            # boards, running from pole to pole, each a little out of line with the next
    many = 72
    for b in range(many):
        lon = math.tau * b / many
        h = WALL + 9 * (b % 3 - 1)
        for a in np.arange(-1.52, 1.53, 0.095):
            d = at(a, lon)
            wide = math.tau * math.cos(a) * h / many
            if wide < 44 and b % 2 or wide < 24 and b % 4 or wide < 11:
                continue
            wide *= 4 if wide < 24 else 2 if wide < 44 else 1
            if min(keyhole(d, m) for m in KEYHOLES) < 0.05:
                continue
            w.plate(d * (h + 14), d, W.unit(AXIS - d * (d @ AXIS)), (wide * 0.93, 10, 0.095 * h * 0.97), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.125):
        n = max(3, int(round(math.tau * math.cos(la) * 440 / 56)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            w.plate(d * 434, d, W.unit(np.cross(AXIS, d)), (49, 8, 49), W.BLUE)
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in spots) > 0.26]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 90)):
        w.sow(clear[j] * 440, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(200) if min(keyhole(x, m) for m in KEYHOLES) > 0.12 and all(abs(math.asin(float(np.clip(x @ AXIS, -1, 1))) - la) > 0.16 for la, _ in RAILS)][:40]:
        w.sow(d * (WALL - 14), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_c = lambda lat, lon, r: at(lat, lon) * r
_f = next(h for h in HUNG if h[2] is FROCK and abs(h[0] @ AXIS) < 0.1)
SHOTS = {
    "whole": eye(_c(0.42, 0.52, 1130), _c(-0.25, 0.9, 260), None, 98),
    "rail": eye(_c(0.40, 2.2, 800), _c(0.02, 2.9, 800), at(0.2, 2.5), 88),
    "frock": eye(_f[0] * 545 + _f[1] * 20, _f[0] * 900, _f[1], 92),
    "floor": eye(_c(0.34, 3.6, 660), _c(-0.1, 4.2, 500), at(0.1, 3.9), 88),
    "keyhole": eye(_c(0.30, 4.1, 760), _c(0.42, 4.71, 1110), at(0.4, 4.4), 84),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Mouse", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 8, "cap": 11, "sites": W.CLIMB, "scale": 1.3},
    {"species": "LanternCap", "element": "Charge", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.2},
    {"species": "MossBeard", "element": "Space", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 5} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Mass"), ("Silkmoth", "Space"), ("Silkmoth", "Charge"), ("Harvestman", "Mass"))]
HIVES = []
