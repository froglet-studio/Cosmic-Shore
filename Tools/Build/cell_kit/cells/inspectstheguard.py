"""A penguin inspecting the soldiers, with everybody standing very straight.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "inspectstheguard"
SEED = 4144
NAME = "He Has Been Promoted Again"
DESCRIPTION = "Whenever the soldiers come to the city they go to the zoo, and they stand in a long line in their best uniforms, and a penguin walks past and looks at them. He is a colonel. He started at the bottom, like anybody. He takes his time over it, and he stops at the ones with dirty buttons. He has been a sergeant and a knight and now there is a band. The other penguins have come to the edge of the pool to see. Go down the line behind him, between the boots and the drums, and stand up straight."
ORIGIN = {
    "maker": "a zoo, on the day the soldiers come",
    "today": "fifty soldiers, who have been polishing since four o'clock",
    "needs": "a penguin. He is a colonel",
}
G0 = 456.0
H = W.frame([0.24, 0.95, 0.20], [0.91, 0.04, -0.41])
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
R = 466.0


def on(x, z, h=0.0):
    r = math.hypot(x, z)
    a = math.atan2(z, x)
    d = UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
    return d * (R + h), d


def soldier(w, p, u, f, k, K=1.22):
    s = np.cross(u, f)
    for m in (-1, 1):
        w.part = "boot"
        w.plate(p + s * m * 9 * K + u * 15 * K + f * 2, s, u, (13 * K, 14 * K, 28 * K), B)
    w.part = "tunic"
    w.plate(p + u * 48 * K, f, u, (34 * K, 23 * K, 37 * K), C)
    for m in (-1, 1):
        w.plate(p + u * 46 * K + s * m * 24 * K, s, u, (11 * K, 13 * K, 40 * K), C)
    w.part = "belt"
    w.plate(p + u * 47 * K + f * 13 * K, f, W.unit(u + s * 0.6), (8 * K, 4 * K, 40 * K), W.BLUE)
    w.plate(p + u * 77 * K, f, u, (18 * K, 18 * K, 17 * K), W.BLUE)
    w.part = "cap"
    w.plate(p + u * 91 * K, u, f, (25 * K, 9 * K, 31 * K), B)
    w.plate(p + u * 103 * K, f, u, (23 * K, 23 * K, 13 * K), B)
    w.plate(p + u * 121 * K + s * 10 * K, s, u, (7 * K, 13 * K, 29 * K), A)
    w.part = "rifle"
    w.plate(p + u * 72 * K - s * 21 * K + f * 6 * K, f, W.unit(u - f * 0.08), (6 * K, 6 * K, 78 * K), A)


def penguin(w, p, u, f, K, rank):
    """he always looks as if he has got his best coat on, because he has"""
    s = np.cross(u, f)
    w.part = "penguin"
    for h in range(4):
        r = (23, 28, 25, 17)[h]
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(p + u * (19 + 27 * h) * K + o * r * K, W.unit(o + u * (0.35 if h == 3 else -0.1 if h == 0 else 0.1)), u, (math.tau * r / 8 * 0.90 * K, 8 * K, 26 * K), W.BLUE if j in (0, 7) else B)
    w.plate(p + u * 122 * K, f, u, (28 * K, 28 * K, 25 * K), B)
    w.plate(p + u * 122 * K + f * 28 * K, u, f, (10 * K, 8 * K, 27 * K), C)
    for m in (-1, 1):
        w.plate(p + u * 121 * K + s * m * 16 * K + f * 2 * K, s, u, (14 * K, 5 * K, 17 * K), A)
        w.plate(p + s * m * 34 * K + u * (66 if rank else 72) * K, W.unit(s * m + u * (0.3 if rank else 0.8)), W.unit(u - s * m * (0.3 if rank else 0.9)), (20 * K, 7 * K, 60 * K), B)
        w.plate(p + s * m * 14 * K + f * 13 * K + u * 4 * K, u, f, (18 * K, 8 * K, 28 * K), C)
    if rank:
        w.part = "medal"
        for i in range(3):
            w.plate(p + f * 33 * K + u * (84 - 2 * i) * K + s * (i - 1) * 13 * K, f, u, (10 * K, 6 * K, 15 * K), (A, C, A)[i])
        for m in (-1, 1):
            w.plate(p + s * m * 25 * K + u * 105 * K, u, s, (22 * K, 7 * K, 20 * K), A)


def parade(w):
    n = 23
    for i in range(n):
        x = -1.12 + 2.24 * i / (n - 1)
        for m in (-1, 1):
            p, d = on(x, m * 0.19)
            f = turned(d, S * -m)
            soldier(w, p + d * 7, d, f, i)
    p, d = on(-0.10, 0.0)
    penguin(w, p + d * 8, d, W.unit(turned(d, F) + turned(d, S) * 0.18), 1.22, True)
    for i, z in enumerate((-0.050, 0.050)):                       # and somebody to write it down
        p, d = on(-0.42 - 0.12 * i, z)
        w.part = "officer"
        person(w, p + d * 7, d, turned(d, F), W.BLUE, A, ((1.6, 1.1), (0.5, 2.6))[i], 1.06)
        if i == 0:
            w.plate(p + d * 62 + turned(d, F) * 34, W.unit(d + turned(d, F) * -0.4), F, (29, 5, 36), A)
    for i in range(31):
        x = -1.22 + 2.44 * i / 30
        for j in range(3):
            p, d = on(x, (j - 1) * 0.095)
            w.part = "carpet"
            w.plate(p + d * 3, d, turned(d, F), (42, 9, 36), A if j == 1 else W.BLUE)
    for i in range(14):                                           # flags, for the look of it
        p, d = on(-1.13 + 2.26 * (i // 2) / 6, (0.335 if i % 2 else -0.335))
        f = turned(d, F)
        w.part = "flag"
        for h in range(5):
            w.plate(p + d * (20 + 40 * h), f, d, (8, 8, 38), W.BLUE)
        for h in range(3):
            w.plate(p + d * (188 - 21 * h) + f * 37, W.unit(np.cross(d, f) + f * 0.2 * (-1) ** h), f, (19, 5, 66), (C, W.BLUE, B)[h])


def band(w):
    for k in range(18):
        i, j = k % 6, k // 6
        p, d = on(0.93 + 0.115 * j + 0.42, (i - 2.5) * 0.115)
        f = turned(d, -F)
        s = np.cross(d, f)
        c = p + d * 7
        w.part = "bandsman"
        person(w, c, d, f, B, C, (1.5, 1.5), 0.88)
        if j == 0:                                                # trombones in front, for safety
            w.part = "brass"
            w.plate(c + f * 48 + d * 74 + s * 9, s, f, (13, 5, 82), A)
            w.plate(c + f * 23 + d * 76 + s * 9, f, d, (27, 9, 27), A)
        elif j == 1:
            w.part = "drum"
            for t in range(6):
                g = math.tau * t / 6
                o = f * math.cos(g) + d * math.sin(g)
                w.plate(c + f * 37 + d * 48 + o * 25, o, s, (25, 6, 32), C if i % 2 else W.BLUE)
        else:
            w.part = "brass"
            for t in range(5):
                g = math.tau * t / 5
                o = s * math.cos(g) + d * math.sin(g)
                w.plate(c + d * 118 + f * 9 + o * 21, W.unit(o - f * 0.6), W.unit(f + o * 0.6), (24, 6, 26), A)
            w.plate(c + d * 91 - f * 6, f, d, (12, 12, 36), A)
    p, d = on(1.18, 0.0)
    w.part = "bandsman"
    person(w, p + d * 7, d, turned(d, F), W.BLUE, C, (2.4, 1.9), 1.0)
    w.part = "brass"
    w.plate(p + d * 122 + S * 30, F, W.unit(d + S * 0.3), (8, 8, 88), A)


def pool(w):
    """the others have come out to look, and one of them is on the slide"""
    for i in range(7):
        for j in range(4):
            p, d = on(-0.62 + 0.20 * i, 0.60 + 0.155 * j)
            if (i in (0, 6)) and j in (0, 3):
                continue
            w.part = "pool"
            w.plate(p + d * 4, d, turned(d, F), (69, 9, 88), A)
    for k in range(13):
        x = -0.70 + 1.42 * k / 12
        p, d = on(x, 0.485)
        w.part = "kerb"
        w.plate(p + d * 11, d, turned(d, F), (30, 21, 52), W.BLUE)
        penguin(w, p + d * 22, d, turned(d, W.unit(-S + F * 0.3 * math.sin(3 * k))), 0.54 + 0.07 * (k % 3), False)
    for i in range(7):
        p, d = on(0.0 + 0.055 * i, 0.94 - 0.012 * i ** 1.4)
        w.part = "slide"
        w.plate(p + d * (150 - 21 * i), W.unit(d + turned(d, F) * 0.8), turned(d, S), (32, 9, 46), W.BLUE if i % 2 else C)
        w.plate(p + d * (72 - 10 * i), S, d, (15, 15, 132 - 20 * i), B) if i % 2 == 0 and i < 6 else None
    p, d = on(0.045, 0.94)
    penguin(w, p + d * 150, d, turned(d, F), 0.52, False)


def zoo(w):
    SEEN.clear()
    for k in range(290):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        r = math.acos(max(-1, min(1, z)))
        x, y = r * math.cos(a), r * math.sin(a)
        if abs(y) < 0.44 and -1.36 < x < 1.92 or -0.86 < x < 0.86 and 0.40 < y < 1.26 or any(d @ q > math.cos(0.205) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if n % 3 == 0:                                            # something is in there, but it is asleep
            for j in range(10):
                g = math.tau * j / 10
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "cage"
                w.plate(c + o * 46 + d * 46, o, d, (7, 7, 88), W.BLUE)
                w.plate(c + o * 25 + d * 103, W.unit(d + o * 0.6), o, (7, 7, 52), W.BLUE)
            w.plate(c + d * 122, f, d, (17, 17, 17), C)
            w.part = "beast"
            w.plate(c + d * 25, d, f, (33, 31, 52), (C, A, B)[n // 3 % 3])
            w.plate(c + d * 29 + f * 27, d, f, (19, 20, 19), (C, A, B)[n // 3 % 3])
        elif n % 3 == 1:
            for j in range(9):
                g = 2.4 * j
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "tree"
                w.plate(c + d * (62 + 9 * j) + o * (32 - 2.5 * j), W.unit(o + d * 0.4), np.cross(d, o), (31, 8, 34), A if n % 2 else B)
            w.plate(c + d * 24, f, d, (15, 15, 46), W.BLUE)
        else:
            for i in range(3):
                g = 2.1 * i + n
                q = d * (R + 4) + (f * math.cos(g) + s * math.sin(g)) * 38
                w.part = "visitor"
                person(w, q, d, W.unit(turned(d, UP) + s * 0.3 * math.sin(5 * i + n)), (A, B, C, W.BLUE)[(n + i) % 4], (C, A, B)[(n + i) % 3], ((0.6, 2.8), (2.9, 2.9), (0.6, 0.6))[i], 0.66)

    def paint(d, i, h):
        return ("lawn", (W.BLUE, B, W.BLUE, A)[(i // 3 + h // 2) % 4], d @ UP < 0.4 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    parade(w)
    pool(w)
    band(w)
    zoo(w)
    core(w)
    air.fill(w, "drum", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="trumpet")
    land.first(w, "medal", "penguin", "officer", "rifle", "belt", "cap", "boot", "tunic", "brass", "drum", "bandsman", "flag", "slide", "kerb", "visitor", "beast", "cage", "tree", "carpet", "pool", "lawn", "core")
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
    "whole": look(-F * 420 - S * 420 + UP * 960, UP * 480, 104, UP),
    "line": look(on(-0.66, 0.05, 118)[0], on(0.25, -0.02, 62)[0], 104, UP),
    "him": look(on(0.32, 0.03, 60)[0], on(-0.10, 0.0, 86)[0], 104, UP),
    "pool": look(on(0.40, 1.12, 160)[0], on(-0.10, 0.45, 30)[0], 104, UP),
    "band": look(on(0.98, 0.10, 150)[0], on(1.50, 0.0, 50)[0], 104, on(1.2, 0)[1]),
    "far": look(F * 320 + S * 960 + UP * 520, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Crowns", "membrane": "Penguins", "cytoplasm": ("Coronation", "layers"), "sky": "Settingthepace"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Time", 4), ("Paradisaea", "Mass", 4), ("PeacockSpider", "Space", 4), ("Macaw", "Time", 3), ("Parasaurolophus", "Charge", 2))]
HIVES = []
