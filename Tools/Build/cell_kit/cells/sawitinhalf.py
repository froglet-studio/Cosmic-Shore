"""Islands made of cut reeds, that float, with a village on every one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sawitinhalf"
SEED = 3480
NAME = "If You Fall Out, You Saw It in Half"
DESCRIPTION = "There was no land, so they made some. You cut reeds and lay them flat on the lake, and lay some more on those the other way, and go on until you can stand on it. It is soft to walk on, like a bed. It rots away at the bottom, so every few weeks you put some more on the top. The houses are reeds as well, and so are the boats, and the boats have got faces, and you can eat the reeds if you are hungry, the white part. The island is tied to a stick, so that it is still there in the morning. And if two families cannot stand one another any longer, nobody has to move house. They get out the long saw. One of these has just been done."
ORIGIN = {
    "maker": "some people with no land and a great many reeds",
    "today": "reeds laid one way and then the other, and more on the top",
    "needs": "two families who are not speaking",
}
G0 = 456.0
H = W.frame([0.26, 0.92, 0.28], [0.94, -0.18, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


# which way each island lies, how big it is, and whether it has been sawn
ISLANDS = (((0.1, 0.42), 238, 0), ((1.35, -0.36), 226, 0), ((2.55, 0.34), 250, 1), ((3.85, -0.40), 230, 0), ((5.05, 0.30), 240, 0), ((5.95, -0.72), 170, 0))
OUT = 716.0


def ground(k):
    (q, lat), r, sawn = ISLANDS[k]
    u = W.unit(at(q, 1, lat))
    o, t = frame(q)
    f = W.unit(t * math.cos(k * 1.1) + np.cross(u, t) * math.sin(k * 1.1))
    f = W.unit(f - u * (f @ u))
    return u * OUT, u, f, np.cross(u, f), r, sawn


def raft(w, k):
    c, u, f, s, r, sawn = ground(k)
    w.part = "reeds"
    for h in range(5):                                            # one way, and then the other
        a, b = (f, s) if h % 2 else (s, f)
        rr = r * (0.80 + 0.05 * h)
        n = round(2 * rr / 36)
        for i in range(n):
            x = rr * (2 * (i + 0.5) / n - 1)
            half = math.sqrt(max(0, rr * rr - x * x)) + 12 * math.sin(5 * i + 3 * h + k)
            if half < 26:
                continue
            m = 3 if half > 120 else 2
            for j in range(m):
                y = half * (2 * (j + 0.5) / m - 1)
                p = a * x + b * y
                if sawn:
                    d = p @ s
                    if abs(d) < 26 or (b is s and abs(d) < half / m + 20):
                        if b is not s:
                            continue
                        for z in (-1, 1):                         # cut off square at the saw
                            L = half - 30
                            if m == 3 and j == 1 and L > 20:
                                w.plate(c + a * x + s * z * (30 + L / 2 + 30) + u * (h * 15 - 66), u, b, (32, 12, L * 0.96), (C, A)[h % 2])
                        continue
                    if b is s and m == 3:
                        continue
                    p = p + s * (30 if d > 0 else -30)
                w.plate(c + p + u * (h * 15 - 66), u, b, (32, 12, 2 * half / m * 0.96), (C, A)[h % 2] if h else B)
    w.part = "rot"                                                # what is coming away underneath
    for i in range(26):
        a = 2.4 * i
        d = r * 0.72 * math.sqrt((i + 0.5) / 26)
        p = f * math.cos(a) * d + s * math.sin(a) * d
        L = 34 + 26 * math.sin(3.3 * i) ** 2
        w.plate(c + p - u * (80 + L / 2), f, W.unit(u + f * 0.25 * math.sin(i) + s * 0.25 * math.cos(2 * i)), (15, 8, L), B if i % 2 else W.BLUE)


def hut(w, p, u, f, hue, size=1.0):
    """A roof that goes right down to the floor, with a door."""
    s = np.cross(u, f)
    w.part = "hut"
    m = 6
    for z in (-1, 1):
        for h in range(3):
            y, x = 14 + 27 * h, 43 - 15.5 * h
            for i in range(m):
                w.plate(p + size * (s * z * x + u * y + f * (i - (m - 1) / 2) * 20), W.unit(s * z + u * 0.56), f, (30 * size, 7, 18.5 * size), hue)
    w.plate(p + size * u * 98, u, f, (13 * size, 10, 128 * size), W.BLUE)
    for h in range(3):
        w.plate(p - size * (f * 58 - u * (14 + 26 * h)), f, s, (25 * size, 7, (74 - 27 * h) * size), W.BLUE)


def boat(w, p, u, f, hue):
    """A bundle of reeds that turns up at both ends, with a face at the front."""
    s = np.cross(u, f)
    w.part = "boat"
    n = 11
    for i in range(n):
        g = 2 * (i + 0.5) / n - 1
        y = 74 * abs(g) ** 3.2
        slope = 74 * 3.2 * abs(g) ** 2.2 * (1 if g > 0 else -1) / 112
        a = W.unit(f + u * slope)
        L = 224 / n * math.sqrt(1 + slope * slope) * 0.98
        wide = 31 * (1 - 0.62 * abs(g) ** 2)
        for z in (-1, 1):
            w.plate(p + f * g * 112 + u * (y + 11) + s * z * wide, W.unit(np.cross(a, s) * (-1) + s * z * 0.8), a, (30, 14, L), hue)
        w.plate(p + f * g * 112 + u * y, W.unit(np.cross(s, a)), a, (wide * 1.5, 11, L), W.BLUE)
    h = p + f * 120 + u * 96                                      # the face
    w.plate(h, f, u, (46, 26, 42), hue)
    w.plate(h + f * 19 - u * 11, f, s, (13, 13, 30), B if hue != B else C)
    for z in (-1, 1):
        w.plate(h + f * 16 + s * z * 12 + u * 9, f, u, (13, 9, 13), W.BLUE)
        w.plate(h + s * z * 19 + u * 28, f, u, (12, 15, 20), hue)
    w.plate(p - f * 20 + u * 60, s, u, (8, 8, 90), W.BLUE)
    w.plate(p - f * 16 + u * 96, f, s, (74, 6, 66), B if hue != B else A)


def village(w):
    for k in range(6):
        c, u, f, s, r, sawn = ground(k)
        top = c + u * 1
        big = 3 if r > 200 else 1
        for j in range(big):
            a = 0.6 + math.tau * j / 3
            d = 0.56 * r
            p = f * math.cos(a) * d + s * math.sin(a) * d
            if sawn:
                p = s * (150 if j % 2 else -150) + f * (j - 1) * 118
            hut(w, top + p, u, W.unit(f * math.cos(a + 0.7) + s * math.sin(a + 0.7)), (B, C, B)[j] if k % 2 else (C, B, B)[j], 1.12)
        if k in (0, 3, 4):                                        # somewhere to look out from
            w.part = "tower"
            for x in (-1, 1):
                for z in (-1, 1):
                    for h in range(3):
                        w.plate(top + f * x * (30 - 4 * h) + s * z * (30 - 4 * h) + u * (28 + 54 * h), s, u, (10, 10, 52), W.BLUE)
            w.plate(top + u * 170, u, f, (72, 10, 72), C)
            for z in (-1, 1):
                w.plate(top + u * 218 + s * z * 22, W.unit(u + s * z * 0.7), f, (56, 8, 78), B)
        w.part = "stick"                                          # what it is tied to
        for z in (-1, 1):
            for h in range(4):
                w.plate(c + f * z * (r + 26) + u * (-150 + 62 * h), s, u, (13, 13, 60), B if h == 3 else W.BLUE)
        q = 0.4 + k
        e = f * math.cos(q) + s * math.sin(q)
        g = s * math.cos(q) - f * math.sin(q)
        boat(w, c + e * (r + 78) - u * 70, u, g, (C, A, C, A, A, C)[k])
        for j in range(4):
            a = 2.1 * j + k
            w.sow(top + (f * math.cos(a) + s * math.sin(a)) * r * 0.86, u, (W.BED, W.CLIMB, W.LEDGE)[j % 3])


def folk(w):
    w.part = "people"
    for i, (k, x, y, turn, arms) in enumerate(((0, 0.25, 0.75, 0.3, (0.3, 2.7)), (1, -0.2, 0.1, 2.0, (1.4, 1.4)), (3, 0.5, -0.5, 1.0, (0.3, 0.3)), (4, -0.1, -0.72, 4.0, (2.7, 0.4)), (2, 0.0, 0.42, 0.0, (1.5, 1.5)), (2, 0.0, -0.42, math.pi, (1.5, 1.5)), (2, 0.55, 0.36, 1.6, (0.3, 0.3)))):
        c, u, f, s, r, sawn = ground(k)
        look_ = f * math.cos(turn) + s * math.sin(turn)
        if k == 2 and i in (4, 5):
            look_ = s * (-1 if i == 4 else 1)
        person(w, c + f * x * r + s * y * r + u * 2, u, look_, (B, A, C)[i % 3], (C, B, A)[i % 3], arms, 0.9)
    c, u, f, s, r, sawn = ground(2)                               # the saw
    w.part = "saw"
    for i in range(6):
        w.plate(c + s * (i - 2.5) * 21 + u * 44, f, s, (26, 7, 20), W.BLUE)
        w.plate(c + s * (i - 2.5) * 21 + u * 27, f, W.unit(s + u), (11, 6, 11), A)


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


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(9 * lat + 0.8 * math.sin(4 * q)) > 0.2 else (W.BLUE, 0))


def build(w):
    folk(w)
    village(w)
    for k in range(6):
        raft(w, k)
    core(w)
    air.fill(w, "leaf", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "saw", "boat", "hut", "tower", "stick", "reeds", "rot", "core")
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
    "whole": look(at(0.6, 1160, 0.70), Y * 0, 106, Y),
    "island": look(at(0.35, 1040, 0.60), ground(0)[0], 100, at(0.1, 1, 0.42)),
    "sawn": look(ground(2)[0] + ground(2)[1] * 250 + ground(2)[2] * 330, ground(2)[0], 98, ground(2)[1]),
    "below": look(at(3.4, 560, 0.05), ground(3)[0], 108, at(3.6, 1, 0)),
    "street": look(ground(4)[0] + ground(4)[1] * 78 - ground(4)[2] * 250, ground(4)[0] + ground(4)[1] * 60, 104, ground(4)[1]),
    "boats": look(ground(1)[0] + ground(1)[1] * 110 + ground(1)[3] * 380, ground(1)[0], 100, ground(1)[1]),
}
PARTS = {"nucleus": "Anchors", "membrane": "Oneleg", "cytoplasm": ("Chimneys", "layers"), "sky": "Wasburied"}
FLORA = [
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waterscorpion", "Charge", 4), ("Zanclus", "Mass", 4), ("Beaver", "Space", 2), ("Chelodina", "Time", 4), ("Torpedo", "Mass", 4))]
HIVES = []
