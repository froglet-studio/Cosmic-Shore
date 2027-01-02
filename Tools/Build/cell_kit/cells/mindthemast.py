"""A bridge like a rainbow, made of beams that hold each other up, and a boat that has not taken its mast down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthemast"
SEED = 4118
NAME = "He Has Not Taken the Mast Down"
DESCRIPTION = "A crowded wooden bridge woven out of beams with no post in the river, stalls on both sides of it, and a big boat coming at it sideways while everybody shouts and throws ropes."
ORIGIN = {
    "maker": "a river, and a prisoner who was good at sums",
    "today": "beams that hold each other up, so that nobody else has to",
    "needs": "somebody on the boat who is listening",
}
G0 = 456.0
H = W.frame([0.26, 0.93, 0.26], [0.92, 0.0, 0.40])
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
L, S = X, Z                                                       # L is along the bridge, S is up the river
R = 462.0
N = 13


def arch(t):
    """t from -1 to 1, foot to foot"""
    x = 600 * t
    y = 800 - 392 * abs(t) ** 2.15
    v = W.unit(L - UP * (392 * 2.15 / 600) * abs(t) ** 1.15 * np.sign(t))
    n = UP * v[0] * 0 + np.cross(v, S)
    n = n if n @ UP > 0 else -n
    return L * x + UP * y, n, v


def span(w, t0, t1, z, drop, wide, team, part):
    p, q = arch(t0), arch(t1)
    a, b = p[0] - p[1] * drop + S * z, q[0] - q[1] * drop + S * z
    v = b - a
    n = 2
    w.part = part
    for i in range(n):
        w.plate(a + v * (i + 0.5) / n, S, W.unit(v), (wide, wide, np.linalg.norm(v) / n * 0.96), team)


def bridge(w):
    for i in range(8):                                            # two sets of beams, each one resting on the other
        z = -105 + 30 * i
        T = (-1.0, -0.62, -0.24, 0.24, 0.62, 1.0) if i % 2 else (-0.88, -0.44, 0.0, 0.44, 0.88)
        for a, b in zip(T, T[1:]):
            span(w, a, b, z, 27, 19, C if i % 2 else B, "beam")
    for t in (-0.88, -0.62, -0.44, -0.24, 0.0, 0.24, 0.44, 0.62, 0.88):
        p, n, v = arch(t)
        w.part = "crossbeam"
        for j in range(4):
            w.plate(p - n * 86 + S * (j - 1.5) * 62, n, S, (17, 17, 60), A)
    m_ = 30
    for i in range(m_):
        t = -1 + 2 * (i + 0.5) / m_
        p, n, v = arch(t)
        l = np.linalg.norm(arch(t + 1 / m_)[0] - arch(t - 1 / m_)[0])
        for j in range(5):
            w.part = "deck"
            w.plate(p + S * (j - 2) * 48, n, v, (46, 9, l * 0.95), W.BLUE if (i + j) % 5 else B)
        for m in (-1, 1):
            w.part = "railing"
            w.plate(p + S * m * 121 + n * 34, S, v, (8, 7, l * 0.96), C)
            w.plate(p + S * m * 121 + n * 17, S, n, (8, 7, 27), W.BLUE)
    for i in range(16):                                           # stalls, on both sides, which is not allowed
        t = -0.84 + 0.112 * i
        for m in (-1, 1):
            if m > 0 and abs(t) < 0.16:
                continue
            p, n, v = arch(t + 0.02 * m)
            u = W.unit(n + UP)
            c = p + S * m * 84 + n * 4
            k = i + (m > 0) * 2
            for e in (-1, 1):
                w.part = "stall"
                w.plate(c + v * e * 24 + u * 31, v, u, (6, 6, 58), W.BLUE)
            w.plate(c + u * 23, u, v, (26, 8, 38), W.BLUE)
            w.part = "awning"
            for e in (-1, 1):
                w.plate(c + S * e * 17 + u * 76, W.unit(u + S * e * 0.55), v, (40, 5, 62), (C, A, B, W.BLUE)[k % 4])
            w.part = "goods"
            for j in range(3):
                w.plate(c + u * 35 + v * (j - 1) * 16, u, v, (17, 13, 13), (A, C, B)[(j + k) % 3])
    for k in range(34):                                           # and everybody down the middle
        t = -0.90 + 0.0545 * k
        p, n, v = arch(t)
        u = W.unit(n + UP * 1.3)
        w.part = "person"
        person(w, p + S * (30 * math.sin(2.4 * k)) + n * 6, u, v * (1 if k % 2 else -1) if abs(t) > 0.3 else S, (A, B, C, W.BLUE)[k % 4], (C, W.BLUE, A)[k % 3], (0.4, 2.7) if k % 3 else (2.6, 0.7), 0.56)
    for k in range(9):                                            # they can all see it from up here
        p, n, v = arch(-0.15 + 0.0375 * k)
        w.part = "person"
        person(w, p + S * 104 + n * 6, W.unit(UP + S * 0.35), S, (C, A, B)[k % 3], (B, C, A)[k % 3], (2.6, 2.6) if k % 2 else (0.5, 2.8), 0.64)


def river(d):
    return abs(d @ L) < 0.62 and d @ UP > -0.8


def hull(w, c, u, f, s, LEN, WID, H, col, n=9):
    for i in range(n):
        x = (i - (n - 1) / 2) * LEN / n
        q = 1 - 0.62 * abs(2 * x / LEN) ** 2.4
        lift = 0.30 * H * abs(2 * x / LEN) ** 3
        for m in (-1, 1):
            for h in range(2):
                w.part = "hull"
                w.plate(c + f * x + s * m * WID / 2 * q * (0.78 + 0.22 * h) + u * (H * (0.24 + 0.5 * h) + lift), W.unit(s * m - u * 0.28), f, (H * 0.47, 9, LEN / n * 0.95), col if h else W.BLUE)
        w.part = "deckboat"
        w.plate(c + f * x + u * (H * 0.72 + lift), u, f, (WID * q * 0.86, 8, LEN / n * 0.95), W.BLUE)
    for e in (-1, 1):
        w.part = "hull"
        w.plate(c + f * e * LEN * 0.5 + u * H * 0.74, W.unit(f * e + u * 0.3), s, (H * 0.72, 9, WID * 0.36), col)


def boat(w):
    """She is a bit sideways. That is because of the mast."""
    c = W.unit(UP + S * 0.47) * (R - 8)
    f = W.unit(-S + L * 0.55)
    u = W.unit(UP + S * 0.33)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    hull(w, c, u, f, s, 330, 112, 66, C)
    b = c + f * 34 + u * 50
    v = W.unit(u - f * 0.20)
    for h in range(7):                                            # it is coming down as fast as it can come down
        w.part = "mast"
        w.plate(b + v * (24 + 46 * h), f, v, (17 - h, 17 - h, 45), A)
    tip = b + v * 340
    for m in (-1, 1):
        for g in (-1, 1):
            a = c + f * g * 118 + s * m * 34 + u * 56
            for j in range(4):
                w.part = "rope"
                w.plate(a + (tip - a) * (j + 0.5) / 4, s, W.unit(tip - a), (5, 5, np.linalg.norm(tip - a) / 4 * 0.94), W.BLUE)
    for i in range(4):                                            # a round roof of mats
        for j in range(5):
            g = math.pi * (j + 0.5) / 5
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "mats"
            w.plate(c - f * (52 + 26 * i) + u * 48 + o * 41, o, f, (25, 7, 25), A if (i + j) % 2 else W.BLUE)
    for k in range(13):
        x = (-140, -30, -14, 4, 12, 30, 44, 60, 72, 92, 108, 122, 136)[k]
        z = 27 * (-1) ** k * (1 - abs(x) / 220)
        up_ = W.unit(u + f * (0.2 if k % 3 else -0.15))
        w.part = "crew"
        person(w, c + f * x + s * z + u * 54, up_, f if k % 3 else W.unit(s * z), (B, A, C, B)[k % 4], (C, B, A)[k % 3], (2.7, 2.5) if k % 2 else (0.5, 2.8), 0.62)
    for m in (-1, 1):                                             # and a rope that somebody has thrown from the top
        a = UP * 806 + S * 126 + L * m * 66
        e = c + f * 100 + u * 100 + s * m * 26
        for j in range(5):
            t0, t1 = j / 5, (j + 1) / 5
            p, q = a + (e - a) * t0 - UP * 60 * math.sin(math.pi * t0), a + (e - a) * t1 - UP * 60 * math.sin(math.pi * t1)
            w.part = "rope"
            w.plate((p + q) / 2, S, W.unit(q - p), (6, 6, np.linalg.norm(q - p) * 0.94), C)


def town(w):
    SEEN.clear()
    boat(w)
    for k, (a, x) in enumerate(((0.95, 0.20), (1.35, -0.28), (1.85, 0.16), (-0.75, -0.18), (-1.2, 0.26), (-1.7, -0.12))):
        d = W.unit(UP * math.cos(a) + S * math.sin(a) + L * x)
        f = turned(d, -(S * math.cos(a) - UP * math.sin(a)) + L * 0.2 * (-1) ** k)
        s = np.cross(d, f)
        hull(w, d * (R - 6), d, f, s, 200, 74, 44, (B, C)[k % 2], 6)
        for i in range(2):
            for j in range(4):
                g = math.pi * (j + 0.5) / 4
                o = s * math.cos(g) + d * math.sin(g)
                w.part = "mats"
                w.plate(d * (R + 26) - f * (18 - 32 * i) + o * 29, o, f, (24, 6, 30), A if (i + j) % 2 else W.BLUE)
        person(w, d * (R + 28) - f * 72, d, f, (A, B)[k % 2], C, (2.7, 0.6), 0.66)
    for k in range(60):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = L * z + (S * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(d @ L) < 0.70 or (abs(d @ S) < 0.32 and d @ UP > 0) or any(d @ g > math.cos(0.215) for g in SEEN):
            continue
        SEEN.append(d)
        house(w, d, len(SEEN))

    def paint(d, i, h):
        if river(d):
            return ("water", A if (i + h) % 6 else W.BLUE, False, 0)
        return ("bank", (W.BLUE, B, W.BLUE, C)[(i // 2 + h // 2) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - (14 if river(d) else 2), 46, paint)


SEEN = []


def house(w, d, k):
    """The corners of the roofs all turn up."""
    f = turned(d, -L * np.sign(d @ L))
    s = np.cross(d, f)
    c = d * (R + 1)
    n = 1 + k % 2
    for h in range(n):
        b = c + d * 74 * h
        g = 1 - 0.22 * h
        for m in (-1, 1):
            w.part = "wall"
            w.plate(b + f * m * 32 * g + d * 24, f, s, (46, 7, 80 * g), W.BLUE if k % 3 else B)
            w.plate(b + s * m * 43 * g + d * 24, s, f, (46, 7, 56 * g), W.BLUE if k % 3 else B)
            w.part = "eave"
            w.plate(b + f * m * 31 * g + d * 60, W.unit(d + f * m * 0.62), s, (50, 7, 106 * g), C if k % 2 else B if k % 3 else A)
            for e in (-1, 1):
                w.plate(b + f * m * 54 * g + s * e * 72 * g + d * 60, W.unit(d - s * e * 0.7), W.unit(s * e + d * 0.7), (17, 6, 27), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bridge(w)
    town(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "awning", "goods", "person", "railing", "stall", "crew", "rope", "mast", "mats", "hull", "deckboat", "deck", "beam", "crossbeam", "eave", "wall", "water", "bank", "core")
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
    "whole": look(S * 900 + UP * 720 + L * 200, UP * 600, 104, UP),
    "mast": look(S * 520 + UP * 590 - L * 150, UP * 680 + S * 40, 104, UP),
    "top": look(L * -330 + UP * 850 + S * 10, L * 120 + UP * 790, 104, UP),
    "under": look(S * -250 + UP * 545 - L * 60, UP * 660 + S * 150, 104, UP),
    "beams": look(L * 300 + UP * 535 + S * -90, L * -200 + UP * 740 + S * 20, 104, UP),
    "far": look(L * 780 + S * 640 + UP * 700, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Dinghies", "cytoplasm": ("Treasurefleet", "layers"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Space", 4), ("Gerris", "Charge", 4), ("Matamata", "Time", 4), ("Gharial", "Mass", 2), ("Triops", "Space", 4))]
HIVES = []
