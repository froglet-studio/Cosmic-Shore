"""A map of the whole world made of concrete in a pond, and you are allowed to walk on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "leftoutnewzealand"
SEED = 4214
NAME = "They Have Left Out New Zealand"
DESCRIPTION = "A map of the whole world made of concrete in a pond, and you are allowed to walk on it. One farmer built it, with a wheelbarrow, and it took twenty-five years. The mountains come up to your knee. You can step over to Africa without getting your feet wet, and there is a man asleep on most of Russia. Somebody from New Zealand has been standing there for some time, looking."
ORIGIN = {
    "maker": "a pond, a wheelbarrow, and twenty-five years",
    "today": "the whole world, more or less",
    "needs": "two more islands",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


# north is not up. It is up and a bit to the left
NORTH = W.unit(F * -0.55 + UP * 0.80 + S * 0.24)
ZERO = W.unit(UP - NORTH * (UP @ NORTH))
EAST = np.cross(NORTH, ZERO)
if EAST @ np.cross(NORTH, ZERO) < 0:
    EAST = -EAST


def place(lat, lon):
    a, b = math.radians(lat), math.radians(lon - 18)
    return NORTH * math.sin(a) + (ZERO * math.cos(b) + EAST * SIDE * math.sin(b)) * math.cos(a)


SIDE = -1.0                                                       # the game is left-handed, and maps are not
# he drew these from memory, on the back of a feed sack
LANDS = (
    (0, ((71, -156), (70, -128), (68, -100), (63, -92), (58, -94), (52, -80), (62, -76), (59, -65), (52, -56), (46, -62), (41, -71), (31, -81), (25, -80), (30, -90), (26, -97), (18, -94), (21, -87), (15, -84), (8, -78), (14, -93), (20, -106), (32, -117), (40, -124), (50, -127), (59, -139), (55, -160), (61, -166))),
    (2, ((12, -72), (8, -60), (1, -50), (-6, -35), (-14, -39), (-23, -42), (-34, -53), (-41, -63), (-54, -68), (-46, -75), (-30, -71), (-18, -70), (-6, -81), (3, -78))),
    (3, ((82, -60), (83, -30), (74, -20), (68, -28), (60, -44), (68, -53), (76, -68))),
    (2, ((36, -6), (37, 10), (31, 20), (31, 32), (22, 37), (12, 43), (11, 51), (-3, 41), (-16, 40), (-26, 33), (-35, 20), (-30, 17), (-12, 13), (0, 9), (5, 8), (5, -7), (15, -17), (28, -12))),
    (0, ((43, -9), (37, -8), (37, -2), (43, 4), (40, 15), (38, 16), (45, 13), (40, 20), (37, 23), (41, 29), (46, 32), (45, 38), (50, 46), (60, 58), (69, 60), (68, 42), (71, 26), (62, 5), (58, 7), (54, 9), (49, -4))),
    (1, ((51, -5), (51, 1), (54, 0), (58, -3), (58, -6), (54, -4))),
    (1, ((41, 29), (37, 28), (36, 36), (30, 34), (13, 44), (17, 55), (25, 57), (30, 49), (25, 62), (24, 67), (19, 73), (8, 77), (16, 81), (22, 90), (16, 95), (9, 99), (1, 103), (10, 105), (21, 107), (23, 116), (30, 122), (39, 118), (35, 128), (43, 132), (54, 140), (60, 155), (52, 158), (61, 172), (67, 178), (72, 140), (77, 104), (72, 72), (69, 60), (60, 58), (50, 46), (45, 38))),
    (0, ((31, 130), (35, 140), (43, 145), (41, 140), (36, 134))),
    (1, ((5, 96), (-6, 105), (-8, 115), (-4, 117), (5, 118), (1, 109), (-1, 103))),
    (1, ((-1, 131), (-4, 143), (-10, 149), (-8, 138))),
    (2, ((-12, 131), (-15, 136), (-12, 142), (-25, 153), (-37, 150), (-38, 141), (-32, 132), (-35, 117), (-22, 114), (-16, 123))),
)


def where(d):
    # -1 is water
    lat = math.degrees(math.asin(max(-1.0, min(1.0, d @ NORTH))))
    lon = (math.degrees(math.atan2(d @ EAST * SIDE, d @ ZERO)) + 18 + 180) % 360 - 180
    if lat < -71:
        return 4
    for team, edge in LANDS:
        inside = False
        for (a, b), (p, q) in zip(edge, edge[1:] + edge[:1]):
            if (a > lat) != (p > lat) and lon < (q - b) * (lat - a) / (p - a) + b:
                inside = not inside
        if inside:
            return team
    return -1


def rise(d):
    return R + 34 if where(d) >= 0 else R - 3


def peaks(w):
    # they come up to your knee
    rows = (((60, -138), (50, -121), (40, -108), (30, -104), (19, -99)), ((6, -75), (-6, -77), (-16, -70), (-28, -68), (-40, -71)), ((46, 8), (46, 13), (43, 20)), ((36, 72), (31, 78), (28, 86), (30, 95)),
            ((33, -4), (33, 4)), ((9, 39), (1, 37), (-8, 34)), ((62, 60), (54, 59)), ((36, 138),), ((-32, 149), (-24, 148)), ((56, 118), (62, 135)), ((70, -36), (76, -42)), ((-80, 20), (-79, 110), (-78, -80), (-80, 200)))
    n = 0
    for row in rows:
        for lat, lon in row:
            n += 1
            d = place(lat, lon)
            f = turned(d, NORTH) if abs(d @ NORTH) < 0.98 else turned(d, F)
            k = 1.35 if lat < 37 and 70 < lon < 96 else 0.9
            w.part = "peak"
            for h in range(3):
                hoop(w, d * (R + 41 + 28 * h * k), d, f, (32, 21, 9)[h] * k, 8 - 2 * h, 36 * k, 10, ((B, C, B) if h < 2 else (W.BLUE,)) if lat > -60 else (W.BLUE, A), 0.75, 0.5 * (h % 2))


def visitors(w):
    # mind Denmark
    who = ((56, 9, 0.95, 0), (39, -4, 1.0, 1), (9, 8, 1.0, 1), (24, 12, 0.9, 2), (-4, 22, 0.62, 0), (40, -98, 1.0, 1), (52, -108, 0.95, 2), (30, -84, 0.66, 0), (-10, -55, 1.0, 2), (-32, -64, 0.95, 0),
           (24, 45, 0.95, 1), (20, 78, 1.0, 2), (36, 104, 1.0, 1), (46, 90, 0.62, 0), (-25, 134, 1.0, 1), (64, -152, 0.95, 0), (62, 100, 0.95, 2), (-80, 60, 0.95, 1), (74, -40, 0.6, 1))
    for i, (lat, lon, k, m) in enumerate(who):
        d = place(lat, lon)
        f = turned(d, F * math.cos(2.1 * i) + S * math.sin(2.1 * i) + UP * 0.1)
        person(w, d * (R + 36), d, f, (A, B, C)[(i + 1) % 3], (C, A, B, W.BLUE)[i % 4], ((0.4, 0.4), (2.5, 0.4), (1.5, 0.7))[m], 1.02 * k)
    for a, b in (((37, -5), (32, -6)), ((66, -166), (65, 179)), ((12, 45), (15, 42))):       # one big step
        p, q = place(*a), place(*b)
        for m, e in ((-1, p), (1, q)):
            pass
        d = W.unit(p + q)
        f = turned(d, q - p)
        s = np.cross(d, f)
        c = d * (R + 74)
        w.part = "man"
        for m in (-1, 1):
            stick(w, c + s * m * 8, c + f * m * 40 - d * 38 + s * m * 8, 15, 15, W.BLUE)
            stick(w, c + d * 42 + s * m * 17, c + d * 50 + s * m * 54, 10, 10, B)
        w.plate(c + d * 28, f, d, (32, 19, 44), B)
        w.plate(c + d * 62, f, d, (19, 19, 20), C)
        w.plate(c + d * 75, d, f, (27, 8, 29), A)
    # asleep on most of Russia
    d = place(61, 84)
    e = W.unit(place(61, 108) - place(61, 62))
    f = turned(d, e)
    person(w, d * (R + 52) - f * 46, f, d, C, A, (0.6, 2.9), 1.2)
    # and him
    d = place(-41, 174)
    f = turned(d, place(-41, 150) - d)
    s = np.cross(d, f)
    person(w, d * (R - 10), d, f, B, A, (0.3, 2.0), 1.35)
    w.part = "sign"
    c = d * (R + 40) + s * 62
    stick(w, d * (R - 8) + s * 62, c + d * 62, 9, 9, C)
    for i in range(2):
        w.plate(c + d * (44 - 26 * i), f, s, (23, 8, 76 - 12 * i), A if i else C)


def farmer(w):
    # there is always something that needs doing
    d = place(48, 2)
    d = place(3, -26)
    f = turned(d, place(5, 5) - d)
    s = np.cross(d, f)
    c = d * (R - 8)
    person(w, c, d, f, A, C, (1.0, 1.0), 1.3)
    w.part = "barrow"
    b = c + f * 92
    hoop(w, b + f * 40 + d * 18, s, d, 14, 7, 11, 8, (B,))
    for m in (-1, 1):
        stick(w, b - f * 62 + s * m * 24 + d * 38, b + f * 38 + s * m * 10 + d * 20, 7, 7, B)
        w.plate(b + s * m * 27 + d * 48, W.unit(s * m - d * 0.4), f, (30, 8, 58), C)
        w.plate(b + f * m * 30 + d * 48, W.unit(f * m - d * 0.4), s, (30, 8, 46), C)
    w.plate(b + d * 33, d, f, (40, 8, 50), C)
    for h in range(2):
        hoop(w, b + d * (62 + 14 * h), d, f, 17 - 9 * h, 6, 22, 9, (W.BLUE,), 0.8)


def afloat(w):
    # it is a pond, after all
    for i, (lat, lon) in enumerate(((36, -42), (22, -52), (-20, -10), (-14, 72), (0, -112), (24, -150), (12, 162), (-34, -110), (-46, 60), (45, 172), (-28, -160), (4, -172), (-52, -20), (72, 5))):
        d = place(lat, lon)
        f = turned(d, NORTH * math.cos(1.9 * i) + EAST * math.sin(1.9 * i))
        s = np.cross(d, f)
        c = d * (R - 6)
        if i % 3 == 0:                                            # a duck
            k = 1.4
            w.part = "duck"
            for h in range(3):
                hoop(w, c + d * (10 + 17 * h) * k - f * 4 * h, d, f, (27, 33, 21)[h] * k, 8, 19 * k, 10, (A,) if i % 2 else (W.BLUE, A), (-0.5, 0.2, 0.9)[h], 0.5 * (h % 2))
            w.plate(c + (f * 24 + d * 62) * k, f, d, (24 * k, 24 * k, 26 * k), A)
            w.plate(c + (f * 42 + d * 59) * k, d, f, (17 * k, 6 * k, 17 * k), C)
            w.plate(c - (f * 40 - d * 38) * k, W.unit(d + f * 0.5), f, (20 * k, 8 * k, 24 * k), A)
        elif i % 3 == 1:                                          # a boat. He whittled that
            w.part = "boat"
            for m in (-1, 1):
                w.plate(c + s * m * 16 + d * 12, W.unit(s * m - d * 0.4), f, (24, 8, 58), B)
                w.plate(c + s * m * 9 + f * 40 + d * 13, W.unit(s * m + f * 0.7), W.unit(f - s * m * 0.7), (22, 8, 28), B)
            stick(w, c + d * 10, c + d * 126, 7, 7, B)
            for h in range(4):
                w.plate(c + d * (42 + 23 * h) - f * (19 - 4 * h) * 0.9, W.unit(s + f * 0.2), f, (21, 6, 50 - 11 * h), W.BLUE if h % 2 else C)
        else:                                                     # and a lily
            w.part = "lily"
            for j in range(3):
                e = W.unit(c + (f * math.cos(2.1 * j) + s * math.sin(2.1 * j)) * 44) * (R - 5)
                hoop(w, e, W.unit(e), f, 18, 7, 27, 6, (A, B), 1.7)
            for j in range(6):
                a = math.tau * j / 6
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + o * 12 + d * 20, W.unit(o - d * 0.5), W.unit(d + o * 0.4), (14, 6, 30), C)


def world(w):
    def paint(d, i, h):
        k = where(d)
        if k < 0:
            return ("sea", W.BLUE, (i + 2 * h) % 6 == 0 and d @ NORTH < 0.3, 0)
        return ("land", (A, B, C, W.BLUE, W.BLUE)[k], (i + h) % 4 == 0, 0)
    ground(w, rise, 66, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    visitors(w)
    farmer(w)
    peaks(w)
    afloat(w)
    world(w)
    core(w)
    air.fill(w, "palm", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "man", "sign", "barrow", "duck", "boat", "lily", "peak", "land", "sea", "core")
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
    "whole": look(place(14, 14) * 1010, place(14, 14) * 100, 104, NORTH),
    "step": look(place(20, -28) * 700, place(38, 4) * 520, 104, NORTH),
    "zealand": look(place(-24, 178) * 700, place(-40, 160) * 500, 104, NORTH),
    "asia": look(place(12, 78) * 700, place(46, 86) * 520, 104, NORTH),
    "low": look(place(-6, -34) * 560, place(6, 2) * 560, 104, UP),
    "far": look(place(12, -86) * 1010, place(12, -86) * 100, 104, NORTH),
}
PARTS = {"nucleus": "Moon", "membrane": "Contours", "cytoplasm": ("Pond", "even"), "sky": "Forthebirds"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waterscorpion", "Time", 4), ("Triturus", "Space", 4), ("Triops", "Mass", 4), ("Tadpole", "Charge", 4), ("Gerris", "Time", 4))]
HIVES = []
