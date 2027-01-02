"""A factory with a race track on the roof, because the ground was full.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roundontheroof"
SEED = 4119
NAME = "Where Did You Think They Went"
DESCRIPTION = "A long motor car factory with a banked race track on top of it, new cars going round and round up there, and a ramp like a snail shell inside each end which they came up by."
ORIGIN = {
    "maker": "a motor car works, and a field that somebody would not sell",
    "today": "somewhere to see if they go",
    "needs": "a way up, and a better way down",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.93, 0.02, -0.36])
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
L, S = X, Z                                                       # L is along the works
R = 462.0
HALF, TURN = 270.0, 112.0                                         # the straights, and the two ends
TOP = 742.0
FLOORS = (520.0, 594.0, 668.0)


def floor(x, z=0.0):
    return math.sqrt(max(0.0, R * R - x * x - z * z)) if x * x + z * z < R * R else 0.0


LONG = 4 * HALF + math.tau * TURN


def lap(q, r=0.0):
    """q from 0 to 1 round the track; r units outwards. Gives place, up, forward, out."""
    t = (q % 1.0) * LONG
    c0, f, o, e = None, None, None, 0.0
    if t < 2 * HALF:
        c0, f, o, x = S * TURN + L * (HALF - t), -L, S, HALF - t
        e = max(0.0, (abs(x) - HALF + 90) / 90)
    elif t < 2 * HALF + math.pi * TURN:
        g = (t - 2 * HALF) / TURN
        o = S * math.cos(g) - L * math.sin(g)
        f = -S * math.sin(g) - L * math.cos(g)
        c0, e = -L * HALF + o * TURN, 1.0
    elif t < 4 * HALF + math.pi * TURN:
        x = t - 3 * HALF - math.pi * TURN
        c0, f, o = -S * TURN + L * x, L, -S
        e = max(0.0, (abs(x) - HALF + 90) / 90)
    else:
        g = (t - 4 * HALF - math.pi * TURN) / TURN
        o = -S * math.cos(g) + L * math.sin(g)
        f = S * math.sin(g) + L * math.cos(g)
        c0, e = L * HALF + o * TURN, 1.0
    v = r + 48
    b = 0.0085 * e                                                # flat at the inside, and nearly a wall at the outside
    return c0 + o * r + UP * (TOP + b * v * v), W.unit(UP - o * 2 * b * v), f, o


def car(w, p, u, f, k, K=1.0):
    s = np.cross(u, f)
    col = (C, B, C, W.BLUE)[k % 4]
    w.part = "car"
    w.plate(p + u * 19 * K - f * 12 * K, u, f, (34 * K, 15 * K, 40 * K), col)
    w.plate(p + u * 19 * K + f * 27 * K, u, f, (25 * K, 15 * K, 36 * K), col)
    w.plate(p + u * 20 * K + f * 47 * K, f, s, (22 * K, 5 * K, 29 * K), W.BLUE if col is not W.BLUE else A)
    w.plate(p + u * 38 * K + f * 7 * K, W.unit(f - u * 0.4), s, (18 * K, 3 * K, 30 * K), A)
    for m in (-1, 1):
        w.plate(p + u * 27 * K + f * 48 * K + s * m * 16 * K, f, u, (10 * K, 10 * K, 10 * K), A)
        for e in (-1, 1):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + s * m * 22 * K + f * (e * 28 + 3) * K + u * 11 * K, s, f * math.cos(g) + u * math.sin(g), (21 * K, 6 * K, 21 * K), B if col is not B else W.BLUE)
    w.part = "driver"
    w.plate(p + u * 39 * K - f * 14 * K, W.unit(u - f * 0.2), f, (21 * K, 23 * K, 15 * K), W.BLUE if col is not W.BLUE else B)
    w.plate(p + u * 60 * K - f * 16 * K, f, u, (15 * K, 15 * K, 16 * K), W.BLUE)
    for j in range(2):                                            # it is a scarf
        w.plate(p + u * (54 + 3 * j) * K - f * (32 + 22 * j) * K + s * 4 * math.sin(k + j), W.unit(s + u * 0.4), f, (9 * K, 4 * K, 21 * K), C if col is not C else A)


def track(w):
    for k in range(17):
        p, u, f, o = lap((k + 0.34 * math.sin(2.3 * k)) / 17, 26 * math.sin(1.9 * k))
        car(w, p + u * 7, u, f, k)
    n = 92
    for i in range(n):
        for j in range(4):
            p, u, f, o = lap((i + 0.5) / n, 24 * (j - 1.5))
            w.part = "track"
            w.plate(p, u, f, (23, 8, LONG / n * (1 + 0.21 * (j - 1.5) * (1 if abs(p @ L) > HALF else 0)) * 0.96), W.BLUE if j != 3 else (A if i % 2 else C))
        p, u, f, o = lap((i + 0.5) / n, 55)
        w.part = "rail"
        w.plate(p + u * 24, W.unit(o), f, (7, 6, LONG / n * 1.28 if abs(p @ L) > HALF else LONG / n * 0.95), A)
        if i % 2:
            w.plate(p + u * 11, W.unit(o), u, (6, 6, 21), W.BLUE)
    for i in range(20):                                           # everybody who made them, on their dinner break
        x = -HALF + 2 * HALF * (i + 0.5) / 20
        for m in (-1, 1):
            w.part = "worker"
            person(w, L * x + S * m * 34 + UP * (TOP + 6), UP, S * m, (B, W.BLUE, A)[(i + m) % 3], (C, A, B)[i % 3], ((2.6, 0.6), (0.4, 0.5), (1.5, 1.5))[i % 3], 0.58)
    for i in range(12):
        w.part = "roof"
        w.plate(L * (-HALF + 2 * HALF * (i + 0.5) / 12) + UP * (TOP - 4), UP, L, (112, 9, 2 * HALF / 12 * 0.95), B if i % 2 else W.BLUE)


def works(w):
    for m in (-1, 1):
        for i in range(16):
            x = -HALF - 26 + (2 * HALF + 52) * i / 15
            z = m * 164
            lo = floor(x, z)
            for h in range(5):
                a = lo - 4 + (TOP - 12 - lo + 4) * h / 5
                b = lo - 4 + (TOP - 12 - lo + 4) * (h + 1) / 5
                w.part = "column"
                w.plate(L * x + S * z + UP * (a + b) / 2, S, UP, (17, 17, (b - a) * 0.95), B)
            for y in FLOORS:
                if i < 15:
                    c = L * (x + (2 * HALF + 52) / 30) + S * z
                    w.part = "slab"
                    w.plate(c + UP * y, S, L, (17, 13, (2 * HALF + 52) / 15 * 0.92 - 14), W.BLUE)
                    for j in range(2):                            # five hundred metres of windows
                        if (i * 3 + j + int(y)) % 7 < 5:
                            w.part = "window"
                            w.plate(c + UP * (y + 24 + 25 * j), S, L, (20, 5, 26 if i % 2 else 21), A if (i + j + int(y / 70)) % 3 else W.BLUE)
    for y in FLOORS:                                              # it starts at the bottom, as bits
        for i in range(9):
            x = (i - 4) * 58.0
            w.part = "slab"
            for m in (-1, 1):
                w.plate(L * x + S * m * 107 + UP * y, UP, L, (92, 9, 55), W.BLUE if i % 2 else B)
            if y > 560 and i % 2 == 0:
                car(w, L * x + UP * (y + 9) + S * 92, UP, L, i, 0.9)
            else:
                w.part = "bits"
                w.plate(L * x + UP * (y + 21) + S * 92, UP, L, (27, 15, 44), C)
    for e in (-1, 1):                                             # and a snail shell, to come up by
        n = 58
        for i in range(n):
            g = math.tau * 3.4 * i / n
            o = S * math.cos(g) + L * e * math.sin(g)
            c = L * e * (HALF + 62)
            y = 470 + (TOP - 40 - 470) * i / n
            f = W.unit(-S * math.sin(g) + L * e * math.cos(g) + UP * 0.13)
            u = W.unit(np.cross(np.cross(f, UP), f))
            for j in range(2):
                w.part = "ramp"
                w.plate(c + o * (52 + 35 * j) + UP * y, u, f, (33, 8, math.tau * 3.4 / n * (52 + 35 * j) * 1.0), C if j else W.BLUE)
            w.part = "rail"
            w.plate(c + o * 109 + UP * (y + 14), o, f, (12, 6, math.tau * 3.4 / n * 107 * 0.95), A)
            if i % 9 == 4:
                car(w, c + o * 70 + UP * (y + 8), u, f, i, 0.88)
        for h in range(6):
            w.part = "column"
            for j in range(4):
                g = math.tau * (j + 0.5) / 4
                w.plate(L * e * (HALF + 62) + (S * math.cos(g) + L * math.sin(g)) * 126 + UP * (456 + 46 * h), S, UP, (15, 15, 44), B)


def yard(w):
    for k in range(66):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = L * z + (S * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ UP > 0.55:
            continue
        f = turned(d, UP if abs(d @ UP) < 0.9 else L)
        s = np.cross(d, f)
        c = d * (R + 1)
        if k % 3 == 0:                                            # the ones that have come down again
            for j in range(3):
                car(w, c + s * (j - 1) * 62, d, f, k + j, 0.95)
        elif k % 3 == 1:
            for m in (-1, 1):
                w.part = "shed"
                w.plate(c + s * m * 43 + d * 24, s, f, (46, 7, 104), W.BLUE)
                w.plate(c + f * m * 54 + d * 24, f, s, (46, 7, 78), W.BLUE)
            for j in range(3):
                w.part = "sawroof"
                w.plate(c + f * (j - 1) * 36 + d * 59, W.unit(d + f * 0.7), s, (39, 6, 90), B)
                w.plate(c + f * ((j - 1) * 36 + 15) + d * 57, W.unit(f - d * 0.1), s, (24, 5, 84), A)
        else:
            for h in range(6):
                w.part = "chimney"
                w.plate(c + d * (24 + 46 * h), f, d, (31 - 2.5 * h, 31 - 2.5 * h, 45), C if h == 5 else B)
            for j in range(4):
                w.part = "smoke"
                w.plate(c + d * (300 + 24 * j) + f * 12 * j, W.unit(d + f), s, (27 + 8 * j, 16, 29 + 8 * j), W.BLUE)

    def paint(d, i, h):
        a = math.atan2(d @ S, d @ UP)
        if abs(math.sin(2 * a)) < 0.15 or abs(d @ L) < 0.05:
            return ("road", B, False, 0)
        return ("field", (W.BLUE, A, W.BLUE, C)[(int(4 * a + 20) + int(5 * (d @ L) + 9)) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    track(w)
    works(w)
    yard(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cog")
    land.first(w, "car", "driver", "wheel", "bits", "track", "rail", "worker", "ramp", "window", "slab", "column", "roof", "shed", "sawroof", "chimney", "smoke", "road", "field", "core")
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
    "whole": look(S * 780 + UP * 1010 + L * 330, UP * 640, 104, UP),
    "bend": look(L * 90 + UP * 900 + S * 150, L * 310 + UP * 750 - S * 10, 104, UP),
    "ramp": look(L * 332 + UP * 482 + S * 6, L * 338 + UP * 700 - S * 8, 104, S),
    "inside": look(UP * 632 + L * -210 + S * 8, UP * 640 + L * 200, 104, UP),
    "side": look(S * 470 + UP * 640 + L * 320, UP * 640 - L * 20, 104, UP),
    "far": look(L * 960 + S * 420 + UP * 640, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Traffic", "membrane": "Factory", "cytoplasm": ("Prizegiving", "streams"), "sky": "Downtown"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lyrebird", "Space", 4), ("Agapornis", "Time", 4), ("Carnotaurus", "Charge", 2), ("Parasaurolophus", "Mass", 2), ("Corythosaurus", "Mass", 2))]
HIVES = []
