"""Two people with a long saw standing on boards stuck into a tree so wide that they are both inside the cut.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthetree"
SEED = 4100
NAME = "Which Way Is It Going to Go"
DESCRIPTION = "A giant tree being cut down by hand, with the whole camp standing where they think it will not fall."
ORIGIN = {
    "maker": "a tree that was already old when anybody started counting",
    "today": "a slice of it missing at the front, with eleven people in",
    "needs": "the last inch of the saw",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.27], [0.90, 0.02, 0.43])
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
F, S = X, Z                                                       # F is the way it is going to go. They think
R = 466.0
CUT = 730.0


def cyl(a, h, r):
    return UP * h + (F * math.cos(a) + S * math.sin(a)) * r


def girth(h):
    return 226 + 205 * max(0.0, (690 - h) / 430) ** 2.0


def lid(x):
    """The top of the bite they have taken out of the front."""
    return CUT + max(0.0, 176 * (x + 18) / 230)


def trunk(w):
    H = [290 + 62 * i for i in range(14)]
    for i, h in enumerate(H):
        r = girth(h)
        n = 28
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            x = r * math.cos(a)
            if CUT - 31 < h < lid(x) + 24 and x > -10:
                continue
            q = r + (11 if j % 2 else 0) + 6 * math.sin(3 * j + i)
            p, p1 = cyl(a, h - 28, girth(h - 28) + q - r), cyl(a, h + 28, girth(h + 28) + q - r)
            v = W.unit(p1 - p)
            o = turned(v, F * math.cos(a) + S * math.sin(a))
            w.part = "bark"
            w.plate((p + p1) / 2, o, v, (math.tau * r / n * 0.93, 15, 60), B if (j + i // 3) % 4 else W.BLUE)
    for i in range(9):                                            # every year it has ever had, or the front half of them
        r = 19 + 24 * i
        n = max(3, int(math.pi * r / 40))
        for j in range(n):
            a = -math.pi / 2 + math.pi * (j + 0.5) / n
            w.part = "ring"
            w.plate(cyl(a, CUT - 6, r), UP, turned(UP, S * math.cos(a) - F * math.sin(a)), (22.5, 11, math.pi * r / n * 0.95), C if i % 2 else W.BLUE)
            x = r * math.cos(a)
            o = W.unit(-UP + F * 0.765)
            w.plate(UP * (lid(x) + 6) + F * x + S * r * math.sin(a), o, S, (28, 8, 36), W.BLUE if i % 2 else C)
    for k in range(9):                                            # roots
        a = math.tau * (k + 0.35) / 9
        for j in range(6):
            g = 0.86 + 0.085 * j
            d = UP * math.cos(g) + (F * math.cos(a + 0.09 * j) + S * math.sin(a + 0.09 * j)) * math.sin(g)
            v = turned(d, F * math.cos(a) + S * math.sin(a) - UP * 0.4)
            w.part = "root"
            w.plate(d * (R + 26 - 4 * j), d, v, (52 - 6 * j, 42 - 5 * j, 44), B if j % 2 else W.BLUE)


def people(w):
    for k in range(9):                                            # they have all got in, for the photograph
        y = -164 + 41 * k
        x = 158 - 0.0030 * y * y
        w.part = "person"
        person(w, UP * CUT + F * x + S * y, UP, F, A, C, ((0.6, 0.6), (1.4, 1.4), (0.6, 2.2))[(k // 2) % 3], 0.92 if abs(k - 4) < 3 else 0.66)
    for m in (-1, 1):                                             # and these two are nearly through
        c = UP * (CUT - 62) - F * 118 + S * m * 318
        w.part = "board"
        w.plate(c - S * m * 24, UP, S, (36, 9, 170), C)
        person(w, c + UP * 5, UP, -S * m, C if m > 0 else A, A if m > 0 else C, (1.5, 1.5), 0.92)
        c = UP * (CUT - 150) + F * 60 + S * m * 330
        w.part = "board"
        w.plate(c - S * m * 24, UP, S, (32, 9, 170), C)
        person(w, c + UP * 5, UP, -S * m, B, W.BLUE, (2.8, 2.8), 0.78)
        w.part = "axe"
        w.plate(c + UP * 104 + S * m * 6, F, W.unit(UP + S * m * 0.5), (7, 7, 64), W.BLUE)
        w.plate(c + UP * 134 + S * m * 20, F, UP, (30, 9, 22), A)
    w.part = "saw"
    for i in range(14):
        y = -266 + 41 * i
        w.plate(UP * (CUT + 2) - F * 118 + S * y, F, S, (32, 6, 39), A if abs(y) > 200 else W.BLUE)
        if abs(y) > 215:
            for e in (-1, 1):
                w.plate(UP * (CUT - 18) - F * 118 + S * (y + e * 10), F, W.unit(UP + S * 0.5), (9, 5, 13), C)


SPOTS = []


def place(a, b):
    d = UP * math.cos(a) + (F * math.cos(b) + S * math.sin(b)) * math.sin(a)
    f = turned(d, F * math.cos(b + 0.5) + S * math.sin(b + 0.5))
    return d, f, np.cross(d, f), d * (R + 2)


def tent(w, a, b, col):
    d, f, s, c = place(a, b)
    SPOTS.append((d, 0.17))
    for m in (-1, 1):
        w.part = "tent"
        for j in (-1, 1):
            w.plate(c + s * m * 25 + d * 33 + f * j * 27, W.unit(s * m + d * 0.72), f, (80, 6, 52), col if j > 0 else W.BLUE)
    w.plate(c + d * 34 + f * 57, f, d, (6, 6, 68), C)
    w.part = "person"
    person(w, c + f * 88, d, f, (C, B, A)[int(9 * b) % 3], col, (2.7, 0.7), 0.62)


def camp(w):
    SPOTS.clear()
    for k in range(6):                                            # everybody is standing where it will not go
        tent(w, 1.42 + 0.16 * (k % 2), 2.2 + 0.37 * k, (A, C, B)[k % 3])
    tent(w, 1.38, 0.0, C)                                         # and that one is on holiday
    for k in range(18):
        d, f, s, c = place(1.16 + 0.08 * (k % 3), 2.3 + 0.10 * k)
        w.part = "person"
        person(w, c, d, turned(d, UP), (A, C, B)[k % 3], (B, W.BLUE, C)[k % 3], ((2.7, 2.7), (0.5, 0.5), (1.5, 0.5))[k % 3], 0.64)
    for q in range(2):                                            # one they did earlier, and what has to pull it
        d, f, s, c = place(1.50, 1.12 + 3.95 * q)
        SPOTS.append((d, 0.46))
        for i in range(5):
            for j in range(8):
                g = math.tau * j / 8
                o = d * math.cos(g) + s * math.sin(g)
                w.part = "log"
                w.plate(c + d * 68 + f * (i - 3.4) * 52 + o * 42, o, f, (33, 9, 49), B if (i + j) % 3 else W.BLUE)
        for e in (0, 1):
            for r in (9, 26):
                w.plate(c + d * 68 + f * (-3.4 * 52 - 27 + e * 262), f, d if r < 10 else s, (2 * r + 10, 6 + 0.1 * r, 2 * r + 10), C if r < 10 else W.BLUE)
        for e in (-1.1, 0.9):
            for m in (-1, 1):
                w.part = "wheel"
                for t in range(3):
                    g = math.pi * t / 3
                    w.plate(c + d * 25 + f * (e * 62 - 40) + s * m * 52, s, d * math.cos(g) + f * math.sin(g), (22, 9, 50), C)
        for k in range(3):
            for m in (-1, 1):
                x = c + f * (118 + 84 * k) + s * m * 30
                w.part = "ox"
                w.plate(x + d * 42, d, f, (34, 36, 62), W.BLUE if (k + m) % 3 else A)
                w.plate(x + d * 54 + f * 40, f, d, (23, 25, 27), A)
                w.plate(x + d * 70 + f * 40, d, s, (6, 6, 46), C)
                for e in (-1, 1):
                    w.plate(x + d * 13 + f * e * 21, f, d, (24, 9, 24), W.BLUE)
    for k in range(54):                                           # the others
        g = 2.399963 * k
        a = 1.35 + 1.7 * ((k * 0.618) % 1.0)
        d, f, s, c = place(a, g)
        if a < 2.0 and math.cos(g) > 0.80 or any(d @ t > math.cos(r) for t, r in SPOTS):
            continue
        SPOTS.append((d, 0.12))
        n = 6
        r = 23 + 9 * ((k * 0.37) % 1.0)
        H = 1 if k % 3 else 5
        for h in range(H):
            for j in range(n):
                o = f * math.cos(math.tau * j / n) + s * math.sin(math.tau * j / n)
                w.part = "stump"
                w.plate(c + d * (22 + 48 * h) + o * r, o, d, (r * 1.06, 8, 46), B if (j + h) % 3 else W.BLUE)
        if H == 1:
            w.plate(c + d * 47, d, f, (1.5 * r, 7, 1.5 * r), C)
        else:
            for h in range(3):
                for j in range(5):
                    t = math.tau * (j + 0.5 * h) / 5
                    o = f * math.cos(t) + s * math.sin(t)
                    w.part = "needles"
                    w.plate(c + d * (150 + 62 * h) + o * (64 - 15 * h), W.unit(d + o * 0.45), W.unit(o - d * 0.45), (58 - 12 * h, 8, 92 - 18 * h), A)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return None
        return ("floor", (A, W.BLUE, A, B)[int(3 * (d @ F) + 4 * (d @ S) + 1.2 * math.sin(5 * (d @ UP)) + 20) % 4], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    people(w)
    trunk(w)
    camp(w)
    core(w)
    air.fill(w, "tree", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="ladder")
    land.first(w, "person", "axe", "saw", "board", "ring", "wheel", "ox", "tent", "root", "bark", "log", "stump", "needles", "floor", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 760, UP * 660, 104, UP),
    "bite": look(F * 470 + UP * 800 + S * 60, UP * 775 + F * 60, 104, UP),
    "inside": look(F * 128 + UP * 822 - S * 150, UP * 775 + S * 200 + F * 20, 104, UP),
    "saw": look(-F * 330 + UP * 800 + S * 500, UP * 735 - F * 110 + S * 200, 104, UP),
    "oxen": look(place(1.36, 0.42)[0] * 640, place(1.50, 1.05)[0] * 520, 104, place(1.4, 0.7)[0]),
    "far": look(-F * 760 - S * 640 + UP * 420, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Itisthatway", "cytoplasm": ("Sawmill", "even"), "sky": "Shafts"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mantid", "Time", 4), ("LeafInsect", "Charge", 4), ("Dynastes", "Space", 4), ("Shieldbug", "Mass", 4), ("Weevil", "Charge", 5))]
HIVES = []
