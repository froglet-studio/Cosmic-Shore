"""A bakery at four in the morning, the only light in the whole town, with the oven open and the loaves going in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "exceptthecat"
SEED = 4498
NAME = "Nobody Else Is Up Except the Cat"
DESCRIPTION = "Everybody in the town thinks that bread is just there. It is four o'clock, and it is dark, and every window is shut except this one. They have been at it since midnight. The dough is left alone in long wooden boxes until it has climbed out by itself, and it is cut, and rolled, and laid in rows under a cloth like children. The oven is as big as a chapel, and the wooden spade for it is as long as the shop, so they have to open the door into the street to swing it round. The cat is not allowed in. The cat has never been told."
ORIGIN = {
    "maker": "nine bakers and one lamp",
    "today": "flour, water, and being left alone",
    "needs": "a door that opens into the street",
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
    return table(d, 470, 1.0)


HX, HZ, HH = 250.0, 170.0, 210.0


def loaf(w, c, f, k=1.0, hue=C):
    s = np.cross(UP, f)
    w.plate(c, UP, f, (24 * k, 16 * k, 38 * k), hue)
    w.plate(c + UP * 10 * k, UP, f, (15 * k, 6 * k, 28 * k), hue)


def shop(w):
    w.part = "wall_"                                              # you can see in. the front is all glass
    for z in range(8):
        for h in range(5):
            if h in (1, 2, 3) and z in (1, 2, 5, 6):
                w.part = "frame"
                w.plate(G(-HX, 21 + 42 * h, 42.5 * (z - 3.5)), F, UP, (5, 7, 41), A)
                w.part = "wall_"
                continue
            w.plate(G(-HX, 21 + 42 * h, 42.5 * (z - 3.5)), F, UP, (41, 10, 40), B)
    for g in (-1, 1):
        for x in range(12):
            for h in range(5):
                if g > 0 and h in (0, 1, 2) and x in (3, 4, 5, 6, 7, 8):
                    continue                                      # and this is the shutter, which is up
                w.plate(G(41.6 * (x - 5.5), 21 + 42 * h, HZ * g), S, UP, (40, 10, 40), B if h < 4 else A)
    w.part = "beam"
    for x in range(7):
        for m in range(5):
            w.plate(G(-HX + 40 + 70 * x, HH + 6, 68 * (m - 2)), UP, S, (18, 20, 66), C)
    w.part = "roof_"
    for g in (-1, 1):
        for x in range(12):
            for h in range(4):
                if g > 0 and h < 2 and 3 <= x <= 8:
                    continue                                      # somebody has taken the tiles up to let the heat out
                w.plate(G(41.6 * (x - 5.5), HH + 34 + 26 * h, (HZ - 14 - 42 * h) * g), W.unit(UP * 1.5 + S * g), F, (48, 8, 40), A)


def oven(w):
    w.part = "arch"                                               # as big as a chapel
    for lay in range(2):
        r = 74 + 24 * lay
        n = 11 + 3 * lay
        for m in range(n):
            a = math.pi * (m + 0.5) / n
            v = S * math.cos(a) + UP * math.sin(a)
            w.plate(G(HX - 60 + 0 * lay, 34, 0) + v * r, v, W.unit(-S * math.sin(a) + UP * math.cos(a)), (40, 21, math.pi * r / n * 0.94), W.BLUE if lay else C)
    for x in range(4):
        for m in range(9):
            a = math.pi * (m + 0.5) / 9
            v = S * math.cos(a) + UP * math.sin(a)
            w.plate(G(HX - 18 + 40 * x, 34, 0) + v * 82, v, F, (27, 12, 38), C if (m + x) % 3 else B)
    w.part = "sill"
    for m in range(5):
        w.plate(G(HX - 78, 24, 34 * (m - 2)), UP, S, (44, 20, 32), W.BLUE)
    for x in range(4):
        for m in range(4):
            w.plate(G(HX - 24 + 38 * x, 24, 38 * (m - 1.5)), UP, F, (36, 12, 36), C)
    w.part = "bread"
    for x in range(3):
        for m in range(4):
            loaf(w, G(HX - 20 + 42 * x, 40, 33 * (m - 1.5)), F, 0.75, W.BLUE)
    w.part = "ember"
    for m in range(9):
        hh = 26 + 14 * ((m * 5) % 3)
        w.plate(G(HX + 128, 34 + hh / 2, 15 * (m - 4)), F, W.unit(UP + S * 0.15 * (-1) ** m), (12, 8, hh), C)
    w.part = "chimney"
    for m in range(11):
        hoop(w, G(HX + 60, 142 + 38 * m, 0), UP, F, 44 - 1.6 * m, 9, 36, 11, (B, B, W.BLUE), off=0.5 * (m % 2), tilt=0.04)
    w.part = "smoke"
    for m in range(5):
        hoop(w, G(HX + 60 + 10 * m, 540 + 22 * m, 7 * m), UP, F, 28 + 6 * m, 7 + m, 24, 6, (W.BLUE,), tilt=-0.2)


def bakers(w):
    w.part = "trough"                                             # the dough is left alone
    for g, z in ((-1, -118), (1, -36)):
        for m in range(4):
            x = -170 + 56 * m
            for e in (-1, 1):
                w.plate(G(x, 52, z + 27 * e), W.unit(S * e - UP * 0.35), F, (36, 7, 53), C)
            w.plate(G(x, 24, z), UP, F, (34, 7, 53), C)
            w.plate(G(x, 50, z), UP, F, (32, 34, 46), W.BLUE)
            w.plate(G(x, 75, z), UP, F, (22, 14, 32), W.BLUE)      # until it climbs out
    w.part = "table_"
    for m in range(6):
        w.plate(G(-170 + 46 * m, 52, 62), UP, F, (64, 9, 44), A)
        if m % 2 == 0:
            for e in (-1, 1):
                w.plate(G(-170 + 46 * m, 24, 62 + 24 * e), F, UP, (9, 9, 44), A)
    w.part = "bread"
    for m in range(8):
        for e in (-1, 1):
            loaf(w, G(-182 + 34 * m, 66, 62 + 15 * e), S, 0.72, C)
    w.part = "rack"
    for h in range(4):
        for m in range(4):
            w.plate(G(-HX + 30, 30 + 40 * h, 34 * (m - 1.5)), UP, S, (44, 6, 33), W.BLUE)
            loaf(w, G(-HX + 30, 42 + 40 * h, 34 * (m - 1.5)), F, 0.72, C)
    w.part = "spade"                                              # the wooden spade is as long as the shop
    for m in range(8):
        w.plate(G(HX - 128 - 42 * m, 76 + 1.0 * m, 0), UP, F, (9, 9, 41), W.BLUE)
    w.plate(G(HX - 84, 74, 0), UP, F, (46, 6, 50), W.BLUE)
    loaf(w, G(HX - 84, 87, 0), F, 1.0, C)
    ps = [(20, 24, S * -1, (1.5, 1.5)), (-60, 24, S * -1, (1.5, 1.5)), (-150, 106, S * -1, (1.3, 1.3)), (-80, 106, S * -1, (1.3, 1.3)), (-10, 106, S * -1, (1.3, 1.3)), (-120, -82, S * -1, (1.1, 1.1)), (-20, -82, S, (1.1, 1.1)), (HX - 110, 92, F, (1.6, 0.4)), (-180, 14, F, (0.4, 2.5))]
    for m, (x, z, f, arms) in enumerate(ps):
        person(w, G(x, 3, z), UP, f, W.BLUE if m % 3 else A, W.BLUE, arms, 1.02)
    w.part = "lamp"
    for x in (-110, 40):
        w.plate(G(x, HH - 26, 20), F, UP, (4, 4, 40), W.BLUE)
        hoop(w, G(x, HH - 56, 20), UP, F, 22, 8, 19, 6, (A,), tilt=0.6)
        w.plate(G(x, HH - 66, 20), UP, F, (17, 17, 17), C)
    w.part = "cat"                                                # the cat has never been told
    c = G(-60, 58, -112)
    w.plate(c + UP * 22, UP, F, (20, 20, 44), B)
    w.plate(c + UP * 36 + F * 28, F, UP, (20, 17, 18), B)
    for e in (-1, 1):
        w.plate(c + UP * 50 + F * 28 + S * 7 * e, F, UP, (6, 5, 11), B)
        w.plate(c + UP * 38 + F * 37 + S * 5 * e, F, UP, (4, 4, 5), C)
    for m in range(3):
        w.plate(c + UP * (34 + 16 * m) - F * (26 + 4 * m), F, UP, (7, 7, 15), B)


def town(w):
    w.part = "light"                                              # the only light in the whole town
    for m in range(7):
        for k in range(4):
            x, z = -108 + 36 * m, HZ + 24 + 36 * k
            w.plate(G(x * (1 + 0.12 * k), 9, z), UP, F, (32, 5, 34 * (1 + 0.1 * k)), C)
    for k, (x, z, f) in enumerate(((-330, -330, F), (-170, 380, -S), (20, 390, -S), (210, 370, -S), (-370, 170, F), (-370, -60, F), (-120, -330, S), (90, -330, S), (300, -300, S))):
        w.part = "house_"
        home(w, W.unit(G(x, 0, z)), f, W.BLUE if k % 2 else B, A, 1.35, 2, B)

    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (B, W.BLUE)[k % 2], (A, B, A)[k % 3], 1.3, 1 + k % 2, B)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("cobble", W.BLUE if (i + h) % 4 else B, False, 0)
        return ("land", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(2 * lat) * math.sin(4 * q) > 0.1 else (W.BLUE, 0))


def build(w):
    bakers(w)
    oven(w)
    shop(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bakers(w)
    oven(w)
    shop(w)
    town(w)
    core(w)
    air.fill(w, "cup", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "cat", "hat", "arm", "man", "lamp", "bread", "spade", "trough", "table_", "rack", "ember", "sill", "arch", "chimney", "frame", "beam", "wall_", "roof_", "smoke", "light", "window", "house", "wall", "roof", "cobble", "land", "core", "core")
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
    "whole": look(-F * 560 + S * 640 + UP * 1060, UP * 640, 104, UP),
    "in": look(G(-190, 172, -20), G(200, 60, 0), 108, UP),
    "oven": look(G(60, 110, 60), G(260, 60, 0), 106, UP),
    "street": look(G(30, 90, 330), G(0, 90, 0), 106, UP),
    "mouth": look(G(300, 74, 10), G(-120, 90, 0), 110, UP),
    "far": look(F * 760 - S * 420 + UP * 1000, UP * 660, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thereismoreofhim", "cytoplasm": ("Kitchen", "clumps"), "sky": "Askingforafriend"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Time", 2), ("Cockroach", "Time", 3), ("Hedgehog", "Charge", 2), ("Gallus", "Space", 4), ("Mouse", "Mass", 4))]
HIVES = []
