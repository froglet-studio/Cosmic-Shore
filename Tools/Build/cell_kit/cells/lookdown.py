"""A village that is dug down into the ground, with a tree in every hole.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lookdown"
SEED = 3550
NAME = "You Can Walk Right Over It"
DESCRIPTION = "You are walking across a flat field, and there is the top of a tree sticking out of it. That is odd, so you go over to look, and it is a village. All of it is downstairs. Each of the houses is a square hole, as deep as a house is high, with a yard at the bottom and a tree in the yard and washing out, and there are rooms dug into all four of the sides, with round tops to the doors. The earth is soft and yellow and stands up by itself. It is warm in there in the winter and cool in the summer. You can walk right over the whole place and not know, apart from the smoke, and the smell of somebody's lunch. Go down in one and come up in another. There are ways through."
ORIGIN = {
    "maker": "soft yellow earth that stands up by itself",
    "today": "a square hole with a house in each side",
    "needs": "a wedding, so they are digging another room",
}
G0 = 456.0
H = W.frame([0.25, 0.92, 0.28], [0.94, -0.18, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


TOP = 692.0                       # the field
DEEP = 200.0                      # how far down a yard is
HALF = 134.0


def holes():
    """Twelve yards, evenly over the whole field, the way the corners of a twenty-sided ball are."""
    g = (1 + math.sqrt(5)) / 2
    out = []
    for a in (-1, 1):
        for b in (-g, g):
            out += [(0, a, b), (a, b, 0), (b, 0, a)]
    tip = 0.42
    res = []
    for v in out:
        v = W.unit(np.array(v, float))
        v = np.array([v[0] * math.cos(tip) - v[1] * math.sin(tip), v[0] * math.sin(tip) + v[1] * math.cos(tip), v[2]])
        res.append(v)
    return res


HOLES = holes()


def yard(k):
    u = HOLES[k]
    x, y = W.tangent_pair(u)
    a = 0.8 * k
    f = x * math.cos(a) + y * math.sin(a)
    return u * TOP, u, f, np.cross(u, f)


def field(w):
    """Flat fields in strips, with holes in them."""
    w.part = "field"
    n = 1500
    for i, d in enumerate(W.fibonacci(n)):
        d = np.asarray(d, float)
        k = max(range(12), key=lambda j: HOLES[j] @ d)
        c, u, f, s = yard(k)
        e = d * TOP / (d @ u) - c
        x, y = abs(e @ f), abs(e @ s)
        if max(x, y) < HALF + 38:
            continue
        a = W.unit(f - d * (f @ d))
        w.plate(d * TOP, d, a, (62, 9, 62), (W.BLUE, A, W.BLUE, C, W.BLUE, A)[int(((e @ s) + 900) // 66) % 6])
        if i % 41 == 7:
            w.sow(d * (TOP + 7), d, (W.BED, W.CLIMB, W.LEDGE)[i // 41 % 3])


def earth(w):
    """What the rooms are dug out of, in two beds, with ways through between one yard and the next."""
    w.part = "earth"
    for r, n in ((640.0, 420), (560.0, 300)):
        for i, d in enumerate(W.fibonacci(n)):
            d = np.asarray(d, float)
            k = max(range(12), key=lambda j: HOLES[j] @ d)
            c, u, f, s = yard(k)
            e = d * TOP / (d @ u) - c
            if max(abs(e @ f), abs(e @ s)) < HALF + 24 or math.sin(5 * d[0] + 4 * d[1]) > 0.93:
                continue
            a = W.unit(f - d * (f @ d))
            w.plate(d * r, d, a, (r * 0.115, 10, r * 0.115), W.BLUE if i % 5 else C)


def houses(w):
    for k in range(12):
        c, u, f, s = yard(k)
        w.part = "rim"
        for x, z in ((f, s), (-f, s), (s, f), (-s, f)):
            for j in range(5):                                    # a little wall round the top, with tiles
                w.plate(c + x * (HALF + 16) + z * (j - 2) * 60 + u * 12, x, z, (30, 15, 57), B if j % 2 == 0 else C)
                w.plate(c + x * (HALF - 8) + z * (j - 2) * 53 - u * 6, W.unit(u - x * 0.6), z, (34, 7, 50), C)
        w.part = "yard"
        for i in range(4):
            for j in range(4):
                if i in (1, 2) and j in (1, 2):
                    continue
                w.plate(c - u * DEEP + f * (i - 1.5) * 62 + s * (j - 1.5) * 62, u, f, (58, 9, 58), W.BLUE if (i + j) % 2 else C)
        for m, (x, z) in enumerate(((f, s), (-f, s), (s, f), (-s, f))):   # four sides, a door and two windows
            w.part = "wall"
            for h in range(3):
                for j in range(5):
                    if h == 0 and j in (1, 3) or h == 1 and j in (1, 3):
                        continue
                    w.plate(c + x * HALF + z * (j - 2) * 54 - u * (DEEP - 28 - 62 * h), x, z, (59, 12, 51), B)
            w.part = "arch"
            for j in (-1, 1):
                p = c + x * (HALF - 9) + z * j * 54 - u * (DEEP - 66)
                for a in range(5):
                    q = math.pi * (a + 0.5) / 5
                    e = z * math.cos(q) + u * math.sin(q)
                    w.plate(p + e * 31, e, W.unit(np.cross(x, e)), (11, 13, 20), C)
                w.part = "room"                                   # a room goes a long way back
                for g in range(3):
                    for z2 in (-1, 1):
                        w.plate(c + x * (HALF + 26 + 40 * g) + z * (j * 54 + z2 * 33) - u * (DEEP - 38), z, x, (76, 9, 37), A if g % 2 else W.BLUE)
                    w.plate(c + x * (HALF + 26 + 40 * g) + z * j * 54 - u * (DEEP - 82), u, x, (52, 9, 37), A)
                w.part = "arch"
        w.part = "tree"                                           # one tree, that comes up to the top and a bit over
        for h in range(4):
            w.plate(c - u * (DEEP - 30 - 52 * h) + f * 6 * math.sin(2 * h + k), f, u, (17 - 2 * h, 17 - 2 * h, 51), W.BLUE)
        for h in range(4):
            n = (6, 8, 7, 4)[h]
            r = (44, 64, 52, 22)[h]
            for j in range(n):
                q = math.tau * (j + 0.5 * h) / n
                e = f * math.cos(q) + s * math.sin(q)
                w.plate(c + u * (-32 + 31 * h) + e * r, W.unit(e + u * (0.35 * h - 0.3)), np.cross(u, e), (35, 8, math.tau * r / n * 0.86), A)
        w.part = "line"                                           # washing
        for j in range(5):
            w.plate(c + f * 92 + s * (j - 2) * 34 - u * (DEEP - 92), f, u, (24, 5, (38, 30, 44, 30, 38)[j]), (A, C, B, C, A)[j])


def folk(w):
    w.part = "people"
    for i, k in enumerate((0, 2, 3, 5, 6, 8, 9, 11)):
        c, u, f, s = yard(k)
        if i % 4 == 3:                                            # looking down, from the edge
            person(w, c + f * (HALF + 52) + u * 6, u, -f, B, C, (0.3, 2.8), 0.85)
        else:
            z = 1 if i % 2 else -1
            person(w, c - f * 74 + s * z * 72 - u * (DEEP - 6), u, W.unit(f + s * z * -0.4), (A, C, B)[i % 3], (B, A, C)[i % 3], ((1.4, 1.4), (0.3, 0.3), (2.6, 0.4))[i % 3], 0.8)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * lat + 1.5 * math.sin(2 * q)) < 0.5 else (C, 0))


def build(w):
    folk(w)
    houses(w)
    field(w)
    earth(w)
    core(w)
    air.fill(w, "leaf", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "line", "arch", "rim", "wall", "room", "tree", "yard", "field", "earth", "core")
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
    "whole": look(eye(0.6, 900, 500), Y * 0, 106, Y),
    "hole": look(yard(5)[0] + yard(5)[1] * 300 + yard(5)[2] * 150, yard(5)[0] - yard(5)[1] * 200, 100, yard(5)[3]),
    "yard": look(yard(3)[0] - yard(3)[1] * 120 - yard(3)[2] * 110 - yard(3)[3] * 100, yard(3)[0] - yard(3)[1] * 170 + yard(3)[2] * 120 + yard(3)[3] * 60, 108, yard(3)[1]),
    "over": look(yard(8)[0] + yard(8)[1] * 90 + yard(8)[2] * 330, yard(8)[0] + yard(8)[1] * 10, 104, yard(8)[1]),
    "up": look(yard(0)[0] - yard(0)[1] * 190 + yard(0)[2] * 84 + yard(0)[3] * 60, yard(0)[0] + yard(0)[1] * 60 - yard(0)[2] * 10, 110, yard(0)[2]),
    "under": look(eye(2.0, 575, -60), eye(3.0, 590, 90), 108, Y),
}
PARTS = {"nucleus": "Peaks", "membrane": "Mudflat", "cytoplasm": ("Chimneys", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Mass", 4), ("Goose", "Time", 4), ("Helix", "Space", 4), ("Micromys", "Charge", 4), ("Dynastes", "Mass", 4))]
HIVES = []
