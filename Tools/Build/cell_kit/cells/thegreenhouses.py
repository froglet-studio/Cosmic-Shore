"""A plain covered with plastic roofs as far as anybody can see and tomatoes under them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thegreenhouses"
SEED = 3957
NAME = "It Is All Tomatoes"
DESCRIPTION = "A sea of greenhouses roofed with white sheets, with tomatoes on strings inside and one house nobody would sell."
ORIGIN = {
    "maker": "someone who tried it with one, and it worked",
    "today": "a whole country with its coat on",
    "needs": "one more tin of white paint",
}
G0 = 456.0
H = W.frame([0.13, 0.96, 0.24], [0.97, -0.18, -0.16])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

ROWS = [(-1.02 + 0.292 * k, 0.55 * k) for k in range(8)]
WIDE = 58.0
HOME = (0.5, -0.0)


def rise(d):
    return 470 + 6 * math.sin(3 * (d @ X) + 1) * math.sin(4 * (d @ Z))


def gap(k, q):
    """The doors, and the one place where somebody said no."""
    lat, turn = ROWS[k]
    if abs(math.remainder(q - turn, math.tau)) < 0.10 / math.cos(lat) or abs(math.remainder(q - turn - 2.3, math.tau)) < 0.08 / math.cos(lat):
        return True
    return abs(math.remainder(q - HOME[0], math.tau)) < 0.36 and abs(lat - HOME[1]) < 0.20


def tunnels(w):
    """From up there it looks like snow. It is thirty-one degrees."""
    for k, (lat, turn) in enumerate(ROWS):
        n = max(20, round(math.tau * 520 * math.cos(lat) / 54))
        hue = (C, A, B)[k % 3]
        for i in range(n):
            q = math.tau * i / n
            if gap(k, q):
                continue
            d = dirn(q, lat)
            f = frame(q)[1]
            s = np.cross(d, f)
            c = d * (rise(d) + 34)
            L = math.tau * 520 * math.cos(lat) / n
            for j in range(7):
                a = math.pi * (j + 0.5) / 7
                o = s * math.cos(a) + d * math.sin(a)
                if (i * 3 + j * 5 + k) % 13 == 0:                 # a flap, for some air
                    w.part = "flap"
                    w.plate(c + o * (WIDE + 16) + d * 12, W.unit(o + d * 0.8), f, (math.pi * WIDE / 7 * 0.9, 5, L * 0.7), hue)
                    continue
                w.part = "sheet"
                w.plate(c + o * WIDE, o, f, (math.pi * WIDE / 7 * 0.94, 7, L * 0.93), W.BLUE if (i % 4) else hue)
            for z in (-1, 1):
                w.part = "side"
                w.plate(c + s * z * WIDE - d * 17, s, f, (31, 7, L * 0.93), hue if i % 2 else W.BLUE)
            if i % 2 == 0:                                        # tomatoes on strings
                for z in (-1, 1):
                    w.part = "vine"
                    w.plate(c + s * z * 31 - d * 2, s, d, (6, 6, 62), A)
                    for g in range(3):
                        w.part = "tomato"
                        w.plate(c + s * z * (31 - 10 * (g % 2)) + f * 9 * (-1) ** g + d * (-20 + 17 * g), W.unit(d + s * 0.4), f, (13, 12, 13), C)


def home(w):
    """She has said no eleven times. She does not even like tomatoes."""
    d = dirn(HOME[0], HOME[1])
    f = frame(HOME[0])[1]
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    cottage(w, c, d, W.unit(f), 1.5, B, C)
    w.part = "people"
    person(w, W.unit(c + f * 92 + s * 20) * 476, d, f, A, B, (1.1, 1.1), 1.0)
    for i in range(7):
        a = 0.9 + 0.75 * i
        u = W.unit(c + (f * math.cos(a) + s * math.sin(a)) * 118)
        if i % 3 == 0:
            round_tree(w, u * (rise(u) + 3), u, 0.9, A)
        else:
            w.sow(u * (rise(u) + 3), u, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
    for i in range(2):                                            # a cow. It is a very good cow
        u = W.unit(c - f * 104 + s * (62 - 124 * i))
        x = W.unit(s - u * (s @ u)) * (1 - 2 * i)
        y = np.cross(u, x)
        p = u * (rise(u) + 4)
        w.part = "cow"
        w.plate(p + u * 38, u, x, (28, 28, 62), B if i else C)
        w.plate(p + u * 46 + x * 42, u, x, (19, 20, 24), W.BLUE)
        for g in (-22, 22):
            for z in (-1, 1):
                w.plate(p + x * g + y * z * 10 + u * 12, x, u, (8, 8, 23), W.BLUE)


def men(w):
    """They have brought a lorry, and a form, and a pen."""
    for i in range(12):
        k = (i * 5) % 8
        lat, turn = ROWS[k]
        q = turn + (0 if i % 2 else 2.3)
        d = dirn(q, lat)
        f = frame(q)[1]
        p = d * (rise(d) + 4)
        s = np.cross(d, f)
        w.part = "crate"
        for g in range(3):
            w.plate(p + s * 24 + d * (12 + 23 * g), d, f, (36, 20, 40), (C, B, A)[(g + i) % 3])
        w.part = "people"
        person(w, p - s * 20, d, f if i % 2 else -f, (B, A, C)[i % 3], W.BLUE, ((2.8, 2.8), (0.5, 0.5), (1.3, 1.3))[i % 3], 0.8)
    for i in range(3):
        d = dirn(HOME[0] + 0.27, HOME[1] - 0.05 + 0.055 * i)
        f = -frame(HOME[0] + 0.27)[1]
        w.part = "people"
        person(w, d * (rise(d) + 4), d, f, C, B, ((1.2, 0.5), (0.5, 0.5), (0.5, 1.6))[i], 0.9)
    for z in (-1, 1):
        for i in range(16):
            d = dirn(2.39996 * i, z * (1.20 + 0.30 * ((i * 0.618) % 1)))
            if i % 2:
                round_tree(w, d * (rise(d) + 3), d, 1.0, (A, B)[i // 2 % 2])
            else:
                w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def land_(w):
    def paint(d, i, h):
        a = math.asin(max(-1, min(1, float(d @ Y))))
        if abs(a) > 1.16:
            return ("hill", (B, W.BLUE, A)[(i // 2 + h) % 3], False, 0)
        return ("path", (A, W.BLUE, B, A)[(i + h) % 4], abs(a) < 1.0 and (i + 3 * h) % 23 == 0, 0)
    ground(w, rise, 27, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    home(w)
    men(w)
    tunnels(w)
    land_(w)
    core(w)
    air.fill(w, "flower", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "people", "cow", "tomato", "vine", "crate", "house", "roof", "trunk", "leaf", "side", "sheet", "flap", "hill", "path", "core")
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
    "whole": look(dirn(0.9, 0.35) * 1050, dirn(0.7, 0.05) * 300, 106, Y),
    "home": look(dirn(HOME[0] + 0.42, 0.42) * 720, dirn(HOME[0], 0.0) * 510, 104, dirn(HOME[0], 0)),
    "inside": look(dirn(ROWS[4][1] + 1.0, ROWS[4][0]) * 512, dirn(ROWS[4][1] + 1.6, ROWS[4][0]) * 506, 112, dirn(ROWS[4][1] + 1.2, ROWS[4][0])),
    "doors": look(dirn(ROWS[5][1] - 0.16, 0.62) * 640, dirn(ROWS[5][1] + 0.10, 0.36) * 520, 106, dirn(ROWS[5][1], 0.4)),
    "over": look(dirn(3.4, 0.10) * 760, dirn(4.0, 0.0) * 560, 108, dirn(3.7, 0)),
    "far": look(dirn(3.9, -0.40) * 1070, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Webs", "cytoplasm": ("Pappus", "layers"), "sky": "Glasshouse"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Mass", 4), ("SeaDragon", "Charge", 4), ("Harvestman", "Space", 4), ("Dryocopus", "Time", 4), ("Enhydra", "Time", 4))]
HIVES = []
