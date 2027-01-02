"""A market laid out along a railway line, with the awnings pulled in while the train goes through.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindyourtomatoes"
SEED = 4022
NAME = "Mind Your Tomatoes"
DESCRIPTION = "The market is on the railway line. Eight times a day somebody rings a bell, and they all pull their awnings in, and the train goes over the vegetables. Then they put them all out again."
ORIGIN = {
    "maker": "a railway, and a market that got there first",
    "today": "vegetables on the line",
    "needs": "a bell, eight times a day",
}
G0 = 456.0
H = W.frame([0.10, 0.97, 0.22], [0.66, 0.10, -0.74])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))
def lorry(w, c, u, f, hue, cab, long=84, tall=54):
    """c is on the road, in the middle."""
    s = np.cross(u, f)
    w.plate(c + u * (22 + tall / 2) - f * 14, u, f, (45, tall, long), hue)
    w.plate(c + u * 37 + f * (long / 2 + 5), u, f, (41, 40, 29), cab)
    w.plate(c + u * 47 + f * (long / 2 + 22), f, s, (17, 5, 35), W.BLUE)
    for x in (-long * 0.42, long * 0.14, long / 2 + 6):
        for z in (-1, 1):
            w.plate(c + u * 9 + f * x + s * z * 17, s, f, (17, 8, 17), W.BLUE)


def house(w, c, u, f, floors, hue, trim, K=1.0):
    """A tall thin one, with somebody's washing on it."""
    s = np.cross(u, f)
    for h in range(floors):
        z = (28 + 56 * h) * K
        w.part = "house"
        for m in (-1, 1):
            w.plate(c + u * z + f * m * 42 * K, f, s, (52 * K, 9, 92 * K), hue if h % 2 else W.BLUE)
            w.plate(c + u * z + s * m * 42 * K, s, f, (52 * K, 9, 72 * K), W.BLUE if h % 2 else hue)
        w.part = "balcony"
        if h:
            w.plate(c + u * (z - 24 * K) + f * 61 * K, u, s, (26 * K, 6, 84 * K), trim)
            w.plate(c + u * (z - 11 * K) + f * 75 * K, f, s, (19 * K, 4, 84 * K), trim)
    w.part = "roof"
    w.plate(c + u * (56 * floors + 5) * K, u, s, (106 * K, 8, 106 * K), trim)




UP = Y                                                            # the line goes round the middle
S1, S2 = X, Z
R = 474.0
HEAD, TAIL = 2.20, 0.0                                            # the train is from here to there


def spot(a, y=0.0, h=0.0):
    """Along the line, over to one side, and up."""
    d = S1 * math.cos(a) + S2 * math.sin(a)
    return W.unit(d * R + UP * y) * (R + h)


def frame_(a, y=0.0):
    d = spot(a, y) / R
    f = turned(d, spot(a + 0.05, y) - spot(a, y))
    return d, f, turned(d, UP)


def out(a):
    """How far out the awnings are. Nought is up against the wall, with your breath held."""
    x = (a - HEAD) % math.tau                                     # ahead of the engine
    gap = math.tau - (HEAD - TAIL)
    if x > gap:
        return 0.0
    return min(1.0, max(0.0, min((x - 0.10) / 0.30, (gap - x - 0.03) / 0.36)))


def train(w):
    """It does not slow down. It would only encourage them."""
    n = 9
    step = (HEAD - TAIL) / n
    for k in range(n):
        a = TAIL + step * (k + 0.5)
        d, f, s = frame_(a)
        c = d * (R + 14)
        long = step * R * 0.90
        w.part = "train"
        for x in (-0.34, 0.34):
            for z in (-1, 1):
                w.plate(c + d * 8 + f * long * x + s * z * 19, s, f, (15, 8, 26), W.BLUE)
        if k == n - 1:
            w.plate(c + d * 46, d, f, (58, 54, long * 0.80), C)
            w.plate(c + d * 88 - f * long * 0.18, d, f, (54, 26, long * 0.42), A)
            w.plate(c + d * 40 + f * long * 0.44, W.unit(f + d * 0.2), s, (50, 10, 54), A)
            w.plate(c + d * 82 + f * long * 0.30, f, s, (20, 14, 20), A)
            for z in (-1, 1):
                w.plate(c + d * 58 + s * z * 32 - f * 4, s, f, (10, 5, long * 0.7), A)
            continue
        w.plate(c + d * 33, d, f, (58, 28, long), C)
        w.plate(c + d * 90, d, f, (62, 10, long * 1.02), B)
        for x in range(5):
            for z in (-1, 1):
                w.plate(c + d * 66 + f * long * (x - 2) * 0.23 + s * z * 27, s, d, (10, 6, 34), W.BLUE)
        for x in range(4):                                        # hanging out of it, taking photographs
            z = (-1) ** (x + k)
            w.plate(c + d * 66 + f * long * (x - 1.5) * 0.23 + s * z * 33, s, d, (14, 14, 16), A)


def track(w):
    n = 74
    for i in range(n):
        a = math.tau * i / n
        d, f, s = frame_(a)
        w.part = "sleeper"
        w.plate(d * R, d, s, (17, 8, 78), W.BLUE)
        for z in (-1, 1):
            w.part = "rail"
            d1, f1, s1 = frame_(a + math.pi / n)
            w.plate(d1 * (R + 9) + s1 * z * 24, d1, f1, (6, 8, math.tau * R / n * 0.95), A)


STALLS = 58


def stalls(w):
    for i in range(STALLS):
        for z in (-1, 1):
            a = math.tau * (i + (0.25 if z > 0 else 0.75)) / STALLS
            d, f, s = frame_(a, z * 68)
            c = spot(a, z * 68)
            s = s * z                                             # away from the line
            o = out(a)
            k = (i * 5 + (z > 0) * 3) % 7
            w.part = "table"
            w.plate(c + d * 19 + s * 2, W.unit(d - s * 0.25), f, (42, 6, 45), W.BLUE)
            w.part = "veg"
            for j in range(4):                                    # they know what everything weighs by looking at it
                x, y = (j % 2 - 0.5) * 22, (j // 2 - 0.5) * 19
                w.plate(c + d * (38 - y * -0.25) + f * x + s * (y + 2), W.unit(d - s * 0.25), f, (15, 14, 17), (C, A, B, C, A, C, B)[(k + (j if k % 3 == 0 else 0)) % 7])
            h = 120
            t = -0.24 + (1 - o) * 1.72
            v = -s * math.cos(t) + d * math.sin(t)
            p = c + s * 26 + d * h
            m = W.unit(np.cross(v, f))
            for j in range(2):
                w.part = "awning"
                w.plate(p + v * (21 + 41 * j), m, f, (38, 5, 45), ((C, W.BLUE), (A, B), (B, W.BLUE), (W.BLUE, A), (C, A))[(i + (z > 0) * 2) % 5][j])
            w.part = "pole"
            w.plate(c + s * 27 + d * 56, s, d, (5, 5, 110), W.BLUE)
            if i % 2 == (z > 0):
                w.part = "seller"
                person(w, c + s * 40, d, -s, (B, C, A)[(i // 2) % 3], (A, W.BLUE, C)[i % 3], (0.7, 2.4 if o < 0.5 and i % 4 == 0 else 0.9), 0.80)


def tomatoes(w):
    """On the line. It is the best place. Everybody has to look at them."""
    for i in range(100):
        a = math.tau * (i + 0.5) / 100
        if out(a) < 0.3:
            continue
        d, f, s = frame_(a)
        c = d * (R + 6)
        w.part = "tray"
        if i % 6 == 4:                                            # somebody choosing
            person(w, c, d, f * (-1) ** (i // 6), (A, B)[(i // 6) % 2], C, (1.0, 0.5), 0.84)
            continue
        w.plate(c + d * 1, d, f, (38, 7, 25), W.BLUE)
        for z in (-1, 0, 1):
            w.plate(c + d * 11 + s * z * 12, d, f, (10.5, 11, 20), (C, C, A, B, C)[i % 5])


def late(w):
    """There is always one."""
    d, f, s = frame_(HEAD + 0.15)
    c = d * (R + 6)
    w.part = "late"
    person(w, c, W.unit(d + f * 0.25), turned(W.unit(d + f * 0.25), f), C, A, (2.8, 2.8), 1.02)
    w.plate(c + d * 122 + f * 30, d, f, (54, 7, 40), W.BLUE)
    for z in (-1, 0, 1):
        w.plate(c + d * 134 + f * 30 + s * z * 17, d, f, (14, 14, 34), C)
    d, f, s = frame_(HEAD + 0.62, 200)                            # and that is the bell
    c = spot(HEAD + 0.62, 200)
    person(w, c, d, -s, A, B, (2.7, 0.5), 1.1)
    q = c + f * 62
    for z in (-1, 1):
        bar(w, q + f * z * 34, q + f * z * 34 + d * 190, 4, 10, W.BLUE)
    w.plate(q + d * 197, d, f, (13, 13, 92), C)
    drum(w, "late", q + d * 182, q + d * 160, 14, 22, 8, A)
    drum(w, "late", q + d * 158, q + d * 134, 23, 34, 8, A)


def ground_(w):
    def paint(d, i, h):
        y = abs(d @ UP)
        if y < 0.105:
            return None if (i + h) % 2 else ("under", W.BLUE, False, 0)
        if y > 0.86:
            return ("canal", A if (h + i // 3) % 2 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("yard", B if (i + h) % 3 == 0 else W.BLUE, (i * 2 + h) % 4 == 0, 0)
    ground(w, lambda d: R - 10, 38, paint)
    for z in (-1, 1):
        for t, (lat, n) in enumerate(((0.44, 14), (0.80, 9))):
            for i in range(n):
                a = math.tau * (i + 0.5 * t) / n + 0.1
                if t == 0 and z > 0 and abs(a - HEAD - 0.62) < 0.25:
                    continue
                e = S1 * math.cos(a) + S2 * math.sin(a)
                d = W.unit(e * math.cos(lat) + UP * z * math.sin(lat))
                house(w, d * (R - 6), d, turned(d, -UP * z), 2 + (i * 3 + t) % 3, (B, C, B, A)[(i + t) % 4], (C, B, A)[i % 3], 0.92)
        for i in range(5):                                        # those who come by water
            b = math.tau * i / 5
            d = W.unit(UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * 0.34)
            f = turned(d, np.cross(UP, d))
            s = np.cross(d, f)
            c = d * (R - 2)
            w.part = "boat"
            for m in (-1, 1):
                w.plate(c + d * 11 + s * m * 13, W.unit(s * m - d * 0.5), f, (22, 6, 98), C)
            for j in range(4):
                w.plate(c + d * 16 + f * (j * 19 - 38), d, f, (17, 15, 16), (A, B)[(i + j) % 2])
            person(w, c + d * 6 + f * 42, d, f, A, C, (0.8, 0.8), 0.72)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    late(w)
    train(w)
    tomatoes(w)
    stalls(w)
    track(w)
    ground_(w)
    core(w)
    air.fill(w, "pumpkin", "train", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flower")
    land.first(w, "late", "train", "veg", "tray", "seller", "awning", "table", "pole", "rail", "sleeper", "boat", "balcony", "roof", "house", "canal", "yard", "under", "core")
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
    "whole": look(spot(HEAD - 0.2) * 1.0 + UP * 560 + spot(HEAD - 0.2) * 1.05, spot(HEAD - 0.2) * 0.5, 100, UP),
    "coming": look(spot(HEAD + 0.62, 10, 86), spot(HEAD - 0.05, 0, 66), 104, spot(HEAD + 0.4)),
    "under": look(spot(HEAD + 1.9, 0, 78), spot(HEAD + 1.4, 0, 50), 106, spot(HEAD + 1.7)),
    "over": look(spot(HEAD + 0.1, -120, 330), spot(HEAD + 0.1, 0, 20), 104, spot(HEAD + 0.9)),
    "roofs": look(spot(1.0, 260, 250), spot(1.5, 0, 60), 104, spot(1.2)),
    "far": look(spot(HEAD + 2.6) * 2.05 - UP * 420, UP * 0, 102, UP),
}
PARTS = {"nucleus": "Baskets", "membrane": "Signals", "cytoplasm": ("Harvest", "streams"), "sky": "Allofithis"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Centrocercus", "Mass", 4), ("Toucan", "Charge", 4), ("Carnotaurus", "Space", 2), ("Silverfish", "Time", 5), ("Parasaurolophus", "Space", 2))]
HIVES = []
