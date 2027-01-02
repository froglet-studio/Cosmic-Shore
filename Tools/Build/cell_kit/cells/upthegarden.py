"""The whole sheet of ice off a lake, pushed ashore by the wind, coming up over a garden and in at the back door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "upthegarden"
SEED = 3893
NAME = "The Lake Came Up the Garden"
DESCRIPTION = "It does not come fast. It comes at about the speed of somebody carrying a tray. The wind got behind the ice, all four miles of it, and pushed, and there was nowhere for it to go but up the lawn. It makes a sound like all the glasses in the world being put away. It has been through the fence. It has got the deckchair. It went round the gnome on both sides and shut again behind it, and nobody knows why. Mr Pell came down in a dressing gown and told it to stop. It is halfway up the kitchen window now, and very blue, and you can see a fish."
ORIGIN = {
    "maker": "a warm day, a cold lake, and four miles of wind",
    "today": "a wall made of the lake",
    "needs": "somebody to say that is far enough",
}
G0 = 456.0
H = W.frame([-0.20, 0.95, 0.22], [0.93, 0.13, 0.34])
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


HOUSE = 0.0                                                       # round to the house from the top of the lawn
EDGE = 0.86                                                       # and from there to where the water used to stop
LAKE = X * math.cos(math.pi) + Z * math.sin(math.pi)              # the middle of the lake is on the far side


def far(d):
    """How far round from the house, as an angle."""
    return math.acos(max(-1, min(1, d @ -LAKE)))


def rise(d):
    a = far(d)
    return 474 + 66 * smooth(EDGE + 0.12, 0.35, a) + (3 * math.sin(11 * a + 5 * (d @ Y)) if a > EDGE else 0)


def lawn(w):
    def paint(d, i, h):
        a = far(d)
        if a < EDGE:
            return ("lawn", W.BLUE if h % 2 else B, i % 3 == 0, 0)
        q, cut = math.atan2(d @ Z, d @ Y), 0
        lead = abs(math.sin(2.0 * a + 0.8 * math.sin(3 * q))) < 0.10 or abs(math.sin(2.5 * q + 0.7 * math.sin(4 * a))) < 0.06
        if lead and a > 1.25:                                     # where it has cracked, you can see down
            return ("water", A, 0, 24)
        return ("ice", W.BLUE, 0, 0)
    ground(w, rise, 40, paint, LAKE)


def shove(w):
    """The wall of it. Every plate has ridden up over the one before, and the front ones have stood up on end."""
    for row in range(12):
        k = row / 11                                              # 0 at the front, up by the house
        for i in range(-19, 20):
            b = 0.083 * (i + 0.5 * (row % 2))
            if abs(b) > 1.42 - 0.16 * k:
                continue
            tongue = 0.17 * math.exp(-(b / 0.30) ** 2) + 0.07 * math.sin(5 * b + 1) + 0.03 * math.sin(13 * b)
            a = 0.58 - tongue + 0.058 * row
            if abs(b) < 0.10 and 0.50 < a < 0.62:
                continue                                          # it went round the gnome
            d = spot(a, b)
            c, u, f, s = set_up(d, rise(d), -LAKE)
            j = math.sin(7.3 * i + 4.1 * row)
            lean = 1.10 * math.exp(-row / 3.4) + 0.26 + 0.09 * j
            n = W.unit(u * math.cos(lean) + f * math.sin(lean) * -1 + s * 0.07 * math.sin(3.7 * i + row))
            along = W.unit(f - n * (f @ n))
            high = (26 + 104 * math.sin(math.pi * min(1, (row + 1.2) / 7.5)) ** 2 if row < 6.3 else 22) + 15 * j
            w.part = "shove"
            w.plate(c + u * high, n, along, (0.083 * 540 * (1.02 + 0.10 * j), 11, 84 + 12 * j), A if row % 3 == 0 else W.BLUE)


def spot(a, b):
    """a is how far from the house, b is off to the side."""
    e = Z * math.cos(b) * 0
    q = math.atan2(math.sin(b) * 0.95, max(0.05, 1.0))
    return W.unit(-LAKE * math.cos(a) + (W.unit(DOWN * math.cos(b) + SIDE * math.sin(b))) * math.sin(a))


DOWN = W.unit(Z)                                                  # down the garden, from the house to the lake
SIDE = W.unit(np.cross(-LAKE, DOWN))


def house(w):
    d = spot(0.10, 0.0)
    c, u, f, s = set_up(d, 536, DOWN)
    wide, deep = 250, 150
    for h in range(4):
        for i in range(6):
            x = (i - 2.5) * wide / 6
            door = h < 2 and i == 3
            glass = h in (1, 3) and i in (0, 1, 4, 5)
            w.part = "window" if glass else "door" if door else "house"
            w.plate(c + f * deep / 2 + s * x + u * (24 + 46 * h), f, s, (43, 11, wide / 6 * 0.95), A if glass else B if door else C)
            w.part = "house"
            w.plate(c - f * deep / 2 + s * x + u * (24 + 46 * h), f, s, (43, 11, wide / 6 * 0.95), C)
        for z in (-1, 1):
            for i in range(3):
                w.plate(c + s * z * (wide / 2 + 2) + f * (i - 1) * 46 + u * (24 + 46 * h), s, f, (43, 11, 43), C)
    for z in (-1, 1):
        for k in range(4):
            w.part = "roof"
            for i in range(6):
                w.plate(c + f * z * (86 - 24 * k) + u * (200 + 21 * k) + s * (i - 2.5) * 48, W.unit(u + f * z * 0.88), s, (33, 9, 45), B)
        for k in range(3):
            w.part = "house"
            w.plate(c + s * z * (wide / 2) + u * (206 + 22 * k), s, f, (20, 9, 118 - 40 * k), C)
    w.part = "chimney"
    w.plate(c + s * 78 + u * 312, f, u, (32, 32, 74), C)
    for k in range(6):
        w.part = "smoke"
        w.plate(c + s * (78 + 16 * k + 8 * math.sin(k)) + u * (372 + 34 * k), W.unit(u + s * 0.4 * math.sin(2 * k)), s, (24 + 7 * k, 14, 30 + 8 * k), W.BLUE)
    w.part = "people"                                             # everybody else is upstairs, looking
    person(w, c + f * 96 + u * 118 - s * 66, u, f, A, B, (0.8, 2.4), 0.8)
    w.part = "ledge"
    w.plate(c + f * 100 + u * 110 - s * 66, u, s, (46, 8, 78), B)


def garden(w):
    d = spot(0.31, 0.24)                                          # Mr Pell
    c, u, f, s = set_up(d, rise(d) + 6, DOWN)
    w.part = "people"
    person(w, c, u, f, C, B, (1.6, 0.2), 1.05)
    d = spot(0.545, 0.0)                                          # the gnome, who is all right
    c, u, f, s = set_up(d, rise(d) + 6, -LAKE)
    w.part = "gnome"
    w.plate(c + u * 14, f, u, (34, 26, 26), A)
    w.plate(c + u * 40, f, u, (28, 24, 22), W.BLUE)
    for k in range(4):
        w.plate(c + u * (60 + 15 * k), f, u, (27 - 7 * k, 27 - 7 * k, 14), C)
    for side in (-1, 1):                                          # the fence, and where it goes under
        for i in range(17):
            a = 0.16 + 0.036 * i
            d = spot(a, side * (0.62 / max(0.35, a * 1.75)))
            c, u, f, s = set_up(d, rise(d) + 4, DOWN)
            w.part = "fence"
            w.plate(c + u * 32, W.unit(np.cross(u, f)), W.unit(u + f * 0.5 * smooth(9, 14, i)), (13, 7, 60), C)
    for k, (a, b, hue) in enumerate(((0.36, -0.55, C), (0.33, 0.95, B))):  # the washing
        ends = [spot(a, b - 0.32), spot(a, b + 0.32)]
        ps = [e * (rise(e) + 100) for e in ends]
        w.part = "washing"
        for e, p in zip(ends, ps):
            w.plate(p - e * 48, W.tangent_pair(e)[0], e, (8, 8, 100), W.BLUE)
        t = W.unit(ps[1] - ps[0])
        L = np.linalg.norm(ps[1] - ps[0])
        for i in range(5):
            p = ps[0] + t * L * (i + 0.7) / 5.4
            u = W.unit(p)
            w.plate(p - u * 30, W.unit(np.cross(t, u) + u * 0.25), u, (L / 7, 5, 48), (hue, A, W.BLUE)[i % 3])
    d = spot(0.72, 0.52)                                          # it has got the deckchair
    c, u, f, s = set_up(d, rise(d) + 158, -LAKE)
    w.part = "chair"
    for i in range(4):
        w.plate(c + s * (i - 1.5) * 15, W.unit(f + u), W.unit(u - f), (14, 7, 82), C if i % 2 else B)
    for z in (-1, 1):
        w.plate(c + s * z * 36, s, u, (8, 8, 92), W.BLUE)


def lake(w):
    """Out on what is left: huts, holes, and somebody who has not looked round."""
    for k, (a, b) in enumerate(((1.7, 0.5), (2.1, -0.7), (2.6, 1.9), (1.8, 2.7), (2.2, 3.7), (1.75, -1.7))):
        d = spot(a, b)
        c, u, f, s = set_up(d, rise(d) + 6, -LAKE)
        hue = (C, B, C)[k % 3]
        w.part = "hut"
        block(w, c, u, f, (74, 78, 74), hue)
        w.plate(c + u * 34 + f * 43, f, u, (30, 6, 56), W.BLUE)
        w.plate(c + u * 108 + s * 18, f, u, (12, 12, 40), W.BLUE)
        p = c + f * 128
        w.part = "hole"
        for j in range(7):
            e = f * math.cos(math.tau * j / 7) + s * math.sin(math.tau * j / 7)
            w.plate(p + e * 25, W.unit(u + e * 0.4), np.cross(u, e), (13, 9, 21), A)
        w.part = "people"
        person(w, p - s * 62, u, s, (A, C, B)[k % 3], (C, B, C)[k % 3], (1.3, 1.3), 0.85)
        w.part = "rod"
        w.plate(p - s * 18 + u * 66, f, W.unit(s + u * 0.4), (5, 5, 60), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    house(w)
    garden(w)
    lake(w)
    shove(w)
    lawn(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="flake")
    land.first(w, "people", "gnome", "chair", "washing", "window", "door", "ledge", "chimney", "roof", "house", "fence", "rod", "hole", "hut", "shove", "smoke", "water", "ice", "lawn", "core")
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
    "whole": look(-LAKE * 720 + DOWN * 560 + SIDE * 380, -LAKE * 200, 108, -LAKE),
    "garden": look(spot(0.62, 0.62) * 850, spot(0.30, 0.0) * 600, 104, -LAKE),
    "wall": look(spot(0.62, -1.25) * 800, spot(0.50, 0.15) * 590, 104, spot(0.4, 0)),
    "gnome": look(spot(0.34, 0.16) * 730, spot(0.58, 0.0) * 570, 84, spot(0.4, 0)),
    "lake": look(spot(1.25, 0.9) * 760, spot(1.9, 0.3) * 500, 106, spot(1.6, 0.5)),
    "coming": look(spot(1.05, -0.25) * 660, spot(0.45, 0.0) * 640, 102, spot(0.7, 0)),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Bighat", "cytoplasm": ("Daisychain", "even"), "sky": "Nightfishers"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("Fregata", "Charge", 4), ("Butterfly", "Space", 3), ("Skua", "Time", 3), ("Helix", "Mass", 4))]
HIVES = []
