"""A building site up in the sky, where a very large cloud is being put together out of blocks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itwillberainbyfriday"
SEED = 4589
NAME = "It Will Be Rain by Friday"
DESCRIPTION = "They come in kits. The grey ones go at the bottom because that is where the rain is kept, and the white ones go on the top, and somebody has to go round afterwards and make it all look as if it was not planned. There are two cranes and a lot of scaffolding and a man with a drawing who is holding it the wrong way up. The one next to it is finished, and it has been let go. Fly in through the hole they have left for the lightning."
ORIGIN = {
    "maker": "Bright and Sons, Clouds",
    "today": "four thousand blocks, and a drawing",
    "needs": "the drawing the right way up",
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
    return R + 10 + 16 * math.sin(4 * (d @ X) + 1) * math.cos(3 * (d @ Z)) + 9 * math.sin(7 * (d @ Y) + 2 * (d @ X))


HY = 330
BIN = 47                                                          # one block
PUFFS = ((0, 100, 0, 178), (-170, 60, 20, 130), (165, 66, -10, 138), (70, 60, 130, 118), (-70, 66, -130, 122), (90, 190, -50, 112), (-90, 180, 50, 104), (-265, 34, -30, 78), (262, 34, 40, 82))


def inside(x, y, z):
    if y < 0:
        return False
    return any((x - a) ** 2 + ((y - b) * 1.12) ** 2 + (z - c) ** 2 < r * r for a, b, c, r in PUFFS)


def done(x, y, z):
    """they have got this far: all of the bottom, and up one side"""
    if x > 40 and y > 150 - 0.35 * (x - 40):
        return False
    return not (abs(z + 0.25 * x) < 58 and 48 < y < 165)          # and there is a hole right through, for the lightning


def cloud(w):
    n = 0
    for i in range(-7, 8):
        for j in range(0, 7):
            for k in range(-6, 7):
                x, y, z = i * BIN, j * BIN + 14, k * BIN
                if not inside(x, y, z) or not done(x, y, z):
                    continue
                for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    a, b, c = x + v[0] * BIN, y + v[1] * BIN, z + v[2] * BIN
                    if inside(a, b, c) and done(a, b, c):
                        continue
                    o = F * v[0] + UP * v[1] + S * v[2]
                    n += 1
                    hue = (B if n % 4 else C) if j < 2 else (W.BLUE if (i + j + k) % 3 else A)
                    w.part = "grey" if j < 2 else "white"
                    w.plate(G(x, HY + y, z) + o * (BIN / 2 - 6), o, UP if abs(v[1]) < 1 else F, (BIN - 12, 10, BIN - 5), hue)


def scaffold(w):
    """round the side that is not finished"""
    w.part = "scaffold"
    X0 = (110, 190, 270, 350)
    for z in (-215, 215):
        for x in X0:
            for h in range(7):
                w.plate(G(x, HY - 20 + 52 * h, z), S, UP, (7, 7, 50), C)
        for h in range(1, 7):
            for i in range(3):
                w.plate(G(X0[i] + 40, HY - 44 + 52 * h, z), UP, F, (30, 6, 77), W.BLUE if h % 2 else C)
            if h % 2:
                i = h % 3
                stick(w, G(X0[i], HY - 40 + 52 * h, z + 6), G(X0[i + 1], HY + 8 + 52 * h, z + 6), 5, 5, A)
    for z in (-130, -43, 43, 130):
        for h in range(7):
            w.plate(G(350, HY - 20 + 52 * h, z), F, UP, (7, 7, 50), C)
        for h in range(1, 7):
            w.plate(G(350, HY - 44 + 52 * h, z + 43 if z < 100 else z), UP, S, (30, 6, 82), W.BLUE if h % 2 else C)
    w.part = "builder"
    for i, (x, h, z) in enumerate(((150, 2, 215), (230, 4, 215), (310, 6, 215), (230, 3, -215), (150, 5, -215), (310, 1, -215), (350, 3, 0), (350, 5, 86), (350, 6, -86), (350, 2, -120))):
        person(w, G(x, HY - 40 + 52 * h, z), UP, -F * (abs(z) < 200) - S * math.copysign(abs(z) > 200, z) + F * 0.1, (A, B, C)[i % 3], C if i % 3 != 2 else A, (1.6, 2.2), 0.5)


def crane(w, x, z, high, q, hue):
    w.part = "crane"
    for h in range(int(high / 40)):
        hoop(w, G(x, 20 + 40 * h, z), UP, F, 17, 4, 37, 8, (hue, hue, W.BLUE, hue), off=0.5)
    c = G(x, high + 30, z)
    f, s = F * math.cos(q) + S * math.sin(q), -F * math.sin(q) + S * math.cos(q)
    w.plate(c, f, UP, (42, 40, 44), W.BLUE)
    for k in range(9):
        for e in (-1, 1):
            w.plate(c + f * (42 + 34 * k) + s * 13 * e + UP * 22, UP, f, (8, 8, 32), hue)
        w.plate(c + f * (42 + 34 * k) + UP * 22, UP, W.unit(s + f * (0.8 if k % 2 else -0.8)), (6, 6, 30), W.BLUE)
    for k in range(3):
        w.plate(c - f * (42 + 32 * k) + UP * 20, UP, f, (32, 12, 30), hue)
    w.plate(c - f * 118 - UP * 8, UP, f, (44, 38, 34), B)
    w.part = "cable"
    p = c + f * 270 + UP * 12
    for h in range(3):
        w.plate(p - UP * (16 + 28 * h), f, UP, (4, 4, 27), A)
    w.part = "hoisted"
    for v in (f, -f, s, -s, UP, -UP):
        w.plate(p - UP * 124 + v * 19, v, UP if abs(v @ UP) < 0.5 else f, (34, 9, 38), W.BLUE if v @ UP < 0.5 else A)


def yard(w):
    """they come in kits"""
    w.part = "kit"
    for i in range(20):
        q = 2.4 * i + 0.4
        r = 175 + 165 * ((i * 0.618) % 1)
        x, z = r * math.cos(q), r * math.sin(q)
        d = W.unit(G(x, 0, z))
        f = turned(d, F * math.cos(q) + S * math.sin(q))
        s = np.cross(d, f)
        for h in range(1 + i % 3):
            c = d * (rise(d) + 28 + 47 * h)
            for v in (f, -f, s, -s):
                w.plate(c + v * 19, v, d, (30, 9, 40), (W.BLUE, C, A)[i % 3])
        w.plate(d * (rise(d) + 53 + 47 * (i % 3)), d, f, (42, 8, 42), W.BLUE if i % 3 else C)
    w.part = "foreman"                                            # and the drawing
    d = W.unit(G(60, 0, -120))
    f = turned(d, F * 0.4 - S)
    p = d * rise(d)
    person(w, p, d, f, C, A, (1.5, 1.5), 1.1)
    s = np.cross(d, f)
    for i in range(3):
        for j in range(2):
            w.plate(p + f * 42 + d * (72 + 28 * j) + s * (i - 1) * 32, W.unit(f - d * 0.3), d, (31, 5, 27), W.BLUE if (i + j) % 2 else A)


def finished(w):
    """and these have been let go"""
    w.part = "gone"
    for k, (t, z, y, g) in enumerate(((2.2, 60, 260, 1.0), (3.3, -200, 330, 0.8), (-2.0, 170, 300, 0.9), (2.9, 330, 230, 0.7), (-1.35, -260, 350, 0.65), (1.35, 430, 300, 0.7), (-2.75, -420, 280, 0.8))):
        p, d, f, s = at_(t, z, y)
        for j, (a, b, c, r) in enumerate(((0, 30, 0, 72), (-78, 8, 10, 52), (80, 10, -6, 56), (30, 66, 20, 46))):
            m = p + (f * a + d * b + s * c) * g
            for h in (-1, 0, 1):
                hoop(w, m + d * r * g * 0.58 * h, d, f, r * g * (1 if h == 0 else 0.72), 9, r * g * 0.56, 9, (W.BLUE, W.BLUE, A) if h > -1 else (B,), tilt=0.75 * h, off=0.3 * j)
        if k < 3:
            w.part = "rain"                                       # a little early
            for j in range(16):
                q = 2.4 * j
                w.plate(p + (f * math.cos(q) * 78 + s * math.sin(q) * 44) * g * math.sqrt((j + 1) / 16) - d * (62 + 95 * ((43758.5 * math.sin(12.99 * j + k)) % 1)), f, d, (5, 5, 23), A)
            w.part = "gone"


def county(w):
    def clear(d, x, z):
        return d @ UP > 0.72

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 2:
            home(w, d, f, (B, C, W.BLUE)[k % 3], (C, A, C)[k % 3], 1.0, 1 + k % 2, C if k % 3 == 0 else A)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 22), (1, 30), (2, 19)):
            hoop(w, c + d * (36 + 22 * h), d, f, r, 7, 24, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 160, clear, put)

    def paint(d, i, h):
        return ("land", (B, B, W.BLUE, C, B)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint, UP)


def both(w):
    crane(w, 395, -70, 640, math.pi - 0.35, C)
    crane(w, -30, 330, 560, -1.1, C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(2 * lat + 0.6 * math.sin(3 * q))) < 0.35 else (B if int(q * 3) % 2 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    both(w)
    cloud(w)
    scaffold(w)
    yard(w)
    finished(w)
    county(w)
    core(w)
    air.fill(w, "cloud", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "cable", "hoisted", "crane", "builder", "scaffold", "foreman", "kit", "rain", "gone", "white", "grey", "window", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 760 - S * 700 + UP * 1010, UP * 770, 104, UP),
    "hole": look(G(-330, HY + 120, 90), G(60, HY + 108, -10), 108, UP),
    "side": look(G(560, HY + 240, 230), G(60, HY + 120, 0), 104, UP),
    "yard": look(G(210, 90, -270), G(0, HY + 30, 0), 108, UP),
    "up": look(G(380, 90, 60), G(150, HY + 260, 0), 108, UP),
    "far": look(-F * 860 - S * 420 + UP * 900, UP * 740, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Trellis", "cytoplasm": ("Rain", "clumps"), "sky": "Barometer"}
FLORA = [
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Draco", "Time", 4), ("Microraptor", "Charge", 4), ("Quetzalcoatlus", "Mass", 2), ("Tapejara", "Space", 2), ("Nyctosaurus", "Space", 4))]
HIVES = []
