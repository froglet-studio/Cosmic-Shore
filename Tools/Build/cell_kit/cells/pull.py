"""A clay pigeon shoot, with orange discs thrown across the sky and bursting into dust.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pull"
SEED = 4073
NAME = "Pull"
DESCRIPTION = "You shout one word and it throws two of them. It is not the word for stop."
ORIGIN = {
    "maker": "somebody in a cap, and a spring",
    "today": "two little houses that throw plates at one another",
    "needs": "a pigeon, a real one, on the roof",
}
G0 = 456.0
H = W.frame([0.20, 0.93, 0.32], [0.90, 0.02, -0.44])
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
R = 476.0
SITES = [W.unit(UP * 1.0 + S1 * 0.2), W.unit(-UP * 0.45 + S1 * 0.78 + S2 * 0.44), W.unit(-UP * 0.45 - S1 * 0.72 + S2 * 0.55), W.unit(-UP * 0.30 - S2 * 1.0 - S1 * 0.1)]


def axes(k):
    u = SITES[k]
    f = turned(u, SITES[(k + 1) % 4])
    return u, f, np.cross(u, f)


def off(k, x, y):
    """x across to the other house, y out to where they are flying."""
    u, f, s = axes(k)
    a = math.hypot(x, y)
    if a < 1e-9:
        return u
    return u * math.cos(a) + (s * x + f * y) / a * math.sin(a)


HALF = 0.52


def flight(k, m, t):
    """From one house to the other and a bit further. They cross in the middle, over the post."""
    x = HALF * m * (1 - 2 * t)
    h = (96 if m > 0 else 44) + 4 * 236 * t * (1 - t) - (52 * t if m > 0 else -52 * t)
    return off(k, x, 0.10 + 0.24 * math.sin(math.pi * t)) * (R + h)


def clay(w, c, n, v, hue, r=25):
    s = np.cross(n, v)
    w.part = "clay"
    for j in range(6):
        g = math.tau * j / 6
        o = v * math.cos(g) + s * math.sin(g)
        w.plate(c + o * r * 0.74, W.unit(n + o * 0.45), np.cross(n, o), (r * 0.52, 5, r * 0.84), hue)
    w.plate(c + n * 6, n, v, (r * 0.95, 5, r * 0.95), W.BLUE)


def burst(w, c, v, seed):
    for j in range(52):
        z = 1 - 2 * (j + 0.5) / 52
        b = 2.399963 * j + seed
        a, e = turned(v, UP * 0.3 + S1), None
        e = np.cross(v, a)
        o = v * z + (a * math.cos(b) + e * math.sin(b)) * math.sqrt(1 - z * z)
        r = 26 + 74 * ((j * 0.618034) % 1.0)
        w.part = "burst"
        w.plate(c + o * r + v * 0.35 * r, W.unit(np.cross(o, a) + v * 0.2), W.unit(o + v * 0.3), (12 - 0.06 * r, 5, 13 + 0.17 * r), C if j % 4 else W.BLUE)


def clays(w):
    for k in range(4):
        for m, hit in ((1, 0.60), (-1, 0.44)):
            n = 15
            for j in range(n):
                t = (j + 0.6) / n
                if k == 1 and m == 1:                             # nobody hit this one, and they are not talking about it
                    pass
                elif t > hit:
                    break
                p, q = flight(k, m, t), flight(k, m, t + 0.01)
                v = W.unit(q - p)
                u = W.unit(p)
                if j % 2 == 0:
                    clay(w, p, W.unit(turned(v, u)), v, C, 25)
                else:
                    w.part = "streak"
                    w.plate(p, turned(v, u), v, (5, 4, 34), C)
            if not (k == 1 and m == 1):
                p, q = flight(k, m, hit), flight(k, m, hit + 0.01)
                burst(w, p, W.unit(q - p), k + m)


def houses(w):
    for k in range(4):
        for m in (-1, 1):
            d = off(k, HALF * m, 0.0)
            f = turned(d, off(k, 0.0, 0.0) - d)
            s = np.cross(d, f)
            c = d * (R + 3)
            H = 4 if m > 0 else 2                                 # there is a high one and a low one
            for h in range(H):
                for x in (-1, 1):
                    w.part = "house"
                    w.plate(c + s * x * 36 + d * (17 + 32 * h), s, f, (30, 7, 62), B if h % 2 else W.BLUE)
                    if x < 0 or h < H - 1:
                        w.plate(c + f * x * 30 + d * (17 + 32 * h), f, s, (30, 7, 66), B if h % 2 else W.BLUE)
            for x in (-1, 1):
                w.part = "roof"
                w.plate(c + f * x * 20 + d * (32 * H + 17), W.unit(d + f * x * 0.7), s, (52, 7, 92), A)
            w.part = "spring"
            w.plate(c + f * 18 + d * (32 * H - 18), d, W.unit(f + s * 0.5), (8, 6, 58), C)
            if m > 0:                                             # not one of those
                b = c + d * (32 * H + 40)
                w.part = "pigeon"
                w.plate(b + d * 14, d, W.unit(s + d * 0.3), (19, 18, 36), A)
                w.plate(b + s * 20 + d * 30, d, s, (13, 14, 14), A)
                w.plate(b + s * 31 + d * 29, d, s, (5, 5, 10), C)
                w.plate(b - s * 26 + d * 8, d, s, (15, 5, 24), W.BLUE)


def guns(w):
    for k in range(4):
        u, f0, s0 = axes(k)
        for j in range(8):                                        # eight places to stand, and they all go round
            g = math.pi * j / 6 if j < 7 else None
            x, y = (HALF * 0.86 * math.cos(g), -0.05 - 0.42 * math.sin(g)) if g is not None else (0.0, -0.02)
            d = off(k, x, y)
            w.part = "stand"
            f = turned(d, off(k, 0.0, 0.25) - d)
            w.plate(d * (R + 7), d, f, (50, 8, 50), W.BLUE if j % 2 else A)
            if j % 2 == 0:
                shoot = j in (2, 4)
                m = 1 if j == 2 else -1
                hit = 0.60 if m > 0 else 0.44
                e = flight(k, m, hit) if shoot else off(k, 0, 0.2) * (R + 60)
                c = d * (R + 12)
                f = turned(d, e - c)
                w.part = "person"
                person(w, c, d, f, (B, A)[j % 4 == 0], C, (1.7, 1.7) if shoot else (0.6, 0.6), 1.0)
                h = c + d * 78 + np.cross(d, f) * -14
                v = W.unit(e - h) if shoot else W.unit(d - f * 0.2)
                w.part = "gun"
                w.plate(h + v * 34, W.unit(np.cross(v, np.cross(d, v))), v, (8, 11, 74), W.BLUE)
                w.plate(h - v * 14, W.unit(np.cross(v, np.cross(d, v))), v, (8, 15, 26), C)
                if shoot:
                    L = np.linalg.norm(e - h)
                    for i in range(17):                           # a little cone of lead
                        q = 0.24 + 0.68 * i / 17
                        z = np.cross(v, d)
                        o = z * math.cos(2.4 * i) + np.cross(v, z) * math.sin(2.4 * i)
                        w.part = "shot"
                        w.plate(h + v * L * q + o * 17 * q, d, v, (5, 5, 12), A)


def grass(w):
    def paint(d, i, h):
        for k in range(4):
            u, f, s = axes(k)
            x, y = d @ s, d @ f
            if d @ u > 0 and math.hypot(x, y + 0.02) < 0.60:
                return ("lawn", B if (int((x + 1) / 0.12)) % 2 else W.BLUE, False, 0)
        return ("grass", (A, B, W.BLUE)[(i + 2 * h) % 3], (i + h) % 2 == 0, 0)
    ground(w, lambda d: R, 42, paint)
    for k in range(150):                                          # and somebody has to pick all this up
        u, f, s = axes(k % 4)
        b = 2.399963 * k
        a = 0.40 * math.sqrt(((k * 0.618034) % 1.0))
        d = off(k % 4, a * math.cos(b), 0.12 + a * math.sin(b) * 0.7)
        w.part = "bit"
        w.plate(d * (R + 10), W.unit(d + f * 0.5 * math.sin(k)), turned(d, f * math.cos(b) + s * math.sin(b)), (11, 5, 15), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    clays(w)
    houses(w)
    guns(w)
    grass(w)
    core(w)
    air.fill(w, "feather", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "person", "gun", "pigeon", "shot", "burst", "clay", "streak", "spring", "stand", "roof", "house", "bit", "lawn", "grass", "core")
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
    "whole": look(SITES[0] * 1080 - axes(0)[1] * 420, SITES[0] * 420, 104, SITES[0]),
    "pull": look(off(0, 0.12, -0.58) * 590, flight(0, 1, 0.45), 104, SITES[0]),
    "burst": look(flight(0, 1, 0.60) - axes(0)[1] * 175 + SITES[0] * 45, flight(0, 1, 0.60), 104, SITES[0]),
    "along": look(flight(1, 1, 0.02) + SITES[1] * 34, flight(1, 1, 0.55), 104, SITES[1]),
    "pigeon": look(off(3, HALF * 1.02, 0.24) * 660, off(3, HALF, 0.0) * 640, 104, SITES[3]),
    "far": look(S2 * 1080 + UP * 420, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itiscoming", "cytoplasm": ("Personalbest", "even"), "sky": "Asagreed"}
FLORA = [
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Elephant", "Charge", 2), ("Lion", "Mass", 1), ("Upupa", "Space", 4), ("Scarab", "Mass", 3), ("Zebra", "Charge", 2))]
HIVES = []
