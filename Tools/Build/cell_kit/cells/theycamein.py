"""A giant copper lady half put together, with her head on the ground, one hand up on a scaffold and the rest of her still in boxes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theycamein"
SEED = 3926
NAME = "She Came in Two Hundred and Fourteen Boxes"
DESCRIPTION = "It is a present. It is from another country, and it came on a ship, and the ship nearly sank. There are two hundred and fourteen boxes, and the paper with the instructions has got wet. She is all copper, and no thicker than two pennies, and inside there is an iron ladder with nothing to do except hold her up. That is her foot. They have done up to the knee. Her face is over there, looking at the sky, and the men eat their sandwiches in the shade of her nose. A boy went up inside her arm and waved out of the top, and his mother saw. Nobody has thought about where to put the box with the ear in it. When she is finished she will be able to see the whole harbour, and she will hold up a light, and people a long way out who are cold and feeling sick will see it, and stop talking."
ORIGIN = {
    "maker": "a country that wanted to be friends",
    "today": "a lady in two hundred and fourteen boxes",
    "needs": "the instructions, dried out",
}
G0 = 456.0
H = W.frame([0.08, 0.98, -0.16], [0.98, -0.05, 0.17])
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


HEAD = dirn(0.55, 0.22)
ARM = dirn(3.55, 0.12)
SLATE = dirn(2.1, -0.35)


def axes(d, turn):
    x, y = W.tangent_pair(d)
    f = x * math.cos(turn) + y * math.sin(turn)
    return d, f, np.cross(d, f)


def robe(w):
    """Up to the knee, and an iron ladder that is waiting for the rest."""
    for k in range(4):                                            # the steps she stands on
        R = 268 - 34 * k
        n = 24
        for i in range(n):
            e, s = frame(math.tau * i / n)
            r = R * (1 + (0.07 if i % 4 == 0 else 0))
            w.part = "step"
            w.plate(e * r + Y * (470 + 32 * k), e, s, (31, 13, math.tau * R / n * 0.97), W.BLUE if k % 2 else C)
            w.plate(e * (r - 20) + Y * (487 + 32 * k), Y, s, (36, 9, math.tau * R / n * 0.92), W.BLUE)
    n = 34
    for h in range(8):                                            # copper, in folds, no thicker than two pennies
        for i in range(n):
            a = math.tau * i / n
            if h == 7 and i % 3 == 0 or h == 6 and i % 7 == 2:
                continue
            fold = 0.13 * math.sin(8.5 * a + 0.5 * math.sin(a) + 0.12 * h)
            r = (146 - 4.5 * h) * (1 + fold)
            dr = (146 - 4.5 * h) * 0.13 * 8.5 * math.cos(8.5 * a + 0.5 * math.sin(a) + 0.12 * h)
            e, s = frame(a)
            t = W.unit(s * r + e * dr)
            w.part = "copper"
            w.plate(e * r + Y * (608 + 31 * h), np.cross(Y, t) * (1 if np.cross(Y, t) @ e > 0 else -1), Y, (math.tau * 146 / n * 0.98 * math.sqrt(1 + (dr / r) ** 2) * 0.86, 7, 30), A)
    for z in (-1, 1):                                             # toes
        w.part = "copper"
        for j in range(3):
            w.plate(X * (176 + 11 * (j == 1)) + Z * (z * 48 + 17 * (j - 1)) + Y * 597, Y, X, (15, 17, 46), A)
    top = 1085
    m = 11
    for h in range(m):
        y0 = 590 + (top - 590) * h / m
        L = (top - 590) / m
        b = 64 - 30 * h / m
        for i in range(4):
            a = math.pi / 4 + math.pi / 2 * i
            e, s = frame(a)
            e2, s2 = frame(a + math.pi / 4)
            w.part = "iron"
            w.plate(e * b * 1.41 + Y * (y0 + L / 2), e, W.unit(Y - e * 0.09), (13, 13, L * 0.98), B)
            w.plate(e2 * b + Y * (y0 + L), e2, s2, (9, 9, b * 1.8), W.BLUE)
            w.plate(e2 * b + Y * (y0 + L / 2), e2, W.unit(Y * L + s2 * b * 1.7 * (1 if (h + i) % 2 else -1)), (7, 7, math.hypot(L, b * 1.7) * 0.9), W.BLUE)
        if h > 5:                                                 # ribs, for where she will be
            for i in range(14):
                e, s = frame(math.tau * i / 14 + 0.2 * h)
                R = 118 + 18 * math.sin(0.9 * h)
                if (i + 2 * h) % 5 == 0:
                    continue
                w.part = "iron"
                w.plate(e * R + Y * (y0 + 8), e, s, (7, 7, math.tau * R / 14 * 0.9), B)
        for i in range(4):                                        # and the stair
            a = 1.55 * h + 0.39 * i
            e, s = frame(a)
            w.part = "stair"
            w.plate(e * 23 + Y * (y0 + L * (i + 0.5) / 4), Y, e, (17, 5, 36), C)


def head(w):
    """Looking at the sky. It is very good for sandwiches."""
    d, f, s = axes(HEAD, 0.4)
    K = 1.3
    c = d * (474 + 104 * K)
    P = lambda x, y, z: c + (s * x + f * y + d * z) * K           # y towards the top of her head, z the way she looks
    rows = 11
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        y = 128 * math.sin(t)
        r = 92 * math.cos(t) ** 0.8 * (1 - 0.16 * (y < -30) - 0.10 * (y < -80))
        n = max(6, round(math.tau * r / 27))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            nx, nz = math.sin(a), math.cos(a)
            hair = nz < 0.35 or y > 72
            w.part = "hair" if hair else "face"
            m = W.unit((s * nx + d * nz) * math.cos(t) + f * math.sin(t))
            wav = 6 * math.sin(4 * a + 0.9 * h) if hair else 0
            w.plate(P(nx * (r + wav), y, nz * (r + wav) * 0.98), m, np.cross(f, m) if abs(f @ m) < 0.98 else s, (128 * math.pi / rows * 0.86 * K, 7, math.tau * r / n * 0.94 * K), W.BLUE if hair and h % 2 else A)
    w.part = "feature"
    w.plate(P(0, 8, 100), W.unit(d + f * 0.22), f, (17 * K, 25 * K, 58 * K), C)
    for z in (-1, 1):
        w.plate(P(z * 33, 39, 92), W.unit(d + s * z * 0.3), W.unit(s * z - f * 0.2), (11 * K, 15 * K, 48 * K), C)
        w.plate(P(z * 33, 21, 91), W.unit(d + s * z * 0.3), s, (13 * K, 10 * K, 29 * K), B)
        w.plate(P(z * 26, -10, 97), W.unit(d + s * z * 0.4), f, (6 * K, 5 * K, 20 * K), W.BLUE)
    for z in (-1, 1):
        w.plate(P(0, -37 - 7 * z, 94), d, s, (9 * K, 12 * K, 42 * K), C)
    for i in range(7):                                            # it hurts if you sit on one
        a = -1.15 + 2.3 * i / 6
        v = W.unit(s * math.sin(a) + f * math.cos(a) * 0.75 + d * 0.45)
        w.part = "spike"
        for h in range(3):
            w.plate(P(0, 40, 34) + v * (112 + 48 * h) * K, W.tangent_pair(v)[0], v, ((22 - 6 * h) * K, (12 - 3 * h) * K, 46 * K), C)
    for i in range(6):
        g = W.unit(d + W.unit(s * math.cos(i) + f * math.sin(i)) * 0.40)
        w.part = "people"
        person(w, g * 474, g, W.unit(-g + d), (B, C)[i % 2], W.BLUE, (1.3, 0.5), 0.8)


def arm(w):
    d, f, s = axes(ARM, 0.9)
    for h in range(6):                                            # a sleeve, a wrist
        r = 66 - 7 * h
        n = 10
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "copper"
            w.plate(d * (500 + 42 * h) + e * r * (1.25 if h == 0 else 1), W.unit(e + d * 0.16), d, (math.tau * r / n * 0.97, 7, 41), A if h != 1 else W.BLUE)
    c = d * 772
    for i in range(4):                                            # fingers
        for g in range(3):
            a = -0.9 + 0.95 * g
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "hand"
            w.plate(c + e * 38 + d * (-30 + 21 * i), e, np.cross(d, e), (18, 15, 35), A)
    w.plate(c - f * 34, f, d, (64, 15, 86), A)
    w.plate(c + W.unit(s - f * 0.4) * 40 + d * 6, s, W.unit(d + f * 0.5), (18, 16, 66), A)
    for h in range(5):                                            # what she is going to hold up
        for j in range(6):
            a = math.tau * j / 6
            e = f * math.cos(a) + s * math.sin(a)
            r = (13, 14, 18, 26, 44)[h]
            w.part = "torch"
            w.plate(d * (698 + 42 * h) + e * r, W.unit(e - d * (0.6 if h > 2 else 0.05)), d, (math.tau * r / 6 * 1.0, 6, 40), C)
    for j in range(12):
        a = math.tau * j / 12
        e = f * math.cos(a) + s * math.sin(a)
        w.part = "torch"
        w.plate(d * 898 + e * 64, W.unit(e + d * 0.15), np.cross(d, e), (24, 6, 31), W.BLUE)
    for h, r in ((918, 34), (952, 40), (988, 28), (1020, 12)):
        for j in range(7):
            a = math.tau * j / 7 + 0.006 * h
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "flame"
            w.plate(d * h + e * r, W.unit(e + np.cross(d, e) * 0.4), W.unit(d + np.cross(d, e) * 0.45), (math.tau * r / 7 * 0.9, 6, 38), C)
    for h in range(7):                                            # scaffold
        for g in (-1, 1):
            for z in (-1, 1):
                p = d * (494 + 52 * h) + f * g * 112 + s * z * 112
                w.part = "scaffold"
                w.plate(p, f, d, (9, 9, 51), B)
            w.plate(d * (520 + 52 * h) + f * g * 112, d, s, (8, 8, 210), B if h % 2 else W.BLUE)
            w.plate(d * (520 + 52 * h) + s * g * 112, d, f, (8, 8, 210), B if h % 2 else W.BLUE)
        if h % 2 == 0:
            w.part = "plank"
            for z in (-1, 1):
                w.plate(d * (527 + 52 * h) + s * z * 95, d, f, (30, 6, 205), W.BLUE)
            w.part = "people"
            person(w, d * (531 + 52 * h) + s * 95 + f * (50 - 30 * h % 70), d, -s, (C, B)[h % 4 == 0], A, (1.7, 2.3), 0.7)


def slate(w):
    """Her other hand is under this somewhere."""
    d, f, s = axes(SLATE, 0.2)
    c = d * 524
    u = W.unit(d + f * 0.35)
    g = W.unit(f - u * (f @ u))
    for i in range(3):
        for j in range(4):
            w.part = "slate"
            w.plate(c + s * (i - 1) * 62 + g * (j - 1.5) * 62, u, g, (59, 22, 59), A)
            if (i, j) not in ((0, 0), (2, 3)):
                w.part = "letter"
                w.plate(c + s * (i - 1) * 62 + g * (j - 1.5) * 62 + u * 14, u, s if (i + j) % 2 else g, (12, 6, 38), C)


def boxes(w):
    n = 0
    for i in range(96):
        v = W.fibonacci(96)[i]
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if d @ Y > 0.82 or d @ HEAD > 0.885 or d @ ARM > 0.93 or d @ SLATE > 0.94:
            continue
        x, y = W.tangent_pair(d)
        a = 1.3 * i
        f = x * math.cos(a) + y * math.sin(a)
        K = 0.8 + 0.7 * ((i * 0.618) % 1)
        for h in range(1 + (i % 4 == 0) + (i % 8 == 0)):
            c = d * (474 + 58 * K * h)
            s = np.cross(d, f)
            w.part = "box"
            hue = B if (i + h) % 3 else W.BLUE
            for z in (-1, 1):
                w.plate(c + s * z * 27 * K + d * 27 * K, s, f, (52 * K, 7, 62 * K), hue)
                w.plate(c + f * z * 34 * K + d * 27 * K, f, s, (52 * K, 7, 48 * K), hue)
            if i % 5 != 1:
                w.plate(c + d * 54 * K, d, f, (60 * K, 7, 74 * K), hue)
            elif h == 0:                                          # somebody has had a look in this one
                w.part = "copper"
                w.plate(c + d * 52 * K, W.unit(s + d * 0.4), W.unit(d + f * 0.3), (34 * K, 7, 62 * K), A)
        n += 1
        if i % 4 == 2:
            w.sow(d * 474 + np.cross(d, f) * 58 * K, d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])


def rise(d):
    return 464 + 3 * math.sin(6 * (d @ X)) * math.sin(5 * (d @ Z))


def yard(w):
    ground(w, rise, 27, lambda d, i, h: ("yard", W.BLUE if (i // 2 + h // 2) % 3 else C, (i + 2 * h) % 11 == 0, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    head(w)
    arm(w)
    slate(w)
    robe(w)
    boxes(w)
    yard(w)
    core(w)
    air.fill(w, "crown", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="parcel")
    land.first(w, "people", "feature", "spike", "letter", "flame", "torch", "hand", "face", "hair", "copper", "slate", "stair", "iron", "scaffold", "plank", "step", "box", "yard", "core")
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
    "whole": look(eye(-0.55, 980, 440), Y * 260, 106, Y),
    "face": look(HEAD * 1010 - axes(HEAD, 0.4)[1] * 200 - axes(HEAD, 0.4)[2] * 90, HEAD * 600, 94, axes(HEAD, 0.4)[1]),
    "arm": look(ARM * 900 + axes(ARM, 0.9)[1] * 420, ARM * 770, 100, ARM),
    "inside": look(Y * 640 + X * 95 + Z * 30, Y * 1000, 110, Z),
    "nose": look(HEAD * 700 + axes(HEAD, 0.4)[2] * 330 - axes(HEAD, 0.4)[1] * 60, HEAD * 640, 98, HEAD),
    "far": look(eye(2.9, 1010, 420), Y * 230, 106, Y),
}
PARTS = {"nucleus": "Vault", "membrane": "Itisforyou", "cytoplasm": ("Scrumping", "even"), "sky": "Colossi"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelmon", "Mass", 4), ("HorseshoeCrab", "Charge", 4), ("Amphiprion", "Space", 4), ("FanWorm", "Time", 4), ("Cyanea", "Space", 4))]
HIVES = []
