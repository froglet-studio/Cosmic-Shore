"""Fishing boats at night with a hundred lamps on each, and the squid coming up to see what it is.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "squidboats"
SEED = 3988
NAME = "You Can See Them From Space"
DESCRIPTION = "Every boat has more lamps on it than the town has. The squid come up out of the dark to see what it is, which is how it works. The moon is out as well and nobody has noticed."
ORIGIN = {
    "maker": "a lamp, and then a hundred",
    "today": "a row of lights at sea that is brighter than the town",
    "needs": "a moon that does not mind",
}
G0 = 456.0
H = W.frame([0.93, -0.18, -0.31], [0.20, 0.98, 0.03])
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


SEA = 668
BOATS = [W.unit(v) for v in W.fibonacci(10)]


def rise(d):
    return 464 + 4 * math.sin(6 * (d @ X)) * math.sin(6 * (d @ Z))


def swell(d):
    return SEA + 9 * math.sin(9 * (d @ X) + 1) + 8 * math.sin(8 * (d @ Y) + 4 * (d @ Z))


def near(d):
    return max(float(d @ b) for b in BOATS)


def water(w):
    """There is a hole in it under every boat, where the light has got through."""
    m = 40
    for h in range(m):
        t = math.pi * (h + 0.5) / m
        n = max(5, round(math.tau * SEA * math.sin(t) / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = Y * math.cos(t) + (X * math.cos(a) + Z * math.sin(a)) * math.sin(t)
            c = near(d)
            if c > 0.925 and c < 0.986:
                continue
            if c < 0.90 and (math.sin(4.1 * (d @ X) + 2) + math.sin(5.3 * (d @ Y)) + math.sin(4.7 * (d @ Z) + 1)) > 0.12:
                continue                                          # and where there is no water at all, tonight
            u = W.unit(Y - d * (d @ Y))
            w.part = "sea"
            w.plate(d * swell(d), W.unit(d + u * 0.13 * math.cos(9 * (d @ X) + 1)), np.cross(d, u), (math.pi * SEA / m * 0.93, 9, math.tau * SEA * math.sin(t) / n * 0.93), A if c > 0.86 or math.sin(9 * (d @ X) + 1) > 0.62 else W.BLUE)


def boats(w):
    for k, d in enumerate(BOATS):
        f = turned(d, X * math.sin(2.2 * k) + Z * math.cos(2.2 * k) + Y * 0.2)
        s = np.cross(d, f)
        c = d * (SEA + 6)
        for i in range(7):
            t = (i - 3) / 3.4
            b = 34 * (1 - abs(t) ** 2.6) + 5
            for z in (-1, 1):
                w.part = "hull"
                w.plate(c + f * t * 100 + s * z * b + d * (18 + 13 * t * t), W.unit(s * z - d * 0.35), W.unit(f - s * z * 0.9 * t * abs(t)), (39, 8, 31), B)
            w.part = "deck"
            w.plate(c + f * t * 100 + d * (6 + 13 * t * t), d, s, (28, 7, 2 * b - 8), W.BLUE)
        w.part = "cabin"
        for z in (-1, 1):
            w.plate(c - f * 34 + s * z * 19 + d * 48, s, f, (40, 7, 44), W.BLUE)
            w.plate(c - f * 34 + f * z * 22 + d * 48, f, s, (40, 7, 30), B)
        w.plate(c - f * 34 + d * 73, d, f, (52, 7, 60), B)
        for x in (-78, 74):
            w.part = "mast"
            w.plate(c + f * x * 1.22 + d * 68, f, d, (8, 8, 124), W.BLUE)
        for z in (-1, 0, 1):                                      # the lamps, which are the whole idea
            w.part = "wire"
            bar(w, c + f * -84 + s * z * 47 + d * 126, c + f * 80 + s * z * 47 + d * 126, 3, 5, W.BLUE)
            for i in range(7):
                q = c + f * (-72 + 24 * i) + s * z * 47 + d * 108
                w.part = "lamp"
                w.plate(q, f, d, (17, 17, 23), C)
        for i in range(12):                                       # and the light, going down
            a = math.tau * i / 12
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "beam"
            for j in range(3):
                w.plate(d * (630 - 52 * j) + o * (100 + 13 * j), np.cross(d, o), W.unit(d - o * 0.25), (4, 11 - 2 * j, 45), C if (i + j) % 3 else W.BLUE)
        for i, x in enumerate((36, 62)):
            w.part = "people"
            z = 1 if (i + k) % 2 else -1
            person(w, c + f * x + s * z * 9 + d * 12, d, s * z, (A, C)[i], B, (1.6, 1.0), 0.8)
            w.part = "line"
            bar(w, c + f * x + s * z * 52 + d * 60, d * 560 + f * x + s * z * 66, 4, 4, W.BLUE)


def squid(w, c, u, K, k):
    """u is the way it is going, which is backwards."""
    x, y = W.tangent_pair(u)
    for h in range(4):
        r = (13, 17, 15, 9)[h] * K
        for i in range(6):
            a = math.tau * (i + 0.5 * (h % 2)) / 6
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "squid"
            w.plate(c + u * (24 * h) * K + o * r, W.unit(o + u * (-0.1, 0, 0.18, 0.42)[h]), u, (r * 0.98, 7 * K, 23 * K), B if h != 1 else A)
    for z in (-1, 1):
        w.part = "fin"
        w.plate(c + u * 80 * K + x * z * 27 * K, y, W.unit(u - x * z * 0.7), (27 * K, 6 * K, 37 * K), B)
        w.part = "eye"
        w.plate(c - u * 14 * K + x * z * 14 * K, x, u, (13 * K, 8 * K, 13 * K), C)
    for i in range(6):
        a = math.tau * i / 6 + 0.3
        o = x * math.cos(a) + y * math.sin(a)
        for j in range(2):
            w.part = "arm"
            w.plate(c - u * (28 + 26 * j) * K + o * (9 + 7 * j + 4 * math.sin(k + i)) * K, o, W.unit(u - o * (0.2 + 0.3 * math.sin(k + i + j))), (8 * K, 6 * K, 27 * K), A if j else B)


def coming(w):
    """What is that, they said. Let us all go and have a look."""
    k = 0
    for b, d in enumerate(BOATS):
        x, y = W.tangent_pair(d)
        for i in range(6):
            a = math.tau * i / 6 + 0.7 * b
            q = 0.20 + 0.10 * (i % 2)
            e = W.unit(d * math.cos(q) + (x * math.cos(a) + y * math.sin(a)) * math.sin(q))
            k += 1
            squid(w, e * (522 + 27 * (i % 3)), W.unit(d * 640 - e * 540 + e * 90), 0.62 + 0.16 * (i % 3), k)


def moon(w):
    c = W.unit(X * 0.5 + Y * 0.72 - Z * 0.48) * 1040
    u = W.unit(-c)
    x, y = W.tangent_pair(u)
    for h in range(4):
        n = (1, 6, 12, 18)[h]
        for i in range(n):
            a = math.tau * i / n
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "moon"
            w.plate(c + o * 29 * h + u * (18 - 2 * h * h), W.unit(u + o * 0.12 * h), o, (27, 8, 28), W.BLUE if (i + h) % 5 else A)


def weed(w):
    for i, d in enumerate(W.fibonacci(110)):
        if near(d) > 0.93:
            continue
        if i % 2:
            w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])
            continue
        x, y = W.tangent_pair(d)
        for j in range(4):
            v = W.unit(d + x * 0.5 * math.sin(1.4 * j + i))
            w.part = "weed"
            w.plate(d * (rise(d) + 16 + 27 * j) + x * 9 * math.sin(1.4 * j + i - 0.8), W.unit(y + x * math.sin(i)), v, (17 - 3 * j, 6, 27), A)


def bottom(w):
    def paint(d, i, h):
        return ("sand", C if near(d) > 0.955 else (B if (i + 2 * h) % 7 == 0 else W.BLUE), False, 0)
    ground(w, rise, 28, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    boats(w)
    coming(w)
    moon(w)
    water(w)
    weed(w)
    bottom(w)
    core(w)
    air.fill(w, "lamp", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "lamp", "eye", "line", "wire", "squid", "fin", "arm", "hull", "deck", "cabin", "mast", "moon", "beam", "weed", "sea", "sand", "core")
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
    "whole": look(X * 760 + Y * 700 + Z * 480, Y * 0, 106, Y),
    "boat": look(BOATS[2] * 860 + W.tangent_pair(BOATS[2])[0] * 250, BOATS[2] * 710, 102, BOATS[2]),
    "below": look(BOATS[2] * 540 + W.tangent_pair(BOATS[2])[0] * 230, BOATS[2] * 640, 108, BOATS[2]),
    "up": look(BOATS[5] * 500 + W.tangent_pair(BOATS[5])[1] * 60, BOATS[5] * 760, 112, W.tangent_pair(BOATS[5])[0]),
    "skim": look(BOATS[4] * 800 + W.tangent_pair(BOATS[4])[1] * 420, BOATS[4] * 740, 104, BOATS[4]),
    "far": look(-X * 960 - Y * 260 + Z * 420, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Lamp", "membrane": "Fishofthedayagain", "cytoplasm": ("Quayside", "even"), "sky": "Silentrunning"}
FLORA = [
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Space", 4), ("Caligo", "Charge", 4), ("Aix", "Mass", 4), ("Wolf", "Time", 2), ("Actias", "Time", 4))]
HIVES = []
