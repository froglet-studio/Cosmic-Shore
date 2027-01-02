"""A bronze giant standing with one foot on each side of a harbour, so that all the ships have to come in underneath.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onefooteachside"
SEED = 4343
NAME = "Everybody Who Comes In Looks Up"
DESCRIPTION = "It took twelve years. They made the feet first, and then they heaped up earth all round to stand on so that they could do the knees, and then more earth for the middle, and by the time they were doing his hat nobody had seen his feet since they were married. Then they dug him out. He has got a fire in one hand for the ships, and the other hand over his eyes. People come from all over the world to put their arms round his thumb, and they do not reach. He stood up for fifty-six years, and he is going to look just as good lying down. Fly in from the sea with the ships between his feet, up past the knees, and round by the fire to see his face"
ORIGIN = {
    "maker": "a town that had sold a lot of somebody else's catapults",
    "today": "twelve years, and all the bronze there was",
    "needs": "a longer arm",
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


GATE = 78.0


def wet(d):
    x, z = flat(d)
    if d @ UP < -0.5:
        return True
    if x > 64:
        return True
    if abs(x) <= 64 and abs(z) < GATE:
        return True
    return math.hypot((x + 250) / 200, z / 250) < 1


def rise(d):
    x, z = flat(d)
    if wet(d):
        return R + 5
    return R + 24 + 90 * smooth(-440, -700, x) * smooth(-0.5, -0.1, d @ UP) + 60 * smooth(330, 520, abs(z)) * smooth(-0.5, -0.1, d @ UP)


BASE = UP * (R + 40)


def G(x, y, z):
    return BASE + F * x + UP * y + S * z


def limb(w, p, q, r0, r1, n, rows, flat_=1.0, hue=None):
    v = W.unit(q - p)
    ref = S if abs(v @ S) < 0.8 else UP
    long = np.linalg.norm(q - p)
    for h in range(rows):
        t = (h + 0.5) / rows
        hoop(w, p + (q - p) * t, v, ref, r0 + (r1 - r0) * t, n, long / rows * 0.95, 9, (hue or C,), (r0 - r1) / long, 0.5 * (h % 2), flat_)


def giant(w):
    w.part = "bronze"
    for g in (-1, 1):
        z = 112 * g
        for i, (x, y, a, b) in enumerate(((52, 9, 40, 40), (20, 14, 46, 44), (-14, 14, 44, 40))):
            w.plate(G(x, y, z), UP, F, (a, 24, b * 0.86), C)
        for t in range(5):                                        # toes
            w.plate(G(82, 7, z + (t - 2) * 9.5), W.unit(UP + F * 0.3), F, (8.5, 15, 20 + (4 if t == (0 if g > 0 else 4) else 0)), C)
        limb(w, G(-8, 26, z), G(2, 146, 92 * g), 21, 31, 9, 5)
        w.part = "knee"
        hoop(w, G(4, 158, 90 * g), UP, S, 33, 9, 20, 9, (C, W.BLUE))
        w.part = "bronze"
        limb(w, G(4, 172, 88 * g), G(-2, 292, 42 * g), 34, 45, 10, 5)
    w.part = "belt"
    hoop(w, G(0, 304, 0), UP, S, 80, 18, 22, 10, (B, W.BLUE), 0, 0, 0.62)
    w.part = "bronze"
    for h, (y, r) in enumerate(((330, 68), (355, 65), (380, 70), (405, 78), (430, 82), (454, 72))):
        hoop(w, G(0, y, 0), UP, S, r, 18, 23.5, 9, (C,), (0, 0, -0.2, -0.2, 0.1, 0.9)[h], 0.5 * (h % 2), 0.56)
    for g in (-1, 1):
        w.plate(G(44, 418, 28 * g), W.unit(F + UP * 0.2), S, (42, 12, 47), C)
        for h in range(3):
            w.plate(G(41, 388 - 22 * h, 14 * g), F, S, (19, 9, 24), C)
    limb(w, G(0, 468, 0), G(2, 490, 0), 26, 24, 9, 1)
    for h, (y, r) in enumerate(((500, 27), (517, 32), (534, 34), (551, 33), (567, 26))):     # his head
        for j in range(12):
            q = math.tau * (j + 0.5 * (h % 2)) / 12
            o = S * math.sin(q) * 0.88 + F * math.cos(q)
            w.part = "face" if math.cos(q) > 0.3 else "hair"
            w.plate(G(4, y, 0) + o * r, W.unit(o + UP * (0, 0, 0, 0.1, 0.8)[h]), W.unit(S * math.cos(q) - F * math.sin(q) * 0.88), (16.5, 8, math.tau * r / 12 * 0.95), C if math.cos(q) > 0.3 else B)
    w.part = "nose"
    w.plate(G(46, 526, 0), W.unit(F + UP * 0.3), UP, (10, 13, 23), C)
    w.plate(G(41, 507, 0), F, S, (6, 6, 25), B)
    for g in (-1, 1):
        w.plate(G(41, 537, 13 * g), F, S, (9, 6, 14), W.BLUE)
        w.plate(G(46, 537, 13 * g), F, S, (6, 4, 6), A)
    w.part = "ray"
    for j in range(9):                                            # his hat
        q = -1.25 + 2.5 * j / 8
        o = W.unit(UP * math.cos(q) + S * math.sin(q))
        w.plate(G(8, 556, 0) + o * 52, F, o, (8, 6, 42), A)
    w.part = "bronze"
    limb(w, G(0, 448, 74), G(12, 486, 142), 25, 21, 8, 3)
    limb(w, G(12, 490, 146), G(26, 566, 140), 20, 14, 8, 3)
    w.plate(G(27, 580, 139), F, UP, (24, 20, 24), C)
    limb(w, G(0, 448, -74), G(56, 470, -124), 25, 20, 8, 3)
    limb(w, G(60, 474, -124), G(78, 546, -48), 19, 13, 8, 4)
    w.plate(G(78, 556, -18), UP, S, (31, 9, 44), C)              # over his eyes
    w.part = "torch"
    for h in range(3):
        hoop(w, G(27, 582 + 16 * h, 139), UP, S, 13 + 5 * h, 7, 16, 6, (B, W.BLUE), -0.4)
    w.part = "fire"
    for h in range(5):
        hoop(w, G(27, 622 + 11 * h, 139), UP, S, (15, 19, 15, 10, 5)[h], 6, 14, 6, (A,), (-0.3, 0, 0.4, 0.5, 0.6)[h], 0.5 * (h % 2))
    w.part = "cloak"
    for i in range(6):
        for h in range(9):
            z = -62 + 25 * i
            y = 452 - 29 * h
            x = -52 - 9 * h * 0.8 - 7 * math.sin(1.4 * i + 0.5 * h)
            w.plate(G(x, y, z * (1 + 0.05 * h)), W.unit(-F + UP * 0.25 + S * 0.35 * math.cos(1.4 * i + 0.5 * h)), S, (27.5, 6, 23 * (1 + 0.05 * h)), A if (i + h) % 4 else W.BLUE)


def ship(w, x, z, turn, k, K=1.0):
    d, f0, s0 = axes(x, z)
    f = f0 * math.cos(turn) + s0 * math.sin(turn)
    s = np.cross(d, f)
    c = d * (R + 8)
    P = lambda a, y, b: c + (f * a + d * y + s * b) * K
    w.part = "hull"
    for i in range(5):
        t = -1 + 0.5 * i
        b = 17 * (1 - 0.35 * t * t)
        for g in (-1, 1):
            w.plate(P(58 * t, 14 + 6 * t * t, b * g), W.unit(s * g - d * 0.3 - f * g * 0), f, (25 * K, 6 * K, 28.5 * K), (B, W.BLUE)[k % 2])
    w.plate(P(0, 15, 0), d, f, (27 * K, 5 * K, 120 * K), W.BLUE)
    w.plate(P(73, 40, 0), s, W.unit(d + f * 0.5), (9 * K, 7 * K, 46 * K), C)
    w.part = "mast"
    stick(w, P(4, 18, 0), P(4, 122, 0), 6 * K, 6 * K, C)
    w.part = "sail"
    for a in range(4):
        for b in range(3):
            w.plate(P(11 + 10 * math.sin(math.pi * (b + 0.7) / 3.4), 106 - 23 * b, (a - 1.5) * 21), W.unit(f + d * 0.35 * math.cos(math.pi * (b + 0.7) / 3.4)), s, (22 * K, 5 * K, 20 * K), (A, W.BLUE, B)[k % 3] if a % 2 else W.BLUE)
    w.part = "oar"
    for i in range(6):
        for g in (-1, 1):
            w.plate(P(-42 + 16 * i, 12, 33 * g), f, W.unit(s * g - d * 0.35), (4 * K, 4 * K, 34 * K), C)


def ships(w):
    ship(w, 0, 0, math.pi, 0, 0.92)
    ship(w, 230, 14, math.pi, 1)
    ship(w, 420, -50, math.pi - 0.2, 2)
    ship(w, 560, 150, math.pi + 0.3, 3)
    ship(w, -200, 90, 2.0, 4, 0.9)
    ship(w, -270, -110, 0.7, 5, 0.9)
    ship(w, -340, 30, 1.4, 3, 0.8)
    for i in range(10):
        ship(w, 720 + 118 * i, 280 * math.sin(2.2 * i), math.pi + 0.6 * math.sin(i), i, 0.95)


def quay(w):
    for g in (-1, 1):
        for i in range(6):
            x = -62 + 23 * i
            d, f, s = axes(x, g * GATE)
            w.part = "quay"
            w.plate(at(x, g * GATE, 18), -s * g, f, (28, 12, 24), W.BLUE if i % 2 else B)
        for i in range(14):                                       # looking up
            x = -52 + 15 * (i % 7)
            z = g * (164 + 34 * (i // 7) + 6 * math.sin(i))
            c, d = on(x, z)
            v = turned(d, -S * g + F * 0.4 * math.sin(2 * i))
            person(w, c + d * 5, W.unit(d - v * 0.2), v, (A, B, W.BLUE)[i % 3], (C, B, A)[(i // 2) % 3], (2.6, 0.5) if i % 4 == 1 else (0.5, 0.5), 0.5)
    for k in range(26):
        q = math.tau * (k + 0.5) / 26
        x, z = -250 + 206 * math.cos(q), 257 * math.sin(q)
        if x > -70 and abs(z) < 90:
            continue
        d, f, s = axes(x, z)
        o = W.unit(f * math.cos(q) + s * math.sin(q))
        w.part = "quay"
        w.plate(at(x, z, 17), o, W.unit(np.cross(d, o)), (27, 12, 56), W.BLUE if k % 2 else C)


def town(w):
    def clear(d, x, z):
        return wet(d) or d @ UP < -0.4 or (x > -110 and abs(z) < 250) or math.hypot((x + 250) / 236, z / 290) < 1

    def put(k, d, x, z):
        f = turned(d, at(-250, 0, 0) - d * R)
        home(w, d, f, (W.BLUE, W.BLUE, B)[k % 3], C if k % 4 else A, 0.88, 1 + k % 3, A if k % 2 else C)
    spread(w, 300, clear, put)


def sea(w):
    def paint(d, i, h):
        if wet(d):
            return ("sea", A if (i + 2 * h) % 3 == 0 else W.BLUE, d @ UP < 0.3 and (i + h) % 3 == 0, 0)
        return ("land", W.BLUE if (i + h) % 3 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (B, 0))


def build(w):
    giant(w)
    ships(w)
    quay(w)
    town(w)
    sea(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    giant(w)
    ships(w)
    quay(w)
    town(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "hat", "head", "arm", "man", "nose", "ray", "fire", "torch", "face", "hair", "knee", "belt", "bronze", "cloak", "mast", "oar", "hull", "sail", "window", "house", "roof", "quay", "land", "sea", "core", "core")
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
    "whole": look(F * 900 + S * 380 + UP * 760, UP * 660, 104, UP),
    "in": look(at(330, 20, 70), UP * (R + 330), 104, UP),
    "up": look(at(96, 0, 60), UP * (R + 420), 104, F),
    "face": look(G(210, 610, 60), G(0, 530, 10), 104, UP),
    "harbour": look(at(-430, -60, 210), UP * (R + 300), 104, UP),
    "far": look(-F * 760 - S * 720 + UP * 620, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Shields", "membrane": "Shipanddolphins", "cytoplasm": ("Regattaday", "clumps"), "sky": "Colossi"}
FLORA = [
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AngelShark", "Time", 4), ("Zanclus", "Charge", 4), ("Murex", "Mass", 4), ("Cucumaria", "Space", 4), ("Haliclystus", "Time", 4))]
HIVES = []
