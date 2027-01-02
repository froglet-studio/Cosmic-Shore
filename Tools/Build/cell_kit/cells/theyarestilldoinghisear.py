"""A face as high as a building, being painted on the end wall of a row of flats by four people hanging on ropes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyarestilldoinghisear"
SEED = 4405
NAME = "They Are Still Doing His Ear"
DESCRIPTION = "The end wall of a row of flats is turning into the face of the old man who sells fruit on the corner. Four painters hang on ropes with buckets under them, and from up there none of them can see what it is. One has been painting the same ear since Tuesday. He comes out between customers, looks up at himself, and goes back in."
ORIGIN = {
    "maker": "four people who are not afraid of ropes",
    "today": "a wall with nothing on it, and somebody everybody knows",
    "needs": "forty buckets of paint",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def rise(d):
    return table(d, 380, 1.0)


def face(a, b):
    """what is on the wall at a (across, -1 to 1) and b (up, 0 to 1): the paint and how far it stands out"""
    y = b * 2 - 1
    q = math.hypot(a / 0.66, (y + 0.02) / 0.80)
    if a > 0.30 + 0.16 * math.sin(9 * y) and y > 0.42:            # nobody has done this corner
        return None, 0
    if y > 0.42 and abs(a) < 0.80 - 0.4 * max(0.0, y - 0.72):     # a flat cap
        return (A, 34 if y > 0.56 else 52)
    if abs(a) > 0.62 and abs(a) < 0.84 and -0.16 < y < 0.26:      # ears. there is only one
        return (C if a < 0 else None, 22)
    if q > 1.0:
        return None, 0
    out = 44 * math.sqrt(max(0.0, 1 - q * q))
    if 0.24 < y < 0.36 and 0.12 < abs(a) < 0.46:                  # eyebrows
        return (W.BLUE, out + 15)
    e = math.hypot((abs(a) - 0.29) / 0.17, (y - 0.13) / 0.085)
    if e < 0.45:
        return (B, out + 3)
    if e < 1.0:
        return (W.BLUE, out - 2)
    if abs(a) < 0.12 + 0.07 * (0.2 - y) and -0.20 < y < 0.24:     # his nose got here before him
        return (C, out + 34 * (0.35 + 0.9 * (0.24 - y)))
    if -0.38 < y < -0.22 and abs(a) < 0.40 - 0.8 * abs(y + 0.30): # moustache
        return (W.BLUE, out + 20)
    if -0.50 < y < -0.40 and abs(a) < 0.24:
        return (B, out + 2)
    if abs(a) > 0.44 and y < 0.05 or 0.36 < abs(a) < 0.44 and -0.25 < y < 0.0:
        return (B, out)
    return (C, out)


WIDE, TALL = 236.0, 560.0


def wall(w):
    n, m = 23, 27
    w.part = "face"
    for i in range(n):
        for j in range(m):
            a, b = 2 * (i + 0.5) / n - 1, (j + 0.5) / m
            hue, out = face(a, b)
            w.part = "face" if hue is not None else "wall"
            da = (face(a + 0.05, b)[1] - face(a - 0.05, b)[1]) / (0.1 * WIDE) if hue is not None else 0
            db = (face(a, min(1, b + 0.03))[1] - face(a, b - 0.03)[1]) / (0.06 * TALL) if hue is not None else 0
            v = W.unit(F - S * max(-0.6, min(0.6, da)) - UP * max(-0.6, min(0.6, db)))
            w.plate(G(out, 14 + TALL * b, WIDE * a), v, UP, (2 * WIDE / n * 0.95, 9, TALL / m * 0.95), hue if hue is not None else (W.BLUE if (i * 3 + j) % 4 else A))


def flats(w):
    """people live behind him"""
    for g in (-1, 1):
        for i in range(6):
            for h in range(9):
                x, y = -40 - 62 * i, 40 + 61 * h
                w.part = "side"
                w.plate(G(x, y, g * (WIDE - 6)), S * g, UP, (56, 9, 56), B if h % 2 else W.BLUE)
                if (i + 2 * h) % 3 == 0:
                    w.part = "balcony"
                    w.plate(G(x, y - 18, g * (WIDE + 20)), UP, F, (32, 5, 48), C)
                    w.plate(G(x, y - 7, g * (WIDE + 35)), S * g, F, (18, 4, 48), C)
                    if (i + h) % 4 == 0:
                        person(w, G(x, y - 14, g * (WIDE + 20)), UP, S * g, (A, C)[i % 2], W.BLUE, (0.6, 2.0), 0.42)
    w.part = "roof"
    for i in range(6):
        for j in range(6):
            w.plate(G(-40 - 62 * i, TALL + 16, 78 * (j - 2.5)), UP, F, (74, 9, 58), B if (i + j) % 2 else A)
    w.part = "crane"                                              # and this is what holds the ropes
    for k in range(4):
        z = -178 + 118 * k
        stick(w, G(-46, TALL + 32, z), G(92, TALL + 38, z), 9, 9, C)


def painters(w):
    for k, (z, y, a) in enumerate(((-178, 330, (2.6, 0.4)), (-60, 456, (1.7, 0.6)), (58, 214, (2.2, 0.5)), (176, 292, (2.7, 0.4)))):
        x = 92
        w.part = "rope"
        p = G(x, TALL + 32, z)
        q = G(x, y + 74, z)
        for h in range(4):
            stick(w, p + (q - p) * h / 4, p + (q - p) * (h + 0.93) / 4, 4, 4, C)
        w.part = "seat"
        w.plate(G(x, y - 2, z), UP, S, (24, 6, 46), W.BLUE)
        person(w, G(x, y - 24, z), UP, -F, (A, B, A, B)[k], W.BLUE, a, 0.78)
        w.part = "bucket"
        hoop(w, G(x + 6, y - 56, z), UP, F, 13, 8, 27, 5, ((C, B, W.BLUE, C)[k],), tilt=0.25)
        stick(w, G(x + 6, y - 40, z), G(x, y - 6, z), 3, 3, W.BLUE)
        for m in range(4):                                        # it drips
            w.plate(G(x + 6, y - 92 - 34 * m, z + 5 * math.sin(3 * m)), F, UP, (5, 5, 15 - 2 * m), (C, B, W.BLUE, C)[k])


def stall(w):
    """this is him"""
    c = lambda x, y, z: G(236 + x, y, z)
    w.part = "stall"
    for h in range(3):
        for k in range(5):
            w.plate(c(-34 + 25 * h, 30 + 15 * (2 - h), 46 * (k - 2)), W.unit(UP + F * 0.5), S, (27, 5, 43), W.BLUE if (h + k) % 2 else B)
    w.part = "fruit"
    n = 0
    for h in range(3):
        for k in range(14):
            n += 1
            o = c(-34 + 25 * h + 5 * (-1) ** k, 43 + 15 * (2 - h), 16 * (k - 6.5))
            w.plate(o, UP, F, (11, 11, 11), (C, A, B)[(k // 5 + h) % 3])
    w.part = "awning"
    for k in range(8):
        w.plate(c(-6, 142, 31 * (k - 3.5)), W.unit(UP + F * 0.45), W.unit(F - UP * 0.45), (29, 5, 116), C if k % 2 else W.BLUE)
        w.plate(c(50, 110, 31 * (k - 3.5)), F, UP, (27, 4, 17), C if k % 2 else W.BLUE)
    for g in (-1, 1):
        stick(w, c(44, 0, 116 * g), c(44, 112, 116 * g), 7, 7, B)
    person(w, c(58, 3, 176), UP, -F, C, A, (0.4, 2.2), 1.0)       # he is looking up at himself
    for k, (x, z, v) in enumerate(((118, -40, -F), (128, 14, -F), (96, -148, S - F), (112, 84, -F), (60, -190, -F))):
        person(w, c(x, 3, z), UP, W.unit(v), (B, A, C)[k % 3], (W.BLUE, C)[k % 2], ((0.4, 2.6), (0.4, 0.4), (1.6, 0.5))[k % 3], 0.86)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.50

    def put(k, d, x, z):
        f = turned(d, UP)
        home(w, d, f, (W.BLUE, A, B)[k % 3], C, 1.05, 1 + k % 3, (C, A)[k % 2])
    spread(w, 122, clear, put)


def street(w):
    def paint(d, i, h):
        if d @ UP > 0.50:
            p = d * rise(d)
            if abs(p @ F - 150) < 16 and (i // 2) % 2:
                return ("land", W.BLUE, False, 0)
            return ("land", A if p @ F > 40 else B, False, 0)
        if d @ F > 0.1:
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", A if d @ S > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    painters(w)
    wall(w)
    stall(w)
    flats(w)
    town(w)
    street(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    painters(w)
    wall(w)
    stall(w)
    flats(w)
    town(w)
    street(w)
    core(w)
    air.fill(w, "ladder", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "hat", "arm", "man", "bucket", "seat", "rope", "crane", "fruit", "stall", "awning", "face", "wall", "balcony", "side", "roof", "tree", "window", "house", "land", "core", "core")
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
    "whole": look(F * 1010 + S * 320 + UP * 900, UP * 700, 104, UP),
    "face": look(G(470, 250, 40), G(0, 290, 0), 104, UP),
    "rope": look(G(170, 470, -250), G(60, 330, -20), 104, UP),
    "nose": look(G(170, 130, 0), G(20, 400, -30), 104, UP),
    "stall": look(G(350, 150, -200), G(200, 90, 60), 104, UP),
    "far": look(-F * 620 - S * 900 + UP * 760, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tieddown", "cytoplasm": ("Goingup", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Space", 4), ("Meleagris", "Time", 4), ("Dynastes", "Mass", 4), ("Mantid", "Charge", 4), ("Panorpa", "Charge", 4))]
HIVES = []
