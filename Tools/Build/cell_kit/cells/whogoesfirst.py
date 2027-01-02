"""A swing hung from a tree house on the very edge of a cliff, that goes out over nothing at all.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whogoesfirst"
SEED = 4188
NAME = "Hold On Till It Comes Back"
DESCRIPTION = "There is a hut in a tree, for a man who watches the mountain in case it goes off. He got bored, so he put a swing on it. It is a plank and two ropes. You sit down, and somebody pulls you back as far as the fence, and lets go, and then the hill is not there any more. There are clouds, and they are underneath your feet. There is a whole other mountain, with smoke coming out of the top. For a moment you do not weigh anything. Then it comes back, and the man says next please, and there is a queue all down the path. Go out with the swing, let go at the far end, and look back at the tree."
ORIGIN = {
    "maker": "the edge of everything, and a tree",
    "today": "a plank, two ropes, and a man who was bored",
    "needs": "the next person in the queue",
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


EDGE = 262.0                                                      # how high up it is
PIVOT = P(34, 0, EDGE + 262)
ROPE = 262.0
OUT = 1.12


def cliff(w):
    for h in range(6):
        for j in range(11):
            z = (j - 5) * 54
            x = -6 + 16 * math.sin(1.7 * h + 2.1 * j) - 0.0011 * z * z
            n = W.unit(F + S * 0.25 * math.sin(2.3 * j + h) + UP * 0.14 * math.sin(3 * h + j))
            w.part = "cliff"
            w.plate(P(x, z, 8 + 44 * h - z * z / 1500), n, W.unit(S - n * (S @ n)), (42, 28, 53), (B, C, W.BLUE, B)[(h + j // 3) % 4])
    for i in range(7):                                            # grass on the top, and then no grass
        for j in range(11):
            x, z = -30 - 52 * i, (j - 5) * 54
            w.part = "grass"
            w.plate(P(x - 0.0011 * z * z, z, EDGE - (z * z + 0.35 * x * x) / 1500), W.unit(UP + S * z / 900 + F * x / 1500), S, (50, 13, 52), A if (i * 3 + j) % 4 else W.BLUE)
            if i == 6:
                for h in range(4):
                    w.part = "cliff"
                    w.plate(P(x - 34 - 0.0011 * z * z, z, EDGE - 40 - 52 * h - (z * z + 0.35 * x * x) / 1500), W.unit(-F + UP * 0.4), S, (52, 20, 53), (B, W.BLUE, C)[(h + j) % 3])


def tree(w):
    p = P(-92, -14, EDGE)
    for h in range(6):
        w.part = "trunk"
        hoop(w, p + UP * (22 + 43 * h) + F * 5 * h, W.unit(UP + F * 0.12), F, 25 - 1.6 * h, 6, 43, 9, (B, W.BLUE), 0.0, 0.5 * (h % 2))
    c = P(-74, 0, EDGE + 172)                                     # he is watching the mountain
    for i in range(4):
        w.part = "floor"
        w.plate(c + S * (i - 1.5) * 38, UP, F, (35, 9, 150), W.BLUE)
    for m in (-1, 1):
        for h in range(2):
            w.part = "hut"
            w.plate(c + S * m * 64 + UP * (22 + 34 * h), S, F, (32, 8, 116), C)
            if h or m > 0:
                w.plate(c - F * 56 + S * m * 32 + UP * (22 + 34 * h), F, S, (32, 8, 60), C)
        w.plate(c + UP * 94 + S * m * 37, W.unit(UP + S * m * 0.62), F, (88, 9, 150), W.BLUE)
    person(w, c + F * 40 + UP * 5, UP, F, A, W.BLUE, (0.6, 1.4), 0.62)
    for i in range(7):                                            # and a ladder
        w.part = "floor"
        w.plate(P(-152 + 8 * i, 34, EDGE + 14 + 24 * i), W.unit(UP + F * 0.2), S, (9, 6, 40), W.BLUE)
    w.part = "limb"
    stick(w, P(-80, 0, EDGE + 262), PIVOT + F * 22, 26, 24, B)
    stick(w, P(-80, 0, EDGE + 172 + 88), P(-36, 0, EDGE + 262), 16, 16, B, 0.6)
    for m in (-1, 1):
        stick(w, PIVOT - S * m * 52, PIVOT, 13, 13, B, 0.8)
    for k in range(30):                                           # leaves
        a = 2.4 * k
        r = 34 + 21 * math.sqrt(k)
        q = P(-86, 0, EDGE + 318 + 34 * math.cos(1.3 * k)) + F * math.cos(a) * r + S * math.sin(a) * r
        for j in range(4):
            g = math.tau * j / 4 + k
            o = W.unit(F * math.cos(g) + S * math.sin(g) + UP * 0.6)
            w.part = "leaf"
            w.plate(q + o * 17, o, W.unit(np.cross(UP, o)), (34, 7, 36), A if k % 3 else B)


def swing(w):
    v = F * math.sin(OUT) - UP * math.cos(OUT)                    # the hill is not there any more
    o = F * math.cos(OUT) + UP * math.sin(OUT)
    for m in (-1, 1):
        for i in range(6):
            w.part = "rope"
            w.plate(PIVOT + S * m * 33 + v * ROPE * (i + 0.5) / 6, S, v, (6, 6, ROPE / 6 * 0.98), W.BLUE)
    c = PIVOT + v * (ROPE + 6)
    w.part = "seat"
    w.plate(c, v, S, (36, 9, 92), C)
    w.part = "rider"
    w.plate(c - v * 34 - o * 4, o, v, (32, 22, 50), A)
    w.plate(c - v * 72 - o * 4, o, v, (22, 21, 23), W.BLUE)
    w.plate(c - v * 86 - o * 8, W.unit(-v - o * 0.4), S, (22, 9, 30), C)
    for m in (-1, 1):
        w.plate(c - v * 9 + o * 34 + S * m * 11, v, o, (15, 14, 46), W.BLUE)
        w.plate(c - v * 10 + o * 74 + S * m * 13, v, o, (12, 12, 32), W.BLUE)
        w.plate(c - v * 10 + o * 94 + S * m * 13, o, v, (22, 11, 13), C)
        w.plate(c - v * 58 + S * m * 25, o, W.unit(S * m - v * 0.6), (10, 10, 34), W.BLUE)
    for i in range(7):                                            # where it has just been
        t = -0.75 + 0.27 * i
        q = PIVOT + (F * math.sin(t) - UP * math.cos(t)) * (ROPE + 6)
        w.part = "whoosh"
        w.plate(q + S * 60 * (-1) ** i, S, F * math.cos(t) + UP * math.sin(t), (6, 4, 44), W.BLUE)


def queue(w):
    for i in range(15):                                           # next please
        x = -112 - 17 * i if i < 10 else -282 - 20 * (i - 10)
        z = 74 + 52 * math.sin(0.55 * i)
        e = P(x, z, EDGE + 7 - (z * z + 0.35 * x * x) / 1500)
        person(w, e, UP, W.unit(F - S * 0.5 * math.cos(0.55 * i)), (C, A, B)[i % 3], (A, W.BLUE, C)[i % 3], ((0.6, 0.6), (0.6, 1.4), (2.4, 2.4))[i % 3], 0.6)
    for i in range(9):
        w.part = "fence"
        x = -20 - 0 * i
        z = 86 + 24 * i
        w.plate(P(x - 0.0011 * z * z, z, EDGE + 26 - z * z / 1500), F, UP, (8, 8, 40), W.BLUE)
        w.plate(P(x - 0.0011 * z * z, -z, EDGE + 26 - z * z / 1500), F, UP, (8, 8, 40), W.BLUE)


def mountain(w):
    d = spot(0.0, 1.30)                                           # there is a whole other mountain
    f = turned(d, UP)
    s = np.cross(d, f)
    for h in range(8):
        r = 196 - 21 * h - 0.4 * h * h
        n = max(8, round(math.tau * r / 62))
        w.part = "mountain"
        hoop(w, d * (R + 12 + 38 * h - 0.06 * max(0, r - 90)), d, f, r, n, 45, 17, (B, B, W.BLUE) if h < 6 else (C,), 0.75, 0.5 * (h % 2))
    for h in range(6):
        w.part = "smoke"
        for j in range(5):
            g = math.tau * j / 5 + h
            o = f * math.cos(g) + s * math.sin(g)
            r = 15 + 9 * h
            w.plate(d * (R + 334 + 38 * h) + f * (5 * h * h) + o * r, W.unit(o + d * 0.3 * (-1) ** j), W.unit(np.cross(d, o)), (36, 13, r * 1.2), W.BLUE if j % 2 else A)
    for k in range(30):                                           # clouds, underneath your feet
        a = -1.15 + 2.3 * ((k * 0.618) % 1.0)
        r = 0.42 + 0.60 * ((k * 0.414) % 1.0)
        e = spot(a, r)
        if e @ d > math.cos(0.42) or (e * 600) @ F < 90:
            continue
        g = turned(e, UP)
        t = np.cross(e, g)
        for i in range(4):
            w.part = "cloud"
            w.plate(e * (R + 74 + 10 * (i % 2)) + t * (i - 1.5) * 29, W.unit(e + t * 0.3 * (i - 1.5)), g, (31, 18, 46 - 9 * abs(i - 1.5)), W.BLUE)


def forest(w):
    SEEN.clear()
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.66 and d @ F < 0.2 or d @ spot(0.0, 1.30) > math.cos(0.50) or z > 0.9 or any(d @ q > math.cos(0.175) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        for h in range(2):
            r = 31 - 9 * h
            for j in range(5):
                g = math.tau * (j + 0.5 * h) / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "wood"
                w.plate(d * (R + 26 + 26 * h) + o * r, W.unit(o + d * (0.4 + 0.7 * h)), W.unit(np.cross(d, o)), (31, 8, r * 1.2), (A, B, C)[n % 3])

    def paint(d, i, h):
        return ("floor", (B, W.BLUE, A, W.BLUE)[(i // 2 + h) % 4], d @ UP < 0.5 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    swing(w)
    tree(w)
    queue(w)
    cliff(w)
    mountain(w)
    forest(w)
    core(w)
    air.fill(w, "tree", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "rider", "rope", "seat", "whoosh", "man", "fence", "hut", "floor", "limb", "leaf", "trunk", "grass", "cliff", "smoke", "cloud", "mountain", "wood", "floor", "core")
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
    "whole": look(F * 620 + S * 880 + UP * 720, UP * 640 + F * 60, 104, UP),
    "behind": look(P(-60, 6, EDGE + 96), P(300, 0, EDGE + 120), 104, UP),
    "rider": look(P(330, 160, EDGE + 110), P(190, 0, EDGE + 150), 104, UP),
    "below": look(P(250, -110, 70), P(120, 0, EDGE + 170), 104, UP),
    "back": look(PIVOT + F * 420 - UP * 60, P(-60, 0, EDGE + 90), 104, UP),
    "far": look(-F * 860 - S * 560 + UP * 640, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Swings", "membrane": "Doorwasopen", "cytoplasm": ("Oakfall", "streams"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Time", 3), ("Manis", "Charge", 4), ("Hobby", "Time", 3), ("Badger", "Mass", 4), ("Tyrannosaurus", "Space", 2))]
HIVES = []
