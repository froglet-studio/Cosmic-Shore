"""An enormous wooden boat in a field, a long way from the sea, with all of the animals waiting to get on.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notwodonkeys"
SEED = 4378
NAME = "The Neighbours Have Stopped Laughing"
DESCRIPTION = "He has been at it for years, in the field, and it is nowhere near the sea. The neighbours came to look every Sunday. Then the animals turned up, two of each, and stood in a line, and nobody had asked them to. It has just started to spit."
ORIGIN = {
    "maker": "a man who had been told",
    "today": "a boat in a field, and everybody",
    "needs": "a bit of rain",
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


HALF = 262.0


def rise(d):
    return table(d, 335, 0.92)


def beast(w, c, u, f, kind, K):
    """anybody with four legs"""
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    #        body: long, wide, deep, up;  neck: long, lean;  head;  colour
    L, wide, deep, y, n, lean, head, hue = {
        "elephant": (62, 42, 46, 60, 0, 0, 34, B), "giraffe": (44, 22, 27, 78, 84, 0.35, 14, C), "lion": (48, 20, 22, 40, 10, 0.6, 20, C),
        "zebra": (44, 19, 23, 48, 25, 0.8, 15, W.BLUE), "camel": (48, 22, 24, 58, 38, 0.8, 15, C), "pig": (42, 25, 26, 28, 0, 0, 20, B),
        "bear": (52, 28, 32, 42, 6, 0.6, 22, W.BLUE), "tortoise": (44, 38, 26, 24, 10, 1.2, 12, A), "rhino": (62, 32, 36, 48, 8, 1.3, 24, B)}[kind]
    P = lambda a, h, b=0.0: c + (f * a + u * h + s * b) * K
    w.part = "beast"
    if kind == "zebra":
        for m in range(4):
            w.plate(P((m - 1.5) * L / 4, y), f, u, (deep * K, wide * K, L / 4 * 0.94 * K), hue if m % 2 else B)
    else:
        for m in (-1, 1):
            w.plate(P(m * L / 4, y + (2 if m > 0 else 0)), u, f, (wide * K, deep * K, L / 2 * 0.97 * K), hue)
    if kind == "giraffe":
        w.part = "spot"
        for m in (-1, 0, 1):
            for g in (-1, 1):
                w.plate(P(13 * m, y + 4 * (-1) ** m, g * 12), s, f, (11 * K, 3 * K, 10 * K), B)
        w.part = "beast"
    low = y - deep / 2
    for m in (-1, 1):
        for g in (-1, 1):
            w.plate(P(m * (L / 2 - 7), low / 2, g * (wide / 2 - 5)), f, u, (10 * K, 10 * K, low * K), hue if kind != "zebra" else W.BLUE)
    v = W.unit(u * math.cos(lean) + f * math.sin(lean))
    p = P(L / 2 - 4, y + deep * 0.28)
    if n:
        for m in range(2 if n > 30 else 1):
            k = 2 if n > 30 else 1
            w.plate(p + v * n * (m + 0.5) / k * K, W.unit(np.cross(s, v)), v, (11 * K, 12 * K, n / k * 0.97 * K), hue)
    h = p + v * (n + head * 0.3) * K + f * head * 0.4 * K
    w.plate(h, u, f, (head * 0.8 * K, head * 0.85 * K, head * 1.35 * K), hue)
    w.part = "extra"
    if kind == "elephant":
        for m in range(4):
            w.plate(h + (f * (24 + 5 * m) - u * (6 + 15 * m)) * K, f, u, (11 * K, 11 * K, 15 * K), hue)
        for g in (-1, 1):
            w.plate(h + (s * 25 * g - f * 4) * K, W.unit(f + s * g * 0.4), u, (24 * K, 4 * K, 34 * K), hue)
    elif kind == "lion":
        hoop(w, h - f * 9 * K, f, u, 16 * K, 7, 12 * K, 6 * K, (B,))
    elif kind == "camel":
        for m in (-1, 1):
            w.plate(P(11 * m, y + 18), u, f, (13 * K, 16 * K, 15 * K), C)
    elif kind == "tortoise":
        w.plate(P(0, y + 16), u, f, (28 * K, 12 * K, 32 * K), C)
    elif kind == "rhino":
        w.plate(h + (f * 17 + u * 17) * K, f, W.unit(u + f * 0.3), (6 * K, 6 * K, 22 * K), W.BLUE)
    elif kind == "giraffe":
        for g in (-1, 1):
            w.plate(h + (u * 12 + s * 4 * g - f * 5) * K, f, u, (3 * K, 3 * K, 12 * K), B)


KINDS = ("elephant", "giraffe", "tortoise", "lion", "zebra", "camel", "pig", "rhino", "bear")


def queue(w):
    # two of everything, in a line, and it goes all the way round
    n = 30
    for k in range(n):
        q = 0.70 + 4.35 * k / n
        bend = 0.20 * math.sin(3.2 * q)
        P = lambda q: W.unit((UP * math.cos(q) + S * math.sin(q)) + F * 0.20 * math.sin(3.2 * q) + F * 0.12)
        d = P(q)
        f = W.unit(P(q - 0.02) - d)
        s = np.cross(d, f)
        kind = KINDS[(5 * k) % 9]
        for g in (-1, 1):
            beast(w, d * (rise(d) + 7) + s * 34 * g, d, f, kind, (1.0, 0.92)[g > 0] * (0.85 if kind == "elephant" else 1.0))
        if k % 2 == 0:
            w.part = "bird"
            for g in (-1, 1):
                c = d * (rise(d) + 170 + 20 * math.sin(k)) + s * 24 * g
                w.plate(c, d, f, (9, 9, 24), A)
                for m in (-1, 1):
                    v = W.unit(s * m + d * 0.4 * (-1) ** k)
                    w.plate(c + v * 17, W.unit(np.cross(v, f)), v, (14, 3, 26), A)
    for g in (-1, 1):                                             # the first two are on the ramp already
        beast(w, G(12 + 27 * g, 57, 190), UP, -S, "giraffe", 0.82)


def width(x, y):
    """how wide the boat is, there"""
    t = abs(x) / HALF
    return 106 * (1 - t ** 3.2) * (0.62 + 0.38 * min(1.0, y / 110)) + 7


def boat(w):
    rows, cols = 5, 13
    for h in range(rows):
        y = 26 + 27 * h
        for j in range(cols):
            x = HALF * 2 * (j + 0.5) / cols - HALF
            for g in (-1, 1):
                if g > 0 and h in (1, 2, 3) and j == 6:           # the door
                    continue
                z = width(x, y) * g
                z1 = width(x + 14, y) * g
                z0 = width(x - 14, y) * g
                v = W.unit(F * 28 + S * (z1 - z0))
                n = W.unit(np.cross(v, UP)) * -g
                n = n if n @ S * g > 0 else -n
                w.part = "hull"
                w.plate(G(x, y, z), W.unit(n - UP * 0.28), v, (26, 9, 2 * HALF / cols * 1.02), C if (h + j) % 5 else B)
    w.part = "rib"
    for j in range(6):                                            # and you can see how it was done
        x = -210 + 84 * j
        for g in (-1, 1):
            z = width(x, 60) * g
            w.plate(G(x, 90, z * 0.90), F, UP, (9, 9, 130), W.BLUE)
        w.plate(G(x, 14, 0), UP, S, (12, 10, 2 * width(x, 20) * 0.8), W.BLUE)
    for g in (-1, 1):
        w.part = "stem"
        for m in range(5):
            w.plate(G((HALF + 6 + 5 * m) * g, 24 + 34 * m, 0), W.unit(F * g - UP * 0.15), UP, (18, 16, 34), B)
    w.part = "keel"
    w.plate(G(0, 6, 0), UP, F, (18, 10, 460), B)
    w.part = "deck"
    for j in range(9):
        x = -200 + 50 * j
        if j in (2, 6):                                           # there are two holes, for the tall ones
            continue
        w.plate(G(x, 152, 0), UP, F, (2 * width(x, 150) - 22, 6, 47), W.BLUE if j % 2 else C)


def house(w):
    for j in range(6):
        x = 42 * (j - 2.5)
        for g in (-1, 1):
            w.part = "wall"
            w.plate(G(x, 170, 50 * g), S, F, (24, 6, 40), W.BLUE)
            w.part = "pane"
            w.plate(G(x, 194, 50 * g), S, F, (18, 5, 28), A)
            w.part = "wall"
            w.plate(G(x, 212, 50 * g), S, F, (13, 6, 40), W.BLUE)
            w.part = "roof"
            if (j, g) in ((4, 1), (5, 1), (5, -1)):               # nearly
                continue
            w.plate(G(x, 236, 32 * g), W.unit(UP + S * g * 0.62), F, (78, 6, 40), B if j % 2 else C)
    for g in (-1, 1):
        w.part = "wall"
        w.plate(G(127 * g, 190, 0), F, S, (62, 6, 94), W.BLUE)
    for m, x in enumerate((70, 92, 112)):
        person(w, G(x, 222, 18 - 12 * m), UP, W.unit(S + F * (m - 1)), (A, C, B)[m], W.BLUE, (2.7, 0.8), 0.52)
    b = Bigger(w, G(-172, 156, 0), 1.7)                           # he has got a list
    c = G(-172, 156, 0)
    f = W.unit(S - F * 0.2)
    person(b, c, UP, f, A, W.BLUE, (1.5, 1.5), 1.0)
    w.part = "beard"
    b.plate(c + UP * 65 + f * 12, f, UP, (17, 6, 27), W.BLUE)
    w.part = "list"
    b.plate(c + UP * 36 + f * 38, W.unit(f - UP * 0.2), UP, (22, 3, 70), C)


def ramp(w):
    w.part = "ramp"
    for j in range(7):
        t = (j + 0.5) / 7
        w.plate(G(12, 6 + 82 * (1 - t), 104 + 190 * t), W.unit(UP + S * 0.43), S, (92, 7, 29), C if j % 2 else W.BLUE)
    w.part = "fence"
    for g in (-1, 1):
        for m in range(4):
            t = (m + 0.5) / 4
            w.plate(G(12 + 52 * g, 26 + 82 * (1 - t), 104 + 190 * t), F, W.unit(S * 190 - UP * 82), (8, 5, 48), B)


def rain(w):
    # it has only just started
    w.part = "rain"
    for k, v in enumerate(W.fibonacci(110)):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if d @ UP < -0.2:
            continue
        w.plate(d * (R + 330 + 130 * math.sin(2.1 * k)), W.tangent_pair(d)[0], W.unit(d + F * 0.25), (4, 4, 44), A if k % 2 else W.BLUE)


def neighbours(w):
    def clear(d, x, z):
        q = math.atan2(d @ S, d @ UP) % math.tau
        side = math.asin(max(-1, min(1, d @ F))) - 0.20 * math.sin(3.2 * q) - 0.12
        return d @ UP > math.cos(0.86) or 0.4 < q < 5.3 and abs(side) * R < 118

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 0.95, 1, A)
            for g in (-1, 1):                                     # not laughing
                person(w, c + f * 66 + s * 17 * g, d, f, (A, B)[(k + g) % 2], C, (0.3, 0.3), 0.66)
            return
        w.part = "tree"
        stick(w, c, c + d * 56, 12, 12, C)
        w.part = "leaf"
        for h in range(3):
            hoop(w, c + d * (62 + 23 * h), d, f, (29, 34, 20)[h], 7, 25, 9, (A,), off=0.5 * (h % 2), tilt=(-0.3, 0.1, 0.7)[h])
    spread(w, 118, clear, put)


def field(w):
    def paint(d, i, h):
        q = math.atan2(d @ S, d @ UP) % math.tau
        side = math.asin(max(-1, min(1, d @ F))) - 0.20 * math.sin(3.2 * q) - 0.12
        if 0.6 < q < 5.2 and abs(side) * R < 84:
            return ("path", C if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (B if d @ F < -0.38 else A if d @ F < 0.2 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, F)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    house(w)
    queue(w)
    ramp(w)
    boat(w)
    rain(w)
    neighbours(w)
    field(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    house(w)
    queue(w)
    ramp(w)
    boat(w)
    rain(w)
    neighbours(w)
    field(w)
    core(w)
    air.fill(w, "tree", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="ladder")
    land.first(w, "hat", "head", "arm", "man", "list", "beard", "bird", "spot", "extra", "beast", "fence", "ramp", "rib", "stem", "keel", "deck", "pane", "wall", "roof", "hull", "rain", "window", "house", "leaf", "tree", "path", "land", "core", "core")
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
    "whole": look(F * 560 + S * 960 + UP * 900, UP * 580, 104, UP),
    "ramp": look(G(-70, 90, 400), G(20, 100, 60), 104, UP),
    "line": look(W.unit(UP * math.cos(1.5) + S * math.sin(1.5) + F * 0.45) * (R + 200), W.unit(UP * math.cos(1.0) + S * math.sin(1.0) + F * 0.05) * (R + 60), 104, UP),
    "in": look(G(-190, 60, 0), G(120, 100, 0), 104, UP),
    "deck": look(G(-330, 310, 200), G(-60, 180, 0), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Zoogarden", "cytoplasm": ("Stiffbreeze", "even"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pagurus", "Charge", 4), ("Firefish", "Time", 4), ("Delphinapterus", "Space", 2), ("AngelShark", "Mass", 4), ("Heterocentrotus", "Space", 4))]
HIVES = []
