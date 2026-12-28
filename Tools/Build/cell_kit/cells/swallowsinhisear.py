"""Four enormous stone faces on a cliff, having their noses done with small brushes by people on ropes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "swallowsinhisear"
SEED = 4261
NAME = "He Has Got a Swallow's Nest in His Ear"
DESCRIPTION = "Four enormous stone faces on a cliff, having their noses done with small brushes by people on ropes. It is once every ten years. There are weeds in the eyebrows, and something with roots has got into his chin and it will have to be filled. You start at the hair and work down, because it all runs. She has been on the same nostril since Monday. They were going to do them all down to the waist, but the money ran out at the collar."
ORIGIN = {
    "maker": "a cliff, and somebody who wanted visitors",
    "today": "small brushes, and rope",
    "needs": "money, as far as the collar",
}
G0 = 456.0
H = W.frame([0.94, 0.16, 0.30], [0.12, 0.92, 0.38])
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


FACES = (-0.99, -0.34, 0.31, 0.96)
BACK = 520.0


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    if abs(a) < 1.45 and q < 1.32:
        return R - 30 if q > 0.8 else R - 10
    return R + 3 + 14 * (1 + math.sin(4 * a + 5 * q)) * min(1.0, max(0.0, q - 0.9))


def bump(x, y, r):
    return math.exp(-(x * x + y * y) / (r * r))


def face(x, y, who):
    """How far out the stone comes at x across and y up (each -1 to 1), and what it is."""
    e = x * x / 0.80 + (y - 0.02) ** 2 / 1.0
    out = 118 * math.sqrt(max(0.0, 1 - 0.86 * e)) - 40
    what = "stone"
    nose = max(0.0, 1 - abs(x) / (0.10 + 0.13 * max(0.0, 0.30 - y))) * (1.0 if -0.17 < y < 0.30 else 0.0)
    if nose > 0:
        out += (26 + 78 * (0.30 - y)) * min(1.0, 1.6 * nose)
        what = "nose"
    for m in (-1, 1):
        if abs(x - m * 0.36) < 0.20 and abs(y - 0.21) < 0.11:
            out -= 34
            what = "eye"
        if abs(x - m * 0.36) < 0.26 and 0.33 < y < 0.45:
            out += 34
            what = "brow"
    if abs(x) < 0.32 and -0.47 < y < -0.32:
        out += 7
        what = "mouth"
    out += 24 * bump(x, y + 0.78, 0.26)
    if y > (0.62, 0.72, 0.55, 0.66)[who] + 0.12 * math.cos(3 * x + who) or abs(x) > 0.80 and y > (0.0, -0.3, 0.1, -0.1)[who]:
        out += 22
        what = "hair"
    if who == 3 and y < -0.24 and what != "mouth" and what != "nose":
        out += 24
        what = "hair"
    if who == 2 and abs(x) < 0.40 and -0.31 < y < -0.19:
        out += 24
        what = "hair"
    if who == 1 and what == "eye":
        what = "eye"
    return out, what


def heads(w):
    paint = {"stone": C, "nose": W.BLUE, "eye": B, "brow": A, "mouth": B, "hair": A}
    nx, ny = 15, 19
    for who, a in enumerate(FACES):
        o = F * math.cos(a) + S * math.sin(a)
        v = np.cross(UP, o)
        root = o * BACK + UP * (356 + (0, 26, 8, 18)[who])
        half, tall = 150.0, 196.0

        def at(x, y):
            return root + v * x * half + UP * y * tall + o * face(x, y, who)[0]
        for i in range(nx):
            for j in range(ny):
                x = -1 + 2 * (i + 0.5) / nx
                y = -1 + 2 * (j + 0.5) / ny
                if x * x / 1.0 + max(0.0, abs(y) - 0.25) ** 2 / 0.62 > 1.0:
                    continue
                out, what = face(x, y, who)
                e = 0.05
                dx = (at(x + e, y) - at(x - e, y)) / (2 * e * half)
                dy = (at(x, y + e) - at(x, y - e)) / (2 * e * tall)
                n = W.unit(np.cross(dy, dx))
                if n @ o < 0:
                    n = -n
                n = W.unit(n + o * 0.8)
                w.part = what
                hue = paint[what]
                w.plate(root + v * x * half + UP * y * tall + o * out, n, W.unit(UP - n * (UP @ n)), (2 * half / nx * 0.95, 15, 2 * tall / ny * 0.96), hue)
        w.part = "ear"
        for m in (-1, 1):
            hoop(w, root + v * m * 158 + UP * 22 + o * 18, W.unit(v * m + o * 0.8), UP, 24, 8, 17, 13, (C,), 0.0)
        w.part = "nest"
        if who == 1:                                              # nobody has said anything
            p = root + v * 166 + UP * 24 + o * 40
            hoop(w, p, UP, o, 13, 7, 13, 9, (A,), 0.5)
            for g in range(6):
                q = p + o * (34 + 24 * g) + UP * (10 + 22 * math.sin(2 * g)) + v * 24 * math.cos(3 * g)
                w.part = "swallow"
                for m in (-1, 1):
                    w.plate(q + v * m * 10, W.unit(UP - v * m * 0.5), W.unit(v * m + UP * 0.5), (9, 4, 22), A)


def cliff(w):
    n = 44
    for i in range(n):
        a = -1.45 + 2.9 * (i + 0.5) / n
        o = F * math.cos(a) + S * math.sin(a)
        v = np.cross(UP, o)
        for j in range(11):
            y = 96 + 47 * j
            r = BACK - 58 + 15 * math.sin(3 * a + 0.9 * j) + (6 - j) * 3
            if any(abs(a - g) * BACK < 128 and abs(y - 360) < 165 for g in FACES):
                continue
            w.part = "cliff"
            w.plate(o * r + UP * y, W.unit(o + UP * 0.12), v, (45, 17, 2.9 * r / n * 0.96), B if j % 3 else W.BLUE)
        if i % 2 == 0:
            w.part = "pine"
            c = o * (BACK - 86) + UP * (618 + 6 * math.sin(5 * a))
            w.plate(c, o, UP, (11, 11, 40), C)
            for h in range(3):
                hoop(w, c + UP * (30 + 23 * h), UP, o, 22 - 7 * h, 6, 28 - 6 * h, 7, (A,), 0.7)


def ropes(w):
    # because it all runs
    for i, (who, x, y) in enumerate(((0, -0.35, 0.60), (0, 0.45, -0.1), (0, 0.05, -0.62), (1, 0.12, 0.06), (1, -0.5, 0.35), (1, 0.55, -0.45), (2, -0.12, 0.02), (2, 0.4, 0.5), (2, -0.5, -0.4), (3, 0.1, 0.1), (3, 0.42, 0.62), (3, -0.4, -0.3))):
        a = FACES[who]
        o = F * math.cos(a) + S * math.sin(a)
        v = np.cross(UP, o)
        out = face(x, y, who)[0]
        p = o * (BACK + out + 58) + UP * (356 + (0, 26, 8, 18)[who]) + v * x * 150 + UP * y * 196
        person(w, p - UP * 40, UP, -o, A if i % 2 else C, C if i % 2 else A, (1.4, 1.8), 0.78)
        w.part = "rope"
        q = o * (BACK + 40) + v * x * 150 + UP * 632
        stick(w, p + UP * 48, q, 4, 4, A)
        w.part = "brush"
        stick(w, p + UP * 16 + v * 22, p + UP * 30 + v * 10 - o * 36, 9, 9, C)
        w.part = "bucket"
        w.plate(p - UP * 58 + v * 14, v, UP, (17, 17, 19), C)


def visitors(w):
    for i in range(34):
        a = -1.0 + 2.0 * (i % 17) / 16
        q = 1.42 + 0.10 * (i // 17)
        d = spot(a, q)
        person(w, d * (rise(d) + 4), d, turned(d, UP), (A, C, B)[i % 3], (C, B, A)[i % 3], (2.4, 0.6) if i % 3 == 0 else (0.5, 0.5), 0.8)
    for i in range(70):
        z = 0.75 - 1.70 * (i + 0.5) / 70
        a = 2.399963 * i
        d = spot(a, math.acos(max(-1.0, min(1.0, z))))
        q = math.acos(z)
        if abs(a % math.tau - math.pi) > math.pi - 1.6 and q < 1.75:
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if i % 8 == 1:
            w.part = "hut"
            for m in (-1, 1):
                w.plate(c + f * m * 28 + d * 26, f, s, (50, 8, 76), W.BLUE)
                w.plate(c + s * m * 40 + d * 26, s, f, (50, 8, 48), W.BLUE)
                w.plate(c + f * m * 20 + d * 66, W.unit(d + f * m * 0.9), s, (52, 8, 96), C)
        elif i % 3 == 0:
            w.part = "rubble"                                     # what they took off
            for g in range(4):
                w.plate(c + f * 26 * math.cos(2 * g) + s * 26 * math.sin(2 * g) + d * 14, W.unit(d + f * math.sin(g)), W.unit(s + f * 0.3 * g), (30, 24, 32), B)
        else:
            w.part = "pine"
            w.plate(c + d * 24, f, d, (13, 13, 46), C)
            for h in range(3):
                hoop(w, c + d * (60 + 30 * h), d, f, 30 - 9 * h, 7, 32 - 6 * h, 8, (A,), 0.7)


def hills(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if abs(a) < 1.45 and 0.8 < q < 1.32:
            return ("scree", B if (i + h) % 3 == 0 else W.BLUE, False, 0)
        k = math.floor(3 * a) + math.floor(4 * q)
        return ("hills", C if k % 4 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.4, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ropes(w)
    heads(w)
    cliff(w)
    visitors(w)
    hills(w)
    core(w)
    air.fill(w, "feather", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="ladder")
    land.first(w, "brush", "bucket", "man", "swallow", "nest", "rope", "eye", "nose", "brow", "mouth", "ear", "hair", "stone", "rubble", "hut", "pine", "cliff", "scree", "hills", "core")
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
    "whole": look(F * 1010 + S * 60 + UP * 380, F * 300 + UP * 360, 104, UP),
    "face": look(F * 860 * math.cos(-0.34) + S * 860 * math.sin(-0.34) + UP * 330, F * 500 * math.cos(-0.34) + S * 500 * math.sin(-0.34) + UP * 390, 104, UP),
    "nose": look(F * 740 * math.cos(0.52) + S * 740 * math.sin(0.52) + UP * 300, F * 600 * math.cos(0.24) + S * 600 * math.sin(0.24) + UP * 420, 104, UP),
    "along": look(F * 820 * math.cos(1.5) + S * 820 * math.sin(1.5) + UP * 420, F * 610 * math.cos(0.2) + S * 610 * math.sin(0.2) + UP * 370, 104, UP),
    "top": look(-F * 420 + UP * 860, F * 480 + UP * 560, 104, UP),
    "far": look(-F * 860 + S * 520 + UP * 420, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Masks", "membrane": "Tieddown", "cytoplasm": ("Roost", "streams"), "sky": "Moai"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pachycephalosaurus", "Space", 2), ("Stegosaur", "Mass", 2), ("Casuarius", "Charge", 2), ("Styracosaurus", "Time", 2), ("Dimetrodon", "Time", 2))]
HIVES = []
