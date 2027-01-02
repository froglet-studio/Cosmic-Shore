"""A very large ship standing on blocks in a dry dock, with people painting the bottom of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "longbrush"
SEED = 4106
NAME = "It Is Quite Big Underneath"
DESCRIPTION = "A dock with steps for walls and the water let out, a hull like a cathedral roof, and people under it on ladders with long brushes."
ORIGIN = {
    "maker": "a ship that everybody had only ever seen the top half of",
    "today": "a hole beside the sea with a door in it",
    "needs": "eleven tins of the red and a very long brush",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.28], [0.90, 0.04, -0.43])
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
L, S = X, Z                                                       # L is along the ship
R = 466.0
KEEL = 612.0
DECK = 968.0


def beam(x):
    """How wide it is, half of it, at x along."""
    if x < 0:
        return 196 * (1 - max(0.0, (-x - 260) / 330) ** 2.2)
    return 196 * (1 - (x / 585) ** 2.4)


def skin(x, t, m):
    """t goes from 0 at the keel, out along the flat bottom and round, to 1 at the deck."""
    b = max(4.0, beam(x))
    fine = 0.30 + 0.70 * (b / 196)
    if t < 0.34:
        z, h = b * fine * 0.82 * t / 0.34, KEEL
    elif t < 0.52:
        g = (t - 0.34) / 0.18 * math.pi / 2
        z, h = b * fine * (0.82 + 0.18 * math.sin(g)), KEEL + 58 * (1 - math.cos(g))
    else:
        q = (t - 0.52) / 0.48
        z, h = b * (fine + (1 - fine) * q ** 0.8), KEEL + 58 + (DECK - KEEL - 58) * q
    lean = 0.0 if x < 300 else 55 * ((x - 300) / 285) ** 2 * (h - KEEL) / 350
    return L * (x + lean) + UP * h + S * m * z


def hull(w):
    N = 23
    T = [0.0, 0.17, 0.34, 0.43, 0.52, 0.64, 0.76, 0.88, 1.0]
    for i in range(N):
        x = -575 + 1150 * (i + 0.5) / N
        for m in (-1, 1):
            for j in range(8):
                t0, t1 = T[j], T[j + 1]
                p = [skin(x + e * 25, t, m) for e in (-1, 1) for t in (t0, t1)]
                c = sum(p) / 4
                v = (p[2] + p[3] - p[0] - p[1]) / 2
                q = (p[1] + p[3] - p[0] - p[2]) / 2
                if np.linalg.norm(q) < 9:
                    continue
                n = W.unit(np.cross(v, q))
                n = n if n @ (S * m - UP * 0.4) > 0 else -n
                below = j < 6
                done = x < 95 + 30 * math.sin(2.2 * j)
                missed = m > 0 and 2 < j < 6 and -215 < x < -120
                w.part = "missed" if missed and below else "hull"
                team = (A if missed else C if done else W.BLUE) if below else B
                w.plate(c, n, W.unit(v), (np.linalg.norm(q) * 0.95, 9, np.linalg.norm(v) * 0.95), team)
    for i in range(20):                                           # the deck, and everything the captain likes
        x = -545 + 1080 * (i + 0.5) / 20
        for j in range(3):
            if i in (12, 13, 14, 8, 9) and j == 1:
                continue
            w.part = "deck"
            w.plate(L * (x + (0 if x < 300 else 30)) + UP * (DECK - 8) + S * (j - 1) * beam(x) * 0.62, UP, L, (beam(x) * 0.58, 7, 51), W.BLUE)
    for h in range(3):
        for e in (-1, 1):
            w.part = "bridge"
            w.plate(L * (-330 + e * (66 - 13 * h)) + UP * (DECK + 26 + 42 * h), L, S, (39, 8, 210 - 38 * h), W.BLUE if h % 2 else B)
            w.plate(L * -330 + S * e * (103 - 19 * h) + UP * (DECK + 26 + 42 * h), S, L, (39, 8, 128 - 26 * h), W.BLUE if h % 2 else B)
    for j in range(8):
        g = math.tau * j / 8
        o = L * math.cos(g) + S * math.sin(g)
        w.part = "bridge"
        w.plate(L * -170 + o * 32 + UP * (DECK + 44), o, UP, (24, 7, 84), C if j % 2 else A)


def stern(w):
    c = L * -612 + UP * (KEEL + 74)
    w.part = "screw"
    w.plate(c, L, UP, (34, 44, 34), A)
    for k in range(5):
        g = math.tau * k / 5 + 0.3
        o = UP * math.cos(g) + S * math.sin(g)
        s = np.cross(L, o)
        for r, wd in ((34, 28), (62, 42)):
            w.plate(c + o * r + s * 4, W.unit(L + s * 0.75), o, (wd, 7, 27), A)
    for h in range(3):
        w.part = "rudder"
        w.plate(L * -668 + UP * (KEEL + 36 + 62 * h), S, UP, (56 - 8 * h, 12, 58), B)
    for m in (-1, 1):                                             # the anchor, let right down
        a = skin(430, 0.86, m) + S * m * 9
        for j in range(8):
            w.part = "chain"
            w.plate(a - UP * (14 + 25 * j), S if j % 2 else L, UP, (13, 5, 27), W.BLUE)
        b = a - UP * 225
        w.part = "anchor"
        w.plate(b, S, UP, (11, 11, 58), A)
        for e in (-1, 1):
            w.plate(b - UP * 22 + L * e * 21, S, W.unit(L * e + UP * 0.8), (13, 11, 42), A)


def floor(x, z):
    return math.sqrt(max(0.0, R * R - x * x - z * z))


def blocks(w):
    for x in range(-520, 521, 80):
        for z in ((0,) if abs(x) > 360 else (-96, 0, 96)):
            top = KEEL - 7
            lo = floor(x, z)
            n = max(2, round((top - lo) / 34))
            H = (top - lo) / n
            for h in range(n):
                w.part = "block"
                w.plate(L * x + S * z + UP * (lo + H * (h + 0.5)), UP, S if h % 2 else L, (27, H * 0.92, 50), B if h % 2 else W.BLUE)


def painters(w):
    Q = ((40, 52, 1), (105, -50, -1), (150, 52, -1), (-60, -52, 1), (215, -55, -1), (270, 40, -1), (-150, 48, 1))
    for k, (x, z, e) in enumerate(Q):
        d = W.unit(L * x + S * z + UP * floor(x, z))
        p = d * (R + 1)
        w.part = "painter"
        person(w, p, d, turned(d, L * e), W.BLUE if k % 2 else A, (C, B)[k % 2], (2.5, 1.3), 0.88)
        q = L * (x + e * 22) + S * z + UP * (KEEL - 14)
        v = q - (p + d * 74)
        w.part = "brush"
        w.plate(p + d * 74 + v * 0.45, turned(W.unit(v), S), W.unit(v), (6, 6, np.linalg.norm(v) * 0.88), W.BLUE)
        w.plate(q, UP, L, (32, 10, 17), C)
        w.part = "tin"
        w.plate(p + turned(d, S) * 40 + d * 12, L, d, (21, 21, 23), C)
    for m in (-1, 1):                                             # two planks on ropes, one for each side
        for k, x in enumerate((-235, 40, 235)):
            t = 0.60 if k != 0 else 0.70
            a = skin(x, t, m) + S * m * 34
            w.part = "plank"
            w.plate(a, UP, L, (32, 7, 128), B)
            for e in (-1, 1):
                b = skin(x + e * 54, 1.0, m) + S * m * 26
                v = b - (a + L * e * 54)
                w.plate(a + L * e * 54 + v / 2, L, W.unit(v), (5, 5, np.linalg.norm(v) * 0.95), W.BLUE)
            for e in (-1, 1):
                w.part = "painter"
                person(w, a + UP * 5 + L * e * 32, UP, -S * m, (A, W.BLUE)[(k + (e > 0)) % 2], C, (1.6, 0.6) if e > 0 else (0.6, 2.4), 0.72)
    d = W.unit(S * 300 + L * -170 + UP * 330)                     # and there is always one of these
    w.part = "painter"
    person(w, L * -170 + S * 318 + UP * (step(0) + 4), UP, -S, B, C, (2.2, 0.5), 0.95)


def step(j):
    return 474 + 62 * j


def dock(w):
    for m in (-1, 1):
        for j in range(6):
            z = 318 + 47 * j
            for i in range(13):
                x = -546 + 91 * i
                if x * x + z * z + step(j) ** 2 > 1120 ** 2:
                    continue
                w.part = "dock"
                w.plate(L * x + S * m * z + UP * step(j), UP, L, (45, 9, 87), W.BLUE if (i + j) % 6 else A)
                w.plate(L * x + S * m * (z + 24) + UP * (step(j) + 31), S, L, (52, 9, 87), B if j % 2 else W.BLUE)
        for i in range(9):
            x = -420 + 105 * i
            w.part = "watcher"
            j = (i * 5 + (m > 0)) % 4 + 1
            person(w, L * x + S * m * (318 + 47 * j) + UP * (step(j) + 5), UP, -S * m, (A, B, C)[i % 3], (C, W.BLUE, A)[i % 3], ((0.6, 0.6), (1.5, 1.5), (2.5, 0.6))[i % 3], 0.60)
    for i in range(7):                                            # the door. On the other side of it is the sea
        for h in range(6):
            z = (i - 3) * 90
            if 690 ** 2 + z * z + (400 + 66 * h) ** 2 > 1130 ** 2:
                continue
            w.part = "gate"
            w.plate(L * (690 - 0.00022 * z * z) + S * z + UP * (400 + 66 * h), W.unit(L - S * z * 0.0006), S, (62, 13, 85), A if h % 2 else B)
    for j in range(9):
        w.part = "leak"
        t = j / 8
        w.plate(L * (672 - 215 * t) + S * (122 + 10 * math.sin(j)) + UP * (598 + 20 * t - 205 * t * t), S, W.unit(-L * 215 + UP * (20 - 410 * t)), (12 + 9 * t, 10, 25), A)

    def paint(d, i, h):
        if d @ UP > 0.05:
            return ("floor", W.BLUE if (i + 2 * h) % 5 else B, d @ UP < 0.45 and (i + h) % 3 == 0, 0)
        return ("sea", A if int(8 * math.acos(d @ UP) + 0.8 * math.sin(4 * math.atan2(d @ S, d @ L))) % 3 else W.BLUE, (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    painters(w)
    stern(w)
    hull(w)
    blocks(w)
    dock(w)
    core(w)
    air.fill(w, "ladder", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "brush", "tin", "painter", "missed", "plank", "chain", "anchor", "screw", "rudder", "hull", "block", "bridge", "deck", "watcher", "leak", "gate", "dock", "floor", "sea", "core")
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
    "whole": look(L * 430 + S * 330 + UP * 1020, UP * 740 + L * 40, 104, UP),
    "under": look(L * 330 + S * 45 + UP * 528, L * -260 + UP * 590, 104, UP),
    "bow": look(L * 640 + UP * 660 + S * 90, UP * 720, 104, UP),
    "missed": look(L * -170 + S * 420 + UP * 640, L * -170 + S * 190 + UP * 690, 104, UP),
    "screw": look(L * -790 + S * 170 + UP * 600, L * -560 + UP * 700, 104, UP),
    "far": look(-L * 900 - S * 170 + UP * 720, UP * 720, 104, UP),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Alittleoffthetop", "cytoplasm": ("Moorings", "even"), "sky": "Verylikeher"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Euprymna", "Mass", 4), ("BoxJelly", "Time", 4), ("Solaster", "Charge", 4), ("Guitarfish", "Space", 4), ("Harlequin", "Charge", 4))]
HIVES = []
