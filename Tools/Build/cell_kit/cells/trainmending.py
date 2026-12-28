"""An engine shed in a ring, with a turning table in the middle and one engine on it, being pushed round by hand.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "trainmending"
SEED = 4007
NAME = "It Only Goes Forwards"
DESCRIPTION = "A railway engine cannot turn round by itself. So they built a table for it to stand on, and six people push. It weighs a hundred and ten tons and it goes round quite easily, which nobody has ever got used to."
ORIGIN = {
    "maker": "an engine that has got to the end of the line",
    "today": "a shed bent round until it met itself",
    "needs": "six people who have had their breakfast",
}
G0 = 456.0
H = W.frame([0.18, 0.95, -0.26], [0.70, 0.56, 0.44])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z
N = 11                                                            # the twelfth has gone


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def rise(d):
    c = d @ UP
    if c > 0.925:
        return 470.0 / c
    return 468.0


def yard(w):
    def paint(d, i, h):
        c = d @ UP
        a = math.atan2(d @ S2, d @ S1)
        if c > 0.925:
            return ("pit", W.BLUE, False, 0)
        if c < -0.62:
            return ("coal", B if (i + h) % 3 else W.BLUE, (i + h) % 3 == 0, 0)
        if c < 0.12:
            return ("floor", C if h % 2 else W.BLUE, (i * 2 + h) % 7 == 0, 0)
        return ("cinders", A if (i + 2 * h) % 3 == 0 else W.BLUE, (i + h) % 9 == 0, 0)
    ground(w, rise, 34, paint)


def engine(w, c, u, f, K, hue, trim, bend=0.0):
    """Everything on it is round, and hot. Do not lean on that."""
    s = np.cross(u, f)

    def P(x, y, z):
        return c + (f * x + s * y + u * (z - bend * x * x)) * K
    drum(w, "boiler", P(-30, 0, 46), P(20, 0, 46), 25 * K, 25 * K, 8, hue)
    drum(w, "boiler", P(21, 0, 46), P(70, 0, 46), 25 * K, 24 * K, 8, hue)
    w.part = "engine"
    w.plate(P(76, 0, 46), f, u, (40 * K, 9 * K, 40 * K), trim)
    drum(w, "engine", P(56, 0, 70), P(56, 0, 103), 9 * K, 13 * K, 6, trim)
    w.plate(P(14, 0, 77), u, f, (19 * K, 19 * K, 19 * K), A if trim != A else C)
    w.plate(P(-12, 0, 76), u, f, (13 * K, 16 * K, 13 * K), trim)
    for z in (-1, 1):
        w.plate(P(-57, z * 27, 55), s, f, (62 * K, 6 * K, 46 * K), hue)
        w.part = "wheel"
        for x, r in ((-52, 21), (-8, 21), (36, 21), (66, 12)):
            w.plate(P(x, z * 29, r - 6), s, W.unit(f + u * (0.4 + x * 0.01)), (r * 1.62 * K, 7 * K, r * 1.62 * K), trim)
        w.plate(P(-8, z * 36, 17), s, f, (8 * K, 5 * K, 92 * K), W.BLUE)
        w.part = "engine"
        w.plate(P(82, z * 17, 17), f, u, (13 * K, 14 * K, 13 * K), W.BLUE)
    w.plate(P(-57, 0, 90), u, f, (66 * K, 7 * K, 58 * K), trim)
    w.plate(P(0, 0, 20), u, f, (40 * K, 9 * K, 156 * K), W.BLUE)


def table(w):
    """A hundred and ten tons. Push."""
    o0 = UP * 478
    f = W.unit(S1 * math.cos(0.45) + S2 * math.sin(0.45))
    s = np.cross(UP, f)
    for i in range(24):
        a = math.tau * i / 24
        o = S1 * math.cos(a) + S2 * math.sin(a)
        w.part = "rim"
        w.plate(o0 + o * 176 + UP * 8, UP, np.cross(UP, o), (15, 18, 43), C if i % 2 else W.BLUE)
    for z in (-1, 1):
        w.part = "table"
        w.plate(o0 + s * z * 34 + UP * 15, s, f, (22, 13, 312), A)
        w.plate(o0 + s * z * 62 + UP * 22, UP, f, (38, 6, 300), W.BLUE)
        for m in (-1, 1):                                         # the long handle, one at each end
            w.plate(o0 + f * m * 192 + s * z * 30 + UP * 44, UP, f, (9, 9, 86), A)
    engine(w, o0 + UP * 33, UP, f, 1.62, C, B)
    for m in (-1, 1):
        for k in range(3):
            w.part = "pusher"
            v = s * m                                             # they all go the same way round
            c = o0 + f * m * (206 + 27 * k) - v * 46 + UP * 0
            d = W.unit(c)
            c = d * (rise(d) + 8)
            person(w, c, W.unit(UP + v * 0.42), v, (B, A, C)[k], (C, C, A)[k], (1.75, 1.75), 1.05)


def rails(w):
    for k in range(12):
        a = math.tau * k / 12 + 0.45
        for j in range(13):
            lat = 1.13 - 1.62 * j / 13
            d = spot(a, lat - 0.06)
            f = W.unit(UP - d * (d @ UP))
            s = np.cross(d, f)
            for z in (-1, 1):
                w.part = "rail"
                w.plate(d * 484 + s * z * 23, d, f, (8, 9, 57), A)
            w.part = "sleeper"
            w.plate(d * 477 + f * 14, d, s, (13, 6, 72), W.BLUE)


def shed(w):
    """One stall each, and a hole in the roof for the smoke, which goes out of the door."""
    for k in range(12):
        a = math.tau * k / 12 + 0.45
        lat = -0.08
        d = spot(a, lat)
        f = W.unit(UP - d * (d @ UP))
        if k != 4:
            hue, trim = ((B, A), (C, B), (A, C))[k % 3]
            engine(w, d * 489, d, f, 1.08, hue, trim, 0.0009)
            for j in range(6):                                    # breathing
                t = j / 5
                c = d * (610 + 330 * t) + f * (62 + 20 * math.sin(3 * t + k)) + np.cross(d, f) * 62 * t * math.sin(2 * t + 1.3 * k)
                R = 13 + 30 * t
                w.part = "smoke"
                for i in range(5):
                    b = math.tau * i / 5 + j
                    e = f * math.cos(b) + np.cross(d, f) * math.sin(b)
                    w.plate(c + e * R, W.unit(e + d * 0.3), np.cross(d, e), (R * 1.0, 6, R * 1.1), W.BLUE)
        wall = spot(a + math.tau / 24, lat - 0.05)
        ff = W.unit(UP - wall * (wall @ UP))
        s = np.cross(wall, ff)
        w.part = "wall"
        for j in range(3):
            w.plate(wall * 540 + ff * (j - 1) * 66, s, ff, (112, 11, 63), W.BLUE if j % 2 else B)
        back = spot(a, lat - 0.40)
        fb = W.unit(UP - back * (back @ UP))
        w.plate(back * 538, fb, np.cross(back, fb), (118, 10, 214), B)
        w.part = "roof"
        for z in (-1, 1):
            r = spot(a + z * math.tau / 48 * 1.06, lat - 0.24)
            fr = W.unit(UP - r * (r @ UP))
            sr = np.cross(r, fr)
            w.plate(r * 628, W.unit(r + sr * (0.40 if (spot(a + 0.1, lat) - spot(a, lat)) @ sr * z > 0 else -0.40)), fr, (142, 8, 128), C)


TILT = W.unit(UP * 0.86 + S1 * 0.42 - S2 * 0.28)


def line(a, lift=0.0):
    e = W.unit(np.cross(TILT, S2))
    g = np.cross(TILT, e)
    return (e * math.cos(a) + g * math.sin(a)) * (905 + lift)


def away(w):
    """The one that has been turned. There it goes, facing the way that it is going."""
    n = 96
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = W.unit(line(a))
        v = np.cross(TILT, o)
        for z in (-1, 1):
            w.part = "track"
            w.plate(o * 905 + TILT * z * 25, o, v, (9, 11, math.tau * 905 / n * 0.97), A)
        w.part = "tie"
        w.plate(o * 894, o, TILT, (17, 7, 82), W.BLUE)
    for k in range(8):
        a = 1.2 - 0.176 * k
        o = W.unit(line(a))
        v = np.cross(TILT, o)
        if k == 0:
            engine(w, o * 914, o, v, 1.12, C, B, 0.0006)
            continue
        c = o * 926
        w.part = "coach"
        for z in (-1, 1):
            w.plate(c + TILT * z * 29 + o * 38, TILT, v, (52, 6, 140), (B, C)[k % 2])
            for j in range(4):
                w.part = "window"
                w.plate(c + TILT * z * 34 + o * 45 + v * (j - 1.5) * 32, TILT, v, (22, 4, 20), A)
            w.part = "coach"
            w.plate(c + v * z * 69 + o * 38, v, o, (54, 6, 52), W.BLUE)
        w.plate(c + o * 69, o, v, (68, 8, 148), W.BLUE)
        w.plate(c + o * 9, o, v, (58, 8, 144), W.BLUE)
    for j in range(9):
        a = 1.26 - 0.062 * j
        w.part = "steam"
        R = 14 + 6.5 * j
        o = W.unit(line(a))
        w.plate(o * (1046 + 9 * j) + TILT * 9 * math.sin(1.9 * j), o, np.cross(TILT, o), (R * 1.3, R, R * 1.3), W.BLUE)


def tower(w):
    """Water. It drinks more than you would think."""
    c = -UP * 470
    for i in range(6):
        b = math.tau * i / 6
        o = S1 * math.cos(b) + S2 * math.sin(b)
        w.part = "tower"
        w.plate(c + o * 62 - UP * 66, o, UP, (13, 13, 138), W.BLUE)
    drum(w, "tower", c - UP * 142, c - UP * 236, 88, 88, 12, C, B)
    drum(w, "tower", c - UP * 242, c - UP * 286, 96, 8, 12, A)
    for k in range(7):                                            # and coal
        a = math.tau * k / 7
        d = spot(a, -1.12)
        x, y = W.tangent_pair(d)
        for j in range(9):
            b = 2.39996 * j
            q = x * math.cos(b) + y * math.sin(b)
            w.part = "heap"
            w.plate(d * (484 + 38 * (1 - j / 9)) + q * 13 * math.sqrt(j), W.unit(d + q * 0.6), x, (25, 21, 25), B if j % 3 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    table(w)
    away(w)
    rails(w)
    shed(w)
    tower(w)
    yard(w)
    core(w)
    air.fill(w, "cog", "train", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "pusher", "engine", "wheel", "boiler", "table", "rim", "window", "coach", "steam", "smoke", "track", "tie", "heap", "tower", "rail", "sleeper", "roof", "wall", "pit", "coal", "floor", "cinders", "core")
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
    "whole": look(S1 * 900 + UP * 700 + S2 * 260, UP * 60, 106, UP),
    "table": look(S1 * 330 + UP * 760 - S2 * 320, UP * 530, 98, UP),
    "push": look(UP * 590 + S1 * 60 - S2 * 300, UP * 540 + S1 * 90 + S2 * 40, 104, UP),
    "shed": look(spot(0.98, 0.62) * 690, spot(0.98, 0.0) * 550, 102, spot(0.98, 0.35)),
    "away": look(line(0.52) * 0.90 + TILT * 190, line(1.0), 104, W.unit(line(0.8))),
    "far": look(-S1 * 900 - UP * 420 - S2 * 440, UP * 0, 108, UP),
}
PARTS = {"nucleus": "Railway", "membrane": "Contraption", "cytoplasm": ("Repairs", "clumps"), "sky": "Nave"}
FLORA = [
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Helix", "Charge", 4), ("Shieldbug", "Time", 4), ("Equus", "Mass", 2), ("Spirobranchus", "Mass", 4))]
HIVES = []
