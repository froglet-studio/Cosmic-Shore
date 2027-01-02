"""The attic of a castle, with a wall in it that was not there last week, and an aeroplane behind the wall.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wewillbuildaplane"
SEED = 4182
NAME = "They Have Not Counted the Floorboards"
DESCRIPTION = "They have locked them all up in a castle on top of a rock, because these are the ones who keep getting out. There are bars, and dogs, and lights, and a great big drop on every side. So they have put a pretend wall across the end of the attic, and they are building a glider behind it. It is made out of floorboards and bed slats and the blue checked sheets, and they have boiled up their porridge to paint it with, so that it goes tight. The runway is going to be along the top of the roof on some tables, and they are going to drop a bath full of concrete off the end to pull it. Come in at the attic window and go along the wing."
ORIGIN = {
    "maker": "a castle with too many people in it who are good at getting out",
    "today": "floorboards, bed slats, checked sheets and porridge",
    "needs": "a windy night",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.93, 0.02, 0.36])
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


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


FLOOR = 214.0
RIDGE = 392.0
WIDE = 176.0
LONG = 236.0


def rock(w):
    for h in range(3):
        n = 26 - 3 * h
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n
            o = F * math.cos(g) * (LONG + 74 - 24 * h) + S * math.sin(g) * (WIDE + 74 - 22 * h)
            r = np.linalg.norm(o)
            w.part = "rock"
            w.plate(UP * (LEV + 10 + 27 * h - r * r / 1200) + o, W.unit(o / r + UP * 0.8), W.unit(np.cross(UP, o)), (46, 20, 62), (B, W.BLUE, C)[(j + h) % 3])


def castle(w):
    for h in range(4):
        for m in (-1, 1):
            for j in range(9):
                x = (j - 4) * 52
                w.part = "wall"
                w.plate(P(x, m * WIDE, 46 + 43 * h), S, F, (41, 14, 49), B if (h + j) % 4 else W.BLUE)
                if h > 0 and j % 2:
                    w.part = "bars"
                    w.plate(P(x, m * (WIDE + 11), 46 + 43 * h), S, UP, (17, 4, 27), A)
            for j in range(7):
                z = (j - 3) * 50
                w.part = "wall"
                w.plate(P(m * LONG, z, 46 + 43 * h), F, S, (41, 14, 47), B if (h + j) % 4 else W.BLUE)
    for a in (-1, 1):                                             # and a tower at each corner, with a hat on
        for m in (-1, 1):
            c = (a * (LONG + 22), m * (WIDE + 22))
            for h in range(7):
                for j in range(7):
                    g = math.tau * (j + 0.5 * (h % 2)) / 7
                    o = F * math.cos(g) + S * math.sin(g)
                    w.part = "tower"
                    w.plate(P(c[0], c[1], 18 + 42 * h) + o * 38, o, UP, (33, 10, 40), W.BLUE if h % 3 else B)
            for h in range(3):
                for j in range(7):
                    g = math.tau * j / 7
                    o = F * math.cos(g) + S * math.sin(g)
                    w.part = "hat"
                    w.plate(P(c[0], c[1], 312 + 30 * h) + o * (38 - 13 * h), W.unit(o + UP * 0.45), W.unit(UP - o * 0.45), ((38 - 13 * h) * 0.9, 7, 33), C)


def attic(w):
    v = W.unit(UP * (RIDGE - FLOOR) - S * WIDE)
    L = math.hypot(RIDGE - FLOOR, WIDE)
    for j in range(9):
        x = (j - 4) * 52
        for i in range(6):
            t = (i + 0.5) / 6
            w.part = "tile"                                       # this side still has got its tiles on
            w.plate(P(x, WIDE * (1 - t) + 6, FLOOR + 8 + (RIDGE - FLOOR) * t), W.unit(np.cross(F, v)), v, (50, 8, L / 6 * 0.96), C if (i + j) % 5 else W.BLUE)
        q = W.unit(UP * (RIDGE - FLOOR) + S * WIDE)
        for i in range(0 if j % 2 else 4):
            t = (i + 0.5) / 4
            w.part = "rafter"                                     # and this side you can see in
            w.plate(P(x - 26, -WIDE * (1 - t) - 4, FLOOR + 8 + (RIDGE - FLOOR) * t), F, q, (9, 13, L / 4 * 0.97), W.BLUE)
        for i in range(6):
            w.part = "board"
            if (i * 5 + j * 3) % 7 == 0:                          # nobody has counted them
                continue
            w.plate(P(x, (i - 2.5) * 56, FLOOR), UP, F, (52, 8, 49), W.BLUE if (i + j) % 3 else B)
    for e, part in ((1, "gable"), (-0.62, "pretend")):            # and the pretend wall
        for i in range(7):
            z = (i - 3) * 46
            top = (RIDGE - FLOOR) * (1 - abs(z) / WIDE) - 16
            n = max(1, round(top / 40))
            for h in range(n):
                if part == "pretend" and i == 3 and h == 0:       # you go in at the bottom
                    continue
                w.part = part
                w.plate(P(e * LONG, z, FLOOR + 10 + top * (h + 0.5) / n), F, S, (top / n * 0.94, 9, 43), A if part == "pretend" else B)


def glider(w):
    c = P(62, 0, FLOOR + 40)
    for i in range(8):                                            # nose first
        x = 118 - 31 * i
        r = (13, 22, 27, 27, 23, 18, 13, 9)[i]
        for j in range(4):
            g = math.tau * (j + 0.5) / 4
            o = UP * math.cos(g) + S * math.sin(g)
            w.part = "body"
            w.plate(c + F * x + o * r * 0.8, o, F, (r * 1.24, 5, 29), A if i % 2 else W.BLUE)
    for m in (-1, 1):
        for j in range(5):                                        # checked, because of the sheets
            for q in range(2):
                w.part = "wing"
                w.plate(c + F * (56 - 32 * q) + S * m * (30 + 24 * j) + UP * 19, UP, F, (22, 6, 30), A if (j + q) % 2 else W.BLUE)
        for j in range(2):
            w.part = "wing"
            w.plate(c - F * 112 + S * m * (15 + 24 * j) + UP * 6, UP, F, (22, 5, 34), A if j else W.BLUE)
    w.plate(c - F * 114 + UP * 32, S, UP, (32, 5, 42), A)
    for i, (x, z) in enumerate(((150, -46), (90, 66), (26, -92), (-20, 60), (-62, -48))):
        f = turned(UP, c + F * x * 0.5 - P(x, z, FLOOR + 40))
        w.part = "man"
        p = P(62 + x - 62, z, FLOOR + 5)
        w.plate(p + UP * 16, f, UP, (20, 13, 30), W.BLUE)
        w.plate(p + UP * 43, f, UP, (24, 15, 25), (C, B)[i % 2])
        w.plate(p + UP * 63, f, UP, (13, 13, 13), W.BLUE)
        w.plate(p + UP * 48 + f * 17, UP, f, (20, 6, 22), W.BLUE)
    w.part = "pot"                                                # porridge
    for j in range(5):
        g = math.tau * j / 5
        o = F * math.cos(g) + S * math.sin(g)
        w.plate(P(-104, 74, FLOOR + 20) + o * 17, o, UP, (20, 5, 26), C)


def runway(w):
    for i in range(10):                                           # some tables, end to end along the top
        x = -LONG + 26 + 50 * i
        w.part = "table"
        w.plate(P(x, 0, RIDGE + 26), UP, F, (62, 8, 47), W.BLUE if i % 2 else B)
        for m in (-1, 1):
            w.plate(P(x, m * 20, RIDGE + 10), S, UP, (7, 7, 23), W.BLUE)
    for h in range(4):                                            # and a bath full of concrete
        w.part = "rope"
        w.plate(P(LONG + 62, 0, RIDGE + 14 - 41 * h), F, UP, (6, 6, 39), W.BLUE)
    c = P(LONG + 62, 0, RIDGE - 166)
    w.part = "bath"
    for m in (-1, 1):
        w.plate(c + F * m * 24, W.unit(F * m - UP * 0.2), S, (30, 7, 72), C)
        w.plate(c + S * m * 40, W.unit(S * m - UP * 0.2), F, (30, 7, 42), C)
    w.plate(c - UP * 16, UP, S, (38, 7, 66), C)


def guards(w):
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        d = spot(a, 0.98)
        f = turned(d, UP)
        s = np.cross(d, f)
        for m in (-1, 1):
            for e in (-1, 1):
                for h in range(3):
                    w.part = "leg"
                    w.plate(d * (R + 22 + 40 * h) + s * m * (30 - 4 * h) + f * e * (30 - 4 * h), s, d, (8, 8, 38), W.BLUE)
        w.part = "hut"
        for m in (-1, 1):
            w.plate(d * (R + 146) + s * m * 30, s, f, (38, 7, 54), B)
        w.plate(d * (R + 146) - f * 27, f, s, (38, 7, 52), B)
        w.plate(d * (R + 184), W.unit(d + f * 0.2), s, (74, 8, 82), C)
        v = W.unit(P((-1) ** k * 60, 0, 170) - d * (R + 158))
        o = W.unit(np.cross(v, s))
        for i in range(5):                                        # they are looking at the wrong bit
            w.part = "beam"
            for q in (-1, 1):
                w.plate(d * (R + 158) + v * (40 + 46 * i) + np.cross(v, o) * q * (6 + 7 * i), np.cross(v, o), v, (4, 4, 43), A)
        for q in range(2):
            p = spot(a + 0.32 * (q + 0.8), 0.92)
            g = turned(p, spot(a + 1.2, 0.92) - p)
            r = np.cross(p, g)
            w.part = "dog"
            w.plate(p * (R + 28), p, g, (15, 17, 44), W.BLUE)
            w.plate(p * (R + 41) + g * 26, g, p, (14, 13, 17), C)
            for e in (-1, 1):
                w.plate(p * (R + 11) + g * e * 16, g, p, (14, 8, 20), W.BLUE)


def country(w):
    SEEN.clear()
    for k in range(330):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.34 or any(d @ q > math.cos(0.215) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        for h in range(4):
            r = 40 - 9 * h
            for j in range(5):
                g = math.tau * (j + 0.5 * h) / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "fir"
                w.plate(d * (R + 28 + 34 * h) + o * r, W.unit(o + d * 0.75), W.unit(np.cross(d, o)), (39, 7, r * 1.2), (A, B, A)[n % 3])

    def paint(d, i, h):
        z = d @ UP
        return ("snow", W.BLUE if (i + h) % 4 else (B, C)[h % 2], z < 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    glider(w)
    runway(w)
    attic(w)
    castle(w)
    rock(w)
    guards(w)
    country(w)
    core(w)
    air.fill(w, "plane", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "man", "rope", "pot", "beam", "bars", "body", "wing", "bath", "dog", "table", "leg", "hut", "rafter", "pretend", "gable", "board", "tile", "hat", "tower", "wall", "fir", "rock", "snow", "core")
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
    "whole": look(F * 640 - S * 800 + UP * 760, UP * 650, 104, UP),
    "attic": look(P(-116, -56, 292), P(90, 0, 250), 104, UP),
    "side": look(P(110, -330, 330), P(30, 0, 280), 104, UP),
    "runway": look(P(-LONG - 60, 26, RIDGE + 86), P(LONG, 0, RIDGE + 20), 104, UP),
    "bath": look(P(LONG + 260, -130, 120), P(LONG, 0, 310), 104, UP),
    "far": look(-F * 800 - S * 560 + UP * 600, UP * 540, 104, UP),
}
PARTS = {"nucleus": "Flutter", "membrane": "Castlecut", "cytoplasm": ("Dart", "even"), "sky": "Castles"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sagittarius", "Space", 4), ("Heron", "Time", 4), ("Podiceps", "Charge", 4), ("Matamata", "Mass", 4), ("Fox", "Time", 2))]
HIVES = []
