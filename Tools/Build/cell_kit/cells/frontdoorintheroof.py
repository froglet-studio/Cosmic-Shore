"""A town with no streets at all, where all the houses touch, and everybody walks about on top and climbs in by a ladder.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "frontdoorintheroof"
SEED = 4305
NAME = "The Front Door Is in the Roof"
DESCRIPTION = "Nobody has thought of a street yet. Every house is built straight on to the side of the next one, and if you want to go and see your sister you go up your ladder, over eleven roofs, say good morning to people doing their cooking, and down hers. The smoke comes out by the same hole as you do. There are bulls' horns on the walls and grandfather is under the bed, which is usual. At night they pull the ladders up. Fly over the roofs between the washing and the ovens, drop through a square hole into a room, and come up out of the next one"
ORIGIN = {
    "maker": "people who had not thought of a street",
    "today": "mud, reeds, and very good neighbours",
    "needs": "a ladder each",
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


PITCH = 124
SPAN = 4


def rise(d):
    a = math.atan2(d @ S, d @ F)
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    if abs(q - 1.42 - 0.12 * math.sin(3 * a)) < 0.13:
        return R + 4
    return R + 16 + 10 * smooth(1.6, 2.2, q) * (1 + math.sin(4 * a + 3 * q))


def tall(i, j):
    # one house on to the side of the next
    if math.hypot(i, j) > 4.35:
        return 0
    return 82 + 24 * ((3 * i + 5 * j + i * j) % 4) + 16 * (abs(i) + abs(j) < 3)


def shrink(z):
    return math.cos(z / (R + 40))


def houses(w):
    for i in range(-SPAN, SPAN + 1):
        for j in range(-SPAN, SPAN + 1):
            h = tall(i, j)
            if not h:
                continue
            x, z = PITCH * i, PITCH * j
            c = shrink(z)
            d, f, s = axes(x, z)
            wide = PITCH * c
            hue = C
            w.part = "roof"
            hole = 66
            if (i + j) % 2 == 0:                                  # that square is the front door
                for g in (-1, 1):
                    w.plate(at(x, z + g * (hole + PITCH) / 4, h), d, f, ((PITCH - hole) / 2 * 0.94, 10, wide * 0.95), hue)
                    w.plate(at(x + g * (hole + PITCH) / 4, z, h), d, f, (hole * 0.90, 10, (PITCH - hole) / 2 * c * 0.94), hue)
                indoors(w, i, j, x, z, h, c)
            else:
                for g in (-1, 1):
                    for k in (-1, 1):
                        w.plate(at(x + g * PITCH / 4, z + k * PITCH / 4, h), d, f, (PITCH / 2 * 0.95, 10, wide / 2 * 0.95), hue)
                above(w, i, j, x, z, h)
            for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                o = tall(i + a, j + b)
                if o >= h and (a + b > 0 or o > h) and o:
                    continue
                if o == h and a + b < 0:
                    continue
                y0 = o + 6 if o and (i + j) % 2 else 18
                w.part = "wall"
                e, f2, s2 = axes(x + a * (PITCH / 2 - 7), z + b * (PITCH / 2 - 7))
                for g in (-1, 1):
                    p = at(x + a * (PITCH / 2 - 7) + (b != 0) * g * PITCH / 4, z + b * (PITCH / 2 - 7) + (a != 0) * g * PITCH / 4, (y0 + h - 7) / 2)
                    w.plate(p, f2 if a else s2, e, (PITCH / 2 * 0.93 * (c if b else 1), 11, h - 9 - y0), B)


def indoors(w, i, j, x, z, h, c):
    d, f, s = axes(x, z)
    w.part = "ladder"
    a, b = at(x + 8, z - 22, 26), at(x - 12, z - 22, h + 58)
    for g in (-1, 1):
        w.plate((a + b) / 2 + s * 10 * g, f, W.unit(b - a), (6, 6, float(np.linalg.norm(b - a))), A)
    for k in range(int(h / 17)):
        w.plate(a + (b - a) * (k + 0.8) / (h / 17 + 1), f, s, (5, 5, 15), A)
    w.part = "bed"                                                # and he is under it
    w.plate(at(x + 26, z + 22, 34), d, f, (34, 20, 48), C)
    w.plate(at(x + 40, z + 22, 48), d, s, (14, 9, 28), W.BLUE)
    w.part = "horn"
    p = at(x - 44, z + 18, h * 0.62)
    w.plate(p, f, d, (20, 14, 26), C)
    for g in (-1, 1):
        stick(w, p + s * 11 * g + d * 6, p + s * 31 * g + d * 12, 7, 7, W.BLUE)
        stick(w, p + s * 31 * g + d * 12, p + s * 36 * g + d * 32, 6, 6, W.BLUE)
    w.part = "smoke"
    for k in range(4):
        w.plate(at(x + 14 + 9 * k, z + 12 + 7 * math.sin(2 * k), h + 24 + 27 * k), W.unit(d + s * math.sin(k + i)), f, (15 + 6 * k, 9, 17 + 6 * k), W.BLUE)
    if (i * 3 + j) % 4 == 0:
        person(w, at(x - 2, z - 16, h - 40), d, -f, B, C, (2.3, 2.6), 0.85)


def above(w, i, j, x, z, h):
    d, f, s = axes(x, z)
    n = 5 * i + 3 * j
    if n % 3 == 0:
        w.part = "oven"
        c = at(x - 24, z + 18, h + 5)
        for k in range(2):
            hoop(w, c + d * (12 + 19 * k), d, f, 21 - 6 * k, 8, 22, 8, (C,), 0.3 + 0.7 * k)
        person(w, at(x + 14, z + 14, h + 5), W.unit(d - f * 0.2), -f, A, W.BLUE, (1.3, 1.3), 0.85)
        w.part = "bread"
        for k in range(3):
            w.plate(at(x + 30, z - 30 + 17 * k, h + 9), d, f, (13, 8, 20), C)
    elif n % 3 == 1:
        w.part = "washing"
        a, b = at(x - 46, z - 34, h + 5), at(x + 46, z + 30, h + 5)
        for p in (a, b):
            stick(w, p, p + d * 72, 7, 7, C)
        for k in range(5):
            q = (k + 0.5) / 5
            v = W.unit(b - a)
            w.plate(a + (b - a) * q + d * (50 - 6 * math.sin(math.pi * q)), np.cross(v, d), d, (17, 5, 30 + 7 * (k % 2)), (A, B, W.BLUE)[(k + n) % 3])
    else:
        for k in range(3):
            g = 2.1 * k + n
            person(w, at(x + 27 * math.cos(g), z + 27 * math.sin(g), h + 5), d, -f * math.cos(g) - s * math.sin(g), (A, C, B)[k], (W.BLUE, A)[k % 2], (0.8, 1.5), 0.85 if k else 0.55)
    if n % 4 == 0:
        person(w, at(x + 40, z - 40, h + 5), d, f, B, C, (0.4, 0.4), 0.9)


def outside(w):
    k = 0
    made = []
    for i in range(420):
        d = spot(2.399963 * i, math.acos(0.42 - 1.40 * (i + 0.5) / 420))
        a = math.atan2(d @ S, d @ F)
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if abs(q - 1.42 - 0.12 * math.sin(3 * a)) < 0.17 or q < 1.2 or any(d @ e > 0.970 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, F * math.sin(k) + UP * math.cos(k))
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if k % 3 == 0:
            w.part = "reed"
            for g in range(5):
                v = W.unit(d + (f * math.cos(1.26 * g) + s * math.sin(1.26 * g)) * 0.35)
                w.plate(c + v * 36, W.unit(np.cross(v, f + s * 0.2)), v, (8, 5, 70), A)
                w.plate(c + v * 78, f, v, (9, 9, 19), C)
        elif k % 3 == 1:
            for g in range(3):                                    # sheep, or nearly
                p = c + f * (32 * g - 32) + s * 15 * math.sin(3 * g + k)
                w.part = "sheep"
                w.plate(p + d * 21, d, f, (20, 20, 29), W.BLUE)
                w.plate(p + d * 28 + f * 19, d, f, (10, 10, 13), C)
                w.plate(p + d * 6, f, d, (13, 17, 11), B)
        else:
            w.part = "tree"
            stick(w, c, c + d * 40, 11, 11, C)
            hoop(w, c + d * 58, d, f, 30, 8, 38, 9, (B,), 0.2)
            hoop(w, c + d * 88, d, f, 18, 6, 30, 8, (B,), 0.9)


def plain(w):
    def paint(d, i, h):
        a = math.atan2(d @ S, d @ F)
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if abs(q - 1.42 - 0.12 * math.sin(3 * a)) < 0.12:
            return ("river", A, False, 0)
        if q < 1.05:
            return ("floor", B, False, 0)
        return ("field", A if (i + h) % 3 == 0 else W.BLUE if (i + h) % 3 == 1 else C, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    houses(w)
    outside(w)
    plain(w)
    core(w)
    air.fill(w, "house", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "hat", "head", "arm", "man", "ladder", "horn", "bed", "bread", "oven", "washing", "smoke", "roof", "wall", "reed", "sheep", "tree", "river", "floor", "field", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 940, UP * 420, 104, UP),
    "roofs": look(at(-420, 60, 330), at(60, 0, 130), 104, UP),
    "hole": look(at(-30, 30, 330), at(6, -6, 60), 104, F),
    "room": look(at(0, 40, 60), at(8, -40, 90), 104, UP),
    "low": look(at(330, -190, 230), at(-60, 60, 140), 104, UP),
    "far": look(-F * 760 - S * 560 + UP * 640, UP * 240, 104, UP),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Heisnothim", "cytoplasm": ("Waiting", "clumps"), "sky": "Highboard"}
FLORA = [
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Space", 3), ("Musca", "Charge", 4), ("Poodle", "Time", 4), ("Mouse", "Mass", 3), ("Dachshund", "Charge", 4))]
HIVES = []
