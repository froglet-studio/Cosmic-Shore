"""An opera on a stage in a lake, and the stage is an enormous head with a hand on each side of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theheadsings"
SEED = 4174
NAME = "He Swallows the Soprano in Act Two"
DESCRIPTION = "It is on the lake, and seven thousand people are sitting on the shore with blankets. The scenery is a head. It is as high as a block of flats and its eyes open. When he is cross it goes under the water up to the nose. The hands come up out of the lake, and one of them is holding a balloon. The chorus have to come on by boat, and they have all got wetsuits on under their frocks. The orchestra is indoors, in the dry. Fly in over the front rows, round his ears, and mind his teeth."
ORIGIN = {
    "maker": "a lake, and an audience that has brought a blanket",
    "today": "an enormous head, two hands, and an orchestra in the dry",
    "needs": "the third act, if it does not rain",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.23], [0.92, 0.03, 0.39])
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


HX, HZ, HY = 118.0, 142.0, 176.0
MID = 178.0


def skin(g, e):
    """round his head, and up it"""
    o = F * math.cos(g) * math.cos(e) * HX + S * math.sin(g) * math.cos(e) * HZ + UP * math.sin(e) * HY
    n = W.unit(F * math.cos(g) * math.cos(e) / HX + S * math.sin(g) * math.cos(e) / HZ + UP * math.sin(e) / HY)
    return UP * (LEV + MID) + o, n


def head(w):
    for h in range(9):
        e = -1.02 + 0.285 * h
        r = math.cos(e)
        n = max(6, round(math.tau * 130 * r / 42))
        for j in range(n):
            g = math.tau * (j + 0.5 * (h % 2)) / n
            q = (g + math.pi) % math.tau - math.pi
            if h in (1, 2) and abs(q) < 0.86:                     # wide open. It is a high note
                continue
            if h == 5 and 0.20 < abs(q) < 0.72:
                continue
            p, nn = skin(g, e)
            w.part = "hair" if h > 6 or (h > 3 and abs(q) > 1.75) else "head"
            w.plate(p, nn, W.unit(np.cross(UP, nn)), (0.285 * 170 * 0.95, 12, math.tau * 130 * r / n * 0.95), (B if (j + h) % 3 else A) if w.part == "hair" else C)
    for m in (-1, 1):
        p, nn = skin(0.46 * m, 0.40)
        w.part = "eye"
        w.plate(p + nn * 3, nn, UP, (52, 12, 46), W.BLUE)
        w.plate(p + nn * 13, nn, UP, (25, 9, 27), A)
        w.plate(p + nn * 20, nn, UP, (12, 6, 13), B)
        w.plate(p + nn * 14 + UP * 37, nn, W.unit(S + UP * m * 0.35), (12, 14, 62), B)
        p, nn = skin(1.0 * m, -0.14)
        w.part = "cheek"
        w.plate(p + nn * 11, nn, UP, (42, 10, 42), A)
        p, nn = skin(1.57 * m, 0.12)
        w.part = "ear"
        for i in range(3):
            w.plate(p + nn * 15 + UP * (i - 1) * 29, nn, UP, (34 - 9 * abs(i - 1), 20, 27), C)
    p, nn = skin(0.0, 0.10)
    w.part = "nose"
    for i in range(3):
        w.plate(p + nn * (12 + 7 * (2 - i)) + UP * (i - 1) * 25, nn, S, (24, 28, 46 - 9 * i), A)
    for i in range(9):                                            # teeth, top and bottom. Mind them
        g = (i - 4) * 0.19
        for e, k in ((-0.36, -1), (-0.94, 1)):
            p, nn = skin(g, e)
            w.part = "tooth"
            w.plate(p - nn * 1 + UP * k * 12, nn, UP, (22, 13, 29), W.BLUE)
    for i in range(5):                                            # and she is standing on his tongue
        for j in range(3):
            w.part = "tongue"
            w.plate(P(96 - 34 * i + 0, (j - 1) * 41, 46 - 3 * i), UP, F, (39, 12, 32), A if j == 1 else B)
    w.part = "singer"
    c = P(64, 0, 52)
    for h in range(3):
        for j in range(5):
            g = math.tau * (j + 0.5 * h) / 5
            o = F * math.cos(g) + S * math.sin(g)
            w.plate(c + UP * (12 + 21 * h) + o * (25 - 7 * h), W.unit(o + UP * 0.35), W.unit(UP - o * 0.35), ((25 - 7 * h) * 1.1, 6, 21), W.BLUE if h % 2 else C)
    w.plate(c + UP * 82, F, UP, (17, 15, 28), C)
    w.plate(c + UP * 105, F, UP, (15, 15, 15), W.BLUE)
    for m in (-1, 1):
        w.plate(c + UP * 88 + S * m * 21, F, W.unit(S * m + UP * 0.6), (7, 7, 30), W.BLUE)


def collar(w):
    n = 24
    for j in range(n):
        g = math.tau * j / n
        o = F * math.cos(g) + S * math.sin(g)
        for i in range(2):
            w.part = "ruff"
            w.plate(P(0, 0, 12 + 9 * ((j + i) % 2)) + o * (150 + 46 * i), W.unit(UP + np.cross(UP, o) * 0.55 * (-1) ** (j + i)), o, (math.tau * (150 + 46 * i) / n * 0.9, 9, 44), W.BLUE if i else (A, C)[j % 2])


def hands(w):
    for m in (-1, 1):
        z = m * 304
        for h in range(3):
            for j in range(6):
                g = math.tau * j / 6
                o = F * math.cos(g) + S * math.sin(g)
                w.part = "hand"
                w.plate(P(16, z, 8 + 40 * h) + o * 36, o, UP, (37, 9, 39), C)
        for i in range(3):
            for j in range(2):
                w.part = "hand"
                w.plate(P(16, z + (i - 1) * 36, 132 + 37 * j), F, UP, (34, 30, 35), C)
        for i in range(4):
            for j in range(3):
                bend = 0.18 * j * (1 if m > 0 else 2.2)
                w.part = "finger"
                w.plate(P(16 + 13 * bend * j, z + (i - 1.5) * 29, 206 + 31 * j - 6 * bend * j), W.unit(F - UP * bend), W.unit(UP + F * bend), (22, 23, 30), C if j < 2 else W.BLUE)
        for j in range(2):
            w.plate(P(26, z - m * (64 + 13 * j), 140 + 27 * j), F, W.unit(UP - S * m * 0.5), (22, 22, 30), C)
    c = P(38, 304, 0)                                             # it is only holding it
    for i in range(3):
        w.part = "string"
        w.plate(P(44, 304, 226 + 41 * i), F, UP, (5, 5, 39), W.BLUE)
    b = P(44, 304, 410)
    for h in range(6):
        e = -1.25 + 0.5 * h
        r = 66 * math.cos(e)
        n = max(4, round(r / 7))
        for j in range(n):
            g = math.tau * j / n
            o = (F * math.cos(g) + S * math.sin(g)) * math.cos(e) + UP * math.sin(e)
            w.part = "balloon"
            w.plate(b + o * 66, o, W.unit(np.cross(UP, o)), (32, 7, math.tau * r / n * 0.94), A if j % 2 else W.BLUE)


def chorus(w):
    for k in range(9):                                            # they have got wetsuits on underneath
        a = -0.95 + 0.24 * k
        r = 0.52 + 0.045 * (k % 2)
        d = spot(a, r)
        f = turned(d, spot(a + 0.2, r) - d)
        s = np.cross(d, f)
        c = d * (R + 6)
        for i in range(4):
            w.part = "boat"
            w.plate(c + f * (i - 1.5) * 24 + d * (8 + 3 * (i - 1.5) ** 2), d, f, (32 - 5 * abs(i - 1.5), 13, 23), B if k % 2 else C)
        for i in (-1, 1):
            w.part = "singer"
            w.plate(c + f * i * 19 + d * 40, f, d, (26, 22, 40), (A, W.BLUE)[(k + (i > 0)) % 2])
            w.plate(c + f * i * 19 + d * 68, f, d, (14, 14, 14), C)
            w.plate(c + f * i * 19 + d * 82, f, d, (20, 20, 12), W.BLUE)


def seats(w):
    for h in range(8):
        r = 0.80 + 0.060 * h
        z = R + 8 + 23 * h
        n = round(1.9 * z * math.sin(r) / 44)
        for i in range(n):
            a = -0.95 + 1.9 * (i + 0.5) / n
            d = spot(a, r)
            f = turned(d, UP)
            L = 1.9 * z * math.sin(r) / n
            w.part = "step"
            w.plate(d * z, d, W.unit(np.cross(d, f)), (38, 11, L * 0.95), W.BLUE if h % 2 else B)
            w.plate(d * (z - 13) + f * 21, f, W.unit(np.cross(d, f)), (22, 6, L * 0.95), W.BLUE)
            if (i * 7 + h * 3) % 6 == 0:
                continue
            w.part = "people"
            col = (A, B, C, W.BLUE)[(i * 5 + h * 3) % 4]
            w.plate(d * (z + 22), f, d, (24, 17, 31), col)
            w.plate(d * (z + 46), f, d, (14, 14, 14), W.BLUE if col is not W.BLUE else C)
    for a in (-1.12, 1.12):                                       # the lights
        d = spot(a, 0.98)
        f = turned(d, UP)
        s = np.cross(d, f)
        for h in range(7):
            w.part = "mast"
            w.plate(d * (R + 22 + 42 * h), f, d, (15, 15, 40), W.BLUE if h % 2 else C)
        for i in range(3):
            for j in range(2):
                w.part = "lamp"
                w.plate(d * (R + 322 + 34 * j) + s * (i - 1) * 36, W.unit(f - d * 0.3), s, (30, 11, 32), A)


def lake(w):
    SEEN.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.42 or (d @ F > 0.45 and z > -0.05) or any(d @ q > math.cos(0.27) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        for h in range(4):                                        # mountains, for the scenery
            r = 74 - 18 * h
            m = 7 - h
            for j in range(m):
                g = math.tau * (j + 0.5 * h) / m
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "peak"
                w.plate(c + d * (18 + 37 * h) + o * r, W.unit(o + d * 0.5), W.unit(np.cross(d, o)), (43, 11, math.tau * r / m * 0.93), W.BLUE if h > 1 else B if n % 3 else C)

    def paint(d, i, h):
        z = d @ UP
        if z > 0.45 and not (d @ F > 0.68 and z < 0.76):
            return ("lake", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        return ("shore", (B, W.BLUE, C, W.BLUE)[(i // 2 + h) % 4], z < 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    head(w)
    hands(w)
    collar(w)
    chorus(w)
    seats(w)
    lake(w)
    core(w)
    air.fill(w, "trumpet", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="crown")
    land.first(w, "singer", "tooth", "eye", "nose", "cheek", "ear", "tongue", "string", "finger", "hand", "balloon", "hair", "head", "ruff", "boat", "lamp", "mast", "people", "step", "peak", "lake", "shore", "core")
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
    "whole": look(F * 900 + S * 420 + UP * 860, UP * 560, 104, UP),
    "seats": look(spot(0.12, 1.02) * 720, UP * (LEV + 190), 104, UP),
    "mouth": look(P(330, 22, 104), P(60, 0, 118), 104, UP),
    "inside": look(P(-58, 14, 130), P(140, 0, 92), 104, UP),
    "hand": look(P(260, 420, 330), P(20, 250, 230), 104, UP),
    "far": look(F * -660 - S * 760 + UP * 470, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Masks", "membrane": "Stringsattached", "cytoplasm": ("Birdsong", "streams"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caddis", "Charge", 4), ("Paddlefish", "Mass", 4), ("Apalone", "Time", 4), ("Tadpole", "Space", 4), ("Hydrochoerus", "Space", 4))]
HIVES = []
