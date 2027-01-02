"""One enormous ship full of boxes being turned round in a harbour by six very small tugboats.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "elevenmilestostop"
SEED = 4089
NAME = "It Takes It Eleven Miles to Stop"
DESCRIPTION = "Six tugs, four pulling and two pushing with their noses, and a ship with four thousand boxes on it. The pilot has gone up a rope ladder on the side."
ORIGIN = {
    "maker": "a harbour that was built for fishing boats",
    "today": "one ship, with everybody's things in it",
    "needs": "six little ones, and some rope",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.89, 0.03, -0.46])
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


UP = Y                                                            # the ship lies along S1, and it is turning
S1, S2 = X, Z
R = 474.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def P(y, x, z):
    d = at(y / R)
    return d * (R + z) + S2 * x, d, turned(d, at(y / R + 0.01) - d)


BAYS = 15
STEP = 55


def ship(w):
    n = 22
    for i in range(n):
        y = (i - (n - 1) / 2) * 41
        u = (i + 0.5) / n
        wide = 78 * min(1.0, (1.02 - u) * 4.4) ** 0.7 * min(1.0, 0.72 + 2.6 * u)
        for h in range(3):
            for m in (-1, 1):
                q, d, f = P(y, m * wide * (0.80 + 0.10 * h), 16 + 33 * h)
                w.part = "hull"
                w.plate(q, W.unit(S2 * m - d * 0.18 + f * (0.8 if u > 0.86 else 0)), f, (32, 9, 40), C if h == 0 else B)
        q, d, f = P(y, 0, 98)
        w.part = "deck"
        w.plate(q, d, f, (2 * wide + 6, 8, 40), W.BLUE)
    k = 0
    for b in range(BAYS):                                         # socks, bananas, one piano, eleven thousand umbrellas
        y = (b - (BAYS - 1) / 2) * STEP + 12
        if b == 3:
            continue
        up = 1 + int(3.4 * abs(math.sin(1.9 * b + 0.8)))
        for x in range(5):
            if b > BAYS - 3 and x in (0, 4):
                continue
            for h in range(up + (1 if (b * 3 + x) % 5 == 0 else 0)):
                q, d, f = P(y, (x - 2) * 29, 117 + 28 * h)
                w.part = "box"
                w.plate(q, d, f, (27, 26, 50), (A, C, W.BLUE, B, C, A)[(b * 5 + x * 2 + h * 3) % 6])
                k += 1
    y = (3 - (BAYS - 1) / 2) * STEP + 12                          # the house, and he can just about see over
    w.part = "house"
    for h in range(6):
        for m in (-1, 1):
            q, d, f = P(y + 18 * m, 0, 122 + 27 * h)
            w.plate(q, f, S2, (25, 8, 146 if h < 5 else 176), W.BLUE if h % 2 else A)
            q, d, f = P(y, m * (73 if h < 5 else 88), 122 + 27 * h)
            w.plate(q, S2, f, (25, 8, 32), W.BLUE)
    q, d, f = P(y, 0, 288)
    w.plate(q, d, S2, (52, 8, 178), W.BLUE)
    for h in range(2):
        w.part = "funnel"
        w.plate(q - f * 58 + d * (4 + 28 * h), d, f, (44, 26, 30), C if h else B)
    q, d, f = P(-170, 82, 0)                                      # the pilot, on a rope ladder. It is only his job
    w.part = "ladder"
    for h in range(7):
        w.plate(q + d * (10 + 13 * h) + S2 * 4, S2, f, (4, 5, 22), C)
    w.part = "person"
    person(w, q + d * 34 + S2 * 14, d, -S2, C, B, (2.7, 2.4), 0.46)


TUGS = ((1.17, -0.36, 1), (1.24, 0.10, 1), (0.62, 0.300, 0), (-0.70, -0.300, 0), (-1.20, 0.26, 1), (-1.17, -0.14, 1))


def tugs(w):
    for k, (t, y, pull) in enumerate(TUGS):
        d = at(t, y)
        if pull:                                                  # these are on a rope, and they are leaning on it
            goal = at((1 if t > 0 else -1) * 0.90, 0.0)
            f = turned(d, d - goal + S2 * (-0.10 if t > 0 else 0.10))
        else:                                                     # and these are using their noses
            f = turned(d, -S2 * (1 if y > 0 else -1))
        s = np.cross(d, f)
        c = d * (R + 4)
        col, trim = ((C, A), (A, C), (C, B), (A, C), (C, A), (A, B))[k]
        for i in range(5):
            x = (22, 27, 27, 23, 12)[i]
            for m in (-1, 1):
                w.part = "tug"
                w.plate(c + f * (i - 2) * 25 + s * m * x + d * 15, W.unit(s * m - d * 0.2 + f * (0.7 if i == 4 else 0)), f, (28, 7, 24), col)
            w.plate(c + f * (i - 2) * 25 + d * 26, d, f, (2 * x, 6, 24), W.BLUE)
        w.part = "bumper"
        for j in (-1, 0, 1):
            w.plate(c + f * (66 - 7 * abs(j)) + s * j * 13 + d * 20, W.unit(f + s * j * 0.6), d, (13, 11, 25), B)
        w.part = "tug"
        for h in range(2):
            w.plate(c + f * 8 + d * (41 + 23 * h), d, f, (34 - 6 * h, 20, 42 - 10 * h), trim if h else W.BLUE)
        w.plate(c - f * 14 + d * 72, f, d, (14, 14, 38), col)
        w.part = "person"
        person(w, c - f * 38 + d * 29, d, f, trim, col, (1.6, 1.6), 0.36)
        for j in range(11):                                       # flat out, all of them
            g = 2.399963 * j
            w.part = "churn"
            w.plate(c - f * (72 + 9 * j) + s * (7 + 2.4 * j) * math.cos(g) + d * (7 + 5 * abs(math.sin(g))), W.unit(d + s * math.cos(g)), f, (17, 7, 21), W.BLUE if j % 3 else A)
        if pull:
            e = 1 if t > 0 else -1
            q, d2, f2 = P(e * 425, 0, 100)
            a = c - f * 30 + d * 40
            L = np.linalg.norm(q - a)
            for j in range(6):
                z0, z1 = j / 6, (j + 1) / 6
                p0, p1 = a + (q - a) * z0, a + (q - a) * z1
                p0, p1 = W.unit(p0) * max(np.linalg.norm(p0), R + 24), W.unit(p1) * max(np.linalg.norm(p1), R + 24)
                w.part = "rope"
                w.plate((p0 + p1) / 2, d, W.unit(p1 - p0), (6, 6, np.linalg.norm(p1 - p0) * 0.95), C)


def harbour(w):
    for m in (-1, 1):
        for i in range(30):                                       # the walls. Somebody has moved in the flower pots
            t = -1.35 + 2.7 * (i + 0.5) / 30
            d = at(t, m * 0.86)
            f = turned(d, at(t + 0.02, m * 0.86) - d)
            s = turned(d, at(t, 0) - d)
            w.part = "quay"
            w.plate(d * (R + 14) + s * 6, s, f, (34, 12, 2.7 / 30 * R * 0.66 * 0.95), W.BLUE if i % 3 else B)
        for k in range(4):
            t = -0.90 + 0.60 * k
            d = at(t, m * 0.98)
            s = turned(d, at(t, 0) - d)
            f = np.cross(d, s)
            c = d * (R + 24)
            w.part = "crane"
            for x in (-1, 1):
                for y in (-1, 1):
                    for h in range(4):
                        w.plate(c + f * x * 32 + s * y * 26 + d * (24 + 46 * h), f, d, (11, 11, 43), (C, A)[k % 2] if h % 2 else W.BLUE)
                w.plate(c + f * x * 32 + d * 112, f, s, (9, 9, 46), W.BLUE)
            for j in range(-2, 6):
                w.plate(c + s * j * 38 + d * (212 + 13 * max(0, j - 1)), d, W.unit(s + d * (0.3 if j > 1 else 0)), (24, 14, 37), (C, A)[k % 2])
            w.part = "rope"
            w.plate(c + s * 74 + d * 160, f, d, (4, 4, 84), W.BLUE)
            w.part = "box"
            w.plate(c + s * 74 + d * 106, d, f, (27, 24, 48), (A, C)[k % 2])
    for k in range(18):                                           # everybody has come out to see if it hits anything
        m = -1 if k % 2 else 1
        t = -1.1 + 2.2 * ((k * 0.618) % 1.0)
        d = at(t, m * 0.93)
        w.part = "person"
        person(w, d * (R + 25), d, turned(d, at(t, 0) - d), (B, A, C)[k % 3], (C, B, A)[k % 3], ((2.7, 0.6), (1.5, 1.5), (0.6, 0.6))[k % 3], 0.62)

    def paint(d, i, h):
        t, y = away(d)
        if abs(y) < 0.86 and abs(t) < 1.9:
            return ("water", W.BLUE if (i + 2 * h) % 5 == 0 else A, False, 0)
        if abs(y) < 0.86:
            return ("water", B if h % 4 < 2 else W.BLUE, (i + 3 * h) % 5 == 0, 0)
        return ("land", (W.BLUE, B, W.BLUE, C)[int(abs(y) * 9 + 1.5 * t) % 4], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R + (20 if abs(away(d)[1]) > 0.86 else -6), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ship(w)
    tugs(w)
    harbour(w)
    core(w)
    air.fill(w, "boat", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="parcel")
    land.first(w, "person", "ladder", "rope", "bumper", "churn", "funnel", "tug", "house", "deck", "hull", "box", "crane", "quay", "water", "land", "core")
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
    "whole": look(at(0.20, 0.80, 1130), at(0.0, 0.0, 560), 104, UP),
    "bow": look(at(1.42, -0.12, 620), at(0.5, 0.0, 600), 104, at(0.9)),
    "nose": look(at(0.60, 0.62, 580), at(0.55, 0.0, 600), 104, at(0.6, 0.3)),
    "over": look(at(-0.98, 0.10, 900), at(0.4, 0.0, 560), 104, at(-0.3)),
    "quay": look(at(-0.55, 0.90, 640), at(-0.2, 0.0, 580), 104, at(-0.4, 0.6)),
    "far": look(-UP * 260 + S1 * 760 + S2 * 860, UP * 80, 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Highbridge", "cytoplasm": ("Moorings", "even"), "sky": "Dockside"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Octopus", "Charge", 4), ("Tursiops", "Mass", 2), ("Cowfish", "Time", 4), ("SpiderCrab", "Space", 4), ("Enhydra", "Mass", 4))]
HIVES = []
