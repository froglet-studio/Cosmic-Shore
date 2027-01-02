"""A castle with the water let out of its moat, and everything that anybody ever dropped lying on the bottom.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "drainedmoat"
SEED = 4019
NAME = "So That Is Where It Went"
DESCRIPTION = "They have let the water out of the moat for the first time in six hundred years. There is a suit of armour, and a bath, and four hundred spoons. There is the crown. They hanged a man for that."
ORIGIN = {
    "maker": "a pump, some long boots, and permission",
    "today": "a castle with its plug out",
    "needs": "the family of the man that they hanged",
}
G0 = 456.0
H = W.frame([0.36, 0.86, 0.36], [0.72, -0.22, -0.66])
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


UP = Y
S1, S2 = X, Z


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


LO, HI = -0.30, 0.44                                              # the moat is in between


def rise(d):
    lat = math.asin(max(-1.0, min(1.0, d @ UP)))
    if lat > HI:
        return max(530.0, 520.0 / (d @ UP) if d @ UP > 0.90 else 0)
    if lat < LO:
        return 530.0
    x = (lat - LO) / (HI - LO)
    return 530 - 62 * min(1.0, 5.5 * min(x, 1 - x))


def land_(w):
    def paint(d, i, h):
        lat = math.asin(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S2, d @ S1)
        if lat > HI:
            return ("lawn", W.BLUE if d @ UP > 0.90 or (i + h) % 4 else A, False, 0)
        if lat < LO:
            return ("lawn", (A, W.BLUE, A, W.BLUE)[h % 4], (i * 2 + h) % 4 == 0, 0)
        if abs(lat - 0.05 - 0.06 * math.sin(4 * a)) < 0.035:
            return ("puddle", A, False, 0)
        return ("mud", B if (i * 3 + h) % 4 else W.BLUE, (i + 2 * h) % 6 == 0, 0)
    ground(w, rise, 40, paint)


def castle(w):
    o = UP * 526
    n = 4
    R = 188
    for k in range(n):
        a = math.tau * k / n + math.pi / 4
        q = o + (S1 * math.cos(a) + S2 * math.sin(a)) * R
        drum(w, "tower", q, q + UP * 98, 47, 45, 10, C, W.BLUE)
        drum(w, "tower", q + UP * 100, q + UP * 190, 45, 45, 10, W.BLUE, C)
        for j in range(10):
            b = math.tau * j / 10
            e = S1 * math.cos(b) + S2 * math.sin(b)
            w.part = "teeth"
            if j % 2:
                w.plate(q + UP * 206 + e * 47, e, UP, (24, 9, 26), C)
        if k % 2:
            for j, (r0, r1) in enumerate(((38, 27), (26, 15), (14, 4))):
                drum(w, "spire", q + UP * (196 + 34 * j), q + UP * (228 + 34 * j), r0, r1, 7, B)
        a1 = math.tau * (k + 0.5) / n + math.pi / 4
        e = S1 * math.cos(a1) + S2 * math.sin(a1)
        t = np.cross(UP, e)
        far = R * math.cos(math.pi / n)
        for j in range(5):
            for h in range(3):
                if k == 3 and j == 2 and h < 2:                   # the gate
                    continue
                w.part = "wall"
                w.plate(o + e * far + t * (j - 2) * 34 + UP * (22 + 42 * h), e, t, (40, 11, 32), W.BLUE if (j + h) % 2 else C)
            w.part = "teeth"
            if j % 2 == 0:
                w.plate(o + e * far + t * (j - 2) * 34 + UP * 140, e, t, (24, 9, 19), C)
    for z in (-1, 1):                                             # the bit in the middle where it is warm
        for h in range(4):
            w.part = "keep"
            w.plate(o + S1 * z * 48 + UP * (30 + 54 * h), S1, UP, (104, 9, 51), W.BLUE if h % 2 else B)
            w.plate(o + S2 * z * 53 + UP * (30 + 54 * h), S2, UP, (86, 9, 51), B if h % 2 else W.BLUE)
            w.part = "window"
            w.plate(o + S1 * z * 54 + UP * (30 + 54 * h), S1, UP, (13, 5, 28), A)
    w.part = "flag"
    w.plate(o + UP * 292, S1, UP, (7, 7, 134), W.BLUE)
    for j in range(3):
        w.plate(o + UP * 338 + S2 * (22 + 36 * j), W.unit(S1 + S2 * 0.35 * (-1) ** j), S2, (46, 5, 34), A)


GATE = math.tau * 3.5 / 4 + math.pi / 4


def bridge(w):
    for i in range(9):
        lat = HI + 0.05 - (HI - LO + 0.10) * i / 8
        d = spot(GATE, lat)
        w.part = "bridge"
        w.plate(d * 548, d, np.cross(UP, d), (44, 10, 92), C if i % 2 else W.BLUE)
        if i in (3, 5):
            for z in (-1, 1):
                w.plate(d * 506 + W.unit(np.cross(UP, d)) * z * 34, W.unit(np.cross(UP, d)), d, (14, 14, 68), W.BLUE)


def place(a, lat, turn):
    d = spot(a, lat)
    x = turned(d, np.cross(UP, d))
    y = np.cross(d, x)
    f = x * math.cos(turn) + y * math.sin(turn)
    return d, f, np.cross(d, f), d * (rise(d) + 8)


def crown(w):
    """There it is."""
    d, f, s, c = place(GATE + 0.62, 0.04, 0.4)
    u = W.unit(d + f * 0.42)
    f = turned(u, f)
    s = np.cross(u, f)
    c = c + d * 20
    for j in range(12):
        b = math.tau * j / 12
        o = f * math.cos(b) + s * math.sin(b)
        w.part = "crown"
        w.plate(c + o * 66 + u * 16, o, np.cross(u, o), (28, 9, 33), A)
        if j % 2 == 0:
            w.plate(c + o * 71 + u * 53, W.unit(o - u * 0.15), u, (19, 8, 42), A)
            w.plate(c + o * 75 + u * 82, o, u, (17, 14, 15), C)
        else:
            w.plate(c + o * 73 + u * 17, o, u, (13, 6, 13), C)


def things(w):
    d, f, s, c = place(GATE + 1.35, 0.06, 0.9)                    # a knight, who went in to get a duck
    P = lambda x, y, z: c + f * x + s * y + d * z
    w.part = "armour"
    drum(w, "armour", P(-30, 0, 26), P(34, 0, 28), 23, 29, 8, W.BLUE, A)
    drum(w, "armour", P(44, 0, 26), P(82, 0, 26), 21, 19, 8, W.BLUE, A)
    w.plate(P(63, 0, 48), d, s, (9, 6, 30), B)
    w.plate(P(90, 0, 32), f, W.unit(d + f * 0.3), (6, 8, 44), C)
    for z in (-1, 1):
        drum(w, "armour", P(-36, z * 14, 18), P(-82, z * 19, 15), 12, 10, 6, W.BLUE)
        drum(w, "armour", P(-86, z * 19, 15), P(-128, z * 26, 13), 10, 9, 6, A)
        w.plate(P(-138, z * 28, 20), f, d, (18, 11, 32), W.BLUE)
        drum(w, "armour", P(28, z * 40, 24), P(-10, z * 62, 14), 10, 9, 6, W.BLUE)
    d, f, s, c = place(GATE + 2.15, 0.09, 0.3)                    # a bath
    for j in range(12):
        b = math.tau * j / 12
        o = f * math.cos(b) * 72 + s * math.sin(b) * 40
        n = W.unit(f * math.cos(b) / 72 + s * math.sin(b) / 40)
        w.part = "bath"
        w.plate(c + o + d * 34, W.unit(n - d * 0.3), np.cross(d, n), (46, 7, 31), W.BLUE if j % 2 else C)
        w.plate(c + o * 1.12 + d * 60, d, np.cross(d, n), (12, 7, 33), C)
    for x in (-40, 0, 40):
        w.plate(c + f * x + d * 11, d, s, (37, 7, 52), W.BLUE)
    for z in (-1, 1):
        w.plate(c + f * 88 + s * z * 12 + d * 78, s, d, (7, 7, 26), A)
    d, f, s, c = place(GATE + 2.95, 0.02, 1.2)                    # a cannon, which was thrown at somebody in the end
    v = W.unit(f + d * 0.16)
    drum(w, "cannon", c + d * 26 - v * 74, c + d * 26 - v * 14, 29, 26, 9, B)
    drum(w, "cannon", c + d * 26 - v * 12, c + d * 26 + v * 48, 24, 21, 9, B)
    drum(w, "cannon", c + d * 26 + v * 50, c + d * 26 + v * 100, 20, 24, 9, B)
    for j in range(9):
        b = 2.4 * j
        q = W.unit(c + f * 118 + (f * math.cos(b) + s * math.sin(b)) * 21 * math.sqrt(j))
        w.part = "ball"
        w.plate(q * (rise(q) + 17), q, turned(q, f), (21, 21, 21), C)
    d, f, s, c = place(GATE + 3.75, 0.08, 0.2)                    # a chest. It has got more spoons in it
    w.part = "chest"
    for z in (-1, 1):
        w.plate(c + s * z * 36 + d * 28, s, f, (50, 8, 118), C)
        w.plate(c + f * z * 60 + d * 28, f, s, (50, 8, 62), C)
    for j in range(5):
        b = math.pi * (j + 0.5) / 5
        o = s * math.cos(b) + W.unit(d + s * 1.6) * math.sin(b)
        w.plate(c - s * 58 + d * 70 + o * 34, o, f, (20, 7, 122), B if j % 2 else C)
    for j in range(16):
        b = 2.4 * j
        o = (f * math.cos(b) * 1.5 + s * math.sin(b)) * 6.4 * math.sqrt(j)
        w.part = "spoon"
        w.plate(c + d * (58 + (j % 3) * 7) + o, W.unit(d + o * 0.02), W.unit(f + s * math.sin(j)), (12, 6, 14), A)
    d, f, s, c = place(GATE + 4.45, 0.03, 2.0)                    # half a cart, and the wheel off the other half
    for k, (x, r) in enumerate(((0, 62), (122, 44))):
        u = W.unit(d + s * (0.5 if k else 1.6))
        e = turned(u, f)
        g = np.cross(u, e)
        q = c + f * x + d * (12 + (44 if k == 0 else 8))
        for j in range(12):
            b = math.tau * j / 12
            o = e * math.cos(b) + g * math.sin(b)
            w.part = "cart"
            w.plate(q + o * r, o, np.cross(u, o), (11, 13, math.tau * r / 12 * 0.93), C)
            if j % 2 == 0:
                w.plate(q + o * r * 0.52, u, o, (8, 8, r * 0.72), W.BLUE)
        w.plate(q, u, e, (20, 16, 20), B)
    d, f, s, c = place(GATE + 5.1, 0.09, 0.7)                     # and that is what had been eating the ducks
    for j in range(13):
        x = -120 + 19 * j
        h = 44 * math.sin(math.pi * (j + 1) / 15) ** 0.8
        w.part = "pike"
        w.plate(c + f * x + d * 30, d, f, (9, 9, 17), W.BLUE)
        for z in (-1, 1):
            w.plate(c + f * x + s * z * (9 + h * 0.4) + d * (30 + 6), W.unit(f), W.unit(s * z + d * 0.55), (5, 6, h), W.BLUE)
    for z in (-1, 1):
        w.plate(c + f * 158 + d * (31 + z * 13), W.unit(d - f * z * -0.18), f, (36, 8, 78), W.BLUE)
        w.plate(c - f * 142 + s * z * 15 + d * 30, d, W.unit(-f + s * z * 0.8), (15, 6, 48), A)
        for j in range(4):
            w.plate(c + f * (136 + 16 * j) + s * z * 13 + d * 31, f, d, (5, 5, 13), C)


def spoons(w):
    """There are four hundred. The kitchen was up there, and somebody was lazy."""
    for k in range(64):
        a = 2.399963 * k
        lat = 0.05 + 0.20 * math.sin(3.3 * k)
        d, f, s, c = place(a, lat, 1.7 * k)
        w.part = "spoon"
        w.plate(c + d * 9 + f * 26, W.unit(d + f * 0.15), f, (18, 5, 24), A)
        w.plate(c + d * 9 - f * 10, d, f, (6, 5, 44), A)


def people(w):
    for k in range(13):
        a = GATE + 0.30 + math.tau * k / 13
        d, f, s, c = place(a, 0.05 + 0.15 * (-1) ** k, 1.3 * k)
        w.part = "digger"
        person(w, c, d, f, (C, W.BLUE, B)[k % 3], (A, C)[k % 2], (1.5, 0.9), 0.96)
        for z in (-1, 1):
            w.plate(c + d * 19 + s * z * 9 + f * 12, f, d, (11, 7, 38), C)
    for k in range(20):                                           # watching. One of them has seen her spoon
        a = math.tau * k / 20 + 0.1
        d, f, s, c = place(a, LO - 0.06, 0)
        w.part = "watching"
        person(w, c, d, turned(d, UP), (A, C, B)[k % 3], W.BLUE, (0.4, 2.0 if k % 3 == 0 else 0.4), 0.9)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    crown(w)
    things(w)
    people(w)
    castle(w)
    bridge(w)
    spoons(w)
    land_(w)
    core(w)
    air.fill(w, "key", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boot")
    land.first(w, "crown", "spoon", "armour", "cannon", "ball", "chest", "bath", "cart", "pike", "digger", "watching", "flag", "window", "teeth", "spire", "tower", "wall", "keep", "bridge", "puddle", "mud", "lawn", "core")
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
    "whole": look(S1 * 700 + UP * 640 + S2 * 700, UP * 90, 104, UP),
    "crown": look(spot(GATE + 0.92, 0.14) * 640, spot(GATE + 0.62, 0.03) * 510, 98, spot(GATE + 0.7, 0.3)),
    "moat": look(spot(GATE + 1.95, 0.07) * 545, spot(GATE + 1.35, 0.04) * 500, 106, spot(GATE + 1.6, 0.1)),
    "cannon": look(spot(GATE + 3.35, 0.22) * 640, spot(GATE + 2.95, 0.02) * 500, 102, spot(GATE + 3.1, 0.3)),
    "castle": look(spot(GATE, 0.30) * 860 + UP * 160, UP * 640, 100, UP),
    "far": look(-S1 * 820 + UP * 260 - S2 * 640, UP * 70, 106, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Castlecut", "cytoplasm": ("Bailing", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Betta", "Time", 4), ("Clawfish", "Space", 4), ("Jacana", "Mass", 4), ("Sunbittern", "Charge", 4), ("Hydrochoerus", "Time", 4))]
HIVES = []
