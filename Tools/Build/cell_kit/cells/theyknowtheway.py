"""A very deep well, and two oxen who bring the water up by walking down a hill.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyknowtheway"
SEED = 4280
NAME = "They Walk Down So That It Comes Up"
DESCRIPTION = "The water is a long way down. A rope goes over a wheel at the top to a leather bag as big as a bath, and the other end is tied to two oxen, who walk down a slope to pull it up and then walk backwards up the slope to let it down again. They have done it since they were small and they stop by themselves at the end. There is a wheel and a slope on every side and the bags take turns, and the water runs away in channels to the melons. Fly in over the oxen, over the edge, and all the way down the well past the bags to the bottom"
ORIGIN = {
    "maker": "somebody who was sure there was some down there",
    "today": "leather, rope, a wheel, and eight oxen",
    "needs": "melons",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.34], [0.92, 0.18, 0.36])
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


HIGH = 336.0
MOUTH = 128.0


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 4 + HIGH * (1 - smooth(0.26, 1.12, q))


def tilted(d):
    m = 0.02
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    o = turned(d, -UP) if q > 0.01 else F
    g = (rise(W.unit(d + o * m)) - rise(W.unit(d - o * m))) / (2 * m * rise(d))
    return W.unit(d - o * g), o


def ox(w, c, u, f, k, hue):
    s = np.cross(u, f)

    def at(x, z, h):
        return c + (f * x + s * z + u * h) * k
    w.part = "ox"
    for x in (-32, 0, 32):
        w.plate(at(x, 0, 58), u, f, (40 * k, 40 * k, 31 * k), hue)
    w.plate(at(24, 0, 84), W.unit(u + f * 0.3), f, (24 * k, 18 * k, 26 * k), hue)
    w.plate(at(62, 0, 66), W.unit(u + f * 0.5), W.unit(f - u * 0.5), (24 * k, 23 * k, 32 * k), hue)
    w.plate(at(80, 0, 50), W.unit(f - u * 0.3), s, (15 * k, 13 * k, 17 * k), W.BLUE)
    for m in (-1, 1):
        a, b = at(58, m * 13, 80), at(62, m * 29, 96)
        w.part = "horn"
        stick(w, a, b, 7 * k, 7 * k, C)
        stick(w, b, at(66, m * 23, 119), 6 * k, 6 * k, A)
        w.part = "ox"
        for x in (-34, 32):
            w.plate(at(x, m * 13, 20), f, u, (12 * k, 12 * k, 37 * k), hue)


ROADS = 4
OUT = (0.86, 0.50, 1.02, 0.66)


def works(w):
    for i in range(ROADS):
        a = math.tau * (i + 0.5) / ROADS
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        top = UP * (R + HIGH + 4)
        w.part = "frame"
        for m in (-1, 1):
            stick(w, top + o * 176 + t * m * 42, top + o * 104 + t * m * 30 + UP * 138, 15, 15, C)
            stick(w, top + o * 138 + t * m * 40, top + o * 96 + t * m * 30 + UP * 138, 12, 12, C)
        w.plate(top + o * 100 + UP * 146, UP, t, (17, 15, 92), C)
        w.part = "wheel"
        hub = top + o * 82 + UP * 128
        hoop(w, hub, t, o, 39, 11, 17, 12, (C, W.BLUE))
        for j in range(3):
            g = math.pi * j / 3
            v = o * math.cos(g) + UP * math.sin(g)
            w.plate(hub, t, v, (8, 9, 64), A)
        q = OUT[i]
        d = spot(a, q)
        u, f = tilted(d)
        f = W.unit(np.cross(np.cross(u, turned(d, d - UP * (d @ UP))), u))
        f = f if f @ o > 0 else -f
        s = np.cross(u, f)
        c = d * (rise(d) + 8)
        for m in (-1, 1):
            ox(w, c + s * m * 36, u, f, 1.12, W.BLUE if m > 0 else B)
        w.part = "yoke"
        w.plate(c + f * 42 + u * 104, u, s, (13, 12, 126), C)
        person(w, c - f * 62, u, f, A, C, (1.2, 2.3), 1.05)     # he is only there to talk to them
        w.part = "rope"
        # over the wheel, down the slope, and down the hole
        pts = [hub + UP * 41 + o * 4]
        for j in range(1, 9):
            e = spot(a, 0.26 + (q - 0.30) * j / 8)
            pts.append(e * (rise(e) + 104 - 24 * math.sin(math.pi * min(1.0, j / 8))))
        for j in range(8):
            v = pts[j + 1] - pts[j]
            w.plate((pts[j] + pts[j + 1]) / 2, W.unit(np.cross(v, t)), W.unit(v), (10, 10, float(np.linalg.norm(v)) * 0.95), C)
        deep = HIGH * (1.10 - (q - 0.50) / 0.52 * 0.86)
        e = top + o * 46
        n = max(2, int(deep / 44))
        for j in range(n):
            w.plate(e + UP * (124 - (124 + deep - 62) * (j + 0.5) / n), o, UP, (10, 10, (124 + deep - 62) / n * 0.95), C)
        w.part = "bag"
        b = e - UP * (deep - 26)
        hoop(w, b, UP, o, 27, 8, 34, 8, (A, B), 0.05)
        hoop(w, b - UP * 27, UP, o, 17, 6, 25, 8, (A,), -0.7)
        w.plate(b + UP * 12, UP, o, (42, 6, 42), A)


def well(w):
    n = 18
    rows = 11
    for h in range(rows):
        w.part = "well"
        y = R + 10 + (HIGH - 2) * (h + 0.5) / rows
        for j in range(n):
            a = math.tau * (j + 0.5 * (h % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(UP * y + o * MOUTH, o, np.cross(UP, o), (HIGH / rows * 0.95, 14, math.tau * MOUTH / n * 0.95), B if h % 3 else W.BLUE)
            if j % 9 == h % 9 and h < rows - 1:                   # the pigeons live down here as well
                w.part = "bird"
                p = UP * (y + 6) + o * (MOUTH - 26)
                w.plate(p, UP, np.cross(UP, o), (10, 10, 25), C)
                for m in (-1, 1):
                    w.plate(p + o * m * 17 + UP * 5, W.unit(UP - o * m * 0.4), o, (13, 4, 25), C)
                w.part = "well"
    w.part = "water"
    for r, m in ((0, 1), (44, 6), (88, 13)):
        for j in range(m):
            a = math.tau * j / m
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(UP * (R + 6) + o * r, UP, o, (42, 9, 50 if m == 1 else math.tau * r / m * 0.9), A)
    w.part = "rim"
    n = 22
    for j in range(n):
        a = math.tau * (j + 0.5) / n
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(UP * (R + HIGH + 20) + o * (MOUTH + 12), UP, np.cross(UP, o), (34, 18, math.tau * MOUTH / n), C if j % 2 else W.BLUE)


def farms(w):
    for i in range(ROADS):                                        # and off it goes to the melons
        a = math.tau * i / ROADS
        w.part = "channel"
        for j in range(26):
            q = 0.27 + 0.062 * j
            b = a + 0.12 * math.sin(3 * q)
            d = spot(b, q)
            u, f = tilted(d)
            e = spot(a + 0.12 * math.sin(3 * (q + 0.02)), q + 0.02) - d
            v = W.unit(e - u * (e @ u))
            s = np.cross(u, v)
            w.plate(d * (rise(d) + 11), u, v, (32, 9, 0.062 * rise(d) * 1.08), A)
            for m in (-1, 1):
                w.plate(d * (rise(d) + 14) + s * m * 23, u, v, (9, 17, 0.062 * rise(d) * 1.02), W.BLUE)
    made = []
    n = 0
    for i in range(420):
        z = 0.52 - 1.48 * (i + 0.5) / 420
        q = math.acos(z)
        a = 2.399963 * i
        d = spot(a, q)
        o = (d @ F) * math.sin(math.pi / 4)
        if any(d @ e > 0.962 for e in made) or any(abs(math.sin(a - math.tau * k / ROADS)) < 0.16 and math.cos(a - math.tau * k / ROADS) > 0 and q < 2.0 for k in range(ROADS)):
            continue
        if any(abs(math.sin(a - math.tau * (k + 0.5) / ROADS)) < 0.20 and math.cos(a - math.tau * (k + 0.5) / ROADS) > 0 and q < 1.32 for k in range(ROADS)):
            continue
        made.append(d)
        n += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        k = n % 6
        if k in (0, 2, 4):
            for x in (-1, 0, 1):
                for g in (-1, 0, 1):
                    if (x + g + n) % 2:
                        continue
                    w.part = "melon"
                    p = c + f * 40 * x + s * 42 * g
                    w.plate(p + d * 16, d, s, (27, 26, 33), C)
                    w.part = "leaf"
                    for m in (-1, 1):
                        w.plate(p + f * m * 21 + d * 11, W.unit(d + f * m * 0.6), W.unit(s + f * 0.4), (18, 5, 27), B)
        elif k == 1:
            w.part = "palm"
            v = W.unit(d + s * 0.18)
            for h in range(4):
                w.plate(c + v * (20 + 38 * h), s, v, (15 - 2 * h, 15 - 2 * h, 37), W.BLUE if h % 2 else C)
            for j in range(7):
                g = math.tau * j / 7
                x = f * math.cos(g) + s * math.sin(g)
                w.plate(c + v * 162 + x * 35 + d * 2, W.unit(d + x * 0.5), W.unit(x - d * 0.4), (18, 5, 66), B)
        elif k == 3:
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + f * m * 34 + d * 26, f, s, (50, 9, 84), W.BLUE)
                w.plate(c + s * m * 42 + d * 26, s, f, (50, 9, 58), W.BLUE)
            w.plate(c + f * 39 + d * 21, f, d, (22, 6, 38), A)
            w.plate(c + d * 54, d, f, (84, 9, 100), B)
        else:
            person(w, c, d, turned(d, f * math.cos(n) + s * math.sin(n)), (A, B)[n % 2], C, (2.6, 2.6) if n % 4 else (0.5, 1.2), 0.95)
            w.part = "melon"
            if n % 4:
                w.plate(c + d * 128, d, s, (33, 31, 40), C)


def hill(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.185:
            return None
        a = math.atan2(d @ S, d @ F)
        e = min(abs(math.sin(a - math.tau * (k + 0.5) / ROADS)) if math.cos(a - math.tau * (k + 0.5) / ROADS) > 0 else 9 for k in range(ROADS))
        if q < 1.24 and e * math.sin(q) * rise(d) < 92:
            return ("road", C, False, 0)
        if q < 1.15:
            return ("hill", B if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        k = math.floor(5 * a) + math.floor(7 * q)
        return ("field", (A, W.BLUE, B, W.BLUE)[k % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    works(w)
    well(w)
    farms(w)
    hill(w)
    core(w)
    air.fill(w, "bucket", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="drop")
    land.first(w, "hat", "man", "horn", "yoke", "wheel", "bag", "rope", "ox", "frame", "bird", "rim", "water", "well", "channel", "melon", "leaf", "palm", "house", "road", "hill", "field", "core")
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
    "whole": look(F * 820 + S * 300 + UP * 960, UP * 560, 104, UP),
    "in": look(UP * (R + HIGH + 210) + F * 175 + S * 30, UP * (R + 170), 104, F),
    "down": look(UP * (R + HIGH + 40) - F * 66 - S * 60, UP * (R + 20) + F * 20, 104, F),
    "up": look(UP * (R + 46) - F * 40, UP * (R + 400) + F * 12, 104, F),
    "oxen": look(spot(0.45, 1.02) * (R + 330), spot(math.pi / 4, 0.80) * (rise(spot(math.pi / 4, 0.80)) + 60), 104, UP),
    "far": look(-F * 900 + S * 420 + UP * 520, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Camels", "membrane": "Horseshoes", "cytoplasm": ("Bailing", "streams"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Calopteryx", "Charge", 4), ("WaterBug", "Space", 4), ("Mudskipper", "Time", 4), ("Caddis", "Mass", 4), ("Hydrochoerus", "Charge", 4))]
HIVES = []
