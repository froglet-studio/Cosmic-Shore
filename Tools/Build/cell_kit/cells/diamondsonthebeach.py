"""A black beach with great clear lumps of ice lying about on it, that were a glacier a thousand years ago.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "diamondsonthebeach"
SEED = 4194
NAME = "It Took a Thousand Years to Get to the Beach"
DESCRIPTION = "It fell as snow on top of a mountain, when there were Vikings. Then some more fell on it, and squashed it, and it set off down the hill at about the speed that your hair grows. It has been under there in the dark all that time. Then the front fell off, and it floated round a lagoon for a year or two, and went out under the road bridge with the tide, and the sea turned it over and polished it and put it back. So here it is on the sand, and the sand is black, and the sun is coming through it. There is one like a swan, and one like a chair. By tonight they will all have gone, and there will be some more tomorrow. Go in between them with the sun behind, through the one with a hole in it, and out under the bridge to where they come from."
ORIGIN = {
    "maker": "snow, and a thousand years of more snow",
    "today": "the tide, and a beach that is quite black",
    "needs": "somebody with a camera before tonight",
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


SHORE, ROAD, POND, FRONT = -0.40, 0.17, 0.34, 0.92               # sea, beach, road, lagoon, ice


def on(u, v):
    """u inland, v along the beach"""
    return F * math.sin(u) + (UP * math.cos(v) + S * math.sin(v)) * math.cos(u)


def inland(d):
    return math.asin(max(-1.0, min(1.0, d @ F)))


def along(d):
    return math.atan2(d @ S, d @ UP)


def rise(d):
    u, v = inland(d), along(d)
    if u < SHORE:
        k = smooth(SHORE, SHORE - 0.25, u)
        return R - 8 + k * 17 * math.sin(21 * u + 1.1 * math.sin(3 * v))
    if u < ROAD - 0.08:
        return R - 8 + 30 * smooth(SHORE, ROAD, u)
    if u < POND:
        g = 1 - math.exp(-(v / 0.17) ** 4)
        return R - 8 + (20 + 62 * smooth(ROAD - 0.08, ROAD, u) * smooth(POND, POND - 0.07, u)) * g
    if u < FRONT:
        return R - 8
    return R + 96 + 60 * smooth(FRONT, 1.5, u)


def lump(w, c, d, f, r, h, n):
    """there are not two of them the same"""
    s = np.cross(d, f)
    f = f * math.cos(n) + s * math.sin(n)
    lean = W.unit(d + f * 0.22 * math.sin(1.7 * n))
    k = 5 + n % 2
    for j, (a, t) in enumerate(((0.80, -0.30), (1.0, 0.10), (0.66, 0.75))):
        w.part = "ice"
        hoop(w, c + lean * h * (0.17 + 0.32 * j), lean, f, r * a, k, h * 0.33, 8, (A, A, W.BLUE) if (n + j) % 3 == 0 else (A,), t, 0.5 * (j % 2))
    w.plate(c + lean * h * 1.02, W.unit(lean + f * 0.3), f, (r * 0.62, 8, r * 0.62), W.BLUE if n % 2 else A)


def beach(w):
    PUT.clear()
    special = (on(-0.10, 0.0), on(-0.04, -0.42), on(-0.16, 0.44))
    n = 0
    for k in range(2600):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        u = inland(d)
        wet = POND + 0.07 < u < FRONT - 0.10
        if not (SHORE - 0.02 < u < ROAD - 0.14 or wet) or any(d @ q > math.cos(0.16 if wet else 0.128) for q in PUT) or any(d @ q > math.cos(0.24) for q in special):
            continue
        PUT.append(d)
        n += 1
        big = 0.62 + 0.62 * ((n * 0.618) % 1.0) ** 2
        lump(w, d * (rise(d) - 2), d, turned(d, S if abs(d @ S) < 0.8 else UP), (46 if wet else 31) * big, (92 if wet else 56) * big, n)
    d = special[0]                                                # the one with a hole in it
    f = turned(d, -F)
    s = np.cross(d, f)
    c = d * (rise(d) + 74)
    for j in range(13):
        g = math.tau * j / 13 + 0.2
        o = d * math.cos(g) + s * math.sin(g)
        t = d * -math.sin(g) + s * math.cos(g)
        for i in range(4):
            q = math.tau * i / 4 + 0.4 * j
            e = o * math.cos(q) + f * math.sin(q)
            w.part = "arch"
            w.plate(c + o * 84 + e * (21 + 5 * math.sin(2 * j)), e, t, (32, 9, 42), A if i else W.BLUE)
    d = special[1]                                                # a swan
    f = turned(d, S)
    s = np.cross(d, f)
    c = d * rise(d)
    w.part = "arch"
    for i in range(5):
        hoop(w, c + d * (30 + 5 * abs(i - 2)) + f * (i - 2) * 29, f, d, (16, 31, 36, 30, 14)[i], 7, 28, 8, (A,), 0.0, 0.5 * (i % 2))
    for i, (x, y) in enumerate(((66, 58), (80, 86), (74, 116), (54, 136), (70, 158))):
        hoop(w, c + d * y + f * x, W.unit(d + f * (0.5, 0.1, -0.5, -0.1, 1.2)[i]), s, 12 - i, 5, 27, 7, (A,))
    w.plate(c + d * 160 + f * 92, d, f, (11, 9, 24), C)
    for m in (-1, 1):
        for i in range(4):
            w.plate(c + d * (54 + 13 * i) - f * (12 + 17 * i) + s * m * (39 - 3 * i), W.unit(s * m + d * 0.2), W.unit(-f + d * 0.8), (19, 6, 52), W.BLUE)
    d = special[2]                                                # and a chair
    f = turned(d, -F)
    s = np.cross(d, f)
    c = d * rise(d)
    for m in (-1, 1):
        for i in (-1, 1):
            w.plate(c + s * m * 32 + f * i * 32 + d * 28, f, d, (18, 18, 52), A)
        for h in range(3):
            w.plate(c + s * m * 32 - f * 34 + d * (76 + 36 * h), f, d, (17, 14, 34), A)
    w.plate(c + d * 60, d, f, (86, 12, 84), W.BLUE)
    for h in range(2):
        w.plate(c - f * 34 + d * (92 + 54 * h), f, s, (30, 9, 44), W.BLUE)
    person(w, c + d * 68 + f * 6, d, f, C, B, (0.4, 0.4), 0.7)


def front(w):
    """where they come from"""
    n = 40
    for i in range(n):
        v = math.tau * i / n
        k = 0.02 * math.sin(5 * v) + 0.014 * math.sin(11 * v)
        d = on(FRONT + k, v)
        o = turned(d, -F)
        s = np.cross(d, o)
        for h in range(4):
            w.part = "front"
            w.plate(d * (R + 14 + 42 * h) + o * (9 * math.sin(2.3 * i + h) - 7 * h), W.unit(o + s * 0.35 * (-1) ** (i + h) + d * 0.12), d, (math.tau * R * math.cos(FRONT) / n * 0.93, 17, 40), (A, W.BLUE, A, A)[(i + h) % 4])
    for k in range(80):                                           # all cracked, on the top
        u = FRONT + 0.10 + 0.52 * ((k * 0.618) % 1.0) ** 0.8
        d = on(u, math.tau * ((k * 0.414) % 1.0))
        if any(d @ q > math.cos(0.085) for q in SEEN):
            continue
        SEEN.append(d)
        f = turned(d, -F)
        w.part = "serac"
        hoop(w, d * (rise(d) + 26), W.unit(d + f * 0.25), f, 17 + 6 * (k % 3), 4, 50 + 14 * (k % 4), 9, (A, W.BLUE), 0.12, 0.13 * k)


def road(w):
    n = 74
    for i in range(n):
        v = math.tau * i / n
        q = (v + math.pi) % math.tau - math.pi
        d = on((ROAD + POND) / 2 - 0.02, v)
        f = turned(d, S if abs(v) < 1 else on(0, v + 0.1))
        f = turned(d, on((ROAD + POND) / 2 - 0.02, v + 0.05))
        s = np.cross(d, f)
        L = math.tau * R * math.cos(0.25) / n * 1.16
        w.part = "road"
        w.plate(d * (R + 86), d, f, (46, 9, L * 0.97), W.BLUE)
        if abs(q) < 0.30:                                         # the bridge, that they go out underneath
            for m in (-1, 1):
                w.part = "bridge"
                w.plate(d * (R + 76) + s * m * 29, s, f, (26, 9, L * 0.97), C)
                w.plate(d * (R + 114) + s * m * 27, s, f, (7, 6, L * 0.97), C)
                w.plate(d * (R + 104) + s * m * 27, s, d, (7, 6, 18), C)
    for m in (-1, 1):
        for z in (-1, 1):
            d = on((ROAD + POND) / 2 - 0.02 + z * 0.04, m * 0.13)
            for h in range(2):
                w.part = "bridge"
                w.plate(d * (R + 14 + 32 * h), turned(d, S), d, (22, 22, 31), C)
        d = on((ROAD + POND) / 2 - 0.02, m * 0.29)
        f = turned(d, UP)
        for h in range(5):                                        # two towers, and the wires
            for z in (-1, 1):
                w.part = "bridge"
                w.plate(d * (R + 100 + 32 * h) + turned(d, F) * z * 38, f, d, (13, 13, 31), C)
        for z in (-1, 1):
            for i in range(9):
                v = -0.29 + 0.58 * (i + 0.5) / 9
                e = on((ROAD + POND) / 2 - 0.02 + z * 0.078, v)
                if m > 0:
                    w.plate(e * (R + 118 + 1500 * v * v), F, W.unit(S + UP * 5 * v), (6, 6, 32), C)


def people(w):
    for i, (u, v) in enumerate(((-0.26, 0.12), (-0.02, 0.22), (-0.24, -0.2), (0.0, -0.18), (-0.28, 0.62), (-0.08, 0.72), (-0.22, -0.66), (-0.02, -0.74), (-0.2, 1.1), (-0.1, -1.1))):
        d = on(u, v)
        f = turned(d, on(-0.10, 0.0) - d)
        s = np.cross(d, f)
        c = d * rise(d)
        person(w, c, d, f, (C, W.BLUE)[i % 2], C, (1.5, 1.5) if i % 2 else (0.4, 2.3), 0.62)
        if i % 2:                                                 # everybody has got a camera on legs
            w.part = "man"
            w.plate(c + f * 44 + d * 52, f, d, (17, 17, 15), C)
            for a in range(3):
                g = math.tau * a / 3
                o = f * math.cos(g) + s * math.sin(g)
                stick(w, c + f * 44 + o * 22, c + f * 44 + o * 5 + d * 42, 5, 5, W.BLUE)


def sea(w):
    for j in range(4):                                            # it turns them over, and puts them back
        for i in range(44):
            v = math.tau * (i + 0.5 * (j % 2)) / 44
            u = SHORE - 0.03 - 0.19 * j + 0.018 * math.sin(6 * v + j)
            d = on(u, v)
            o = turned(d, F)
            t = np.cross(d, o)
            for k in range(3):
                g = 0.5 + 0.85 * k
                e = d * math.sin(g) - o * math.cos(g)
                w.part = "surf"
                w.plate(d * (R + 8) + e * (17 + 5 * j), e, t, (17 + 4 * j, 6, math.tau * R * math.cos(u) / 44 * 0.95), W.BLUE if k == 2 or j == 0 else C)


def country(w):
    def paint(d, i, h):
        u = inland(d)
        if u < SHORE:
            return ("sea", C if (i + h) % 3 else W.BLUE, False, 0)
        if u < POND:
            return ("beach", B, (i + 2 * h) % 3 == 0 and u < ROAD - 0.1, 0)
        if u < FRONT:
            return ("pond", W.BLUE, False, 0)
        return ("top", A if (i + h) % 2 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint, F)


def inlet(w):
    PUT.clear()
    SEEN.clear()
    beach(w)
    front(w)


PUT, SEEN = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    inlet(w)
    road(w)
    sea(w)
    country(w)
    core(w)
    air.fill(w, "flake", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "man", "arch", "ice", "serac", "surf", "bridge", "road", "front", "pond", "beach", "top", "sea", "core")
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
    "whole": look(UP * 980 - F * 380 + S * 430, UP * 430 + F * 60, 104, UP),
    "hole": look(on(-0.52, 0.0) * 560, on(0.2, 0.0) * 590, 104, UP),
    "beach": look(on(-0.10, -0.95) * 560, on(-0.1, -0.2) * 540, 104, UP),
    "bridge": look(on(0.66, 0.06) * 560, on(0.0, 0.0) * 550, 104, UP),
    "ice": look(on(0.42, 0.35) * 640, on(0.95, 0.1) * 590, 104, UP),
    "far": look(F * 560 + UP * 760 - S * 640, F * 260 + UP * 160, 104, UP),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Biggestsnowman", "cytoplasm": ("Thaw", "layers"), "sky": "Highwatermark"}
FLORA = [
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amblyrhynchus", "Charge", 4), ("SeaDragon", "Time", 4), ("Cyanea", "Mass", 4), ("SpanishDancer", "Space", 4), ("Parthenope", "Space", 4))]
HIVES = []
