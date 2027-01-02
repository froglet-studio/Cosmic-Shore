"""Forty thousand brand new cars parked in rows beside the sea, sorted by colour, and a ship like a shoe box coming to fetch them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eightmilesontheclock"
SEED = 4179
NAME = "Eight Miles on the Clock"
DESCRIPTION = "Nobody has ever driven them, except from the factory to here. They have still got the plastic on the seats. They are put away so close together that the drivers have to climb out of the window, and then a little bus goes round and picks up the drivers. All the red ones are together, and somebody has put one white one in with them and has not owned up. The ship has got thirteen floors and no windows. Go up and down the rows, find the white one, and drive up the ramp."
ORIGIN = {
    "maker": "a quay, and a great many tins of three sorts of paint",
    "today": "a ship with thirteen floors and no windows",
    "needs": "somebody to own up about the white one",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.92, 0.04, 0.39])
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
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


LEAD = 0.5
FY = 0.56                                                         # where the ship is tied up
WHITE = (3, 5, 8)


def car(w, p, u, f, col, k=1.0, part="car"):
    w.part = part
    w.plate(p + u * 9 * k, u, f, (25 * k, 13 * k, 50 * k), col)
    w.part = "cabin"
    w.plate(p + u * 21 * k - f * 4 * k, u, f, (21 * k, 10 * k, 25 * k), W.BLUE if col is not W.BLUE else A)


def rows(w):
    """all the red ones together"""
    lots = 9
    for i in range(lots):
        b0 = LEAD + math.tau * (i + 0.5) / lots
        col = (C, A, B)[i % 3]
        for r in range(17):
            y = 0.20 - 0.076 * r - 0.026 * (r // 4)
            span = math.tau / lots * 0.86
            n = int(span * R * math.cos(y) / 58)
            for j in range(n):
                b = b0 + ((j + 0.5) / n - 0.5) * span
                p, u, f, s = seat(b, y)
                own = (i, r, j) == WHITE
                car(w, p + u * 3, u, f, W.BLUE if own else col, 1.0, "white" if own else "car")
        for m in range(3):                                        # a light on a pole, and which row you are in
            e = at(b0 - math.tau / lots / 2, 0.16 - 0.5 * m)
            f = turned(e, UP)
            for h in range(4):
                w.part = "pole"
                w.plate(e * (R + 22 + 40 * h), f, e, (9, 9, 38), W.BLUE)
            w.part = "lamp"
            w.plate(e * (R + 176) , e, np.cross(e, f), (17, 9, 78), A)
            w.part = "letter"
            w.plate(e * (R + 108) + f * 9, f, np.cross(e, f), (38, 7, 44), (C, A, B)[i % 3])


def drivers(w):
    for i in range(16):                                           # out of the window
        b = LEAD + math.tau * i / 16 + 0.1
        y = 0.235
        p, u, f, s = seat(b, y)
        person(w, p + u * 3, u, f if i % 2 else -f, (A, C, B)[i % 3], (C, B, A)[i % 3], ((0.6, 2.6), (0.6, 0.6), (1.4, 0.6))[i % 3], 0.5)
    p, u, f, s = seat(LEAD + 0.95, 0.30)                          # the little bus
    w.part = "bus"
    for m in (-1, 1):
        w.plate(p + u * 34 + s * m * 26, s, f, (42, 8, 118), C)
        w.plate(p + u * 41 + s * m * 31, s, f, (17, 4, 96), A)
        w.plate(p + u * 34 + f * m * 60, f, s, (42, 8, 46), C)
    w.plate(p + u * 59, u, f, (58, 8, 122), W.BLUE)


def ship(w):
    n = 15
    for i in range(n):
        b = LEAD + (i - 7) * 0.105
        d = at(b, FY)
        f = turned(d, at(b + 0.05, FY) - d)
        s = np.cross(d, f)
        L = 0.105 * R * math.cos(FY)
        c = d * R
        for h in range(9):
            k = 1 - 0.55 * max(0, i - 11.5) / 3 * (1 if h > 2 else 1.3)
            H = 30 * (1 + (h * 0.0))
            z = 24 + 34 * h
            G = L * (1 + z / R)
            for m in (-1, 1):
                w.part = "hull"
                w.plate(c + d * z + s * m * 92 * k, s, f, (32, 10, G * 0.96), C if h < 2 else B if h < 7 else W.BLUE)
            if h % 2 == 0 and i < 13:
                w.part = "deck"
                w.plate(c + d * (z + 17), d, f, (176 * k, 6, G * 0.96), W.BLUE if h % 4 else B)
                if h < 7 and i > 0:
                    for q in (-1, 1):
                        car(w, c + d * (z + 21) + s * q * (38 + 0 * i) * k, d, f, (A, C, B)[(i // 3 + h // 2) % 3], 0.9, "loaded")
        if i < 13:
            w.part = "lid"
            w.plate(c + d * 322, d, f, (190, 9, L * 1.62), W.BLUE if i % 2 else A)
        if i == 11:
            w.part = "bridge"
            for m in (-1, 1):
                w.plate(c + d * 350 + s * m * 60, s, f, (44, 9, 58), W.BLUE)
            w.plate(c + d * 350 + f * 30, f, s, (40, 8, 116), A)
            w.plate(c + d * 377, d, s, (62, 9, 236), C)
    d = at(LEAD - 0.80, FY)                                       # the front door is at the back
    g = turned(d, at(LEAD - 0.9, FY) - d)
    s = np.cross(d, g)
    for j in range(5):
        for q in (-1, 0, 1):
            w.part = "ramp"
            w.plate(d * (R + 40 - 8 * j) + g * (8 + 36 * j) + s * q * 41, W.unit(d + g * 0.22), g, (39, 8, 34), C if q else W.BLUE)
    for j in range(5):
        car(w, d * (R + 46 - 8 * j) + g * (6 + 58 * j) + s * 20 * (-1) ** j, W.unit(d + g * 0.2), W.unit(-g + d * 0.2), (A, B)[j % 2], 1.0, "loaded")


def shore(w):
    for i in range(30):
        b = LEAD + math.tau * i / 30
        p, u, f, s = seat(b, 0.335)
        w.part = "bollard"
        w.plate(p + u * 17, u, f, (25, 28, 25), C if i % 2 else W.BLUE)

    def paint(e, i, h):
        q = lat(e)
        if q > 0.365:
            return ("sea", A if (i + 2 * h) % 4 else W.BLUE, q > 0.9 and (i + 2 * h) % 2 == 0, 0)
        return ("tarmac", W.BLUE if (i + h) % 5 else B, q < -1.12, 0)
    ground(w, lambda e: R - 6, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ship(w)
    rows(w)
    drivers(w)
    shore(w)
    core(w)
    air.fill(w, "car", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "white", "cabin", "loaded", "ramp", "bus", "car", "letter", "lamp", "pole", "bollard", "bridge", "deck", "hull", "lid", "sea", "tarmac", "core")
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
    "whole": look(at(LEAD - 0.85, 0.35, 1130), at(LEAD, 0.25, 560), 104, at(LEAD)),
    "stern": look(at(LEAD - 1.62, 0.44, 640), at(LEAD - 0.6, FY, 610), 104, at(LEAD - 1.0, 0.5)),
    "rows": look(at(LEAD + 1.2, -0.33, 545), at(LEAD + 2.0, -0.33, 470), 104, at(LEAD + 1.5, -0.3)),
    "hold": look(at(LEAD - 0.58, FY, R + 84), at(LEAD - 0.1, FY, R + 84), 104, at(LEAD, FY)),
    "above": look(at(LEAD + 2.7, -0.25, 1050), at(LEAD + 2.7, -0.27, 470), 104, UP),
    "far": look(at(LEAD + 0.9, 0.95, 1130), at(LEAD + 0.1, 0.2, 560), 104, at(LEAD)),
}
PARTS = {"nucleus": "Traffic", "membrane": "Highbridge", "cytoplasm": ("Repairs", "layers"), "sky": "Dockside"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Euprymna", "Mass", 4), ("Cucumaria", "Charge", 4), ("Hapalochlaena", "Time", 4), ("Wobbegong", "Space", 4), ("Zanclus", "Time", 4))]
HIVES = []
