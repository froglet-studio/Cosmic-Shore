"""A yard where they put the incense out to dry, in thousands of bunches that open like flowers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youmaysneeze"
SEED = 4320
NAME = "Please Do Not Sneeze in the Yard"
DESCRIPTION = "It is only bamboo to begin with. They split it as thin as grass, and dip one end in the powder, and then it has to dry before it rains. So they stand it up in bunches, tied in the middle, and give each one a twist, and it opens out like a flower as wide as a cartwheel. By nine o'clock there is no yard left, only flowers, with one little path for the woman who turns them. The whole street smells of church. Nobody is allowed a bicycle. Fly low over the bunches, down the path behind the woman in the pointed hat, and round and round inside the biggest one of all"
ORIGIN = {
    "maker": "somebody who gives each one a twist",
    "today": "bamboo as thin as grass, powder, and no rain",
    "needs": "one little path",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


PATH = [W.unit(UP * math.cos(t) + F * math.sin(t) + S * 0.34 * math.sin(2.3 * t)) for t in [(-1.75 + 3.5 * i / 60) for i in range(61)]]


def off(d):
    return min(math.acos(max(-1.0, min(1.0, float(d @ p)))) for p in PATH)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 6 + 16 * smooth(1.5, 2.1, q) * (1 + math.sin(4 * math.atan2(d @ S, d @ F) + 3 * q))


def bunch(w, d, f, z, n, hue=C):
    # tied in the middle, and it opens out like a flower
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    w.part = "tie"
    hoop(w, c + d * 37 * z, d, f, 9 * z, 5, 9 * z, 7, (W.BLUE,))
    for k in range(2):
        m = n if k else n * 2 // 3
        for i in range(m):
            a = math.tau * (i + 0.5 * k) / m
            o = f * math.cos(a) + s * math.sin(a)
            t = np.cross(d, o)
            lean = 0.55 + 0.50 * k
            v = W.unit(d * math.cos(lean) + o * math.sin(lean) + t * 0.25)
            foot = W.unit(d * math.cos(0.42) - o * math.sin(0.42) * -1 - t * 0.2)
            if k:
                w.part = "foot"
                p0 = c + d * 37 * z + o * 7 * z
                p1 = c + o * (25 * z) + t * 7 * z
                w.plate((p0 + p1) / 2, W.unit(np.cross(p1 - p0, t)), W.unit(p1 - p0), (5 * z, 4, float(np.linalg.norm(p1 - p0)) * 0.94), B)
            w.part = "stick"
            q = c + d * 41 * z + o * 11 * z
            w.plate(q + v * 25 * z, W.unit(np.cross(v, t)), v, (7 * z, 4, 47 * z), B)
            w.part = "powder"
            w.plate(q + v * 73 * z, W.unit(np.cross(v, t)), v, ((13 + 5 * k) * z, 5, 47 * z), hue)


def woman(w, c, d, f, z, hue, arms):
    person(w, c, d, f, hue, W.BLUE, arms, z)
    w.part = "cone"                                               # in the pointed hat
    hoop(w, c + d * 95 * z, d, f, 19 * z, 6, 25 * z, 9, (W.BLUE,), 1.05)


def yard(w):
    made = []
    d = W.unit(UP + S * 0.62 + F * 0.1)
    bunch(w, d, turned(d, F), 2.9, 26)                            # the biggest one of all
    made.append((d, 0.56))
    d = W.unit(UP - S * 0.75 - F * 0.35)
    bunch(w, d, turned(d, F), 2.2, 22, A)
    made.append((d, 0.43))
    k = 0
    for i in range(1500):
        d = spot(2.399963 * i, math.acos(1 - 1.42 * (i + 0.5) / 1500))
        z = (0.88, 0.74, 1.04)[k % 3]
        if off(d) < 0.075 + 0.135 * z or any(math.acos(max(-1.0, min(1.0, float(d @ e)))) < g + 0.146 * z for e, g in made):
            continue
        made.append((d, 0.146 * z))
        k += 1
        bunch(w, d, turned(d, F * math.cos(k) + S * math.sin(k)), z, 13 if z > 0.8 else 11, A if k % 8 == 3 else C)


def people(w):
    for i in range(3, 58, 4):
        d = PATH[i]
        f = turned(d, PATH[i + 1] - PATH[i])
        c = d * (rise(d) + 3)
        s = np.cross(d, f)
        n = i // 4
        if n % 3 == 0:
            woman(w, c, W.unit(d + f * 0.12), W.unit(f + s * 0.7), 0.95, A, (1.5, 1.9))
        elif n % 3 == 1:                                          # two poles and as many as she can carry
            woman(w, c, d, f, 0.95, B, (0.9, 0.9))
            w.part = "pole"
            w.plate(c + d * 76, d, s, (8, 7, 118), W.BLUE)
            w.part = "load"
            for g in (-1, 1):
                for h in range(5):
                    v = W.unit(d + f * 0.28 * (h - 2) / 2)
                    w.plate(c + d * 40 + s * 58 * g + v * 5 + f * 8 * (h - 2), s, v, (6, 13, 54), C)
        else:
            w.part = "tray"
            w.plate(c + d * 16 + s * 6, d, f, (46, 6, 60), W.BLUE)
            for h in range(4):
                w.plate(c + d * 25 + s * (12 * h - 12), d, f, (9, 8, 52), C)


def houses(w):
    made = []
    k = 0
    for i in range(420):
        d = spot(2.399963 * i, math.acos(-0.50 - 0.49 * (i + 0.5) / 420))
        if any(d @ e > 0.958 for e in made):
            continue
        made.append(d)
        k += 1
        home(w, d, turned(d, UP), W.BLUE, (A, B)[k % 2], 1.0, 1 + k % 2, C)


def ground_(w):
    def paint(d, i, h):
        if off(d) < 0.085:
            return ("path", A, False, 0)
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        return ("yard", (C if (i + h) % 2 else A) if q > 2.05 else W.BLUE if (i + h) % 4 else B, q > 2.0 and (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    yard(w)
    houses(w)
    ground_(w)
    core(w)
    air.fill(w, "broom", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "hat", "head", "cone", "arm", "man", "load", "pole", "tray", "tie", "stick", "powder", "foot", "window", "house", "roof", "path", "yard", "core")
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
    "whole": look(-F * 520 - S * 420 + UP * 980, UP * 420, 104, UP),
    "low": look(PATH[14] * 640, PATH[30] * 560, 104, UP),
    "big": look(W.unit(UP + S * 0.62 + F * 0.1) * 840 - F * 60, W.unit(UP + S * 0.62 + F * 0.1) * 560, 104, F),
    "under": look(PATH[36] * 530, W.unit(UP + S * 0.62 + F * 0.1) * 620, 104, UP),
    "path": look(PATH[44] * 590, PATH[34] * 530, 104, PATH[44]),
    "far": look(F * 760 + S * 620 + UP * 760, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Posy", "membrane": "Filings", "cytoplasm": ("Orchard", "even"), "sky": "Forthebirds"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Charge", 4), ("MoleCricket", "Time", 4), ("Dynastes", "Mass", 4), ("Shieldbug", "Space", 4), ("Panorpa", "Mass", 4))]
HIVES = []
