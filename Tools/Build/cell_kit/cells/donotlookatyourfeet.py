"""A bridge with a glass floor, a very long way up between two cliffs, and a queue of people who do not want to go first.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotlookatyourfeet"
SEED = 4181
NAME = "Whatever You Do, Do Not Look at Your Feet"
DESCRIPTION = "It is as long as four football pitches and you can see straight through it, all the way down to the river. It will hold eight hundred people. They drove a lorry over it, and then they gave somebody a sledge hammer and told him to hit it as hard as he could, to show that it was all right. That did not help. About half of them walk across the middle quite happily and take a picture. The other half go along the edge on their hands and knees, holding on to the rail. There is one man lying down. Go under it and look up at all the shoes, and then come up at the far side where they are being very brave about it."
ORIGIN = {
    "maker": "two cliffs, and a gap",
    "today": "glass, and a man with a sledge hammer",
    "needs": "you to go first",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.24], [0.93, 0.03, 0.36])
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


DECK = 318.0
HALF = 236.0
LANE = 46.0


def cliffs(w):
    for m in (-1, 1):
        for h in range(8):
            for j in range(9):
                z = (j - 4) * 56
                x = HALF + 24 + 15 * math.sin(1.9 * h + 2.3 * j) + 0.26 * abs(z) * (0.6 if h > 5 else 1)
                w.part = "cliff"
                n = W.unit(-F * m + S * 0.28 * math.sin(2.1 * j + h) + UP * 0.12 * math.sin(3 * h + j))
                w.plate(P(m * x, z, 2 + 40 * h - z * z / 1500), n, W.unit(S - n * (S @ n)), (38, 26, 55), (B, B, W.BLUE, C)[(h + j // 3) % 4] if h < 7 else W.BLUE)
        for i in range(5):                                        # the top, and pines on it
            for j in range(9):
                x, z = HALF + 58 + 42 * i, (j - 4) * 54
                w.part = "top"
                w.plate(P(m * x, z, DECK - 18 - z * z / 1500 - 12 * i), W.unit(UP + F * m * 0.25), S, (40, 12, 51), A if (i + j) % 3 else W.BLUE)
                if (i * 5 + j * 3 + (m > 0)) % 4 == 0 and (abs(j - 4) > 1 or i > 3):
                    for h in range(3):
                        for q in range(5):
                            g = math.tau * (q + 0.5 * h) / 5
                            o = F * math.cos(g) + S * math.sin(g)
                            w.part = "pine"
                            w.plate(P(m * x, z, DECK + 14 + 27 * h - z * z / 1500 - 12 * i) + o * (21 - 6 * h), W.unit(o + UP * 0.7), W.unit(np.cross(UP, o)), (31, 6, (21 - 6 * h) * 1.25), A if m > 0 else B)


def bridge(w):
    n = 13
    L = 2 * HALF / n
    for i in range(n):
        x = (i - (n - 1) / 2) * L
        z = DECK - 14 * (1 - (x / HALF) ** 2)
        for m in (-1, 1):
            w.part = "beam"
            w.plate(P(x, m * LANE, z), S, F, (14, 9, L * 0.97), W.BLUE)
            w.part = "rail"
            w.plate(P(x, m * (LANE + 4), z + 42), S, F, (6, 6, L * 0.97), C)
            w.plate(P(x + L / 2 * 0.98, m * (LANE + 4), z + 23), S, UP, (5, 5, 34), C)
        w.part = "frame"
        w.plate(P(x - L / 2, 0, z - 13), F, S, (9, 6, 2 * LANE + 10), W.BLUE)
        for q in (-1, 1):                                         # glass. You can see right through it
            w.part = "glass"
            w.plate(P(x + q * 9, q * 18 * (-1) ** i, z), UP, W.unit(F + S * 0.8), (3, 3, 30), A)
    for m in (-1, 1):                                             # what is holding it up
        for e in (-1, 1):
            for h in range(4):
                w.part = "tower"
                w.plate(P(e * (HALF + 12), m * 66, DECK + 22 + 41 * h), S, UP, (24, 20, 39), C if h % 2 else W.BLUE)
        k = 14
        pts = [P(HALF * (2 * i / k - 1) * 1.05, m * 62, DECK + 38 + 138 * (2 * i / k - 1) ** 2) for i in range(k + 1)]
        for i in range(k):
            w.part = "cable"
            stick(w, pts[i], pts[i + 1], 9, 9, C, 1.0)
            if 0 < i:
                q = pts[i]
                lo = P(HALF * (2 * i / k - 1) * 1.05, m * 53, DECK - 6)
                stick(w, lo, q, 4, 4, W.BLUE, 0.95)
    for e in (-1, 1):
        w.part = "tower"
        w.plate(P(e * (HALF + 12), 0, DECK + 178), UP, S, (24, 15, 160), C)


def feet(w, c, u, f, col, k):
    """shoes first, because that is what you see from down here"""
    s = np.cross(u, f)
    for m in (-1, 1):
        w.part = "shoe"
        w.plate(c + u * 4 + s * m * 8 + f * 3, u, f, (11, 7, 20), C if k % 2 else A)
        w.part = "man"
        w.plate(c + u * 22 + s * m * 7, f, u, (10, 11, 27), W.BLUE)
    w.plate(c + u * 48, f, u, (24, 15, 27), col)
    w.plate(c + u * 71, f, u, (14, 14, 15), W.BLUE)


def crossing(w):
    def z(x):
        return DECK + 6 - 14 * (1 - (x / HALF) ** 2)
    for i, (x, y) in enumerate(((-196, 10), (-150, -12), (-104, 14), (-38, -10), (22, 16), (70, -8), (128, 12), (176, -14))):
        feet(w, P(x, y, z(x)), UP, F if i % 3 else S, (A, B, A)[i % 3], i)
        if i % 3 == 0:                                            # smile
            w.part = "man"
            w.plate(P(x, y, z(x) + 62) + S * 17, F, S, (7, 7, 22), W.BLUE)
    for i, x in enumerate((-170, -112, -60, 0, 52, 104, 158)):    # hands and knees
        m = 1 if i % 2 else -1
        c = P(x, m * 34, z(x))
        w.part = "man"
        w.plate(c + UP * 24, UP, F, (19, 15, 36), C)
        w.plate(c + UP * 27 + F * 27, F, UP, (13, 13, 13), W.BLUE)
        for e in (-1, 1):
            w.plate(c + UP * 10 + F * e * 14, F, UP, (17, 8, 17), W.BLUE)
    w.part = "man"                                                # and there is one man lying down
    w.plate(P(-10, 2, z(0) + 5), UP, S, (24, 13, 32), C)
    for m in (-1, 1):
        w.plate(P(-10 + m * 7, 34, z(0) + 5), UP, S, (10, 10, 30), W.BLUE)
    w.plate(P(-10, -24, z(0) + 6), UP, S, (14, 13, 14), W.BLUE)
    for i in range(11):                                           # after you. No, after you
        x = -HALF - 34 - 27 * (i // 2)
        feet(w, P(x, 20 * (-1) ** i, DECK - 6 - 0.28 * (-x - HALF - 34)), UP, F, (A, C, B)[i % 3], i)


def river(w):
    for j in range(17):
        a = -1.02 + 0.1275 * j
        d = UP * math.cos(a) + S * math.sin(a)
        v = -UP * math.sin(a) + S * math.cos(a)
        for i in range(5):
            w.part = "river"
            x = (i - 2) * 46 + 14 * math.sin(3.2 * a)
            w.plate(d * (R + 6) + F * x, W.unit(d + v * 0.12 * (-1) ** (i + j)), v, (44, 9, 57), A if (i + j) % 4 else W.BLUE)
        if j in (3, 7, 11, 14):                                   # they are waving
            c = d * (R + 14) + F * 14 * math.sin(3.2 * a)
            for m in (-1, 1):
                w.part = "raft"
                w.plate(c + F * m * 25 + d * 7, W.unit(d + F * m), v, (17, 16, 74), C)
                w.plate(c + v * m * 41 + d * 9, W.unit(d + v * m), F, (17, 16, 44), C)
            for q in (-1, 1):
                w.part = "man"
                w.plate(c + v * q * 16 + d * 24, v, d, (21, 15, 28), B)
                w.plate(c + v * q * 16 + d * 46, v, d, (13, 13, 13), W.BLUE)


def mountains(w):
    SEEN.clear()
    for k in range(330):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.40 or abs(d @ F) < 0.26 and z > -0.3 or any(d @ q > math.cos(0.29) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        H = 4 + n % 3                                             # stone, standing up like fingers
        for h in range(H):
            r = 46 - 4 * h + 6 * math.sin(2 * h + n)
            for j in range(5):
                g = math.tau * (j + 0.5 * h) / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "finger"
                w.plate(d * (R + 20 + 42 * h) + o * r, o, d, (r * 1.16, 14, 40), A if h == H - 1 else (B, C, W.BLUE)[n % 3] if h % 2 else W.BLUE)

    def paint(d, i, h):
        z = d @ UP
        return ("floor", (B, W.BLUE, C, W.BLUE)[(i // 2 + h) % 4], z < 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 10, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    crossing(w)
    bridge(w)
    cliffs(w)
    river(w)
    mountains(w)
    core(w)
    air.fill(w, "boot", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "shoe", "man", "glass", "frame", "rail", "beam", "cable", "tower", "raft", "pine", "top", "cliff", "river", "finger", "floor", "core")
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
    "whole": look(S * 960 + F * 260 + UP * 860, UP * 660, 104, UP),
    "under": look(P(-60, 34, 150), P(30, -6, 330), 104, F),
    "deck": look(P(-226, 28, 412), P(60, -4, 318), 104, UP),
    "down": look(P(30, -74, 420), P(-10, 30, 60), 104, F),
    "river": look(UP * 360 + S * 610, P(0, 0, 230), 104, UP),
    "far": look(-F * 800 - S * 640 + UP * 640, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Contours", "cytoplasm": ("Pappus", "even"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Space", 4), ("Salamander", "Charge", 4), ("Gharial", "Time", 2), ("Shoebill", "Mass", 4), ("Tadpole", "Space", 4))]
HIVES = []
