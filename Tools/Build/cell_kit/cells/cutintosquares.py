"""Men cutting a frozen lake into square blocks with long saws, and floating them down a black channel to a tall ice house.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cutintosquares"
SEED = 3919
NAME = "They Are Taking the Lake Away"
DESCRIPTION = "In the summer it is for swimming in. In January the men come with a horse and a ruler. They draw lines on it, very straight, as if they were going to do sums, and then they get out the saws. They take it away in squares. Each one is as big as a mattress and as heavy as a horse, and it is as clear as a window, with sometimes a leaf in it. Somebody opens up a road of black water, and they push the squares along it with poles, one behind another, all the way to the big shed, and up the ramp they go, and get packed in sawdust. Then in August a man in a hot country far away will put a bit of this lake in a glass. The horse has fallen in once. They have got a special rope for the horse. Nobody has got one for the boy."
ORIGIN = {
    "maker": "January, and a horse, and a ruler",
    "today": "a lake that is put away for later",
    "needs": "a hot country, far away",
}
G0 = 456.0
H = W.frame([0.14, 0.97, 0.20], [0.96, -0.10, -0.26])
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


ICE = 492.0
SHEDS = [0.45 + math.tau * k / 3 for k in range(3)]


def road(d):
    """How far off the black water: the road goes right round, with a wiggle, and a turning for every shed."""
    lat = math.asin(max(-1, min(1, d @ Y)))
    q = math.atan2(d @ Z, d @ X)
    return lat - 0.16 * math.sin(3 * q)


def hollow(w, c, u, f, a, hue, part):
    """A block of ice, clear, so it is all sides and nothing in it."""
    s = np.cross(u, f)
    w.part = part
    for v, o in ((u, f), (f, s), (s, u)):
        for z in (-1, 1):
            w.plate(c + v * z * (a / 2 - 4), v, o, (a * 0.90, 7, a * 0.90), hue)


def lake(w):
    """Scored like a page of sums. The squares that have gone have gone."""
    rows = 26
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * ICE / 62))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = dirn(q, t)
            g = road(d)
            cut = abs(g) < 0.10 + 0.16 * max(0, math.sin(4 * q + 1)) * (g > 0)
            size = (math.pi * ICE / rows * 0.90, 24 if not cut else 9, math.tau * ICE * math.cos(t) / n * 0.90)
            w.part = "water" if cut else "ice"
            w.plate(d * (ICE - (34 if cut else 0)), d, frame(q)[1], size, B if cut else A if abs(g) < 0.30 and (i + h) % 2 else C if abs(g) > 0.62 and (i // 2 + h // 2) % 3 == 0 else W.BLUE)
            if not cut and (3 * i + 5 * h) % 13 == 0:
                w.sow(d * (ICE + 14), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def rafts(w):
    n = 44
    for i in range(n):                                            # one behind another
        q = math.tau * i / n
        d = dirn(q, 0.16 * math.sin(3 * q))
        d2 = dirn(q + 0.05, 0.16 * math.sin(3 * (q + 0.05)))
        f = W.unit(d2 - d - d * ((d2 - d) @ d))
        hollow(w, d * (ICE - 2 + 4 * math.sin(2 * i)), W.unit(d + f * 0.06 * math.sin(3 * i)), f, 47, A, "block")
        if i % 4 == 1:
            z = 1 if i % 8 == 1 else -1
            e = dirn(q, 0.16 * math.sin(3 * q) + z * 0.135)
            w.part = "people"
            person(w, e * (ICE + 14), e, -Y * z, (C, B)[i % 3 == 0], C if i % 3 == 0 else A, (1.4, 1.6), 0.95)
            w.part = "pole"
            a, b = e * (ICE + 78), d * (ICE + 26)
            w.plate((a + b) / 2, d, W.unit(b - a), (5, 5, np.linalg.norm(b - a) * 1.05), C)


def sheds(w):
    """Up the ramp they go, into the dark, in sawdust."""
    for k, q in enumerate(SHEDS):
        t0 = 0.16 * math.sin(3 * q)
        d = dirn(q, t0 + 0.62)
        f = W.unit(Y - d * (Y @ d))                               # away from the water
        s = np.cross(d, f)
        c = d * (ICE + 10)
        L, B2, H = 190, 128, 236
        w.part = "shed"
        for z in (-1, 1):
            for h in range(5):
                for j in range(3):
                    w.plate(c + s * z * B2 / 2 + f * (j - 1) * L / 3 + d * (H * (h + 0.5) / 5), s, f, (H / 5 * 0.95, 9, L / 3 * 0.96), C if h % 2 == 0 else W.BLUE)
                if z > 0 or h < 4:
                    w.plate(c + f * z * L / 2 + d * (H * (h + 0.5) / 5), f, s, (H / 5 * 0.95, 9, B2 * 0.96), C if h % 2 == 0 else W.BLUE)
        w.part = "roof"
        for z in (-1, 1):
            for j in range(3):
                w.plate(c + s * z * 38 + f * (j - 1) * L / 3 * 1.1 + d * (H + 34), W.unit(s * z * 0.75 + d), f, (98, 10, L / 3 * 1.05), B)
        n = 9
        a = dirn(q, t0 + 0.09) * (ICE - 6)
        b = c - f * (L / 2 + 4) + d * (H * 0.90)
        v = W.unit(b - a)
        o = np.cross(s, v)
        o = o if o @ d > 0 else -o
        for i in range(n):
            p = a + (b - a) * (i + 0.5) / n
            w.part = "ramp"
            for z in (-1, 1):
                w.plate(p + s * z * 25, o, v, (9, 13, np.linalg.norm(b - a) / n * 0.97), C)
            if i % 2 == 1:
                hollow(w, p + o * 32, o, v, 45, A, "block")
            e = W.unit(p)
            g = p @ e - ICE
            if i % 2 == 0 and g > 40:
                w.part = "prop"
                for z in (-1, 1):
                    w.plate(e * (ICE + 8 + g / 2) + s * z * 27, s, e, (9, 9, g - 12), W.BLUE)
        for g in (-1, 1):                                         # and what will not go in is left outside, in a wall
            base = W.unit(d + s * g * 0.40)
            u = base
            m = W.unit(f - u * (f @ u))
            r = np.cross(u, m)
            for h in range(4):
                for j in range(4 - h):
                    hollow(w, u * (ICE + 40 + 52 * h) + m * (52 * j - 78 + 26 * h), u, m, 49, B if (h + j) % 2 else W.BLUE, "stack")


def horse(w, c, u, f):
    s = np.cross(u, f)
    w.part = "horse"
    w.plate(c + u * 62, u, f, (32, 36, 84), C)
    w.plate(c + u * 92 + f * 47, W.unit(f - u * 0.7), s, (46, 19, 21), C)
    w.plate(c + u * 116 + f * 66, W.unit(u + f * 0.4), f, (18, 17, 42), C)
    for x in (-33, 33):
        for z in (-1, 1):
            w.plate(c + u * 22 + f * x + s * z * 11, f, u, (9, 11, 42), W.BLUE)
    w.plate(c + u * 56 - f * 48, f, W.unit(u + f * 0.3), (9, 9, 44), W.BLUE)


def horses(w):
    for i in range(7):
        q = math.tau * i / 7 + 0.75
        t = 0.16 * math.sin(3 * q) - 0.42 - 0.12 * (i % 2)
        d = dirn(q, t)
        f = frame(q)[1] * (1 if i % 2 else -1)
        c = d * (ICE + 14)
        horse(w, c, d, f)
        w.part = "plough"
        w.plate(c - f * 108 + d * 14, np.cross(d, f), f, (30, 6, 92), W.BLUE)
        for z in (-1, 1):
            w.plate(c - f * 146 + d * 40 + np.cross(d, f) * z * 9, np.cross(d, f), W.unit(d - f * 0.6), (6, 6, 62), C)
        w.part = "people"
        person(w, c - f * 178, d, f, A, B, (1.3, 1.3), 1.0)


def saws(w):
    for i in range(9):
        q = math.tau * i / 9 + 0.12
        t = 0.16 * math.sin(3 * q) - 0.17
        d = dirn(q, t)
        c = d * (ICE + 14)
        w.part = "people"
        person(w, c, d, Y, (B, C, B)[i % 3], A, (2.0, 2.0), 0.95)
        f = W.unit(Y - d * (Y @ d))
        w.part = "saw"
        w.plate(c + f * 34 + d * 30, np.cross(d, f), W.unit(d - f * 0.25), (17, 4, 122), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    horses(w)
    sheds(w)
    rafts(w)
    saws(w)
    lake(w)
    core(w)
    air.fill(w, "sledge", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flake")
    land.first(w, "people", "horse", "plough", "saw", "pole", "block", "ramp", "roof", "shed", "stack", "prop", "ice", "water", "core")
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
    "whole": look(eye(1.0, 940, 330), Y * 0, 106, Y),
    "road": look(dirn(1.7, 0.16 * math.sin(5.1)) * 620, dirn(2.2, 0.16 * math.sin(6.6)) * 520, 104, dirn(1.9, 0)),
    "shed": look(dirn(SHEDS[1] - 0.55, 0.42) * 860, dirn(SHEDS[1], 0.55) * 600, 98, dirn(SHEDS[1], 0.6)),
    "ramp": look(dirn(SHEDS[2] + 0.18, 0.16 * math.sin(3 * SHEDS[2]) - 0.05) * 575, dirn(SHEDS[2], 0.6) * 650, 104, dirn(SHEDS[2], 0.4)),
    "horse": look(dirn(math.tau * 2 / 7 + 0.75 + 0.42, -0.5) * 640, dirn(math.tau * 2 / 7 + 0.75, -0.42) * 540, 100, dirn(math.tau * 2 / 7 + 0.9, -0.42)),
    "far": look(eye(4.0, 920, 440), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Biggestsnowman", "cytoplasm": ("Snowday", "layers"), "sky": "Whatisleft"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.3},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solifuge", "Mass", 4), ("Deathstalker", "Time", 4), ("Bactrianus", "Charge", 2), ("Myrmecocystus", "Space", 4), ("Cordylus", "Time", 4))]
HIVES = []
