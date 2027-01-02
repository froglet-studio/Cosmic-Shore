"""A town the morning after it has snowed for three days, with only the chimneys sticking out, and people coming up from underneath.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cannotfindthecar"
SEED = 4339
NAME = "We Think the Car Is Under Here"
DESCRIPTION = "It started on Thursday. By Friday they could not open the front door, and by Saturday they could not see out of the upstairs. So Dad has gone out of the bathroom window with a shovel, and he has dug a tunnel to next door to see if they have any milk, and next door had dug a tunnel to us. Now there is a tunnel to everywhere. There is one to the school but nobody has mentioned it. There are poles sticking up with flags on for where the cars might be. A dog is stood on somebody's roof looking pleased. Fly over the smooth white tops and round the chimneys, down a hole, and along the tunnels from door to door"
ORIGIN = {
    "maker": "three days of it, sideways",
    "today": "one shovel, and a bathroom window",
    "needs": "some milk, if you have any",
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


SITES = [W.unit(X * v[0] + Y * v[1] + Z * v[2]) for v in W.fibonacci(44)]
DEEP = 172.0


def rise(d):
    best = max(float(d @ b) for b in SITES)
    a = math.acos(min(1.0, best)) * R
    x, y, z = d @ F, d @ UP, d @ S
    return R + DEEP + 16 * math.sin(4 * x + 2 * z) * math.sin(3 * y + 1) + 20 * smooth(75, 20, a)


def links():
    out = []
    for i, a in enumerate(SITES):
        near = sorted((-(a @ b), j) for j, b in enumerate(SITES) if j != i)[:3]
        for m, j in near:
            if (min(i, j), max(i, j)) not in out:
                out.append((min(i, j), max(i, j)))
    return out


LINKS = links()
HOLES = []
for n, (i, j) in enumerate(LINKS):
    if n % 4 == 0:
        HOLES.append(W.unit(SITES[i] + SITES[j]))


def tube(n, t):
    """a place along one of the tunnels"""
    a, b = SITES[LINKS[n][0]], SITES[LINKS[n][1]]
    return W.unit(a * (1 - t) + b * t) * (R + 52)


def houses(w):
    for k, d in enumerate(SITES):
        f = turned(d, SITES[(k + 1) % len(SITES)])
        s = np.cross(d, f)
        hue = (C, B, A)[k % 3]
        for h in range(3):
            y = 30 + 46 * h
            for g in (-1, 1):
                w.part = "wall"
                for m in (-1, 1):
                    if h:
                        w.plate(d * (R + y) + f * 38 * g + s * 22 * m, f, d, (42, 7, 44), hue)
                        w.plate(d * (R + y) + s * 47 * g + f * 18 * m, s, d, (33, 7, 44), hue)
                    else:                                         # downstairs is open where the tunnels come in
                        w.plate(d * (R + y) + f * 38 * g + s * 40 * m, f, d, (13, 7, 44), hue)
                w.part = "pane"
                if h:
                    w.plate(d * (R + y + 2) + f * 43 * g, f, d, (20, 4, 25), C if k % 3 else W.BLUE)
        top = d * (R + 150)
        w.part = "roof"
        for g in (-1, 1):
            w.plate(top + f * 22 * g + d * 13, W.unit(d + f * g * 0.62), s, (52, 8, 104), W.BLUE if k % 2 else hue)
        w.part = "chimney"
        c = top + s * 30 + d * 24
        for h in range(3):
            hoop(w, c + d * (6 + 17 * h), d, f, 11, 4, 16, 8, (C if k % 3 else B, W.BLUE), off=0.5)
        hoop(w, c + d * 57, d, f, 13, 4, 7, 9, (W.BLUE,), off=0.5)
        if k % 3 != 2:
            w.part = "smoke"
            for h in range(6):
                w.plate(c + d * (76 + 21 * h) + f * 5 * h * math.sin(k) + s * 7 * math.sin(1.3 * h + k), W.unit(d + f * math.sin(2 * h)), s, (13 + 3 * h, 8, 14 + 3 * h), W.BLUE)


def tunnels(w):
    n = 0
    for link, (i, j) in enumerate(LINKS):
        hue = C if link % 3 == 2 else B
        a, b = SITES[i], SITES[j]
        t = math.acos(max(-1.0, min(1.0, a @ b)))
        long = t * (R + 50)
        m = max(2, int((long - 96) / 31))
        v0 = W.unit(b - a * (a @ b))
        for k in range(m):
            q = (54 + (long - 108) * (k + 0.5) / m) / (R + 50)
            d = a * math.cos(q) + v0 * math.sin(q)
            v = v0 * math.cos(q) - a * math.sin(q)
            hole = any(d @ e > 0.997 for e in HOLES)
            s = np.cross(d, v)
            for e in range(9):
                g = -0.35 + (math.pi + 0.7) * (e + 0.5) / 9
                if hole and 2 < e < 6:
                    continue
                o = s * math.cos(g) + d * math.sin(g)
                w.part = "tunnel"
                w.plate(d * (R + 48) + o * 43, o, v, (18.5, 8, (long - 108) / m * 0.95), hue if (k + e) % 5 else W.BLUE)
            n += 1
            if n % 4 == 0:
                person(w, d * (R + 11), d, v * (1 if n % 8 else -1), (C, B, W.BLUE)[n // 4 % 3], (A, C)[n // 4 % 2], (0.7, 1.4), 0.58)
            if n % 13 == 6:
                w.part = "tcar"
                c = d * (R + 11)
                w.plate(c + d * 12, d, v, (27, 13, 25), (C, B)[n % 2])
                w.plate(c + d * 23, d, v, (22, 9, 17), W.BLUE)


def holes(w):
    for k, d in enumerate(HOLES):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        w.part = "rim"
        hoop(w, d * (rise(d) + 7), d, f, 47, 11, 15, 11, (W.BLUE,), 0.7)
        w.part = "ladder"
        for g in (-1, 1):
            stick(w, d * (R + 92) + f * 30 + s * 10 * g, d * (rise(d) + 38) + f * 41 + s * 10 * g, 5, 5, C)
        for h in range(6):
            t = (h + 0.5) / 6
            w.plate((d * (R + 92) + f * 30) * (1 - t) + (d * (rise(d) + 38) + f * 41) * t, f, s, (5, 5, 18), C)
        c = d * (rise(d) + 4) + f * 78
        e = W.unit(c)
        person(w, e * (rise(e) + 2), e, turned(e, -f), (B, C, A)[k % 3], (C, A, B)[k % 3], (1.2, 1.7), 0.8)
        w.part = "shovel"
        q = e * (rise(e) + 42) - f * 26
        w.plate(q, s, W.unit(d * 0.8 - f), (5, 5, 62), C)
        w.plate(q + W.unit(d * 0.8 - f) * 41, W.unit(d + f * 0.8), s, (20, 4, 19), A)


def poles(w):
    k = 0
    for v in W.fibonacci(96):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if any(d @ b > 0.984 for b in SITES) or any(d @ b > 0.982 for b in HOLES):
            continue
        k += 1
        f = turned(d, F + UP * 0.1)
        c = d * (rise(d) + 2)
        if k % 6 == 3:                                            # a snowman, with a carrot
            w.part = "snowman"
            for y, r in ((14, 19), (42, 14), (63, 9)):
                hoop(w, c + d * y, d, f, r, 7, r * 1.35, 7, (W.BLUE,))
            w.plate(c + d * 64 + f * 17, d, f, (5, 5, 17), C)
            w.plate(c + d * 76, d, f, (22, 7, 22), B)
            continue
        w.part = "pole"
        stick(w, c - d * 14, c + d * 82, 5, 5, C)
        w.part = "flag"
        w.plate(c + d * 72 + f * 17, np.cross(d, f), f, (19, 4, 29), (C, A, B)[k % 3])
    d = SITES[3]                                                  # the dog
    f = turned(d, SITES[4])
    s = np.cross(d, f)
    c = d * (R + 184)
    w.part = "dog"
    w.plate(c + d * 27 - s * 12, d, s, (17, 18, 40), C)
    for a in (-26, 2):
        for g in (-6, 6):
            w.plate(c + d * 9 + s * a + f * g, f, d, (6, 6, 21), C)
    w.plate(c + d * 45 + s * 15, f, W.unit(s + d * 0.2), (17, 15, 23), C)
    w.plate(c + d * 45 - s * 38, f, W.unit(d - s * 0.5), (6, 5, 25), C)


def snow(w):
    def paint(d, i, h):
        if any(d @ b > 0.9965 for b in HOLES) or any(d @ b > 0.9955 for b in SITES):
            return None
        blown = math.sin(5 * (d @ F) + 2 * (d @ S)) + math.sin(6 * (d @ UP) - 3 * (d @ F))
        return ("snow", A if blown > 0.45 else C if blown < -0.75 else B if (i + 2 * h) % 5 == 0 else W.BLUE, (i + h) % 3 == 0, 0)
    ground(w, rise, 60, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(7 * lat + math.sin(3 * q)) < -0.4 else (W.BLUE, 0))


def build(w):
    holes(w)
    poles(w)
    houses(w)
    tunnels(w)
    snow(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    holes(w)
    poles(w)
    houses(w)
    tunnels(w)
    snow(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, 18, 4, second="flake")
    land.first(w, "hat", "head", "arm", "man", "dog", "shovel", "ladder", "flag", "pole", "snowman", "pane", "chimney", "smoke", "tcar", "rim", "wall", "roof", "tunnel", "snow", "core", "core")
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
    "whole": look(F * 760 + S * 620 + UP * 900, UP * 480, 104, UP),
    "over": look(at(-190, 40, 330), at(140, -40, 210), 104, UP),
    "tunnel": look(tube(0, 0.32), tube(0, 0.95), 104, tube(0, 0.32)),
    "hole": look(HOLES[0] * (R + 330) - turned(HOLES[0], UP + F * 0.2) * 70, HOLES[0] * (R + 60), 104, turned(HOLES[0], UP + F * 0.2)),
    "next": look(tube(5, 0.30), tube(5, 0.95), 104, tube(5, 0.30)),
    "far": look(-F * 960 - S * 460 + UP * 380, UP * 240, 104, UP),
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Icicles", "cytoplasm": ("Snowday", "even"), "sky": "Hamlet"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Space", 2), ("WeaverBird", "Charge", 4), ("Fox", "Time", 2), ("Dachshund", "Mass", 4), ("Harvestman", "Charge", 4))]
HIVES = []
