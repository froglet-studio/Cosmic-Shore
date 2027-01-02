"""A valley of tall stone chimneys, each with a black stone hat on, that people have dug their houses into.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everyonewithahaton"
SEED = 4198
NAME = "Every One of Them Has Got Its Hat On"
DESCRIPTION = "A volcano put it all down, first the soft sort and then a lid of the hard sort. Then it rained for a few million years. Wherever there was a bit of lid left it kept the rain off, so there is a tall stalk with a hat on, and there are thousands of them. You can dig it with a spoon. So somebody did, and put in a door, and a shelf, and then a bedroom for his mother, and when they had a baby they dug a bit further in. There are little square holes at the top for the pigeons, painted round the edges, because pigeons like red. The kitchen is always cool. If the hat ever falls off, they have to move. Slalom in and out between the stalks, go in at somebody's front door, up the stairs, and out where the pigeons live."
ORIGIN = {
    "maker": "ash, a lid, and a lot of rain",
    "today": "rock that you can dig with a spoon",
    "needs": "one more bedroom",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


def rise(d):
    a = math.atan2(d @ S, d @ F)
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R - 6 + 22 * math.sin(3 * a + 4 * r) + 14 * math.sin(7 * r - 2 * a)


def lean(d, n):
    f = turned(d, F if abs(d @ F) < 0.8 else S)
    return W.unit(d + 0.07 * math.sin(2.1 * n) * f + 0.07 * math.cos(1.3 * n) * np.cross(d, f))


def door(w, c, o, u, big, col):
    """and somebody's front step"""
    t = np.cross(u, o)
    for m in (-1, 1):
        w.part = "door"
        w.plate(c + t * m * 15 * big + u * 20 * big, o, u, (7 * big, 9, 40 * big), col)
    w.plate(c + u * 43 * big, o, t, (8 * big, 9, 36 * big), col)
    w.plate(c - u * 3 + o * 9 * big, u, t, (20 * big, 6, 36 * big), W.BLUE)


def stalk(w, d, k, n, col):
    u = lean(d, n)
    f = turned(u, F if abs(u @ F) < 0.8 else S)
    s = np.cross(u, f)
    c = d * (rise(d) - 6)
    rows = 5 + n % 3
    tall = (150 + 38 * (n % 4)) * k
    for h in range(rows):
        t = (h + 0.5) / rows
        r = (45 * (1 - t) ** 0.8 + 13) * k * (1 + 0.05 * math.sin(5 * h + n))
        m = max(5, round(math.tau * r / 34))
        w.part = "stalk"
        hoop(w, c + u * tall * t, u, f, r, m, tall / rows * 0.95, 10, (col,), 0.27, 0.5 * (h % 2))
    w.part = "hat"                                                # it kept the rain off
    q = c + u * (tall + 11)
    hoop(w, q, u, f, 24 * k, 7, 22, 25 * k, (B,), 0.25, 0.13 * n)
    w.plate(q + u * 20 + f * 3, W.unit(u + 0.2 * f * math.sin(n)), s, (31 * k, 17, 31 * k), B)
    g = 1.9 * n
    for z in range(1 + n % 3):                                    # a door, and a shelf, and a bedroom for his mother
        a = g + 1.3 * z
        o = f * math.cos(a) + s * math.sin(a)
        t = (0.05, 0.36, 0.60)[z]
        r = (45 * (1 - t) ** 0.8 + 21) * k
        door(w, c + u * (tall * t + 7) + o * r, W.unit(o + u * 0.2), u, 1.0 - 0.17 * z, A)
        if z == 0 and n % 2 == 0:
            e = W.unit(c + o * (r + 42))
            person(w, e * (rise(e) + 5), e, turned(e, o), (W.BLUE, A)[n % 4 == 0], B, ((0.5, 0.5), (0.5, 2.4))[n % 4 == 0], 0.62)
    if n % 3 == 0:                                                # and the pigeons, who like red
        a = g + 3.3
        o = f * math.cos(a) + s * math.sin(a)
        for i in range(4):
            r = (45 * 0.36 ** 0.8 + 21) * k
            w.part = "door"
            w.plate(c + u * (tall * (0.60 + 0.07 * (i // 2))) + (o + np.cross(u, o) * (0.45 * (i % 2) - 0.22)) * r, o, u, (9, 6, 9), A)
        p = c + u * tall * 0.86 + o * (70 + 11 * (n % 4)) * k
        for i in range(3):
            e = p + np.cross(u, o) * 27 * (i - 1) + u * 14 * (i % 2)
            w.part = "pigeon"
            w.plate(e, u, o, (9, 7, 19), W.BLUE)
            for m in (-1, 1):
                w.plate(e + np.cross(u, o) * m * 13, W.unit(u - np.cross(u, o) * m * 0.7), np.cross(u, o), (12, 4, 17), A)


def halls(w):
    """these ones you can fly through"""
    for n, (a, r) in enumerate(((0.0, 0.0), (0.7, 0.98), (2.9, 1.02), (4.8, 1.1), (1.8, 2.1), (4.1, 2.3))):
        d = spot(a, r)
        u = d
        f = turned(d, F if abs(d @ F) < 0.8 else S)
        s = np.cross(u, f)
        c = d * (rise(d) - 4)
        rows = 9
        for h in range(rows):
            t = (h + 0.5) / rows
            q = 104 * (1 - t) ** 0.62 + 27
            m = 16 if h < 6 else 11
            for j in range(m):
                g = math.tau * (j + 0.5 * (h % 2)) / m
                o = f * math.cos(g) + s * math.sin(g)
                if h < 3 and abs(math.sin(g)) < 0.42:             # in at the front, and out at the back
                    continue
                if h in (5, 6) and math.sin(g) > 0.75:            # where the pigeons live
                    continue
                w.part = "stalk"
                w.plate(c + u * 46 * (h + 0.5) + o * q, W.unit(o + u * (0.12 + 0.5 * t * t)), np.cross(u, o), (44, 11, math.tau * q / m * 0.95), W.BLUE if h % 3 else C)
        w.part = "hat"
        hoop(w, c + u * 431, u, f, 37, 9, 26, 38, (B,), 0.25)
        w.plate(c + u * 455, u, f, (48, 19, 48), B)
        for m in (-1, 1):                                         # painted all round
            o = f * m
            for z in (-1, 1):
                for h in range(3):
                    w.part = "door"
                    w.plate(c + o * (108 - 9 * h) + s * z * 53 + u * (24 + 44 * h), o, u, (13, 15, 41), A)
            for j in range(3):
                w.plate(c + o * 84 + s * (j - 1) * 36 + u * (152 - 9 * abs(j - 1)), o, W.unit(s - u * (j - 1) * 0.5), (13, 15, 35), A)
        for j in range(15):                                       # the stairs, round the inside
            g = 0.7 + 0.42 * j
            o = f * math.cos(g) + s * math.sin(g)
            q = 104 * (1 - (0.06 + 0.045 * j)) ** 0.62 + 27 - 25
            if 26 + 17 * j < 120 and abs(math.sin(g)) < 0.5:
                continue
            w.part = "step"
            w.plate(c + o * q + u * (26 + 17 * j), u, o, (22, 7, 30), W.BLUE if j % 2 else B)
        for j in range(3):                                        # tea
            g = 2.1 * j + 1.2
            o = f * math.cos(g) + s * math.sin(g)
            person(w, c + o * 44 + u * 8, u, -o, (B, W.BLUE, A)[j], C, (0.8, 1.3), 0.6)
        w.part = "step"
        w.plate(c + u * 26, u, f, (34, 6, 34), A)


def valley(w):
    AT.clear()
    for a, r in ((0.0, 0.0), (0.7, 0.98), (2.9, 1.02), (4.8, 1.1), (1.8, 2.1), (4.1, 2.3)):
        AT.append((spot(a, r), 0.36))
    n = 0
    for k in range(3000):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if any(math.acos(max(-1.0, min(1.0, d @ q))) < max(t, 0.28) for q, t in AT):
            continue
        AT.append((d, 0.28))
        n += 1
        stalk(w, d, 0.86 + 0.34 * ((n * 0.618) % 1.0), n, (C, W.BLUE, W.BLUE)[n % 3])


AT = []


def washing(w):
    q = [d for d, t in AT if t < 0.3]
    for i in range(0, len(q), 2):
        j = min((k for k in range(len(q)) if k != i), key=lambda k: -(q[k] @ q[i]))
        a, b = q[i] * (R + 118), q[j] * (R + 118)
        v = W.unit(b - a)
        L = np.linalg.norm(b - a)
        u = W.unit(a + b)
        for m in range(3):
            c = a + v * (62 + (L - 124) * (m + 0.5) / 3)
            w.part = "cloth"
            w.plate(c, u, v, (4, 4, (L - 124) / 3 * 0.96), W.BLUE)
            w.plate(c - u * 18, np.cross(u, v), u, (22, 4, 29), (A, B, A)[m] if i % 4 else (B, A, B)[m])


def country(w):
    def paint(d, i, h):
        return ("floor", (W.BLUE, B)[(i // 3 + h) % 4 == 0], (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    halls(w)
    valley(w)
    washing(w)
    country(w)
    core(w)
    air.fill(w, "hat", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, 26, 6, second="balloon")
    land.first(w, "man", "pigeon", "door", "step", "cloth", "hat", "stalk", "floor", "core")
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
    "whole": look(F * 640 + S * 640 + UP * 720, UP * 480, 104, UP),
    "door": look(spot(0.0, 0.50) * 575, UP * 560, 104, UP),
    "inside": look(P(30, 0, 40), P(-20, 30, 260), 104, F),
    "street": look(spot(1.6, 0.75) * 610, spot(1.9, 0.2) * 590, 104, UP),
    "low": look(spot(3.6, 1.35) * 620, spot(3.1, 0.9) * 600, 104, UP),
    "far": look(-F * 860 - S * 560 + UP * 560, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Sittinggiant", "cytoplasm": ("Commuters", "clumps"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pteridophora", "Mass", 4), ("Hobby", "Time", 3), ("Quetzal", "Charge", 4), ("Argusianus", "Space", 4), ("Llama", "Space", 2))]
HIVES = []
