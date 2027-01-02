"""A whole country that has been folded up like a map, with the people still in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itwasflatwhenweboughtit"
SEED = 4595
NAME = "It Will Not Go Back the Way It Was"
DESCRIPTION = "Somebody wanted to put it in the car. It has gone in half and in half again, and there is a hill where there was not one, and the river goes down into the crease and nobody knows where it comes out. People who live near a fold can lean out of the window and shake hands with a town that used to be forty miles off. Two giants have got hold of the edges and they are not agreeing about which way it goes. Fly along the inside of a fold with a village on both sides."
ORIGIN = {
    "maker": "two giants who are not speaking",
    "today": "one country, and six folds",
    "needs": "a car with a bigger glove box",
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


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def rise(d):
    return table(d, 380, 0.9) - 8


# where it has been folded: (along, up)
FOLD = [(-480, 370), (-330, 96), (-110, 425), (110, 96), (330, 425), (480, 170)]
WIDE = 330                                                        # each side of the middle
N = 8                                                             # squares up one side of a fold


def place(k, a, z, h=0.0):
    """on side k, a of the way across it, z along the fold, h out of the paper; e tells which face of it"""
    p, q = G(FOLD[k][0], FOLD[k][1], 0), G(FOLD[k + 1][0], FOLD[k + 1][1], 0)
    v = W.unit(q - p)
    n = W.unit(np.cross(S, v))
    n = n if n @ UP > 0 else -n
    lift = 22 * math.sin(z / 105 + 0.5 * k)                       # it was never quite flat
    return p + (q - p) * a + S * z + n * h + UP * lift, v, n


def field(k, i, j):
    """what is on the map there"""
    t = k * N + i
    river = 7.0 + 3.4 * math.sin(0.23 * t + 0.6) + 1.3 * math.sin(0.61 * t)
    road = 4.0 + 1.9 * math.cos(0.19 * t)
    if abs(j - river) < 0.75:
        return "river", W.BLUE
    if abs(j - road) < 0.5:
        return "road", C
    g = math.sin(0.5 * t + 1.3 * j) + math.cos(0.8 * j - 0.31 * t)
    return ("wood", B) if g > 0.75 else ("field", A if g > -0.5 else (C if (t + j) % 3 == 0 else A))


def paper(w):
    for k in range(5):
        long = math.hypot(FOLD[k + 1][0] - FOLD[k][0], FOLD[k + 1][1] - FOLD[k][1]) / N
        for i in range(N):
            for j in range(13):
                a, z = (i + 0.5) / N * 0.93 + 0.035, -WIDE + WIDE * 2 * (j + 0.5) / 13
                p, v, n = place(k, a, z)
                part, hue = field(k, i, j)
                w.part = part if part != "wood" else "field"
                w.plate(p + n * 5, n, v, (WIDE * 2 / 13 * 0.96, 9, long * 0.9), hue)
        w.part = "back"                                           # and it is white behind, with the squares on
        for i in range(3):
            for j in range(6):
                p, v, n = place(k, (i + 0.5) / 3 * 0.86 + 0.07, -WIDE + WIDE * 2 * (j + 0.5) / 6)
                w.plate(p - n * 9, n, v, (WIDE / 3 * 0.96, 7, long * 1.66), W.BLUE)


def lived(w):
    """and they were in when it happened"""
    n = 0
    for k in range(5):
        for i in range(N):
            for j in range(13):
                part, hue = field(k, i, j)
                a, z = (i + 0.5) / N * 0.93 + 0.035, -WIDE + WIDE * 2 * (j + 0.5) / 13
                p, v, u = place(k, a, z, 10)
                h = (7 * i + 5 * j + 3 * k) % 11
                if part == "wood":
                    w.part = "tree"
                    for g in range(2):
                        c = p + S * (13 * (-1) ** g) + v * 12 * (-1) ** (g + i)
                        for y in range(2):
                            hoop(w, c + u * (19 + 19 * y), u, v, 12 - 5 * y, 6 - 2 * y, 19, 5, (B, B, W.BLUE), tilt=0.6)
                elif part == "field" and h < 5 and 0 < i < N - 1:
                    f = W.unit(v * math.cos(h) + S * math.sin(h))
                    s = np.cross(u, f)
                    m = 0.62 + 0.05 * h
                    n += 1
                    wall = (W.BLUE, C, B)[n % 3]
                    w.part = "house"
                    for g in (-1, 1):
                        w.plate(p + (f * g * 27 + u * 22) * m, f, s, (42 * m, 9 * m, 70 * m), wall)
                        w.plate(p + (s * g * 33 + u * 22) * m, s, f, (42 * m, 9 * m, 43 * m), wall)
                    w.part = "roof"
                    for g in (-1, 1):
                        w.plate(p + (f * g * 21 + u * 58) * m, W.unit(u + f * g * 0.7), s, (50 * m, 9 * m, 84 * m), C if wall != C else B)
                    if n % 4 == 0:                                # and there is somebody at the window
                        w.part = "neighbour"
                        person(w, p + f * 46 * m + S * 0, u, f, (A, C)[n % 8 // 4], B, (1.6, 2.6), 0.36)
    w.part = "washing"                                            # it is not so far as it was
    for k in (0, 2):
        for z in (-215, -60, 130, 250):
            a, b = place(k, 0.55, z, 34)[0], place(k + 1, 0.45, z, 34)[0]
            for i in range(6):
                stick(w, a + (b - a) * i / 6, a + (b - a) * (i + 1) / 6, 4, 4, W.BLUE)
                if i in (1, 2, 4):
                    q = a + (b - a) * (i + 0.5) / 6
                    w.plate(q - UP * 17, S, UP, (17, 4, 26), (C, A, W.BLUE)[(i + k) % 3])


def giants(w):
    """only the hands of them"""
    for e, c0 in ((-1, G(-480, 370, 0)), (1, G(480, 170, 0))):
        for z0 in (-190, 190):
            c = c0 + S * z0
            o = F * e
            hue = A if e > 0 else B
            w.part = "thumb"
            for i in range(4):
                hoop(w, c - o * (16 - 27 * i) + UP * (35 + 9 * i), W.unit(o + UP * 0.33), UP, 17 + 2 * i, 8, 26, 9, (hue, hue, W.BLUE) if i == 0 else (hue,), tilt=-0.5 if i == 0 else 0)
            w.part = "finger"
            for j in range(4):
                for i in range(4):
                    p = c + S * (j - 1.5) * 37 - o * (34 - 29 * i) - UP * (44 - 3 * i)
                    hoop(w, p, o, UP, 16, 8, 27, 9, (hue,) if i else (W.BLUE, hue), tilt=-0.4 if i == 0 else 0)
            w.part = "cuff"
            for i in range(3):
                q = c + o * (118 + 31 * i) + UP * 6
                hoop(w, q, o, UP, 66 + 7 * i, 14, 30, 13, (C, W.BLUE) if i == 0 else (C,))


def table_(w):
    """and underneath it is only a table"""
    def paint(d, i, h):
        g = d @ F * 9
        return ("table", (B if int(g + 20) % 2 else C) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint, S)

    def clear(d, x, z):
        return d @ UP > 0.5

    def put(k, d, x, z):                                          # the other maps, all done the same way
        f = turned(d, UP * math.cos(k) + F * math.sin(k) + S * 0.1)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        w.part = "atlas"
        for i in range(4):
            e = (-1) ** i
            w.plate(c + f * (i - 1.5) * 25 + d * 30, W.unit(d * 0.42 + f * e), W.unit(d - f * e * 0.42), (76, 6, 62), (W.BLUE, A, C)[(k + i // 2) % 3])
        w.part = "pin"
        w.plate(c + s * 62 + d * 24, f, d, (6, 6, 42), W.BLUE)
        hoop(w, c + s * 62 + d * 52, d, f, 11, 7, 17, 7, ((A, B, C)[k % 3],))
    spread(w, 130, clear, put)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(4 * lat)) < 0.12 or abs(math.sin(4 * q)) < 0.1 else (A if math.sin(3 * q + 2 * lat) > 0 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lived(w)
    paper(w)
    giants(w)
    table_(w)
    core(w)
    air.fill(w, "page", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="sheep")
    land.first(w, "neighbour", "washing", "tree", "house", "roof", "road", "river", "field", "back", "thumb", "finger", "cuff", "pin", "atlas", "table", "core", "core")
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
    "whole": look(F * 640 - S * 820 + UP * 980, UP * 700, 104, UP),
    "fold": look(G(110, 330, -330), G(110, 230, 200), 104, UP),
    "bridge": look(G(-320, 290, 310), G(-330, 210, -200), 106, UP),
    "hand": look(G(400, 440, 60), G(520, 170, -190), 104, UP),
    "under": look(G(-110, 120, -270), G(-110, 260, 100), 108, UP),
    "far": look(-F * 760 + S * 760 + UP * 820, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Script", "cytoplasm": ("Confetti", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Birch", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jacana", "Charge", 4), ("Aix", "Time", 4), ("Macrochelys", "Space", 4), ("Sunbittern", "Mass", 4), ("TreeFrog", "Charge", 4))]
HIVES = []
