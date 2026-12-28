"""A brick tower with a road going round and round it, being built up to the sky by people who have all just started speaking different languages.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyunderstandstheforeman"
SEED = 4377
NAME = "Nobody Understands the Foreman"
DESCRIPTION = "It was going very well until Tuesday. They were up in the clouds and somebody asked for a brick, and got a bucket. Then somebody asked for a bucket. Now there are seventy two languages on the scaffolding, and it is wider on one side than on the other. The road still goes up."
ORIGIN = {
    "maker": "everybody, until Tuesday",
    "today": "a tower with a road going round it",
    "needs": "somebody who can say bucket",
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


STEP, TURNS, N = 52.0, 7.4, 24                            # how high each time round


def rise(d):
    return table(d, 330, 0.92)


def spot_(t, out=0.0, y=0.0):
    """t turns up the road"""
    q = math.tau * t
    h = STEP * t
    r = 214 - 19.5 * t
    o = F * math.cos(q) + S * math.sin(q)
    return UP * (BASE + h + y) + o * (r + out) + F * (0.00026 * h * h), o, S * math.cos(q) - F * math.sin(q), r


def tower(w):
    for j in range(int(TURNS * N)):
        t = (j + 0.5) / N
        gone = t > 5.6 and math.sin(math.tau * t + 0.6) > 0.35    # nobody has done this bit
        p, o, f, r = spot_(t)
        wide = math.tau * r / N
        if not gone:
            w.part = "road"
            w.plate(spot_(t, 21)[0], UP, f, (37, 9, wide * 1.08), C)
            w.part = "brick"
            if j % 2 == 0:
                w.plate(p + UP * 28, o, UP, (wide * 0.93, 15, 49), B if (j // 2) % 4 else W.BLUE)
            else:                                                 # and a round top
                w.plate(p + UP * 43, o, f, (19, 15, wide * 0.93), B)
                w.part = "arch"
                for g in (-1, 1):
                    w.plate(p + UP * 28 + f * wide * 0.33 * g, o, W.unit(UP - f * 0.9 * g), (9, 14, 17), W.BLUE)
        if j % 5 == 2 and not gone:
            c = spot_(t, 24, 7)[0]
            person(w, c, UP, f if j % 2 else -f, (A, C, W.BLUE)[j % 3], (B, W.BLUE, A)[(j // 3) % 3], (0.4 + (j % 3), 1.5), 0.36)
        elif j % 10 == 6 and not gone:
            c = spot_(t, 22, 7)[0]
            w.part = "cart"
            w.plate(c + UP * 12, UP, f, (19, 5, 31), W.BLUE)
            w.plate(c + UP * 20, UP, f, (16, 11, 24), A)
            for g in (-1, 1):
                w.plate(c + o * 12 * g + UP * 7, o, f, (14, 3, 14), A)
    w.part = "inner"                                              # there is another one inside, for the stairs
    for h in range(9):
        c = G(0.00026 * (42 * h) ** 2, 24 + 42 * h, 0)
        for m in range(6):
            q = math.tau * m / 6 + 0.32 * h
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(c + o * 46, UP, o, (24, 7, 40), A if m % 2 else W.BLUE)


def cranes(w):
    for k, t in enumerate((3.12, 4.4, 5.3, 6.2, 7.0)):
        p, o, f, r = spot_(t, 20, 6)
        w.part = "crane"
        stick(w, p, p + UP * 74, 8, 8, W.BLUE)
        tip = p + UP * 96 + o * 58
        stick(w, p + UP * 60, tip, 8, 8, W.BLUE)
        w.part = "rope"
        stick(w, tip, tip - UP * (76 + 20 * (k % 3)), 3, 3, C)
        w.part = "load"
        w.plate(tip - UP * (88 + 20 * (k % 3)), UP, o, (24, 17, 30), (C, A)[k % 2])
    w.part = "pole"
    for k in range(20):                                           # some of these are holding it up
        t = 5.2 + 1.9 * k / 20
        p, o, f, r = spot_(t, 38, 4)
        stick(w, p - UP * 24, p + UP * 72, 5, 5, W.BLUE)
        if k % 2:
            w.part = "plank"
            w.plate(p + UP * 46 - o * 8, UP, f, (20, 4, 50), C)
            w.part = "pole"


def cloud(w):
    for k in range(17):
        q = math.tau * k / 17
        r = 196 + 40 * math.sin(3 * q + 1)
        o = F * math.cos(q) + S * math.sin(q)
        c = G(0, 268 + 15 * math.sin(2 * q), 0) + o * r
        w.part = "cloud"
        size = 23 + 10 * math.sin(4 * k)
        for m in (-1, 0, 1):
            hoop(w, c + (S * math.cos(q) - F * math.sin(q)) * 25 * m, S * math.cos(q) - F * math.sin(q), UP, size * (1.25 if m == 0 else 0.8), 6, 24, 7, (W.BLUE,), off=0.5 * (m % 2), tilt=0.5 * m)


def ground_floor(w):
    for k in range(11):                                           # everybody is explaining something
        q = math.tau * k / 11
        r = 292
        c = G(r * math.cos(q), 5, r * math.sin(q))
        o = F * math.cos(q) + S * math.sin(q)
        t = S * math.cos(q) - F * math.sin(q)
        for g in (-1, 1):
            person(w, c + t * 24 * g, UP, -t * g, (A, B, C)[(k + g) % 3], (C, A, W.BLUE)[(k + 2 * g) % 3], (1.6 + 0.4 * g, 2.6 if k % 2 else 1.0), 0.72)
        w.part = "bucket" if k % 2 else "pile"
        if k % 2:
            hoop(w, c + o * 40 + UP * 15, UP, F, 14, 7, 26, 4, (A,), tilt=-0.25)
        else:
            for m in range(6):
                w.plate(c + o * 44 + t * (17 * (m % 3) - 17) + UP * (8 + 14 * (m // 3)), UP, t, (30, 12, 15), C if m % 2 else B)

    def clear(d, x, z):
        return d @ UP > math.cos(0.84)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 4 == 1:                                            # bricks, and they are still coming
            w.part = "pile"
            for h in range(4):
                for m in range(4 - h):
                    w.plate(c + s * (m - (3 - h) / 2) * 31 + d * (12 + 21 * h), d, f, (29, 19, 60), C if (h + m) % 3 else B)
            return
        if k % 4 == 3:                                            # a kiln
            w.part = "kiln"
            for h in range(3):
                hoop(w, c + d * (17 + 31 * h), d, f, 43 - 10 * h, 9, 31, 8, (B, W.BLUE), tilt=0.35, off=0.5 * (h % 2))
            w.part = "smoke"
            for m in range(3):
                w.plate(c + d * (116 + 27 * m) + f * 9 * m, W.unit(d + f * math.sin(m)), s, (20 + 7 * m, 15, 20 + 7 * m), W.BLUE)
            return
        home(w, d, f, (W.BLUE, C)[k % 2], (B, W.BLUE)[k % 2], 0.95, 1 + k % 3, A)
    spread(w, 128, clear, put)


def plain(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.60:
            return ("yard", W.BLUE if (i + h) % 3 else C, False, 0)
        if abs(d @ F + 0.25 * math.sin(3 * (d @ UP))) < 0.13 and t > 0.8:
            return ("water", W.BLUE, False, 5)
        return ("land", (A if d @ S > -0.25 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    cranes(w)
    tower(w)
    cloud(w)
    ground_floor(w)
    plain(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cranes(w)
    tower(w)
    cloud(w)
    ground_floor(w)
    plain(w)
    core(w)
    air.fill(w, "bucket", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="note")
    land.first(w, "hat", "head", "arm", "man", "load", "rope", "crane", "cart", "bucket", "plank", "pole", "arch", "road", "brick", "inner", "pile", "smoke", "kiln", "cloud", "window", "house", "roof", "yard", "water", "land", "core", "core")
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
    "whole": look(F * 760 + S * 860 + UP * 960, UP * 640, 104, UP),
    "road": look(G(290, 210, 110), G(120, 190, -40), 104, UP),
    "up": look(G(70, 40, 60), G(60, 400, -10), 108, S),
    "top": look(G(-150, 560, 230), G(30, 380, 0), 104, UP),
    "foot": look(G(60, 90, 430), G(0, 200, 0), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 540, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Skyislands", "cytoplasm": ("Goingup", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shoebill", "Space", 4), ("Argyroneta", "Time", 4), ("Mudskipper", "Mass", 4), ("Podiceps", "Charge", 4), ("VampireSquid", "Charge", 4))]
HIVES = []
