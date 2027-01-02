"""A village that a volcano has covered up, slowly, with black rock, all except for the church tower.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itstoppedatthealtar"
SEED = 4345
NAME = "It Stopped Just Before the Altar"
DESCRIPTION = "It began in a farmer's field, on a Saturday, while he was ploughing it. First there was a crack and then there was a hill, and by the end of the week the hill was higher than the church. It was never in any hurry. It came down the street about as fast as you can eat a biscuit, and everybody had time to take the doors off and the windows out and carry the piano up the road. It went in at the front of the church and all the way along, and it stopped just before the altar, and nobody has ever said why. Then it went cold. The farmer has put up a sign to say that he used to own a volcano. Fly low over the black waves of rock, in at the top of the tower, and down the inside of the church"
ORIGIN = {
    "maker": "a farmer, who was only ploughing",
    "today": "one crack, and nine years",
    "needs": "somebody to help with the piano",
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


NAVE, WIDE, MOUTH = -270.0, 74.0, 40.0
HILL = W.unit(at(690, -120, 0))


def rise(d):
    x, z = flat(d)
    t = math.acos(max(-1.0, min(1.0, d @ HILL)))
    q = math.atan2(d @ S, d @ UP)
    peak = 400 * smooth(0.86, 0.13, t) - 130 * smooth(0.13, 0.03, t)
    lump = 26 * math.sin(0.019 * x + 1.4 * math.sin(0.013 * z)) + 14 * math.sin(0.037 * z + 0.01 * x) + 12 * math.sin(0.05 * x - 0.03 * z)
    lava = 104 + lump
    if d @ UP > 0.2 and NAVE - 12 < x < MOUTH and abs(z) < WIDE:
        lava = 14 + 100 * smooth(-176, 10, x) + 0.35 * lump * smooth(-176, -40, x)
    lava *= smooth(-0.55, -0.25, d @ UP + 0.12 * math.sin(3 * q))
    return R + 6 + max(lava, 0) + peak * (0.93 + 0.07 * math.sin(9 * math.atan2(d @ S - HILL @ S, d @ UP - HILL @ UP)))


def towers(w):
    for g, high in ((-1, 9), (1, 14)):
        for h in range(high):
            y = 20 + 31 * h
            K = 1.0 if h < 9 else 0.8
            for m in (-1, 1):
                for a in (-1, 1):
                    w.part = "tower"
                    open_ = h in (6, 7, 11, 12)
                    wide = 13 if open_ else 31
                    off = 24 if open_ else 15.5
                    w.plate(at(MOUTH + 34 + 32 * m * K, g * 50 + off * a * K, y), F * m, UP, (wide * K, 9, 30), C if (h + a) % 4 else W.BLUE)
                    w.plate(at(MOUTH + 34 + off * a * K, g * 50 + 32 * m * K, y), S * m, UP, (wide * K, 9, 30), C if (h + a + 1) % 4 else W.BLUE)
        y = 20 + 31 * high - 12
        w.part = "cap"
        for h in range(2 if g < 0 else 4):
            hoop(w, at(MOUTH + 34, g * 50, y + 9 + 20 * h), UP, W.unit(F + S), 38 - 9 * h, 8, 23, 8, (A,), 0.45)
        w.part = "bell"
        for h in (0, 1):
            hoop(w, at(MOUTH + 34, g * 50, 212 + 14 * h), UP, F, 14 - 4 * h, 7, 16, 5, (A,), 0.3)


def nave(w):
    n = 11
    for g in (-1, 1):
        for i in range(n):
            x = NAVE + (MOUTH - NAVE) * (i + 0.5) / n
            for h in range(7):
                y = 18 + 27 * h
                if h in (3, 4) and i % 2 == 0:
                    w.part = "pane"
                    if h == 3:
                        w.plate(at(x, g * (WIDE + 1), y + 13), S * -g, UP, (19, 4, 50), A)
                    continue
                if h == 6 and (i * 5) % 7 > 3:                    # the roof went
                    continue
                w.part = "nave"
                d, f, s = axes(x, g * WIDE)
                w.plate(at(x, g * WIDE, y), -s * g, f, (25.5, 9, (MOUTH - NAVE) / n * (1 + y / R) * 0.96), C if (i + h) % 5 else W.BLUE)
    for i in range(0, n + 1, 2):                                  # but not all of what held it up
        x = NAVE + (MOUTH - NAVE) * i / n
        for j in range(8):
            q = math.pi * (j + 0.5) / 8
            if i == 6 and j in (3, 4, 5):
                continue
            w.part = "rib"
            o = UP * math.sin(q) + S * math.cos(q)
            w.plate(at(x, 0, 196) + S * math.cos(q) * (WIDE + 24) + UP * math.sin(q) * 74, W.unit(UP * math.sin(q) + S * math.cos(q) * 0.9), W.unit(UP * math.cos(q) - S * math.sin(q)), (13, 11, 34), C)
    for j in range(9):                                            # the far end
        for h in range(9):
            z = -WIDE + 2 * WIDE * (j + 0.5) / 9
            y = 18 + 27 * h
            if y > 200 + 50 * math.cos(math.pi * z / 2 / WIDE) or (j - 4) ** 2 + (h - 5) ** 2 < 4:
                continue
            w.part = "nave"
            w.plate(at(NAVE - 8, z, y), F, S, (25.5, 9, 15.6 * (1 + y / R)), C if (j + h) % 4 else W.BLUE)
    w.part = "pane"
    hoop(w, at(NAVE - 8, 0, 154), F, UP, 26, 10, 14, 5, (A, B))
    hoop(w, at(NAVE - 8, 0, 154), F, UP, 11, 6, 13, 5, (B, A))


def altar(w):
    w.part = "altar"
    x = NAVE + 34
    for h in range(3):
        w.plate(at(x + 6 - 6 * h, 0, 14 + 9 * h), UP, S, (56 - 12 * h, 8, 104 - 18 * h), W.BLUE)
    w.plate(at(x - 4, 0, 53), UP, S, (24, 28, 62), A)
    for z in (-40, -22, 22, 40):
        w.plate(at(x - 6, z, 84), F, UP, (6, 6, 30), W.BLUE)
        w.plate(at(x - 6, z, 105), F, UP, (6, 6, 10), C)
    for i in range(5):                                            # nobody has ever said why
        z = -44 + 22 * i
        e = W.unit(at(-196, z, 0))
        person(w, e * (rise(e) + 4), e, turned(e, F if i % 2 else -F), (B, A, W.BLUE)[i % 3], (A, C, B)[i % 3], (0.4, 1.2) if i % 2 else (2.0, 0.5), 0.52)


def farmer(w):
    e = W.unit(at(330, 190, 0))
    f = turned(e, -F + S * 0.4)
    s = np.cross(e, f)
    c = e * (rise(e) + 4)
    person(w, c, e, f, A, C, (1.3, 0.4), 0.95)
    w.part = "sign"
    q = c + f * 40 - s * 40
    stick(w, q - e * 6, q + e * 84, 8, 8, C)
    w.plate(q + e * 98 + f * 5, f, s, (44, 6, 88), W.BLUE)
    for h in range(3):
        w.plate(q + e * (110 - 12 * h) + f * 11, f, s, (5, 4, (66, 74, 40)[h]), A)
    for i in range(4):                                            # and the piano, going up the road
        e = W.unit(at(-420 + 50 * (i // 2), 236 + 52 * (i % 2), 0))
        person(w, e * (rise(e) + 4), W.unit(e - turned(e, F) * 0.15), turned(e, -F), (B, W.BLUE, A, C)[i], (C, C, B, A)[i], (1.6, 1.6), 0.7)
    d, f, s = axes(-394, 262)
    c = d * (rise(d) + 74)
    w.part = "piano"
    w.plate(c, s, f, (42, 26, 78), A)
    w.plate(c + s * 18 - d * 4, d, f, (17, 7, 70), W.BLUE)
    w.plate(c + d * 25, d, f, (32, 6, 84), A)


def climbers(w):
    for i in range(16):
        x, z = 150 - 34 * i + 12 * math.sin(3 * i), 150 * (1 if i % 2 else -1) + 40 * math.sin(2.3 * i)
        e = W.unit(at(x, z, 0))
        person(w, e * (rise(e) + 4), e, turned(e, at(60, 0, 0) - e * R), (A, W.BLUE, C)[i % 3], (C, A, A)[i % 3], (2.4, 0.6) if i % 3 == 0 else (0.6, 0.9), 0.6)


def drowned(w):
    # the rest of the village, up to the bedroom windows
    def clear(d, x, z):
        return d @ HILL > 0.72 or abs(x + 100) < 260 and abs(z) < 150 or math.hypot(x - 330, z - 190) < 90 or math.hypot(x + 394, z - 262) < 90

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        lean = W.unit(d + f * 0.12 * math.sin(k) + s * 0.12 * math.cos(2 * k))
        if k % 3 == 0:
            w.part = "stump"
            stick(w, c, c + lean * 74, 8, 8, W.BLUE)
            for h in range(3):
                v = W.unit(lean + (f * math.cos(2.1 * h + k) + s * math.sin(2.1 * h + k)) * 0.9)
                stick(w, c + lean * (30 + 20 * h) + v * 13, c + lean * (30 + 20 * h) + v * 42, 5, 5, W.BLUE)
        elif d @ UP < -0.45:
            home(w, d, f, C, A, 0.95, 1, W.BLUE)
        else:
            w.part = "roof"
            for g in (-1, 1):
                w.plate(c + lean * 26 + s * 24 * g, W.unit(lean + s * g * 0.7), f, (56, 8, 92), (C, A)[k % 2])
            w.part = "wallw"
            for g in (-1, 1):
                w.plate(c + f * 38 * g + lean * 9, f, s, (26, 8, 66), W.BLUE)
            w.part = "stack"
            w.plate(c + lean * 58 + f * 22 + s * 12, f, lean, (17, 17, 34), C)
    spread(w, 170, clear, put)


def smoke(w):
    w.part = "smoke"
    c = HILL * (R + 330)
    for i in range(44):
        a = 2.399963 * i
        y = 5.4 * i
        r = 14 + 0.9 * i
        e, g = W.tangent_pair(HILL)
        o = e * math.cos(a) + g * math.sin(a)
        w.plate(c + HILL * y + o * r + UP * 0.012 * y * y, W.unit(HILL * 0.4 + o), g, (24 + 0.5 * i, 9, 26 + 0.5 * i), W.BLUE if i % 4 else C)


def lava(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ HILL)))
        if t < 0.1:
            return ("fire", C, False, 0)
        if rise(d) < R + 30 and d @ UP < 0:
            return ("field", A if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        x, z = flat(d)
        if d @ UP > 0.2 and NAVE - 12 < x < -176 and abs(z) < WIDE:
            return ("field", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("lava", (W.BLUE, C, B, B, C, B, B)[(3 * i + 2 * h) % 7], (i + h) % 5 == 0, 0)
    ground(w, rise, 62, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < -0.3 else (C, 0))


def build(w):
    altar(w)
    farmer(w)
    climbers(w)
    towers(w)
    nave(w)
    drowned(w)
    smoke(w)
    lava(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    altar(w)
    farmer(w)
    climbers(w)
    towers(w)
    nave(w)
    drowned(w)
    smoke(w)
    lava(w)
    core(w)
    air.fill(w, "house", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="candle")
    land.first(w, "hat", "head", "arm", "man", "altar", "sign", "piano", "bell", "pane", "tower", "cap", "rib", "nave", "stack", "roof", "wallw", "window", "house", "stump", "smoke", "fire", "field", "lava", "core", "core")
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
    "whole": look(-F * 460 + S * 860 + UP * 960, UP * 560, 104, UP),
    "church": look(at(300, 60, 250), at(40, 0, 230), 104, UP),
    "inside": look(at(20, 0, 176), at(-260, 0, 110), 104, UP),
    "altar": look(at(-236, -30, 110), at(60, 10, 170), 104, UP),
    "sign": look(at(190, 250, 220), at(420, 90, 200), 104, UP),
    "far": look(-F * 860 - S * 560 + UP * 620, UP * 500 + F * 100, 104, UP),
}
PARTS = {"nucleus": "Basalt", "membrane": "Firemountain", "cytoplasm": ("Vespers", "even"), "sky": "Volcanoes"}
FLORA = [
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Mass", 4), ("Hedgehog", "Charge", 3), ("Rootvole", "Time", 3), ("Squirrel", "Space", 2), ("Kestrel", "Charge", 2))]
HIVES = []
