"""A round stone theatre for eighty thousand people, filled up with water, with a sea battle going on in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "somebodypulltheplug"
SEED = 4348
NAME = "Somebody Has Left the Tap On"
DESCRIPTION = "Last week it was lions. Then they shut all the little doors and opened a big one, and it filled up like a bath in the time it takes to eat a pie, and they brought in the ships. They have flat bottoms because it only comes up to your middle. One side has to be the ones who lost last time, and they have been told that they are losing again, and they have started to wonder about it. Everybody has got a cushion. There is an enormous cloth pulled over the top by a thousand sailors to keep the sun off. In the best seat somebody is eating grapes and looking at something else. Fly round the water between the ships, up over the rows and rows of people, and out under the edge of the cloth"
ORIGIN = {
    "maker": "an emperor who was bored with lions",
    "today": "eighty thousand cushions, and a very large tap",
    "needs": "for the other side to win, one day",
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


LONG, WIDE = 236.0, 168.0
ROWS = 9
GO = 15.5
OUTER = 15 + GO * ROWS


def rise(d):
    return table(d, 300, 1.12)


def oval(q, out):
    """a place on the ring, the way out from it, and the way along"""
    a, b = LONG + out, WIDE + out
    p = F * a * math.cos(q) + S * b * math.sin(q)
    t = W.unit(-F * a * math.sin(q) + S * b * math.cos(q))
    return p, W.unit(np.cross(t, UP)), t


def walk(out, n):
    """n places, evenly along the ring"""
    m = 720
    p = [oval(math.tau * i / m, out)[0] for i in range(m + 1)]
    run_ = [0.0]
    for i in range(m):
        run_.append(run_[-1] + np.linalg.norm(p[i + 1] - p[i]))
    return [math.tau * float(np.interp(run_[-1] * (k + 0.5) / n, run_, range(m + 1))) / m for k in range(n)], run_[-1]


def seats(w):
    for r in range(ROWS):
        out = 15 + GO * (r + 0.5)
        y = 34 + 16.5 * r
        n = 60 + 4 * r
        qs, long = walk(out, n)
        for k, q in enumerate(qs):
            p, o, t = oval(q, out)
            o = o if o @ p > 0 else -o
            w.part = "seat"
            w.plate(UP * (BASE + y) + p, UP, t, (GO - 1.5, 6, long / n * 0.95), W.BLUE)
            if k % 15 == 7 and r % 2 == 0:
                continue
            block = (A, B, C)[int(q / math.tau * 12 + 0.4 * (r > 4)) % 3]
            for g in (-1, 1):
                if (7 * k + 3 * r + g) % 9 == 0:
                    continue
                w.part = "crowd"
                e = UP * (BASE + y + 10) + p + t * g * long / n * 0.23
                w.plate(e + UP * 3, -o, UP, (11.5, 8, 14), block)
                w.part = "face"
                w.plate(e + UP * 15, -o, UP, (8, 8, 8.5), W.BLUE)
                if (5 * k + r + g) % 7 == 0:
                    w.part = "wave"
                    w.plate(e + UP * 21 + t * 7, -o, UP, (3.5, 3.5, 17), block)
    qs, long = walk(13, 56)                                       # the wall round the bath
    for k, q in enumerate(qs):
        p, o, t = oval(q, 13)
        o = o if o @ p > 0 else -o
        w.part = "kerb"
        w.plate(UP * (BASE + 14) + p, -o, t, (30, 8, long / 56 * 0.95), C if k % 7 else W.BLUE)


def outside(w):
    n = 44
    qs, long = walk(OUTER + 12, n)
    for h in range(4):
        y = -34 + 58 * h
        for k, q in enumerate(qs):
            p, o, t = oval(q, OUTER + 12)
            o = o if o @ p > 0 else -o
            c = UP * (BASE + y) + p
            m = long / n
            w.part = "pier"
            for g in (-1, 1):
                w.plate(c + UP * 22 + t * g * (m / 2 - 5), o, UP, (9, 13, 42), C)
            w.part = "arch"
            for g in (-1, 1):
                w.plate(c + UP * 46 + t * g * m * 0.19, W.unit(UP + t * g * 0.6), W.unit(t - UP * g * 0.6), (13, 8, m * 0.40), C)
            w.part = "band"
            w.plate(c + UP * 54, o, t, (6, 17, m * 0.97), W.BLUE)


def cloth(w):
    # to keep the sun off
    n = 44
    qs, long = walk(OUTER + 6, n)
    for k, q in enumerate(qs):
        p, o, t = oval(q, OUTER + 12)
        o = o if o @ p > 0 else -o
        c = UP * (BASE + 198) + p
        w.part = "mast"
        stick(w, c, c + UP * 46, 6, 6, C)
        if 0.6 < q < 2.6:
            continue
        for h in range(3):
            w.part = "cloth"
            e = c + UP * (40 - 7 * h + 3 * h * h * 0.6) - o * (22 + 43 * h)
            w.plate(e, W.unit(UP - o * 0.12), o, (long / n * (0.93 - 0.13 * h), 4, 42), (B if k % 2 else W.BLUE))


def warship(w, x, z, turn, hue, k):
    f = F * math.cos(turn) + S * math.sin(turn)
    s = np.cross(UP, f)
    P = lambda a, y, b: G(x, 9, z) + f * a + UP * y + s * b
    w.part = "hull"
    for i in range(6):
        t = -1 + 0.4 * i
        b = 15 * (1 - 0.45 * t * t)
        for g in (-1, 1):
            w.plate(P(52 * t, 13 + 5 * t * t, b * g), W.unit(s * g - UP * 0.3), f, (22, 6, 20), hue)
    w.plate(P(0, 13, 0), UP, f, (22, 5, 104), W.BLUE)
    w.plate(P(66, 7, 0), UP, f, (8, 7, 26), hue)
    w.plate(P(-64, 36, 0), s, W.unit(UP - f * 0.4), (9, 7, 40), hue)
    w.part = "mast"
    stick(w, P(2, 14, 0), P(2, 96, 0), 5, 5, C)
    w.part = "sail"
    for a in range(3):
        for b in range(2):
            w.plate(P(8, 82 - 24 * b, (a - 1) * 19), W.unit(f + UP * 0.2), s, (22, 4, 18), hue if a % 2 else W.BLUE)
    w.part = "oar"
    for i in range(6):
        for g in (-1, 1):
            w.plate(P(-36 + 14 * i, 9, 28 * g), f, W.unit(s * g - UP * 0.3), (3.5, 3.5, 29), W.BLUE)
    for i in range(6):
        person(w, P(-42 + 17 * i, 15, 6 * (-1) ** i), UP, W.unit(s * (-1) ** i + f * 0.4), hue, C if hue is not C else B, (2.4, 1.5) if i % 2 else (1.5, 1.5), 0.30)


def fleet(w):
    for k, (x, z, a, hue) in enumerate(((-140, 20, 0.2, B), (-60, -70, 0.5, B), (-40, 72, -0.3, B), (62, -10, 2.9, C), (130, 66, 3.5, C), (120, -76, 2.6, C), (0, 4, 1.4, B))):
        warship(w, x, z, a, hue, k)
    for i in range(9):                                            # who are only up to their middles
        q = 2.4 * i
        r = 60 + 14 * i
        person(w, G(r * math.cos(q) * 1.1, -16, r * math.sin(q) * 0.72), UP, F * math.cos(3 * i) + S * math.sin(3 * i), (B, C)[i % 2], W.BLUE, (2.5, 2.5), 0.42)


def best_seat(w):
    p, o, t = oval(math.pi / 2, 30)
    o = o if o @ p > 0 else -o
    c = UP * (BASE + 58) + p
    w.part = "box"
    w.plate(c + UP * 4, UP, t, (46, 8, 96), A)
    for g in (-1, 1):
        for m in (-1, 1):
            stick(w, c + t * 40 * g + o * 16 * m + UP * 8, c + t * 40 * g + o * 16 * m + UP * 74, 7, 7, A)
    w.plate(c + UP * 80, UP, t, (54, 8, 104), A)
    person(w, c + UP * 8, UP, W.unit(t - o * 0.2), C, A, (2.0, 0.4), 0.56)
    w.part = "grape"
    for i in range(6):
        w.plate(c + UP * (62 - 5 * (i // 2)) + t * (28 + 5 * (i % 2)) - o * 8, UP, t, (5, 5, 5), B)


def water(w):
    w.part = "water"
    for i in range(-9, 10):
        for j in range(-6, 7):
            x, z = 26.5 * i, 27.5 * j
            if (x / (LONG + 10)) ** 2 + (z / (WIDE + 10)) ** 2 > 1:
                continue
            w.plate(G(x, 1 + 2.5 * math.sin(i + 2 * j), z), W.unit(UP + F * 0.06 * math.sin(2 * i + j) + S * 0.06 * math.cos(i - 2 * j)), F, (26, 8, 25), A if (i + 2 * j) % 6 else W.BLUE)


def rome(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.84)

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 5 == 0:
            w.part = "pine"
            c = d * (rise(d) + 3)
            stick(w, c, c + d * 70, 9, 9, C)
            hoop(w, c + d * 80, d, f, 27, 8, 32, 9, (A,), 1.4)
        else:
            home(w, d, f, (W.BLUE, C, W.BLUE, B)[k % 4], (C, B, B, C)[k % 4], 0.95, 1 + k % 2, A)
    spread(w, 142, clear, put)


def land_(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.46:
            return None
        return ("land", (C, W.BLUE, B)[(i // 2 + h // 2) % 3], t > 0.8 and (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    best_seat(w)
    fleet(w)
    seats(w)
    outside(w)
    cloth(w)
    water(w)
    rome(w)
    land_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    best_seat(w)
    fleet(w)
    seats(w)
    outside(w)
    cloth(w)
    water(w)
    rome(w)
    land_(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="crown")
    land.first(w, "hat", "head", "arm", "man", "grape", "box", "oar", "sail", "mast", "hull", "wave", "face", "crowd", "kerb", "seat", "pier", "arch", "band", "cloth", "water", "window", "house", "roof", "pine", "land", "core", "core")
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
    "whole": look(F * 660 + S * 620 + UP * 1080, UP * 520, 104, UP),
    "in": look(G(-206, 62, -6), G(60, 40, -10), 104, UP),
    "fight": look(G(20, 74, 122), G(20, 20, -20), 104, UP),
    "crowd": look(G(-60, 130, -196), G(20, 40, 100), 104, UP),
    "cloth": look(G(170, 150, 0), G(-60, 190, 90), 104, UP),
    "far": look(-F * 860 - S * 560 + UP * 460, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Oars", "cytoplasm": ("Overboard", "even"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "Bladderwrack", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Charge", 4), ("Aurelia", "Time", 4), ("Enhydra", "Mass", 4), ("Wobbegong", "Space", 4), ("Uca", "Mass", 4))]
HIVES = []
