"""A hall so big that it was built for an airship that never came, and now there is a sandy beach in it with palm trees, and it is snowing outside.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "snowingoutside"
SEED = 4358
NAME = "It Is Twenty Below Outside and I Have Lost a Flip-Flop"
DESCRIPTION = "They built a round steel hall big enough for the largest airship in the world to turn round in, and then nobody made the airship. It stood in a flat field in the snow with nothing in it at all, and then somebody had an idea. There is a sea in it now, with a painted sky on the wall behind that has a real seam up the middle. There are palm trees, and sand, and a village on legs, and a balloon on a string that goes up as far as the roof and has to stop. It is always just after lunch. Out of the window there is a man clearing the path with a shovel and a scarf. The birds came in by themselves when a door was left open and they have not asked anybody any questions."
ORIGIN = {
    "maker": "somebody with an empty airship shed",
    "today": "one sea, with a tap",
    "needs": "it to stay just after lunch",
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


HALL, HIGH, LONG = 216.0, 330.0, 170.0


def rise(d):
    return table(d, 330, 1.10) + (16 * math.sin(9 * (d @ F)) * math.sin(8 * (d @ S)) if d @ UP < 0.45 else 0)


def hoops_(i):
    """the hall is ribs: rib i, as a place along it from q = 0 on one side to pi on the other"""
    x = -LONG + 2 * LONG * i / 6
    return lambda q, r=1.0: G(HALL * r * math.cos(q), 6 + HIGH * r * math.sin(q), x)


def shed(w):
    n = 11
    for i in range(7):
        P = hoops_(i)
        for k in range(n):
            w.part = "rib"
            stick(w, P(math.pi * k / n + 0.01, 1.03), P(math.pi * (k + 1) / n - 0.01, 1.03), 13, 11, C)
        if i < 6:
            Q = hoops_(i + 1)
            for k in range(n):
                q = math.pi * (k + 0.5) / n
                a, b = P(q), Q(q)
                o = W.unit(F * math.cos(q) / HALL + UP * math.sin(q) / HIGH)
                w.part = "shell"
                long = np.linalg.norm(P(q + 0.1) - P(q - 0.1)) / 0.2 * math.pi / n
                if q < 1.25:                                      # this side is glass
                    w.plate((a + b) / 2, o, S, (5, 5, 50), W.BLUE)
                    continue
                w.plate((a + b) / 2, o, S, (long * 0.95, 7, 51), C if (i + k) % 4 else W.BLUE)
    for g in (-1, 1):                                             # the two round ends, that were going to open
        for m in range(1, 5):
            t = math.pi / 2 * m / 5
            for k in range(n):
                q = math.pi * (k + 0.5) / n
                r = math.cos(t)
                p = G(HALL * r * math.cos(q), 6 + HIGH * r * math.sin(q), g * (LONG + 150 * math.sin(t)))
                o = W.unit(F * math.cos(q) * r / HALL + UP * math.sin(q) * r / HIGH + S * g * math.sin(t) / 150)
                e = W.unit(-F * HALL * math.sin(q) + UP * HIGH * math.cos(q))
                long = math.hypot(HALL * math.sin(q), HIGH * math.cos(q)) * r * math.pi / n
                if long < 9 or (q < 1.25 and m < 4):
                    continue
                w.part = "shell"
                w.plate(p, W.unit(o - e * (o @ e)), e, (44, 7, long * 0.92), C if (m + k) % 3 else B)


def beach(w):
    for i in range(9):                                            # a sea, with a painted sky behind it
        for j in range(9):
            x, z = -176 + 44 * i, -176 + 44 * j
            if (x / 200) ** 2 + (z / 236) ** 2 > 1:
                continue
            edge = -34 + 26 * math.sin(0.022 * z)
            w.part = "sand" if x > edge else "sea"
            y = 11 + (4 + 0.10 * (x - edge) if x > edge else 3 * math.sin(i + 2 * j))
            w.plate(G(x, y, z), W.unit(UP - F * (0.1 if x > edge else 0.05 * math.sin(i + j))), F, (42, 9, 42), C if x > edge else A)
    for j in range(8):
        for h in range(5):
            z = -154 + 44 * j
            w.part = "sky"
            if j == 4:
                z += 5                                            # the seam
            x = -198 + 9 * h + 0.0009 * z * z
            w.plate(G(x, 40 + 40 * h, z), F, S, (38, 5, 41), W.BLUE if (math.sin(1.3 * j) + math.sin(2 * h + j)) > 0.7 else A)
    w.part = "sun"
    hoop(w, G(-178, 160, 70), F, UP, 16, 8, 14, 5, (C,))
    w.plate(G(-178, 160, 70), F, UP, (20, 5, 20), C)


def holiday(w):
    for k, (x, z, y) in enumerate(((30, -132, 150), (62, -96, 190), (120, 60, 170), (24, 128, 200), (92, 140, 140), (150, -30, 130), (8, 20, 120))):
        c = G(x, 18, z)
        v = W.unit(UP + F * 0.14 * math.sin(2 * k) + S * 0.14 * math.cos(3 * k))
        w.part = "palm"
        for h in range(3):
            stick(w, c + v * y * h / 3, c + v * y * (h + 0.96) / 3, 10 - h, 10 - h, C)
        for m in range(7):
            q = math.tau * m / 7 + k
            o = F * math.cos(q) + S * math.sin(q)
            w.part = "leaf"
            w.plate(c + v * (y + 7) + o * 19, W.unit(UP - o * 0.2), o, (11, 4, 30), A)
            w.plate(c + v * (y - 3) + o * 45, W.unit(UP * 0.6 + o), W.unit(o - UP * 0.6), (9, 4, 26), A)
    for k, (x, z, a) in enumerate(((64, 6, 0.3), (120, 108, 1.0), (106, -88, -0.5), (14, 78, 0.1), (52, -48, 0.8), (150, 24, -0.2))):
        f = -F * math.cos(a) + S * math.sin(a)                    # lying down, the lot of them
        s = np.cross(UP, f)
        c = G(x, 24 + 0.08 * x, z)
        w.part = "towel"
        w.plate(c, UP, f, (30, 4, 74), (B, W.BLUE)[k % 2])
        person(w, c + UP * 9 - f * 28, f, UP, (A, B)[k % 2], C, (0.4, 2.9) if k % 2 else (0.4, 0.4), 0.56)
        w.part = "shade"
        if k % 2 == 0:
            stick(w, c + s * 28, c + s * 28 + UP * 58, 4, 4, W.BLUE)
            hoop(w, c + s * 28 + UP * 60, UP, F, 24, 7, 28, 4, (B, C), 0.9)
    for k, (x, z) in enumerate(((-90, -60), (-120, 40), (-70, 100), (-62, -130))):
        person(w, G(x, -14, z), UP, W.unit(F + S * math.sin(3 * k)), (B, C)[k % 2], (C, B)[k % 2], (2.7, 2.7) if k % 2 else (1.6, 1.6), 0.66)
    for g in (-1, 1):                                             # a village, on legs
        c = G(-98, 50, 150 * g)
        w.part = "hut"
        for i in (-1, 1):
            for j in (-1, 1):
                stick(w, c + F * 24 * i + S * 20 * j - UP * 34, c + F * 24 * i + S * 20 * j, 5, 5, C)
            w.plate(c + F * 26 * i + UP * 21, F, S, (32, 5, 46), B)
            w.plate(c + F * 17 * i + UP * 50, W.unit(F * i + UP), S, (46, 6, 66), C)
        w.plate(c + UP * 2, UP, F, (56, 5, 66), W.BLUE)
    top = G(20, 268, -30)                                         # and has to stop
    w.part = "balloon"
    for h in range(4):
        hoop(w, top + UP * (17 * h - 26), UP, F, (24, 33, 34, 24)[h], 9, 17, 5, (B, C, W.BLUE), (-0.4, -0.1, 0.1, 0.5)[h])
    w.plate(top - UP * 74, UP, F, (20, 17, 20), C)
    for g in (-1, 1):
        stick(w, top - UP * 64 + F * 9 * g, top - UP * 40 + F * 20 * g, 2.6, 2.6, W.BLUE)
    stick(w, top - UP * 84, G(20, 24, -30), 2.6, 2.6, W.BLUE)


def outside(w):
    # a man clearing the path, with a shovel and a scarf, and the ones who have come in coats
    c = G(292, 6, 40)
    person(w, c, UP, W.unit(S * 0.6 + F), B, C, (1.5, 1.2), 1.0)
    w.part = "shovel"
    stick(w, c + F * 30 + UP * 62, c + F * 62 + S * 26 + UP * 14, 5, 5, C)
    w.plate(c + F * 70 + S * 32 + UP * 9, W.unit(UP - F * 0.4), F, (22, 4, 26), A)
    w.part = "scarf"
    w.plate(c + UP * 76, UP, F, (30, 9, 30), A)
    w.plate(c + UP * 62 - S * 22, S, UP, (12, 4, 40), A)
    for k in range(9):
        z = -190 + 30 * k
        person(w, G(268 + 8 * math.sin(k), 6, z), UP, S, (C, B, W.BLUE)[k % 3], (A, C, B)[(k // 2) % 3], (0.4, 0.4), 0.66)


def field(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.74)

    def put(k, d, x, z):
        f = turned(d, UP + F * math.sin(k))
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if k % 7 == 3:
            home(w, d, f, B, C, 0.95, 1, C)
        elif k % 7 == 5:                                          # their cars, under it
            w.part = "car"
            w.plate(c + d * 15, d, f, (36, 20, 72), (C, A)[k % 2])
            w.plate(c + d * 36, d, f, (34, 18, 44), W.BLUE)
        else:
            w.part = "pine"
            n = 0.85 + 0.35 * abs(math.sin(1.3 * k))
            for h in range(4):
                hoop(w, c + d * (30 + 30 * h) * n, d, f, (37 - 8.5 * h) * n, 6, 28 * n, 7, (A,) if h % 2 == 0 else (A, W.BLUE), 0.62)
            stick(w, c, c + d * 22 * n, 10, 10, C)
    spread(w, 150, clear, put)


def snow(w):
    def paint(d, i, h):
        return ("land", C if (i // 3 + h // 3) % 4 == 0 else B if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0 and d @ UP < 0.8, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    holiday(w)
    beach(w)
    shed(w)
    outside(w)
    field(w)
    snow(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    holiday(w)
    beach(w)
    shed(w)
    outside(w)
    field(w)
    snow(w)
    core(w)
    air.fill(w, "plane", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "hat", "head", "arm", "man", "scarf", "shovel", "towel", "shade", "balloon", "hut", "leaf", "palm", "sun", "sand", "sea", "sky", "rib", "shell", "window", "house", "roof", "car", "pine", "land", "core", "core")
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
    "whole": look(F * 920 + S * 520 + UP * 760, UP * 600, 104, UP),
    "beach": look(G(172, 96, -30), G(-80, 70, 20), 104, UP),
    "glass": look(G(420, 150, 60), G(40, 130, 0), 104, UP),
    "balloon": look(G(110, 250, 110), G(-30, 150, -40), 104, UP),
    "sea": look(G(-150, 40, 0), G(80, 90, 0), 104, UP),
    "far": look(-F * 900 - S * 560 + UP * 440, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Firs", "membrane": "Balloonrace", "cytoplasm": ("Airshow", "even"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Remora", "Time", 4), ("Murex", "Space", 4), ("Puffer", "Mass", 4), ("Delphinapterus", "Charge", 2), ("Zanclus", "Mass", 4))]
HIVES = []
