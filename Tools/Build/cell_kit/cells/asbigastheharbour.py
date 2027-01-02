"""A fishing net as big as a harbour, spread over the boats and the houses to be mended, with people sitting all over it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "asbigastheharbour"
SEED = 4293
NAME = "One Knot at a Time"
DESCRIPTION = "They have hung it up to dry over everything, because there is nowhere else that it would go. It lies on the masts and the chimneys and the church, and the entire village is sitting on it with wooden needles, tying up the holes. A porpoise made the big one. Somebody's grandmother started at the lighthouse end on Monday, and she is not going to look up until she meets her sister coming the other way. The cats walk about on top. Fly under the net over the boats, up through the porpoise's hole, and along the top past the grandmother"
ORIGIN = {
    "maker": "everybody's grandmother",
    "today": "string, and a very great deal of it",
    "needs": "somewhere to spread it out",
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


HOLD = [(0, 0, 300), (-190, 150, 210), (210, 120, 235), (170, -190, 205), (-200, -170, 225), (-20, 330, 190), (390, -30, 200), (-400, 20, 215), (20, -380, 195), (330, 330, 170), (-350, 330, 180), (350, -330, 180), (-340, -350, 170)]
STEP = 58
SPAN = 10
TORN = (150, 20)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 4 + 30 * smooth(0.60, 0.68, q + 0.05 * math.sin(3 * math.atan2(d @ S, d @ F)))


def net(x, z):
    # it hangs from whatever there is
    h = 96.0
    for a, b, t in HOLD:
        h = max(h, t - 0.62 * math.hypot(x - a, z - b))
    edge = math.hypot(x, z) / 640
    return h * (1 - 0.55 * smooth(0.82, 1.05, edge))


def torn(x, z):
    q = math.hypot(x - TORN[0], (z - TORN[1]) * 1.15)
    return q < 88 + 12 * math.sin(5 * math.atan2(z - TORN[1], x - TORN[0]))


def inside(x, z):
    return math.hypot(x, z) < 625 and not torn(x, z)


def mesh(w):
    for i in range(-SPAN, SPAN + 1):
        for j in range(-SPAN, SPAN + 1):
            x, z = i * STEP, j * STEP
            if not inside(x, z):
                continue
            p = at(x, z, net(x, z))
            d = W.unit(p)
            new = math.hypot(x + 300, z - 170) < 130               # this bit is done
            w.part = "knot"
            if (i + j) % 2 == 0:
                w.plate(p, d, turned(d, F + S), (13, 13, 13), W.BLUE if not new else C)
            w.part = "net"
            for a, b in ((STEP, 0), (0, STEP)):
                if inside(x + a, z + b):
                    q = at(x + a, z + b, net(x + a, z + b))
                    v = q - p
                    w.plate((p + q) / 2, d, W.unit(v), (9, 7, float(np.linalg.norm(v)) - 14), A if new else C)


def sitters(w):
    n = 0
    for i in range(46):
        a = 2.399963 * i
        q = 85 * math.sqrt(i + 0.8)
        x, z = q * math.cos(a), q * math.sin(a)
        if not inside(x, z) or q > 560:
            continue
        n += 1
        d, f, s = axes(x, z)
        p = at(x, z, net(x, z) + 8)
        if n % 6 == 0:                                            # and a cat
            w.part = "cat"
            w.plate(p + d * 17, d, f, (14, 17, 34), B)
            w.plate(p + d * 32 + f * 17, d, f, (15, 14, 15), B)
            w.plate(p + d * 36 - f * 20, f, d, (5, 5, 34), B)
            for g in (-1, 1):
                w.plate(p + d * 43 + f * 17 + s * g * 5, f, d, (5, 4, 9), B)
            continue
        o = f * math.cos(2 * a) + s * math.sin(2 * a)
        big = n == 4
        k = 1.5 if big else 0.95
        person(w, p - d * 26 * k, d, o, (B, W.BLUE, A)[n % 3] if not big else B, (W.BLUE, A, B)[n % 3] if not big else W.BLUE, (1.1, 1.9 if n % 2 else 1.3), k)
        w.part = "needle"
        stick(w, p + d * 48 * k + o * 26 * k, p + d * 20 * k + o * 56 * k, 6 * k, 5 * k, W.BLUE)
        w.part = "ball"
        w.plate(p + np.cross(d, o) * 27 * k + d * 9, d, o, (18 * k, 17 * k, 18 * k), A if n % 2 else C)
    for j in range(13):                                           # a porpoise made this one
        a = math.tau * j / 13
        x, z = TORN[0] + 106 * math.cos(a), TORN[1] + 94 * math.sin(a)
        d, f, s = axes(x, z)
        w.part = "end"
        w.plate(at(x * 0.0 + TORN[0] + 88 * math.cos(a), TORN[1] + 78 * math.sin(a), net(x, z) - 14), W.unit(d + f * 0.4), W.unit(d - (f * math.cos(a) + s * math.sin(a)) * 0.6), (7, 6, 36), C)


def under(w):
    for n, (x, z, t) in enumerate(HOLD):
        d, f, s = axes(x, z)
        if n == 0 or n in (1, 2, 3, 4):                           # boats
            k = 1.25 if n == 0 else 0.85
            f = turned(d, F + S * (n - 2) * 0.5)
            s = np.cross(d, f)
            c = at(x, z, 8)
            w.part = "hull"
            for j in range(5):
                y = 36 * (j - 2)
                b = (1 - (abs(j - 2) / 2.7) ** 2) * 34
                for g in (-1, 1):
                    w.plate(c + (f * y + s * g * b + d * 18) * k, W.unit(s * g - d * 0.45), W.unit(f - s * g * 0.28 * (j - 2)), (34 * k, 8 * k, 37 * k), B if n % 2 else C)
                w.plate(c + (f * y + d * 30) * k, d, f, (max(12, 2 * b - 18) * k, 6 * k, 34 * k), W.BLUE)
            w.part = "mast"
            stick(w, c + d * 34 * k, at(x, z, t - 9), 11, 11, W.BLUE)
            stick(w, c + d * 96 * k - f * 46, c + d * 96 * k + f * 46, 8, 8, W.BLUE)
            w.part = "cabin"
            w.plate(c + (d * 50 - f * 42) * k, d, f, (34 * k, 30 * k, 34 * k), A)
        else:
            home(w, d, turned(d, UP), (W.BLUE, B)[n % 2], t - 14 - (rise(d) - R), 1.15)


def home(w, d, f, hue, tall, k):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    w.part = "window"
    for g in (-1, 1):
        w.plate(c + (f * 37 + s * g * 20 + d * 32) * k, f, d, (15 * k, 5 * k, 22 * k), A)
    w.part = "house"
    for g in (-1, 1):
        w.plate(c + (f * g * 29 + d * 27) * k, f, s, (54 * k, 9 * k, 82 * k), hue)
        w.plate(c + (s * g * 39 + d * 27) * k, s, f, (54 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 19 + d * 68) * k, W.unit(d + f * g * 0.8), s, (48 * k, 8 * k, 92 * k), C if hue != C else B)
    w.part = "chimney"
    stick(w, c + (s * 20 + d * 84) * k, c + s * 20 * k + d * max(tall, 108 * k), 17 * k, 17 * k, W.BLUE)


def rest(w):
    d = spot(2.3, 1.30)                                           # the lighthouse end
    f = turned(d, UP)
    c = d * (rise(d) - 3)
    w.part = "light"
    for h in range(7):
        hoop(w, c + d * (18 + 36 * h), d, f, 40 - 3 * h, 9, 35, 9, (C,) if h % 2 else (W.BLUE,))
    hoop(w, c + d * 268, d, f, 17, 6, 30, 8, (A,))
    hoop(w, c + d * 292, d, f, 13, 6, 24, 8, (B,), 1.0)
    made = [d]
    k = 0
    for i in range(300):
        e = spot(2.399963 * i, math.acos(0.30 - 1.26 * (i + 0.5) / 300))
        if any(e @ g > 0.955 for g in made):
            continue
        made.append(e)
        k += 1
        if k % 4 == 0:
            f = turned(e, UP + S * math.sin(k))
            s = np.cross(e, f)
            c = e * (rise(e) + 3)
            w.part = "barrow"
            for j in range(3):
                hoop(w, c + s * (30 * j - 30) + e * 20, e, f, 13, 7, 34, 7, (C,))
                w.plate(c + s * (30 * j - 30) + e * 34, e, W.unit(s + f * math.sin(j)), (13, 8, 25), A)
            person(w, c + f * 52, e, -f, B, W.BLUE, (0.9, 1.4), 1.0)
        else:
            home(w, e, turned(e, UP + F * 0.4 * math.sin(2 * k)), (W.BLUE, B, W.BLUE)[k % 3], 0, 0.95)


def country(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP))) + 0.05 * math.sin(3 * math.atan2(d @ S, d @ F))
        if q < 0.60:
            return ("water", A, False, 0)
        return ("quay" if q < 0.72 else "town", W.BLUE if q < 0.72 or (i + h) % 3 else B, q > 0.72 and (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sitters(w)
    mesh(w)
    under(w)
    rest(w)
    country(w)
    core(w)
    air.fill(w, "fish", "shoal", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="anchor")
    land.first(w, "cat", "needle", "ball", "hat", "head", "arm", "man", "end", "knot", "net", "mast", "window", "chimney", "light", "barrow", "cabin", "hull", "roof", "house", "water", "quay", "town", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 960, UP * 470, 104, UP),
    "top": look(at(-330, 120, 330), at(60, 0, 190), 104, UP),
    "under": look(at(-120, -20, 100), at(190, 40, 130), 104, UP),
    "hole": look(at(150, 20, 60), at(110, 10, 330), 104, F),
    "gran": look(at(-60, -260, 330), at(40, 40, 230), 104, UP),
    "far": look(-F * 760 - S * 620 + UP * 700, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Anchors", "membrane": "Moonfisher", "cytoplasm": ("Angling", "layers"), "sky": "Everythingup"}
FLORA = [
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lybia", "Time", 4), ("Porpita", "Charge", 4), ("Hammerhead", "Mass", 2), ("SpiderCrab", "Space", 4), ("Firefish", "Charge", 4))]
HIVES = []
