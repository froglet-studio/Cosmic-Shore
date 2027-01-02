"""Thirty thousand people in their grandmothers' skirts on one stage, all singing the same song.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thirtythousandsing"
SEED = 4246
NAME = "The Audience Is Smaller Than the Choir"
DESCRIPTION = "Thirty thousand people in their grandmothers' skirts on one stage, all singing the same song. The stage is a hill with a roof like a shell. It is every five years and you have to practise. For fifty years they were not allowed that one, so at the end they sang it anyway, and the band had been told to play something louder, and you could not hear the band. The conductor is on a tower and has got a very long way to bow."
ORIGIN = {
    "maker": "a song, and somebody saying that you could not",
    "today": "grandmother's skirt",
    "needs": "thirty thousand people who have all practised",
}
G0 = 456.0
H = W.frame([0.94, 0.24, 0.24], [0.05, 0.94, 0.33])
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


ROWS = 8


def rise(d):
    return R + 1


def singer(w, c, d, f, k, hue, n, mouth=True):
    # it was grandmother's
    s = np.cross(d, f)
    w.part = "skirt"
    w.plate(c + d * 22 * k, f, d, (42 * k, 30 * k, 42 * k), hue)
    w.part = "singer"
    w.plate(c + d * 57 * k, f, d, (27 * k, 17 * k, 27 * k), W.BLUE)
    w.plate(c + d * 82 * k, f, d, (17 * k, 17 * k, 18 * k), W.BLUE)
    w.part = "wreath"
    w.plate(c + d * 95 * k, d, f, (25 * k, 7 * k, 25 * k), hue)


def tier(row):
    r = 150 + 42 * row
    h = 6 + 23 * row + 1.6 * row * row
    return r, h


def stage(w):
    n = 0
    for row in range(ROWS):
        r, h = tier(row)
        reach = 1.52
        many = int(2 * reach * r / 47)
        for i in range(many):
            x = -reach + 2 * reach * (i + 0.5) / many
            a = math.pi + x
            o = F * math.cos(a) + S * math.sin(a)
            base = UP * (math.sqrt(R * R - r * r) + 8 + h + (R - math.sqrt(R * R - r * r)) * 0.75) + o * r
            n += 1
            f = W.unit(-o)
            block = int((x + reach) / (2 * reach) * 5.999)
            singer(w, base, UP, f, 0.92, (C, A, B)[block % 3], n)
            w.part = "tier"
            w.plate(base - UP * 9 - o * 3, UP, f, (2 * reach * r / many * 0.93, 12, 39), W.BLUE)
            if row == ROWS - 1 and i % 2 == 0:
                w.plate(base - UP * 62 + o * 20, o, UP, (20, 14, 100), B)


def shell(w):
    # so that it goes the right way
    c = UP * (R + 6)
    ribs = 15
    for i in range(ribs):
        x = -1.62 + 3.24 * i / (ribs - 1)
        o = F * math.cos(math.pi + x) + S * math.sin(math.pi + x)
        for j in range(8):
            g = 0.36 + 1.02 * (j + 0.5) / 8
            p = c + (o * math.cos(g) * 1.0 + UP * math.sin(g) * 0.92) * 545
            q = c + (o * math.cos(g + 0.05) + UP * math.sin(g + 0.05) * 0.92) * 545
            v = W.unit(q - p)
            inn = W.unit(c - p)
            inn = W.unit(inn - v * (inn @ v))
            w.part = "rib"
            w.plate(p, inn, v, (17, 12, 1.02 / 8 * 545 * 0.93), B if i % 2 else W.BLUE)
            if i < ribs - 1 and j in (1, 3, 5, 6, 7):
                x2 = x + 3.24 / (ribs - 1) / 2
                o2 = F * math.cos(math.pi + x2) + S * math.sin(math.pi + x2)
                p2 = c + (o2 * math.cos(g) + UP * math.sin(g) * 0.92) * 545
                w.part = "shell"
                w.plate(p2, W.unit(c - p2), W.unit(np.cross(UP, o2)), (46, 8, 3.24 / (ribs - 1) * 545 * math.cos(g) * 0.72), W.BLUE if j % 2 else A)


def bow(w):
    # a very long way
    for h in range(4):
        w.part = "tower"
        hoop(w, UP * (R + 18 + 30 * h), UP, F, 34 - 5 * h, 8, 28, 8, (W.BLUE, B))
    c = UP * (R + 134)
    w.plate(c, UP, F, (60, 9, 60), W.BLUE)
    person(w, c + UP * 5, UP, -F, B, W.BLUE, (2.5, 1.9), 1.3)
    w.part = "stick"
    stick(w, c + UP * 178 - F * 14 + S * 40, c + UP * 216 - F * 54 + S * 52, 6, 6, C)
    for i in range(46):                                           # there are fewer of them
        x = -1.0 + 2.0 * ((i * 0.618) % 1.0)
        r = 0.42 + 0.36 * ((i * 0.377) % 1.0)
        d = spot(x, r)
        person(w, d * (R + 4), d, turned(d, UP), (W.BLUE, B)[i % 2], (B, A, C)[i % 3], (2.5, 2.5) if i % 7 == 0 else (0.5, 0.5), 0.74)


def coming(w):
    # all of the valleys, one behind another
    n = 0
    for road in range(6):
        a0 = -1.3 + math.tau * road / 6 * 1.0
        hue = (C, A, B)[road % 3]
        for i in range(17):
            r = 1.18 + 0.105 * i
            a = a0 + 0.30 * math.sin(1.7 * r + road)
            e = spot(a0 + 0.30 * math.sin(1.7 * (r - 0.02) + road), r - 0.02)
            d = spot(a, r)
            f = turned(d, e - d)
            s = np.cross(d, f)
            if r > 2.86:
                break
            for m in (-1, 1):
                p = W.unit(d * R + s * m * 21)
                n += 1
                singer(w, p * (R + 4), p, turned(p, f), 0.80, hue, n)
            if i % 4 == 0:                                        # so that you know which
                p = W.unit(d * R + f * 24)
                w.part = "flag"
                w.plate(p * (R + 74), f, d, (7, 7, 140), W.BLUE)
                for j in range(3):
                    w.plate(p * (R + 126) + s * (15 + 24 * j) + f * 6 * math.sin(1.6 * j), W.unit(f + s * 0.25 * math.cos(1.6 * j)), s, (42, 6, 23), hue)
        for i in range(8):
            r = 1.26 + 0.20 * i
            a = a0 + math.tau / 12 + 0.30 * math.sin(1.7 * r + road)
            if r > 2.5:
                break
            d = spot(a, r)
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (R + 2)
            if i % 2:
                w.part = "birch"
                w.plate(c + d * 42, f, d, (11, 11, 82), W.BLUE)
                hoop(w, c + d * 98, d, f, 25, 7, 40, 13, (A, W.BLUE), 0.15)
            else:
                w.part = "house"
                for m in (-1, 1):
                    w.plate(c + s * m * 32 + d * 27, s, f, (52, 8, 66), W.BLUE)
                    w.plate(c + f * m * 35 + d * 27, f, s, (52, 8, 56), W.BLUE)
                    w.plate(c + s * m * 19 + d * 69, W.unit(d + s * m * 0.95), f, (50, 8, 78), B)


def field(w):
    def paint(d, i, h):
        return ("grass", W.BLUE if (i + 2 * h) % 6 else C, (i + 2 * h) % 2 == 0 and d @ UP < 0.4, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    stage(w)
    bow(w)
    shell(w)
    coming(w)
    field(w)
    core(w)
    air.fill(w, "trumpet", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="crown")
    land.first(w, "man", "stick", "wreath", "skirt", "singer", "flag", "tower", "tier", "rib", "shell", "birch", "house", "grass", "core")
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
    "whole": look(F * 860 + UP * 940 + S * 260, UP * 600 - F * 60, 104, UP),
    "conductor": look(F * 250 + UP * 760 + S * 60, -F * 330 + UP * 610, 104, UP),
    "singer": look(-F * 400 + UP * 780 - S * 60, F * 260 + UP * 560, 104, UP),
    "under": look(S * 460 + UP * 690 + F * 60, -S * 300 + UP * 600 - F * 200, 104, UP),
    "road": look(spot(-1.05, 1.95) * (R + 110), spot(-1.02, 1.35) * (R + 70), 104, spot(-1.05, 1.7)),
    "far": look(-UP * 700 + F * 700 - S * 260, -UP * 60, 104, UP),
}
PARTS = {"nucleus": "Band", "membrane": "Stillgoinground", "cytoplasm": ("Birdsong", "even"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Toucan", "Time", 4), ("Parasaurolophus", "Mass", 2), ("Carnotaurus", "Charge", 2), ("Theraphosa", "Space", 4), ("Velociraptor", "Mass", 2))]
HIVES = []
