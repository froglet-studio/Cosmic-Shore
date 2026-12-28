"""A round reading room under a very big dome, with the desks laid out like the spokes of a wheel and one person in the middle who can see everybody.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youmaywhisper"
SEED = 4362
NAME = "You May Whisper If It Is About a Book"
DESCRIPTION = "It is quite quiet. There are three hundred people in here and what you can hear is pages. The desks go out from the middle like the spokes of a wheel, and the person in the middle sits up a bit higher, inside a ring of drawers, and has been able to see everybody since 1857. The books go up the wall all the way round for three floors, on iron shelves, with little galleries, and above that it is windows, and then it is a dome as big as a hill, painted inside like the shell of an egg. Everybody has their own lamp, and a hook for a hat. Somebody at J has changed the world, and somebody at K is asleep. A pencil has just been dropped, on the far side, and it is rolling, and three hundred people are listening to it go."
ORIGIN = {
    "maker": "a librarian in exile, who wanted it round",
    "today": "three hundred hooks for hats",
    "needs": "nobody to drop anything",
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


ROOM_ = 250.0


def rise(d):
    return table(d, 292, 1.02)


def P(r, a, y):
    return G(r * math.cos(a), y, r * math.sin(a))


def books(w):
    # up the wall, all the way round, for three floors
    n = 30
    for h in range(3):
        y = 10 + 66 * h
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            o = F * math.cos(a) + S * math.sin(a)
            t = np.cross(UP, o)
            wide = math.tau * ROOM_ / n
            if h == 0 and k in (0, n - 1, 14, 15):
                continue                                          # the doors
            w.part = "case"
            w.plate(P(ROOM_ + 14, a, y + 28), o, t, (56, 6, wide * 1.02), B)
            for g in (0, 1):
                w.plate(P(ROOM_ + 1, a, y + 2 + 28 * g), UP, t, (22, 4, wide * 0.97), C)
            w.part = "book"
            for g in (0, 1):
                x = -wide / 2 + 5
                m = 0
                while x < wide / 2 - 5:
                    b = 6 + 5 * ((7 * k + 3 * m + 5 * g + h) % 3)
                    if (3 * k + m + g) % 8:
                        w.plate(P(ROOM_ + 2, a, y + 15 + 28 * g) + t * (x + b / 2), W.unit(o + t * (0.3 if (k + m) % 7 == 0 else 0)), UP, (b, 14, 18 + (k + m) % 3 * 2), (A, C, W.BLUE, B)[(k * 5 + m * 3 + h) % 4])
                    x += b + 1.6
                    m += 1
            if h:
                w.part = "gallery"
                w.plate(P(ROOM_ - 25, a, y - 2), UP, t, (30, 5, wide * 0.94), W.BLUE)
                w.plate(P(ROOM_ - 39, a, y + 20), o, t, (4, 4, wide * 0.9), C)
                w.plate(P(ROOM_ - 39, a, y + 9), o, UP, (4, 4, 17), C)
                if (k * 3 + h) % 7 == 1:
                    person(w, P(ROOM_ - 24, a, y + 1), UP, o, (A, C)[k % 2], W.BLUE, (2.5, 0.6), 0.44)


def dome(w):
    # windows, and then a dome like the inside of an egg
    n = 20
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        wide = math.tau * (ROOM_ + 6) / n
        w.part = "pane"
        for g in (-1, 1):
            w.plate(P(ROOM_ + 6, a, 246) + t * 14 * g, o, UP, (22, 4, 66), W.BLUE)
        w.part = "rib"
        e = math.tau * k / n
        stick(w, P(ROOM_ + 6, e, 208), P(ROOM_ + 6, e, 300), 11, 11, C)
        for m in range(5):
            q0, q1 = 0.25 * m, 0.25 * (m + 0.95)
            stick(w, P((ROOM_ + 6) * math.cos(q0), e, 300 + 232 * math.sin(q0)), P((ROOM_ + 6) * math.cos(q1), e, 300 + 232 * math.sin(q1)), 9, 9, C)
        w.part = "egg"
        for m in range(4):
            q = 0.25 * (m + 0.5) + 0.02
            r = (ROOM_ + 10) * math.cos(q)
            w.plate(P(r, a, 300 + 236 * math.sin(q)), W.unit(o * math.cos(q) + UP * math.sin(q) * 1.08), t, (54, 6, math.tau * r / n * 0.80), A if (k + m) % 4 else W.BLUE)
    w.part = "rib"
    hoop(w, G(0, 526, 0), UP, F, 70, 20, 13, 13, (C, W.BLUE))


def desks(w):
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        for m in range(4):
            r = 88 + 30 * m
            w.part = "desk"
            for g in (-1, 1):
                w.plate(P(r, a, 30) + t * 11 * g, W.unit(UP + t * 0.25 * g), o, (20, 4, 28), C)
                w.part = "lamp"
                if g > 0:
                    stick(w, P(r, a, 32), P(r, a, 50), 3, 3, C)
                    w.plate(P(r, a, 53), UP, o, (15, 6, 17), A)
                w.part = "page"
                w.plate(P(r, a, 34) + t * 12 * g, W.unit(UP + t * 0.25 * g), o, (11, 2.5, 15), W.BLUE)
                w.part = "desk"
                if (3 * k + m + g) % 7 == 2:
                    continue
                sleepy = (k, m, g) == (5, 1, 1)
                person(w, P(r, a, 5) + t * 31 * g, W.unit(UP - t * g * (0.8 if sleepy else 0.12)), -t * g, (A, B, C)[(k + m + g) % 3], (W.BLUE, C, B)[(k * m) % 3], (1.0, 1.2), 0.44)
            w.part = "desk"
            w.plate(P(r, a, 16), t, o, (22, 5, 27), B)
    w.part = "ring"                                               # who can see everybody
    for h, r in enumerate((54, 38, 24)):
        hoop(w, G(0, 13 + 21 * h, 0), UP, F, r, 14 - 3 * h, 19, 9, (B, C) if h % 2 == 0 else (C, W.BLUE))
    w.plate(G(0, 66, 0), UP, F, (40, 5, 40), W.BLUE)
    person(w, G(0, 69, 0), UP, W.unit(F + S * 0.4), B, C, (1.5, 0.5), 0.72)
    w.part = "pencil"                                             # and it is rolling
    c = P(176, 0.02, 12)
    stick(w, c - S * 24, c + S * 20, 7, 7, C)
    w.plate(c + S * 26, F, S, (4, 4, 9), W.BLUE)


def stacks(w):
    # and there are the ones that nobody has asked for lately
    def clear(d, x, z):
        return d @ UP > math.cos(0.70)

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        w.part = "case"
        w.plate(c + d * 54, s, f, (104, 7, 102), B if k % 3 else C)
        for g in (-1, 1):
            w.plate(c + f * 52 * g + d * 54, f, s, (108, 6, 34), C)
        w.plate(c + d * 110, d, f, (38, 6, 112), C)
        w.part = "book"
        for g in (-1, 1):
            for h in range(3):
                for m in range(4):
                    if (5 * k + 3 * h + m + g) % 6:
                        w.plate(c + s * 11 * g + d * (20 + 34 * h) + f * (22 * m - 33), W.unit(s * g), d, (17 - (k + m) % 3 * 2, 12, 25 - (m + h) % 3 * 2), (A, C, B, A)[(k + m + 2 * h + g) % 4])
        if k % 5 == 0:
            person(w, c + s * 54, d, f, (A, C)[k % 2], W.BLUE, (2.7, 0.5), 0.72)
    spread(w, 104, clear, put)


def floor_(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.55:
            return ("floor", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("land", (A if h % 4 < 2 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    desks(w)
    books(w)
    dome(w)
    stacks(w)
    floor_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    desks(w)
    books(w)
    dome(w)
    stacks(w)
    floor_(w)
    core(w)
    air.fill(w, "book", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "hat", "head", "arm", "man", "pencil", "page", "lamp", "desk", "ring", "book", "gallery", "case", "rib", "pane", "egg", "floor", "land", "core", "core")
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
    "whole": look(F * 880 + S * 460 + UP * 820, UP * 620, 104, UP),
    "room": look(G(-190, 190, 60), G(60, 110, -10), 104, UP),
    "up": look(G(60, 60, 70), G(0, 480, 0), 108, F),
    "desk": look(G(150, 90, 30), G(0, 60, 0), 104, UP),
    "down": look(G(40, 500, 30), G(0, 60, 0), 104, F),
    "stacks": look(at(520, -80, 210), at(360, 60, 120), 104, axes(520, -80)[0]),
}
PARTS = {"nucleus": "Lamp", "membrane": "Thisoneisoverdue", "cytoplasm": ("Reading", "even"), "sky": "Library"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Groundsel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Charge", 4), ("Manis", "Mass", 4), ("Tarsier", "Space", 4), ("VelvetWorm", "Time", 4), ("Anteater", "Time", 4))]
HIVES = []
