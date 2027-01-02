"""Animals as big as barns standing about in the fields after the harvest, all made of straw.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wewereleftwiththestraw"
SEED = 4187
NAME = "What Are We Going to Do with All This Straw"
DESCRIPTION = "They had cut all the rice, and there was the straw. It used to go into the mats, but nobody has mats now. So they asked some students, and the students built a frame out of poles, and tied the straw on it in bundles, and it was a gorilla. You can sit in his hand. Now there is a new lot every autumn. There is a crab, and a rhinoceros, and one that was going to be a lion and is probably a dog. When it rains they go dark and smell of tea. By Christmas they have begun to lean. Go in and out between their legs, sit in the gorilla's hand, and go round the pole where the last sheaves are drying."
ORIGIN = {
    "maker": "a rice field, afterwards",
    "today": "some students, and a frame made of poles",
    "needs": "somebody to say what the lion is",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.23], [0.93, 0.02, 0.36])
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


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


TOPS = (0.0, 0.0)


def frame(a, r):
    d = spot(a, r) if r else UP
    f = turned(d, F)
    return d * R, d, f, np.cross(d, f)


def bundle(w, p, q, r0, r1, n, rows, a=C, b=W.BLUE):
    """straw goes on in courses, and a string round every other one"""
    v = W.unit(q - p)
    ref = F if abs(v @ F) < 0.8 else UP
    L = np.linalg.norm(q - p) / rows
    for i in range(rows):
        t = (i + 0.5) / rows
        hoop(w, p + v * L * (i + 0.5), v, ref, r0 * (1 - t) + r1 * t, n, L * 1.02, 11, (a,) if i % 2 == 0 else (a, a, b), 0.22, 0.5 * (i % 2))


def gorilla(w):
    c, u, f, s = frame(0, 0)
    w.part = "straw"
    bundle(w, c + u * 10, c + u * 196 - f * 14, 92, 78, 13, 6)
    bundle(w, c + u * 196 - f * 14, c + u * 236 - f * 6, 74, 44, 11, 1)
    for m in (-1, 1):                                             # he is sitting down
        bundle(w, c + s * m * 62 + u * 34 + f * 30, c + s * m * 98 + u * 74 + f * 138, 40, 32, 8, 4)
        bundle(w, c + s * m * 98 + u * 74 + f * 146, c + s * m * 92 + u * 6 + f * 168, 30, 24, 7, 2)
        w.part = "face"
        w.plate(c + s * m * 90 + u * 10 + f * 196, u, f, (44, 18, 62), B)
        w.part = "straw"
        bundle(w, c + s * m * 84 + u * 196, c + s * m * 146 + u * 116 + f * 40, 34, 29, 8, 3)
    bundle(w, c - s * 146 + u * 112 + f * 44, c - s * 128 + u * 34 + f * 104, 28, 23, 7, 3)
    bundle(w, c + s * 146 + u * 112 + f * 44, c + s * 74 + u * 150 + f * 176, 28, 24, 7, 4)
    h = c + s * 58 + u * 150 + f * 214                            # and you can sit in this one
    w.part = "face"
    w.plate(h, u, f, (74, 13, 66), B)
    for i in range(4):
        w.plate(h + f * 44 + s * (i - 1.5) * 19 + u * 13, W.unit(f - u * 0.6), W.unit(u + f * 0.6), (16, 14, 40), B)
    person(w, h + u * 8 - f * 6, u, f, A, W.BLUE, (2.4, 0.6), 0.5)
    k = c + u * 282 + f * 14
    w.part = "straw"
    for i in range(4):
        hoop(w, k + u * (i - 1.5) * 27, u, f, (52, 58, 52, 34)[i], 9, 27, 11, (C, C, W.BLUE) if i % 2 else (C,), 0.1, 0.5 * (i % 2))
    w.part = "face"
    w.plate(k + f * 62 + u * 14, f, s, (30, 10, 72), B)
    w.plate(k + f * 62 + u * 35, W.unit(f + u * 0.4), s, (16, 20, 84), W.BLUE)
    for i in range(3):
        w.plate(k + f * (76 - 5 * abs(i - 1)) - u * (13 + 15 * (i - 1)), W.unit(f - u * 0.3 * (i - 1)), s, (15, 16, 58 - 10 * abs(i - 1)), B)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(k + f * 70 + u * 15 + s * m * 18, f, s, (13, 8, 14), A)


def crab(w, a, r):
    c, u, f, s = frame(a, r)
    w.part = "straw"
    for h in range(3):
        hoop(w, c + u * (58 + 20 * h), u, f, (92, 78, 44)[h], (14, 12, 8)[h], 34, 11, (C, C, W.BLUE), (0.1, 0.8, 2.0)[h], 0.5 * (h % 2), 1.25)
    for m in (-1, 1):
        for i in range(3):
            x = (i - 1) * 46 - 14
            p = c + s * m * 104 + f * x + u * 58
            q = p + s * m * 46 + u * 30 + f * x * 0.4
            bundle(w, p, q, 12, 10, 5, 2)
            bundle(w, q, q + s * m * 34 - u * 84, 10, 6, 5, 2)
        p = c + s * m * 92 + f * 78 + u * 62
        q = p + s * m * 24 + f * 66 + u * 26
        bundle(w, p, q, 17, 21, 6, 2)
        for e in (-1, 1):                                         # nip
            w.part = "claw"
            for i in range(2):
                w.plate(q + f * (28 + 30 * i) + u * 14 + s * e * (24 - 9 * i), W.unit(s * e + f * 0.4 * i), W.unit(f - s * e * 0.4 * i), (30 - 8 * i, 14, 34), B)
        w.part = "eye"
        w.plate(c + f * 98 + s * m * 26 + u * 96, f, u, (13, 13, 40), W.BLUE)
        w.plate(c + f * 98 + s * m * 26 + u * 122, f, u, (18, 18, 18), A)


def beast(w, a, r, kind):
    c, u, f, s = frame(a, r)
    hh = (104, 122, 96)[kind]
    w.part = "straw"
    bundle(w, c - f * 104 + u * hh, c + f * 78 + u * (hh + 8), 56, 66, 11, 5)
    for i in (-1, 1):
        for m in (-1, 1):
            bundle(w, c + f * (i * 74 - 8) + s * m * 36 + u * (hh - 34), c + f * (i * 74 - 8) + s * m * 40 + u * 6, 25, 21, 6, 2)
    q = c + f * 128 + u * (hh + (12, 52, 34)[kind])
    if kind == 0:                                                 # a rhinoceros
        bundle(w, c + f * 80 + u * (hh + 6), c + f * 176 + u * (hh - 18), 50, 30, 9, 3)
        for i, (x, z) in enumerate(((176, 60), (136, 34))):
            for j in range(3 - i):
                w.part = "horn"
                w.plate(c + f * (x + 5 * j) + u * (hh + 16 + 28 * j), f, W.unit(u + f * 0.2), (27 - 8 * j, 24 - 7 * j, 30), W.BLUE)
        q = c + f * 146 + u * hh
        for m in (-1, 1):
            w.part = "horn"
            w.plate(c + f * 96 + s * m * 34 + u * (hh + 62), f, W.unit(u + s * m * 0.4), (22, 8, 34), B)
            w.part = "eye"
            w.plate(q + s * m * 40 + u * 12, s, f, (13, 8, 13), A)
    elif kind == 1:                                               # going to be a lion. Probably a dog
        for h in range(2):
            for j in range(12):
                g = math.tau * (j + 0.5 * h) / 12
                o = u * math.cos(g) + s * math.sin(g)
                w.part = "mane"
                w.plate(q - f * (20 - 14 * h) + o * (62 - 8 * h), W.unit(f + o * 0.5), o, (25, 9, 50), B if h else C)
        w.part = "straw"
        hoop(w, q + f * 14, f, u, 38, 8, 40, 11, (C, C, W.BLUE), 0.3)
        hoop(w, q + f * 50 - u * 12, f, u, 21, 6, 38, 10, (C,), 0.2)
        w.part = "eye"
        w.plate(q + f * 74 - u * 6, f, s, (18, 12, 24), B)
        w.plate(q + f * 60 - u * 40, W.unit(f - u * 0.5), W.unit(u - f * 0.3), (18, 6, 34), A)
        for m in (-1, 1):
            w.plate(q + f * 40 + u * 15 + s * m * 18, f, s, (14, 10, 13), A)
        for i in range(4):
            w.part = "mane"
            v = W.unit(u - f * (0.9 - 0.35 * i))
            w.plate(c - f * (128 + 13 * i) + u * (hh + 20 + 27 * i), s, v, (13, 13, 33), C if i < 3 else B)
    else:                                                         # and a mammoth, more or less
        w.part = "straw"
        for h in range(3):
            hoop(w, q + u * (h - 1) * 30, u, f, (46, 52, 38)[h], 8, 30, 11, (C, C, W.BLUE), 0.1, 0.5 * (h % 2))
        p = q + f * 48 - u * 20
        for i in range(5):
            v = W.unit(-u + f * (0.35 + 0.0 * i) if i < 3 else -u * 0.2 + f)
            w.part = "straw"
            hoop(w, p + v * 15, v, s, 17 - 2 * i, 5, 32, 8, (C,))
            p = p + v * 31
        for m in (-1, 1):
            z = q + f * 40 - u * 30 + s * m * 28
            for i in range(4):
                v = W.unit(f * (0.6 + 0.25 * i) + u * (0.55 * i - 0.8) + s * m * (0.5 - 0.35 * i))
                w.part = "horn"
                w.plate(z + v * 17, W.unit(np.cross(v, s)), v, (14 - 2 * i, 13 - 2 * i, 36), W.BLUE)
                z = z + v * 35
            w.part = "mane"
            w.plate(q + s * m * 60 - f * 8, W.unit(s * m + f * 0.5), u, (50, 9, 66), B)
            w.part = "eye"
            w.plate(q + f * 50 + s * m * 24 + u * 10, f, s, (12, 8, 12), A)


def animals(w):
    gorilla(w)
    crab(w, 0.55, 1.16)
    beast(w, 2.05, 1.12, 0)
    beast(w, 3.60, 1.12, 1)
    beast(w, 5.10, 1.16, 2)
    crab(w, 1.3, 2.10)
    beast(w, 2.9, 2.14, 2)
    beast(w, 4.4, 2.10, 0)
    beast(w, 5.95, 2.14, 1)


def fields(w):
    keep = [UP] + [spot(a, r) for a, r in ((0.55, 1.16), (2.05, 1.12), (3.60, 1.12), (5.10, 1.16), (1.3, 2.10), (2.9, 2.14), (4.4, 2.10), (5.95, 2.14))]
    SEEN.clear()
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if any(d @ q > math.cos(0.45) for q in keep) or any(d @ q > math.cos(0.185) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        if n % 3:                                                 # the last sheaves, drying on a pole
            for h in range(4):
                for j in range(5):
                    g = math.tau * (j + 0.5 * h) / 5
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "sheaf"
                    w.plate(d * (R + 26 + 27 * h) + o * 17, W.unit(o + d * 0.35), W.unit(d - o * 0.35), (22, 7, 33), A)
            w.plate(d * (R + 146), f, d, (7, 7, 34), W.BLUE)
        else:
            person(w, d * (R + 3), d, f, (B, A)[n % 2], W.BLUE, ((0.6, 2.6), (0.6, 0.6))[n % 2], 0.62)

    def paint(d, i, h):
        z = d @ UP
        return ("stubble", (B, W.BLUE, B, W.BLUE)[h % 4] if i % 7 else A, z < 0.6 and (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda d: R - 8, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    animals(w)
    fields(w)
    core(w)
    air.fill(w, "broom", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pumpkin")
    land.first(w, "eye", "face", "claw", "horn", "mane", "straw", "sheaf", "stubble", "core")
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
    "whole": look(F * 960 + S * 260 + UP * 740, UP * 600, 104, UP),
    "gorilla": look(P(420, 40, 170), P(0, 0, 175), 104, UP),
    "hand": look(P(170, 190, 260), P(214, 40, 165), 104, UP),
    "legs": look(spot(3.60, 1.02) * 600, spot(3.60, 1.55) * 520, 104, spot(3.6, 1.0)),
    "crab": look(spot(0.10, 1.05) * 690, spot(0.55, 1.18) * 540, 104, spot(0.3, 0.9)),
    "far": look(-F * 900 - S * 420 + UP * 620, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Cattle", "membrane": "Harvesthome", "cytoplasm": ("Threshing", "clumps"), "sky": "Scarecrows"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Space", 4), ("Remora", "Charge", 4), ("Pagurus", "Mass", 4), ("SlipperLobster", "Time", 4), ("Meleagris", "Mass", 4))]
HIVES = []
