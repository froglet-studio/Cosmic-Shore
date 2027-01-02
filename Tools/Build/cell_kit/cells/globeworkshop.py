"""A workshop for making globes, with the world pasted on in strips and a dozen small ones hung up to dry.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "globeworkshop"
SEED = 3999
NAME = "Is That All of It"
DESCRIPTION = "They paste the world on in strips, like peeling an orange backwards. This one still wants Africa. There are twelve little ones hanging up to dry, and one of them has got two Australias."
ORIGIN = {
    "maker": "paper, paste, and a steady hand",
    "today": "a world, nearly",
    "needs": "somebody to find the rest of Africa",
}
G0 = 456.0
H = W.frame([0.90, 0.20, 0.38], [-0.34, 0.90, 0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


MAP = ("............#####...................",
       ".......####.#####........##..####...",
       ".###########.####..#################",
       ".....#######.....#################..",
       ".....#######......##############....",
       "......#####......##..##########.#...",
       ".......##.......########.#####......",
       "........##......#######..#..#.#.....",
       "..........###....######.....##......",
       "..........#####....###......##..#...",
       "..........####.....###.#.......##...",
       "...........###.....###.......#####..",
       "...........##.......#........#.##...",
       "..........##.......................#",
       "...........#........................",
       "....................................",
       "####################################",
       "####################################")
EAST = W.unit(np.cross(X, Y))                                     # so that nobody has to read it in a mirror


def globe(lat, lon):
    return (X * math.cos(lon) + EAST * math.sin(lon)) * math.cos(lat) + Y * math.sin(lat)


def land_at(lat, lon):
    i = min(17, max(0, int((math.pi / 2 - lat) / math.pi * 18)))
    return MAP[i][int(((lon + math.pi) % math.tau) / math.tau * 36) % 36] == "#"


BARE = (5, 6, 7)                                                  # the strips that they have not got to


def strip(lon):
    return int(((lon + math.pi) % math.tau) / math.tau * 12) % 12


def world(w):
    m = 34
    for h in range(m):
        lat = math.pi / 2 - math.pi * (h + 0.5) / m
        n = 12 * max(1, round(math.tau * 500 * math.cos(lat) / 46 / 12))
        for i in range(n):
            lon = math.tau * (i + 0.5) / n - math.pi
            d = globe(lat, lon)
            bare = strip(lon) in BARE
            r = 486 if bare else 497
            here = land_at(lat, lon)
            w.part = "plaster" if bare else ("land" if here else "sea")
            w.plate(d * r, d, W.unit(Y - d * (d @ Y)), (math.tau * r * math.cos(lat) / n * 0.95, 11, math.pi * r / m * 0.95), W.BLUE if bare else (C if here else A))
            if not bare and here and (i * 3 + h) % 13 == 0:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + h) % 3])


def paper(w):
    """That is most of Africa. Do not let it touch itself."""
    lon0 = math.tau * (5 + 0.5) / 12 - math.pi
    for h in range(20):
        lat = math.radians(74) - math.radians(140) * (h + 0.5) / 20
        t = max(0.0, (h - 4) / 15)                                # stuck at the top, and out in the air at the bottom
        off = 260 * t ** 1.6
        wide = math.tau * 497 * math.cos(lat) / 12
        k = max(1, round(wide / 52))
        for i in range(k):
            lon = lon0 + math.tau / 12 * ((i + 0.5) / k - 0.5)
            d = globe(lat, lon)
            c0 = globe(lat, lon0)
            here = land_at(lat, lon)
            v = W.unit(-W.unit(Y - c0 * (c0 @ Y)) + c0 * 1.05 * t ** 0.6)
            side = np.cross(Y, c0)
            side = W.unit(side)
            w.part = "paper"
            w.plate(globe(lat, lon0) * (503 + off) + side * wide * ((i + 0.5) / k - 0.5), W.unit(np.cross(v, side)), v, (wide / k * 0.94, 6, 60), C if here else A)


def stand(w):
    """It leans. It is meant to."""
    tilt = W.unit(Y * math.cos(0.41) + X * math.sin(0.41))
    side = W.unit(np.cross(tilt, EAST))
    n = 58
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = W.unit(Y) * math.cos(a) + EAST * math.sin(a)
        v = -Y * math.sin(a) + EAST * math.cos(a)
        if abs(a - math.pi) < 0.02:
            continue
        w.part = "meridian"
        w.plate(o * 640, X, v, (13, 34, math.tau * 640 / n * 0.95), B)
        if i % 4 == 0:
            w.plate(o * 664, X, o, (17, 15, 15), W.BLUE)
    for i in range(66):
        a = math.tau * (i + 0.5) / 66
        o = side * math.cos(a) + EAST * math.sin(a)
        w.part = "horizon"
        w.plate(o * 742, tilt, np.cross(tilt, o), (68, 16, math.tau * 742 / 66 * 0.95), B if i % 6 else C)
    for k in range(4):
        a = math.tau * (k + 0.5) / 4
        o = side * math.cos(a) + EAST * math.sin(a)
        for j in range(6):
            r = 758 - 24 * math.sin(math.pi * j / 6)
            w.part = "leg"
            w.plate(o * r - tilt * (38 + 66 * j), o, tilt, ((40, 25, 34, 25, 40, 52)[j], (40, 25, 34, 25, 40, 52)[j], 63), B if j % 2 else W.BLUE)
    for z in (-1, 1):
        w.part = "pin"
        w.plate(Y * z * 570, X, Y, (21, 21, 108), W.BLUE)


def little(w):
    k = 0
    for q in range(12):
        a = math.tau * q / 12 + 0.2
        up = (0.62, -0.46, 0.20)[q % 3]
        d = W.unit(X * math.cos(a) + EAST * math.sin(a) + Y * up)
        r = 66 + 13 * (q % 2)
        c = d * 960
        m = 9
        spin = 1.9 * q
        for h in range(m):
            lat = math.pi / 2 - math.pi * (h + 0.5) / m
            n = max(4, round(math.tau * r * math.cos(lat) / 25))
            for i in range(n):
                lon = math.tau * (i + 0.5) / n - math.pi
                e = globe(lat, lon + spin)
                here = land_at(lat, lon)
                if q == 4 and abs(lat + 0.45) < 0.30 and -2.75 < lon < -2.0:
                    here = True                                   # nobody has noticed that
                w.part = "little"
                w.plate(c + e * r, e, W.unit(Y - e * (e @ Y)), (math.tau * r * math.cos(lat) / n * 0.93, 7, math.pi * r / m * 0.93), (C, B, C)[q % 3] if here else ((A, W.BLUE, W.BLUE)[q % 3]))
        w.part = "string"
        bar(w, c + d * (r + 6), d * 1150, 3, 5, W.BLUE)
        w.plate(c + d * (r + 8), Y, d, (13, 13, 13), B)


def pasters(w):
    """He has got the Sahara on his sleeve."""
    lon0 = math.tau * (7 + 0.1) / 12 - math.pi
    for k, (lat, lon, hue) in enumerate(((0.5, lon0 - 0.26, B), (-0.15, lon0 + 0.02, C), (0.92, lon0 - 0.35, C), (0.1, lon0 + 1.6, B), (-0.5, lon0 + 2.9, B), (0.6, lon0 - 2.2, W.BLUE))):
        d = globe(lat, lon)
        f = turned(d, globe(lat + 0.3 * math.sin(k), lon - 0.7) - d)
        g = np.cross(d, f)
        c = d * (494 if strip(lon) in BARE else 505)
        w.part = "people"
        person(w, c, W.unit(d + f * 0.2), f, hue, W.BLUE if hue != W.BLUE else B, (1.3, 1.0), 1.12)
        w.part = "brush"
        bar(w, c + d * 74 + f * 26 + g * 20, c + d * 12 + f * 74 + g * 26, 2, 8, B)
        w.plate(c + d * 7 + f * 80 + g * 26, d, g, (24, 11, 44), W.BLUE)
        for i in range(6):
            o = f * math.cos(math.tau * i / 6) + g * math.sin(math.tau * i / 6)
            w.part = "bucket"
            w.plate(c - g * 60 + o * 20 + d * 20, o, d, (20, 6, 38), B)
        w.plate(c - g * 60 + d * 32, d, f, (28, 6, 28), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    pasters(w)
    paper(w)
    stand(w)
    little(w)
    world(w)
    core(w)
    air.fill(w, "button", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "brush", "bucket", "string", "pin", "meridian", "horizon", "leg", "paper", "little", "land", "sea", "plaster", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(X * 1040 + Y * 380 - EAST * 420, Y * 0, 106, Y),
    "paste": look(globe(-0.55, -0.55) * 900, globe(0.0, 0.0) * 560, 104, Y),
    "under": look(globe(-0.45, 0.02) * 610, globe(0.25, -0.1) * 660, 110, Y),
    "ring": look(EAST * 690 + Y * 60 - X * 120, EAST * 520 + Y * 420 + X * 200, 106, Y),
    "little": look(W.unit(X * math.cos(2.3) + EAST * math.sin(2.3) + Y * 0.2) * 760 + Y * 60, W.unit(X * math.cos(2.29) + EAST * math.sin(2.29) - Y * 0.46) * 960, 100, Y),
    "far": look(-X * 1000 - Y * 300 + EAST * 430, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Peaks", "membrane": "Stitches", "cytoplasm": ("Leaf", "even"), "sky": "Attic"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StagBeetle", "Time", 4), ("Equus", "Charge", 2), ("LeafInsect", "Mass", 4), ("MoleCricket", "Space", 4), ("Grasshopper", "Charge", 4))]
HIVES = []
