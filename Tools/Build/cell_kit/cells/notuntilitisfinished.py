"""Six harvesters going across a field as big as a country, one behind the shoulder of the next, in the dark.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notuntilitisfinished"
SEED = 4313
NAME = "Nobody Goes to Bed until It Is In"
DESCRIPTION = "It is going to rain on Thursday. So all the neighbours have come with their machines, six of them in a slanting row with the lights on, and they have been going since yesterday. On one side of them the wheat is standing up and on the other side it is not. Lorries drive along beside them and are filled without anybody stopping. Somebody's mother drives out with sandwiches. At the edge of the field are the grain towers, as tall as churches, the only tall thing for a hundred miles. Fly low over the standing wheat at the lights, between two of the machines through the dust, and up the side of the towers"
ORIGIN = {
    "maker": "neighbours, who heard about Thursday",
    "today": "six machines with their lights on",
    "needs": "sandwiches",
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


def front(z):
    # one behind the shoulder of the next
    return 190 - 0.62 * z


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def standing(d):
    x, z = flat(d)
    lane = round(z / 152)
    return x > 118 - 0.62 * 152 * lane - 60 * 0 and x < 1290 and abs(z) < 640


def rise(d):
    x, z = flat(d)
    return R + 6 + (34 if standing(d) else 0) + 9 * math.sin(3 * d @ S + 4 * d @ F)


def machine(w, i):
    z = 152 * (i - 2.5) + 76 * 0
    lane = round(z / 152 + 1e-6)
    z = 152 * (i - 3) + 0
    x = 60 - 0.62 * z
    d, f, s = axes(x, z)
    c = d * (R + 10)

    def p(a, b, h):
        return c + f * a + s * b + d * h
    w.part = "wheel"
    for g in (-1, 1):
        hoop(w, p(6, 50 * g, 38), s, d, 30, 9, 21, 20, (W.BLUE, B))
        hoop(w, p(-86, 42 * g, 24), s, d, 17, 7, 17, 15, (W.BLUE, B))
    w.part = "body"
    for g in (-1, 1):
        w.plate(p(-34, 21 * g, 84), d, f, (40, 62, 128), C)
    w.plate(p(-108, 0, 72), W.unit(f - d * 0.4), s, (46, 12, 72), C)
    w.part = "bin"
    for g in (-1, 1):
        w.plate(p(-52, 34 * g, 128), W.unit(s * g - d * 0.6), f, (28, 7, 84), C)
    w.plate(p(-52, 0, 122), d, f, (52, 12, 78), A)
    w.part = "cab"
    for g in (-1, 1):
        w.plate(p(48, 22 * g, 128), s, d, (36, 5, 52), W.BLUE)
    w.plate(p(48, 0, 158), d, s, (46, 7, 58), C)
    person(w, p(44, 0, 100), d, f, A, B, (1.2, 1.2), 0.55)
    w.part = "feeder"
    w.plate(p(62, 0, 48), W.unit(d + f * 0.5), W.unit(f - d * 0.5), (44, 24, 62), C)
    w.part = "header"
    for k in range(5):
        w.plate(p(94, 28 * (k - 2), 36), W.unit(f + d * 0.4), s, (30, 8, 27), C)
    w.part = "reel"
    for k in range(6):
        a = math.tau * k / 6 + 0.3 * i
        o = f * math.cos(a) + d * math.sin(a)
        for g in (-1, 1):
            w.plate(p(124, 34 * g, 62) + o * 27, o, s, (12, 5, 64), B)
    w.part = "light"
    for g in (-2, -1, 1, 2):
        w.plate(p(74, 15 * g, 164), f, s, (12, 9, 12), W.BLUE)
    for g in (-1, 1):                                             # and they have been on since yesterday
        for k in range(4):
            v = W.unit(f - d * 0.22 + s * 0.16 * g)
            w.plate(p(150, 26 * g, 158) + v * 46 * k, W.unit(np.cross(v, s)), v, (9 + 3 * k, 5, 40), W.BLUE)
    w.part = "dust"
    for k in range(9):
        e, f2, s2 = axes(x - 150 - 24 * k, z + 32 * math.sin(2.4 * k + i))
        w.plate(e * (R + 34 + 50 * ((k * 0.618 + 0.2 * i) % 1) + 4 * k), W.unit(e + s2 * math.sin(k)), W.unit(f2 + s2 * math.cos(3 * k)), (15 + k, 8, 19 + k), W.BLUE)
    if i % 2:                                                     # without anybody stopping
        w.part = "auger"
        a, b = p(-40, 40, 140), p(-40, 118, 168)
        w.plate((a + b) / 2, f, W.unit(b - a), (13, 13, 80), C)
        w.part = "grain"
        for k in range(5):
            w.plate(p(-40 + 5 * math.sin(k), 126 + 3 * k, 154 - 14 * k), d, f, (11, 9, 11), A)
        lorry(w, x - 40 - 34, z + 140)


def lorry(w, x, z):
    d, f, s = axes(x, z)
    c = d * (R + 10)

    def p(a, b, h):
        return c + f * a + s * b + d * h
    w.part = "lorry"
    for g in (-1, 1):
        w.plate(p(0, 29 * g, 52), s, f, (40, 6, 128), B)
    for g in (-1, 1):
        w.plate(p(66 * g, 0, 52), f, s, (40, 6, 50), B)
    w.plate(p(94, 0, 48), f, d, (52, 40, 60), B)
    w.part = "load"
    for k in range(3):
        w.plate(p(-40 + 40 * k, 0, 62 + 7 * (k == 1)), d, f, (46, 14, 37), A)
    w.part = "wheel"
    for a in (-46, 0, 92):
        for g in (-1, 1):
            w.plate(p(a, 29 * g, 14), s, d, (25, 10, 25), W.BLUE)


def machines(w):
    for i in range(1, 6):
        machine(w, i)
    machine(w, 0)


def wheat(w):
    n = 0
    for i in range(1900):
        z = 1 - 2 * (i + 0.5) / 1900
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        x, y = flat(d)
        if abs(y) > 640 or x < 0:
            continue
        lane = round(y / 152)
        if x < 60 - 0.62 * 152 * lane + 190 or x > 1270:
            continue
        n += 1
        f = turned(d, F)
        c = d * (rise(d) + 2)
        w.part = "wheat"
        s = np.cross(d, f)
        for g in range(2):
            v = W.unit(d + f * (0.10 + 0.12 * math.sin(0.02 * x + 0.01 * y)) + s * 0.24 * (2 * g - 1))
            w.plate(c + v * 27, W.unit(np.cross(v, s)), v, (6, 4, 50), A)
            w.part = "ear"
            w.plate(c + v * 63, W.unit(np.cross(v, s)), v, (10, 7, 23), A)
            w.part = "wheat"


def towers(w):
    # the only tall thing for a hundred miles
    for i in range(4):
        d, f, s = axes(-560, 118 * (i - 1.5))
        c = d * (rise(d) + 2)
        w.part = "tower"
        for h in range(7):
            hoop(w, c + d * (26 + 51 * h), d, f, 48, 10, 48, 11, (B, W.BLUE) if i % 2 else (B,))
        w.part = "cap"
        hoop(w, c + d * 392, d, f, 34, 8, 40, 10, (C,), 1.0)
    d, f, s = axes(-640, 0)
    c = d * (rise(d) + 2)
    w.part = "tower"
    for h in range(9):
        for g in (-1, 1):
            w.plate(c + d * (28 + 52 * h) + f * 24 * g, f, d, (70, 9, 50), C if h == 8 else W.BLUE)
            w.plate(c + d * (28 + 52 * h) + s * 34 * g, s, d, (36, 9, 50), C if h == 8 else B)
    w.part = "cap"
    for g in (-1, 1):
        w.plate(c + d * 496 + s * 18 * g, W.unit(d + s * g * 0.8), f, (46, 8, 66), C)
    w.part = "rail"
    for g in (-1, 1):
        for k in range(26):
            e, f2, s2 = axes(-466, 34 * (k - 12.5))
            e = W.unit(at(-466 + 20 * g, 34 * (k - 12.5), 0))
            w.plate(e * (rise(e) + 6), e, s2, (7, 9, 32), W.BLUE)
    w.part = "wagon"
    for k in range(6):
        z = 118 * (k - 2.5)
        e, f2, s2 = axes(-466, z)
        q = e * (rise(e) + 12)
        w.plate(q + e * 44, f2, s2, (52, 40, 98), (C, B)[k % 2])
        w.plate(q + e * 12, f2, s2, (11, 34, 84), W.BLUE)


def rest(w):
    d, f, s = axes(-210, 330)                                     # sandwiches
    c = d * (rise(d) + 3)
    w.part = "car"
    w.plate(c + d * 26, d, f, (46, 26, 104), A)
    w.plate(c + d * 50 - f * 8, d, f, (40, 20, 54), W.BLUE)
    for k in range(6):
        a = math.tau * k / 6
        p = c - f * 128 + f * 44 * math.cos(a) + s * 44 * math.sin(a)
        person(w, p, d, -f * math.cos(a) - s * math.sin(a), (A, C, B)[k % 3], (C, W.BLUE)[k % 2], (1.7, 0.8), 0.85)
    w.part = "cloth"
    w.plate(c - f * 128 + d * 3, d, f, (52, 6, 52), W.BLUE)
    n = 0
    for i in range(300):                                          # on this side it is not
        z = 1 - 2 * (i + 0.5) / 300
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        x, y = flat(d)
        if abs(y) > 600 or x > -40 - 0.62 * y - 330 and x > -760 or abs(x + 560) < 175 and abs(y) < 420 or x > 0:
            continue
        n += 1
        f = turned(d, F)
        c = d * (rise(d) + 2)
        if n % 4 == 0:
            home(w, d, f, C, B, 0.9, 1, C)
        else:
            w.part = "bale"
            hoop(w, c + d * 26, np.cross(d, f), d, 18, 8, 34, 15, (A, C))


def field(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) > 640:
            return ("grass", B if (i + h) % 2 else W.BLUE, True, 0)
        if standing(d):
            return ("crop", A, False, 0)
        return ("stubble", C if round(z / 38) % 2 == 0 else B, x < -760 and (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    machines(w)
    towers(w)
    rest(w)
    wheat(w)
    field(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "hat", "head", "arm", "man", "light", "reel", "cab", "grain", "auger", "load", "wheel", "feeder", "header", "bin", "body", "lorry", "car", "cloth", "wagon", "rail", "cap", "tower", "dust", "ear", "wheat", "bale", "window", "house", "roof", "crop", "stubble", "grass", "core")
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
    "whole": look(-F * 320 + S * 820 + UP * 960, UP * 470 + F * 60, 104, UP),
    "lights": look(at(470, 60, 170), at(60, 0, 90), 104, UP),
    "row": look(at(-330, -420, 230), at(120, 60, 70), 104, UP),
    "between": look(at(-190, -76, 110), at(160, -76, 90), 104, UP),
    "towers": look(at(-270, -330, 210), at(-600, 0, 240), 104, UP),
    "far": look(-F * 960 - S * 420 + UP * 620, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Notscared", "cytoplasm": ("Threshing", "streams"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Mass", 4), ("Meleagris", "Charge", 4), ("Gallus", "Space", 4), ("Firefish", "Time", 4), ("Ceratotherium", "Mass", 2))]
HIVES = []
