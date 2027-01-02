"""A city on the sides of a very steep valley, with cable cars going over the roofs instead of buses.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thequickwayhome"
SEED = 4180
NAME = "It Goes Straight Over My Aunt's House"
DESCRIPTION = "It used to take an hour and a half to get down to work, because the streets go round and round like a dropped piece of string. So now there is a wire. You get in with your shopping and seven other people and a dog, and in ten minutes you are at the bottom, and you can see into everybody's yard on the way. People have started painting their roofs. The red line crosses over the yellow line at the market. Hang on under a cabin over the washing lines, and change at the top."
ORIGIN = {
    "maker": "streets like a dropped piece of string",
    "today": "a wire, and a great many aunts",
    "needs": "somebody to paint the roof",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.03, 0.39])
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
HI = 215.0


def up(q):
    """a steep valley, going all the way round"""
    x = max(0.0, min(1.0, (abs(q) - 0.13) / 0.62))
    return HI * x * x * (3 - 2 * x)


def on(b, y, z=0.0):
    return at(b, y) * (R + up(y) + z)


def cabin(w, p, u, f, col):
    """seven other people, and a dog"""
    s = np.cross(u, f)
    w.part = "cabin"
    for m in (-1, 1):
        w.plate(p - u * 52 + s * m * 25, s, f, (25, 7, 48), col)
        w.plate(p - u * 52 + f * m * 27, f, s, (25, 7, 44), col)
        for e in (-1, 1):
            w.plate(p - u * 28 + s * m * 25 + f * e * 25, s, u, (6, 6, 26), W.BLUE)
    w.plate(p - u * 68, u, f, (50, 7, 56), col)
    w.plate(p - u * 11, u, f, (54, 8, 60), col)
    w.part = "hanger"
    w.plate(p + u * 9, s, u, (9, 9, 34), W.BLUE)
    w.part = "rider"
    for m in (-1, 1):
        w.plate(p - u * 41 + f * m * 10, s, u, (15, 15, 28), A if col is not A else C)


def line(w, pts, col, every):
    """one wire from post to post, and the wire sags"""
    walk = 0.0
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        n = max(3, round(np.linalg.norm(q - p) / 46))
        a = p
        for j in range(n):
            t = (j + 1) / n
            b = p * (1 - t) + q * t
            o = W.unit(b)
            b = b - o * 4 * 16 * t * (1 - t)
            v = W.unit(b - a)
            m = (a + b) / 2
            r = W.unit(m - v * (m @ v))
            side = np.cross(r, v)
            for e in (-1, 1):
                w.part = "wire"
                w.plate(m + side * e * 36, r, v, (6, 6, np.linalg.norm(b - a) * 0.99), W.BLUE)
            walk += 1
            if int(walk) % every == 0 and 0 < j < n - 1:
                e = 1 if (int(walk) // every) % 2 else -1
                cabin(w, m + side * e * 36 - r * 14, r, v * e, col)
            a = b


def post(w, b, y, z, col):
    d = at(b, y)
    lo = R + up(y)
    f = turned(d, UP)
    s = np.cross(d, f)
    n = max(1, round(z / 41))
    for h in range(n):
        for m in (-1, 1):
            w.part = "post"
            w.plate(d * (lo + z * (h + 0.5) / n - 6) + s * m * (24 - 14 * h / n), s, d, (13, 13, z / n * 0.96), col)
    w.part = "arm"
    w.plate(d * (lo + z + 4), d, s, (15, 11, 104), col)
    return d * (lo + z)


def station(w, b, y, col):
    d = at(b, y)
    f = turned(d, UP * (1 if y < 0 else -1))
    s = np.cross(d, f)
    c = d * (R + up(y))
    w.part = "station"
    for m in (-1, 1):
        for h in range(3):
            w.plate(c + d * (20 + 38 * h) + s * m * 88, s, f, (36, 10, 112), col if h != 1 else W.BLUE)
    for j in range(5):
        g = math.pi * (j + 0.5) / 5
        w.plate(c + d * (118 + 52 * math.sin(g)) + s * 92 * math.cos(g), W.unit(d * math.sin(g) * 0.7 + s * math.cos(g)), f, (56, 9, 122), col if j % 2 else W.BLUE)
    return c + d * 96


def lines(w):
    for k, col in ((0, C), (1, A), (2, B)):                       # up one side and down the other
        b = LEAD + math.tau * k / 3
        p = [station(w, b, -0.86, col)]
        for y, z in ((-0.62, 120), (-0.30, 190), (0.0, 250), (0.30, 190), (0.62, 120)):
            p.append(post(w, b, y, z, col))
        p.append(station(w, b, 0.86, col))
        line(w, p, col, 4)
    for k in range(3):                                            # and one that goes along the middle
        p = [post(w, LEAD + math.tau * k / 3 + 0.26 + 0.392 * j, 0.10 * (-1) ** j, 150, W.BLUE) for j in range(5)]
        line(w, p, (C, A, B)[(k + 1) % 3], 4)


def houses(w):
    HERE.clear()
    for k in range(1500):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = lat(e)
        if not 0.17 < abs(q) < 1.15 or any(e @ v > math.cos(0.107) for v in HERE):
            continue
        b = math.atan2(e @ np.cross(UP, at(0.0)), e @ at(0.0))
        near = min(abs((b - LEAD - math.tau * j / 3 + math.pi) % math.tau - math.pi) for j in range(3))
        if near * math.cos(q) < 0.24 and abs(abs(q) - 0.86) < 0.24 or near * math.cos(q) < 0.06:
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP * -np.sign(q))
        s = np.cross(e, f)
        c = e * (R + up(q))
        H = 1 + n % 3
        col = (W.BLUE, W.BLUE, B)[n % 3]
        for h in range(H):
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + e * (12 + 32 * h) + s * m * 21, s, f, (31, 7, 40), col)
            w.plate(c + e * (12 + 32 * h) + f * 19, f, s, (31, 7, 36), col)
            w.part = "window"
            w.plate(c + e * (15 + 32 * h) + f * 24, f, s, (13, 4, 20), W.BLUE if col is A else A)
        w.part = "roof"                                           # they have started painting them
        w.plate(c + e * (32 * H + 2), e, f, (50, 7, 50), (C, A, C)[n % 3])
        if n % 4 == 0:
            w.part = "washing"
            for m in range(3):
                w.plate(c + e * (32 * H + 20) + s * (m - 1) * 16, f, s, (19, 4, 13), (W.BLUE, A, C)[m])


def valley(w):
    for i in range(33):                                           # the market, down at the bottom
        b = LEAD + math.tau * i / 33
        for m in (-1, 1):
            p, u, f, s = seat(b, m * 0.085)
            w.part = "stall"
            w.plate(p + u * 40, W.unit(u + s * m * 0.3), f, (44, 6, 58), (C, A, B)[(i + (m > 0)) % 3])
            w.plate(p + u * 13, u, f, (30, 22, 50), W.BLUE)

    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.14:
            return ("street", W.BLUE, False, 0)
        return ("hill", (B, W.BLUE, W.BLUE, C)[(i // 2 + h) % 4], q > 1.0 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6 + up(lat(e)), 46, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lines(w)
    houses(w)
    valley(w)
    core(w)
    air.fill(w, "house", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="case")
    land.first(w, "rider", "cabin", "hanger", "wire", "arm", "post", "window", "washing", "roof", "station", "house", "stall", "street", "hill", "core")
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
    "whole": look(at(LEAD - 0.55, 0.10, 1130), at(LEAD, 0.0, 600), 104, at(LEAD)),
    "valley": look(at(LEAD - 0.86, 0.0, 700), at(LEAD, 0.0, 640), 104, at(LEAD - 0.4)),
    "cabin": look(at(LEAD - 0.17, -0.52, 860), at(LEAD + 0.03, 0.30, 690), 104, at(LEAD)),
    "roofs": look(at(LEAD + 0.42, 0.62, 800), at(LEAD + 0.0, 0.20, 640), 104, at(LEAD + 0.2, 0.4)),
    "market": look(at(LEAD + 0.40, 0.0, 545), at(LEAD + 1.3, 0.0, 545), 104, at(LEAD + 0.8)),
    "far": look(at(LEAD + 1.5, 0.62, 1130), at(LEAD + 1.5, 0.0, 560), 104, at(LEAD + 1.0)),
}
PARTS = {"nucleus": "Birdhouses", "membrane": "Trafficjam", "cytoplasm": ("Fare", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Badger", "Space", 4), ("Raccoon", "Mass", 2), ("Fox", "Time", 2), ("Tapirus", "Charge", 2))]
HIVES = []
