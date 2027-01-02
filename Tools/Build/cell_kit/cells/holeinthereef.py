"""A perfectly round dark hole in a shallow sea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holeinthereef"
SEED = 3956
NAME = "Do Not Drop Your Keys"
DESCRIPTION = "A blue hole, a deep round shaft in a pale shallow reef, with stalactites under the edge and divers going down a rope."
ORIGIN = {
    "maker": "a cave that fell in, before there was a sea on top of it",
    "today": "somewhere for everything that has ever been dropped",
    "needs": "a very long arm",
}
G0 = 456.0
H = W.frame([0.12, 0.96, 0.25], [0.96, -0.16, -0.23])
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


TOP, HOLE = 890.0, 176.0


def lip(a):
    return HOLE * (1 + 0.05 * math.sin(3 * a) + 0.03 * math.sin(7 * a))


def out(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def reef(w):
    """You could stand up in it. It would come to your knees."""
    for r in range(9):
        R = HOLE + 30 + 50 * r
        n = round(math.tau * R / 54)
        if R > 600:
            break
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n
            o, t = out(a)
            ragged = 520 + 62 * math.sin(3 * a + 1) + 40 * math.sin(7 * a)
            if R > ragged:
                continue
            z = TOP + 9 * math.sin(4 * a + 0.03 * R) - 34 * smooth(0.65, 1.0, R / ragged)
            w.part = "rim" if r == 0 else "reef"
            w.plate(Z * z + o * (R + 0.4 * (lip(a) - HOLE) * (r == 0)), W.unit(Z + o * 0.4 * smooth(0.7, 1.0, R / ragged)), t, (47, 13, math.tau * R / n * 0.95), C if r == 0 else (A if (r + i // 3) % 3 else W.BLUE))
            if (5 * r + i) % 19 == 3:
                w.sow(Z * (z + 9) + o * R, Z, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
            elif (3 * r + i) % 14 == 5:                           # a lump of coral, with opinions
                w.part = "coral"
                for h in range(3):
                    w.plate(Z * (z + 14 + 15 * h) + o * (R + 5 * h), W.unit(Z + t * 0.3 * math.sin(i)), o, (40 - 11 * h, 10, 40 - 11 * h), (B, C)[(i + h) % 2])


def shaft(w):
    """And then it goes down, all at once, and it is a different colour."""
    m = 11
    for h in range(m):
        z = TOP - 14 - 36 * (h + 0.5)
        bell = 1 + 0.30 * smooth(0.15, 0.75, h / m)
        n = 30
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o, t = out(a)
            r = lip(a) * bell + 9 * math.sin(3 * i + 2 * h) * (h > 1)
            w.part = "wall"
            hue = (A, W.BLUE, W.BLUE, B, W.BLUE, B, W.BLUE, B, B, W.BLUE, B)[h]
            w.plate(Z * z + o * r, W.unit(o - Z * 0.2 * (h in (2, 3, 4))), t, (36 * 0.95, 16, math.tau * r / n * 0.93), hue)


def spikes(w):
    """These grew when it was a dry cave, one drip at a time, and then the tide came in and stayed."""
    for i in range(17):
        a = 2.39996 * i
        o, t = out(a)
        r = HOLE * (0.98 + 0.13 * (i % 3))
        z = TOP - 128 - 26 * (i % 3)
        L = 76 + 21 * ((i * 5) % 4)
        for h in range(3):
            w.part = "spike"
            k = 1 - 0.30 * h
            w.plate(Z * (z - L * (h + 0.5) / 3) + o * (r - 14), o, Z, (21 * k, 21 * k, L / 3 * 0.95), C if h != 1 else W.BLUE)


def under(w):
    """The outside of it, which nobody was meant to see."""
    m = 8
    for h in range(m):
        z = TOP - 30 - 48 * (h + 0.5)
        n = 40 - 2 * h
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o, t = out(a)
            ragged = 520 + 62 * math.sin(3 * a + 1) + 40 * math.sin(7 * a)
            r = 258 + (ragged - 296) * (1 - (h + 0.3) / m) ** 1.5 + 10 * math.sin(5 * i + 3 * h)
            slope = 1.5 * (ragged - 296) * (1 - (h + 0.3) / m) ** 0.5 / (48 * m)
            w.part = "rock"
            w.plate(Z * z + o * r, W.unit(o - Z * slope), t, (48 * math.hypot(1, slope) * 0.90, 14, math.tau * r / n * 0.93), (B, W.BLUE, C, W.BLUE)[h % 4])


def divers(w):
    """They are going to have a look for them."""
    for i in range(15):
        z = TOP + 60 - 27 * i
        w.part = "rope"
        w.plate(Z * z + X * 40, X, Z, (5, 5, 25), C if i % 2 else W.BLUE)
    for i in range(5):
        a = 1.1 * i
        c = Z * (TOP - 50 - 66 * i) + X * 40 + (X * math.cos(a) + Y * math.sin(a)) * 46
        f = -(X * math.cos(a) + Y * math.sin(a))
        w.part = "people"
        person(w, c, -Z if i % 2 else Z, f, (A, C, B)[i % 3], C if i % 3 != 1 else B, ((2.8, 0.6), (1.3, 1.3))[i % 2], 0.72)
    c = Z * (TOP + 36) + X * 262 + Y * 40                         # the boat, and the one whose keys they are
    v, s = W.unit(Y + X * 0.2), W.unit(X - Y * 0.2)
    for i in range(7):
        wide = (26, 32, 34, 34, 31, 23, 11)[i]
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + v * (-84 + 28 * i) + s * z * wide, W.unit(s * z - Z * 0.4), v, (30, 7, 28), C)
        w.plate(c + v * (-84 + 28 * i) - Z * 10, Z, v, (2 * wide - 12, 6, 27), W.BLUE)
    w.part = "people"
    person(w, c - Z * 5 - v * 20, Z, -s, B, A, (2.9, 2.9), 0.95)
    person(w, c - Z * 5 + v * 38, Z, -s, A, W.BLUE, (0.5, 0.5), 0.8)


def lost(w):
    """It has all come down here. It is quite tidy, considering."""
    n = 26
    for j in range(16):                                           # the keys
        a = math.tau * j / 16
        e = X * math.cos(a) + Y * math.sin(a)
        w.part = "keys"
        w.plate(Z * 512 + X * 30 + e * 58, W.unit(Z), np.cross(Z, e), (13, 9, 21), C)
    for g, (a, L) in enumerate(((0.4, 96), (1.5, 112), (2.7, 88))):
        e, t = out(a)
        c = Z * (522 + 7 * g) + X * 30 + e * 72
        for j in range(8):
            q = math.tau * j / 8
            w.part = "keys"
            w.plate(c + e * (22 + 20 * math.cos(q)) + t * 20 * math.sin(q), Z, e * -math.sin(q) + t * math.cos(q), (8, 7, 15), A if g % 2 else C)
        w.plate(c + e * (46 + L / 2), Z, e, (11, 7, L), A if g % 2 else C)
        for j in range(3):
            w.plate(c + e * (L + 6 + 13 * j) + t * 13, Z, t, (8, 7, 16 - 4 * (j % 2)), A if g % 2 else C)
    for i in range(34):                                           # one shoe, a watch, a sandwich box, some spectacles
        q = 2.39996 * i
        d = W.unit(Z * math.cos(0.42 + 2.2 * i / 34) + out(q)[0] * math.sin(0.42 + 2.2 * i / 34))
        x, y = W.tangent_pair(d)
        c = d * 478
        hue = (C, A, B)[i % 3]
        w.part = "lost"
        if i % 4 == 0:
            for z in (-1, 1):
                for j in range(8):
                    e = x * math.cos(math.tau * j / 8) + y * math.sin(math.tau * j / 8)
                    w.plate(c + x * z * 24 + e * 18 + d * 5, d, np.cross(d, e), (6, 6, 13), hue)
            w.plate(c + d * 5, d, x, (6, 6, 10), hue)
        elif i % 4 == 1:
            w.plate(c + d * 12, d, x, (28, 20, 62), hue)
            w.plate(c + d * 32 - x * 20, d, x, (26, 24, 26), hue)
        elif i % 4 == 2:
            w.plate(c + d * 12, d, y, (46, 22, 62), hue)
            w.plate(c + d * 28, d, y, (50, 6, 66), W.BLUE)
        else:
            w.sow(d * 474, d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])


def rise(d):
    return 468 + 5 * math.sin(6 * (d @ X)) * math.sin(5 * (d @ Y) + 1)


def bed(w):
    def paint(d, i, h):
        return ("sand", (W.BLUE, B, W.BLUE, A)[(i // 2 + h) % 4], d @ Z < -0.1 and (i + 2 * h) % 13 == 0, 0)
    ground(w, rise, 27, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    divers(w)
    lost(w)
    reef(w)
    spikes(w)
    shaft(w)
    under(w)
    bed(w)
    core(w)
    air.fill(w, "shell", "shoal", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="fish")
    land.first(w, "people", "rope", "boat", "keys", "lost", "coral", "rim", "spike", "reef", "wall", "rock", "sand", "core")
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
    "whole": look(Z * 1130 + X * 560 - Y * 260, Z * 760, 108, Z),
    "down": look(Z * 1120 - X * 60 + Y * 30, Z * 500, 104, Y),
    "inside": look(Z * 700 - X * 90 + Y * 60, Z * 860 + X * 110, 112, Y),
    "keys": look(Z * 640 + X * 190 - Y * 90, Z * 512 + X * 30, 106, Z),
    "boat": look(Z * 1010 + X * 470 + Y * 200, Z * 900 + X * 180, 104, Z),
    "far": look(-Z * 160 + X * 1060 + Y * 160, Z * 360, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Kelp", "cytoplasm": ("Eightarms", "clumps"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hammerhead", "Time", 2), ("Amblyrhynchus", "Mass", 4), ("Chiton", "Space", 4), ("MoonMoth", "Charge", 4), ("Tomopteris", "Charge", 4))]
HIVES = []
