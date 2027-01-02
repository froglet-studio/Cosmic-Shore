"""Great front doors cut into a striped cliff, all the way round, with almost nothing behind them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notmuchbehind"
SEED = 3670
NAME = "There Is Not Much Behind It"
DESCRIPTION = "You go along a crack in the rock for a mile, and it is so narrow that you can touch both the sides, and then it opens and there is the front of a palace. Nobody built it. They started at the top, with a hammer, and took away everything that was not a palace. There are columns, and urns, and eagles, and a roof that has been broken in the middle on purpose. The rock is all in stripes, like something you would eat. And then you go in through the enormous door, and there is one room. It is quite a small room, and it is square, and there is nothing in it at all. People do not know what to say. Look at the front again. It was always about the front. Look out for the camels."
ORIGIN = {
    "maker": "a striped cliff, and somebody with a hammer",
    "today": "a front as high as a cathedral, and one small room",
    "needs": "the next caravan",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.30], [0.94, -0.17, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


FRONTS = 5
FOOT, TOP = -420.0, 470.0


def cliff(q, y):
    """How far out the rock is: it leans and folds, and in front of each palace it has been cut back flat."""
    d = (q * FRONTS / math.tau + 0.5) % 1.0 - 0.5                 # from the middle of the nearest front
    r = 830 + 60 * math.sin(4.1 * q + 0.004 * y) + 34 * math.sin(9 * q - 0.006 * y + 1.0) + 0.10 * y
    flat = min(1.0, max(0.0, (abs(d) - 0.205) / 0.05))
    if y > 345:
        flat = max(flat, min(1.0, (y - 345) / 60))
    return 960 * (1 - flat) + r * flat


def rock(w):
    """In beds, one colour to each, that rise and fall as they go round."""
    rows = 23
    for h in range(rows):
        w.part = "rock"
        n = 128
        hue = (C, W.BLUE, B, W.BLUE, A, W.BLUE)[h % 6]
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            y = FOOT + (TOP - FOOT) * (h + 0.5) / rows
            fold = 24 * math.sin(3 * q + 0.5) + 11 * math.sin(7 * q)
            d = (q * FRONTS / math.tau + 0.5) % 1.0 - 0.5
            inside = abs(d) < 0.215 and y < 350
            if inside and abs(d) < 0.034 and y < -110:            # the door
                continue
            r0, r1 = cliff(q - 0.02, y), cliff(q + 0.02, y)
            yy = y if inside else y + fold
            r = cliff(q, yy)
            o, t = frame(q)
            along = W.unit(t * 0.04 * r + o * (r1 - r0))
            out = W.unit(np.cross(along, Y))
            out = out if out @ o < 0 else -out
            L = math.tau * r / n * math.hypot(1, (r1 - r0) / (0.04 * r))
            w.plate(o * r + Y * yy, out, along, ((TOP - FOOT) / rows * 0.93, 15, min(L, 110) * 0.98), hue)
            if h == 0 and i % 9 == 3 and not inside:
                w.sow(o * (r - 34) + Y * (FOOT + 6), Y, (W.BED, W.CLIMB, W.LEDGE)[i // 9 % 3])


def front(k):
    q = math.tau * k / FRONTS
    o, t = frame(q)
    return o * 930, -o, t


def column(w, c, out, t, y0, y1, r, hue):
    w.part = "column"
    m = max(2, round((y1 - y0) / 62))
    for h in range(m):
        for j in range(5):
            a = math.pi * (j + 0.5) / 5
            e = t * math.cos(a) + out * math.sin(a)
            w.plate(c + e * r + Y * (y0 + (y1 - y0) * (h + 0.5) / m), e, Y, (math.pi * r / 5 * 0.96, 9, (y1 - y0) / m * 0.97), hue)
    for y, g in ((y0 + 5, 1.5), (y1 - 6, 1.6), (y1 - 20, 1.3)):
        w.plate(c + out * r * 0.5 + Y * y, Y, t, (r * g * 1.5, 12, r * g * 2), W.BLUE)


def palaces(w):
    for k in range(FRONTS):
        c, out, t = front(k)
        hue, trim = ((A, C), (B, A), (A, B), (C, A), (A, C))[k]
        for x in (-190, -122, -66, 66, 122, 190):                 # six columns, and a way in between the middle two
            column(w, c + t * x, out, t, FOOT + 14, -96, 17, hue)
        w.part = "beam"
        for i in range(8):
            x = 212 * (2 * (i + 0.5) / 8 - 1)
            w.plate(c + t * x + out * 16 - Y * 82, out, t, (26, 26, 51), trim)
            w.plate(c + t * x + out * 30 - Y * 62, Y, t, (54, 11, 51), W.BLUE)
        for z in (-1, 1):                                         # a low gable over the way in
            for i in range(3):
                g = (i + 0.5) / 3
                w.plate(c + t * z * 104 * (1 - g) + out * 24 + Y * (-48 + 58 * g), W.unit(Y + t * z * 0.56), W.unit(t * z - Y * 0.56), (30, 13, 40), trim)
        for x in (-186, -122, 122, 186):                          # upstairs, with the roof broken in the middle on purpose
            column(w, c + t * x, out, t, 26, 186, 14, hue)
        w.part = "beam"
        for z in (-1, 1):
            for i in range(2):
                w.plate(c + t * z * (130 + 48 * i) + out * 15 + Y * 198, out, t, (24, 24, 45), trim)
            for i in range(3):
                g = (i + 0.5) / 3
                w.plate(c + t * z * (210 - 112 * g) + out * 18 + Y * (216 + 62 * g), W.unit(Y + t * z * 0.56), W.unit(t * z - Y * 0.56), (28, 12, 43), trim)
        w.part = "round"                                          # the round one between the halves, and its urn
        for h in range(3):
            for j in range(7):
                a = math.pi * (j + 0.5) / 7
                e = t * math.cos(a) + out * math.sin(a)
                w.plate(c + e * 58 + Y * (52 + 54 * h), e, Y, (24, 11, 51), hue if j % 2 == 0 else W.BLUE)
        for h in range(4):
            r = 74 - 20 * h
            m = max(4, 7 - h)
            for j in range(m):
                a = math.pi * (j + 0.5) / m
                e = t * math.cos(a) + out * math.sin(a)
                w.plate(c + e * r * 0.8 + Y * (206 + 25 * h), W.unit(e + Y * 0.7), t * math.sin(a) - out * math.cos(a), (32, 9, math.pi * r * 0.8 / m * 0.96), trim)
        for h, r in enumerate((10, 22, 27, 17, 9)):
            w.plate(c + out * 24 + Y * (300 + 15 * h), Y, t, (r * 1.7, 14, r * 1.7), hue)
        w.part = "door"
        for z in (-1, 1):
            for h in range(4):
                w.plate(c + t * z * 36 - out * 10 + Y * (FOOT + 40 + 74 * h), t, Y, (34, 11, 72), trim)
        w.plate(c - out * 10 + Y * -112, Y, t, (34, 13, 84), trim)
        w.part = "room"                                           # and there is the room
        for z in (-1, 1):
            for h in range(3):
                w.plate(c - out * 82 + t * z * 62 + Y * (FOOT + 40 + 66 * h), t, Y, (74, 8, 63), W.BLUE)
        w.plate(c - out * 82 + Y * (FOOT + 208), Y, t, (74, 8, 120), W.BLUE)
        w.plate(c - out * 124 + Y * (FOOT + 105), out, Y, (118, 8, 196), hue)
        w.part = "step"
        for h in range(3):
            w.plate(c + out * (52 + 30 * h) + Y * (FOOT + 14 - 11 * h), Y, t, (28, 10, 250 + 42 * h), W.BLUE if h % 2 else trim)


def floor(w):
    w.part = "floor"
    for g in range(4):
        r = 560 + 82 * g
        n = round(math.tau * r / 96)
        for i in range(n):
            q = math.tau * (i + 0.5 * (g % 2)) / n
            o, t = frame(q)
            w.plate(o * r + Y * (FOOT - 20 + 7 * math.sin(4 * q + g)), Y, t, (74, 9, math.tau * r / n * 0.94), W.BLUE if g % 2 else A)


def folk(w):
    for i, (q, r, turn, arms) in enumerate(((0.10, 690, 1, (0.3, 0.3)), (0.16, 670, 1, (2.8, 0.3)), (1.28, 726, 1, (0.4, 0.4)), (2.6, 700, 1, (2.7, 2.7)), (3.8, 690, 1, (1.4, 0.3)))):
        o, t = frame(q)
        w.part = "people"
        person(w, o * r + Y * (FOOT - 12), Y, o * turn, (B, A, C)[i % 3], (A, C, B)[i % 3], arms, 0.85)
    for i in range(7):                                            # camels, all in a row
        q = 4.2 + 0.125 * i
        o, t = frame(q)
        c = o * (640 + 12 * math.sin(2 * i)) + Y * (FOOT - 12)
        w.part = "camel"
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + t * a * 19 + o * b * 8 + Y * 22, o, Y, (8, 8, 44), B)
        w.plate(c + Y * 53, Y, t, (23, 23, 58), B)
        w.plate(c + Y * 74, Y, t, (26, 17, 27), A if i % 2 else C)
        w.plate(c - t * 38 + Y * 69, o, W.unit(Y - t * 0.6), (10, 10, 42), B)
        w.plate(c - t * 57 + Y * 91, Y, t, (11, 12, 25), B)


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
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(9 * lat + 0.9 * math.sin(3 * q)) > 0.55 else (W.BLUE, 0))


def build(w):
    folk(w)
    palaces(w)
    rock(w)
    floor(w)
    core(w)
    land.first(w, "people", "camel", "round", "column", "beam", "door", "room", "step", "rock", "floor", "core")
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
    "whole": look(eye(0.63, 700, 640), eye(0.63 + math.pi, 640, -120), 110, Y),
    "palace": look(eye(0.24, 520, -120), front(0)[0] - Y * 60, 104, Y),
    "up": look(front(1)[0] + front(1)[1] * 250 - Y * 300, front(1)[0] + Y * 120, 106, Y),
    "camels": look(eye(3.9, 700, -270), eye(4.7, 660, -380), 104, Y),
    "door": look(front(2)[0] + front(2)[1] * 190 - Y * 290, front(2)[0] - Y * 300, 104, Y),
    "cliff": look(eye(2.9, 560, 220), eye(3.5, 830, 60), 106, Y),
}
PARTS = {"nucleus": "Peaks", "membrane": "Canyon", "cytoplasm": ("Nofootholds", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Ammon", "Time", 3), ("Tyrannosaurus", "Space", 2), ("Ankylosaur", "Mass", 2), ("Leopard", "Charge", 1))]
HIVES = []
