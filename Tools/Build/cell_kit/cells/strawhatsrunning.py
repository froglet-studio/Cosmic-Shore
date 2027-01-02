"""A market square covered in round yellow cheeses, and men in straw hats running about with them in pairs.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "strawhatsrunning"
SEED = 4166
NAME = "You Have to Run in Step or It Swings"
DESCRIPTION = "There are thirty thousand cheeses on the square, in rows, like a game that somebody has not started. The two men run with a sort of sledge hung between them on straps, with eight cheeses on it, and they have to run in step or the whole thing swings and they fall over. They have the same colour of hat as their team. A man in a white coat knocks on a cheese, and listens to it. Then somebody slaps somebody's hand and it is sold. Go in along the rows, keep out of the way of the runners, and follow one to the weighing house."
ORIGIN = {
    "maker": "a square in front of a weighing house, on a Friday",
    "today": "thirty thousand cheeses, and four colours of hat",
    "needs": "both of you, on the same foot",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.04, -0.39])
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


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def on(x, z):
    return W.unit(UP + F * x + S * z)


def cheese(w, c, u, f, K=1.0):
    s = np.cross(u, f)
    w.part = "cheese"
    for m in (-1, 0, 1):
        w.plate(c + s * m * 11.5 * K + u * 8 * K, u, f, (10.8 * K, 15 * K, (22 if m else 33) * K), C)


def square(w):
    """in rows. Somebody turns each one over, on a Thursday"""
    for i in range(-10, 11):
        for j in range(-9, 10):
            if i in (-6, 0, 6) or j in (-5, 0, 5) or math.hypot(i, j) > 10.6:
                continue
            d = on(i * 0.084, j * 0.084)
            f = turned(d, F)
            for h in range(2 if (i * j) % 3 else 1):
                cheese(w, d * (R + 2 + 16 * h), d, f, 1.06)


def runners(w):
    RUN = [(0.0, -0.62, 0), (0.0, -0.06, 0), (0.50, 0.30, 0), (-0.504, -0.30, 0), (0.24, 0.0, 1), (0.64, 0.42, 1), (-0.30, -0.42, 1), (-0.66, 0.42, 1), (-0.504, 0.62, 0), (0.50, -0.55, 0)]
    for k, (x, z, way) in enumerate(RUN):
        d = on(x, z)
        f = turned(d, (S if way == 0 else F) * (1 if k % 2 else -1))
        s = np.cross(d, f)
        hat = (C, A, B, W.BLUE)[k % 4]
        c = d * (R + 3)
        for e in (-1, 1):
            K = 0.96
            p = c + f * e * 92
            w.part = "runner"
            for m in (-1, 1):                                     # the same foot. The same foot
                a = 0.66 * m
                w.plate(p + s * m * 9 * K + f * m * 14 * K + d * 21 * K, s, W.unit(d - f * a), (13 * K, 14 * K, 42 * K), W.BLUE)
                w.plate(p + s * m * 27 * K + d * 58 * K, s, W.unit(d + s * m * 0.1), (9 * K, 9 * K, 42 * K), W.BLUE)
            w.plate(p + d * 62 * K, f, d, (33 * K, 22 * K, 42 * K), W.BLUE)
            w.plate(p + d * 93 * K, f, d, (18 * K, 18 * K, 18 * K), B if hat is not B else C)
            w.part = "hat"
            w.plate(p + d * 105 * K, d, f, (44 * K, 6 * K, 44 * K), hat)
            w.plate(p + d * 113 * K, d, f, (22 * K, 10 * K, 22 * K), hat)
            w.part = "strap"
            for m in (-1, 1):
                w.plate(p - f * e * 24 + s * m * 27 + d * 35, s, f, (6, 6, 46), hat)
        w.part = "sledge"
        for m in (-1, 1):
            w.plate(c + s * m * 24 + d * 26, s, f, (9, 8, 134), hat)
            w.plate(c + f * m * 56 + d * 38, f, s, (24, 7, 46), hat)
        w.plate(c + d * 20, d, f, (44, 6, 126), W.BLUE)
        for h in range(2):
            for j in range(3):
                cheese(w, c + f * (j - 1) * 37 + d * (24 + 17 * h), d, f, 1.0)


def scales(w):
    """somebody has to say how much"""
    c = UP * (R + 2) + F * 0
    for h in range(7):
        w.part = "scale"
        w.plate(c + UP * (22 + 43 * h), F, UP, (27 - h, 27 - h, 42), A if h % 2 else W.BLUE)
    t = c + UP * 318
    v = W.unit(S + UP * 0.13)
    for i in range(8):
        w.part = "scale"
        w.plate(t + v * (i - 3.5) * 46, np.cross(v, F), v, (20, 17, 44), A)
    w.plate(t + UP * 25, UP, F, (38, 32, 38), C)
    for m in (-1, 1):
        e = t + v * m * 170
        for q in range(4):
            g = math.tau * (q + 0.5) / 4
            o = F * math.cos(g) + S * math.sin(g)
            for h in range(3):
                w.part = "chain"
                w.plate(e - UP * (24 + 46 * h) + o * (7 + 17 * h), W.unit(np.cross(UP, o)), W.unit(-UP + o * 0.37), (5, 5, 45), W.BLUE)
        w.part = "scale"
        b = e - UP * 158
        w.plate(b, UP, F, (92, 9, 92), A)
        for q in range(4):
            g = math.tau * q / 4
            o = F * math.cos(g) + S * math.sin(g)
            w.plate(b + UP * 9 + o * 48, o, np.cross(UP, o), (18, 6, 92), W.BLUE)
        if m > 0:
            for q in range(4):
                w.part = "weight"
                w.plate(b + UP * 27 + F * 22 * (1 if q % 2 else -1) + S * 22 * (1 if q > 1 else -1), UP, F, (32, 42, 32), B)
        else:
            for h in range(4):
                for q in range(2 if h < 2 else 1):
                    for u2 in range(2 if h < 2 else 1):
                        cheese(w, b + UP * (6 + 17 * h) + F * (40 * q - (20 if h < 2 else 0)) + S * (40 * u2 - (20 if h < 2 else 0)), UP, F, 1.02)


def buyers(w):
    for k, (x, z) in enumerate([(0.17, -0.42), (-0.17, 0.42), (0.42, 0.10), (-0.40, -0.10), (0.58, -0.32), (-0.60, 0.20), (0.24, 0.62), (-0.24, -0.62), (0.75, 0.10), (-0.76, -0.17)]):
        d = on(x, z)
        f = turned(d, (F, S, -F, -S)[k % 4])
        w.part = "buyer"
        person(w, d * (R + 34), d, f, W.BLUE, W.BLUE, ((1.4, 2.3), (1.4, 0.6))[k % 2], 0.74)
        q = d * (R + 34) + f * 33 + d * 44
        cheese(w, q, d, f, 0.8)                                   # he knocks on it, and listens


def town(w):
    SEEN.clear()
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.56 or any(d @ q > math.cos(0.215) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 3 + n % 3
        col = (B, W.BLUE, C, B)[n % 4] if n % 7 else A
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + d * (22 + 43 * h) + f * m * 28, f, s, (41, 8, 62), col)
                w.plate(c + d * (22 + 43 * h) + s * m * 30, s, f, (41, 8, 46), col)
                w.part = "window"
                w.plate(c + d * (23 + 43 * h) + f * 34 + s * m * 14, f, d, (13, 5, 26), W.BLUE if col is not W.BLUE else A)
        for h in range(3):                                        # and steps at the top, for the chimney sweep
            w.part = "gable"
            w.plate(c + d * (43 * H + 9 + 17 * h) + f * 28, f, s, (15, 8, 58 - 18 * h), W.BLUE if col is not W.BLUE else B)
        for m in (-1, 1):
            w.part = "tiles"
            w.plate(c + d * (43 * H + 22) + s * m * 17 - f * 6, W.unit(d + s * m * 1.1), f, (50, 7, 54), C if col is not C else B)

    def paint(d, i, h):
        z = d @ UP
        if z > 0.62:
            return ("cobble", W.BLUE if (i + h) % 6 else B, False, 0)
        if z > 0.53:
            return ("canal", A, False, 0)
        return ("street", (W.BLUE, B, W.BLUE, C)[(i // 2 + h) % 4], z < 0.45 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    scales(w)
    runners(w)
    buyers(w)
    square(w)
    town(w)
    core(w)
    air.fill(w, "cheese", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="wheel")
    land.first(w, "weight", "chain", "hat", "cheese", "strap", "sledge", "scale", "runner", "buyer", "window", "gable", "tiles", "house", "cobble", "canal", "street", "core")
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
    "whole": look(F * 660 + S * 520 + UP * 860, UP * 540, 104, UP),
    "run": look(on(0.0, 0.34) * 580, on(0.0, -0.3) * 510, 104, UP),
    "rows": look(on(0.80, 0.25) * 540, on(0.2, 0.18) * 480, 104, on(0.5, 0.2)),
    "scales": look(UP * (R + 230) + F * 330 + S * 60, UP * (R + 190), 104, UP),
    "chase": look(on(-0.504, 0.02) * 575, on(-0.504, -0.5) * 510, 104, on(-0.5, -0.2)),
    "far": look(F * -760 - S * 700 + UP * 380, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Agate", "membrane": "Geniescloud", "cytoplasm": ("Milking", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Mass", 4), ("Paradisaea", "Space", 4), ("Goose", "Time", 4), ("Babirusa", "Charge", 4), ("Macaw", "Time", 3))]
HIVES = []
