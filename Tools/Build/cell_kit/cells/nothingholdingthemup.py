"""A bay so clear that the boats look as if there is nothing at all underneath them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nothingholdingthemup"
SEED = 4199
NAME = "There Is Nothing Holding Them Up"
DESCRIPTION = "There is water in it. You have to take their word for that. There are a dozen boats, and they are hanging in the air about as high as a house, and each of them has got its own shadow, on the sand, a long way down, in the wrong place. A man leaned over to have a look and got quite giddy. There is an anchor, and you can follow the chain with your eyes all the way to it, and count the links. There are fish at every height, like birds. Somebody has dropped a spoon, and everybody can see it, and it is going to be there for ever. Swim down past the anchor chain into the shadow of a boat, and look up at the bottom of it with the light all round."
ORIGIN = {
    "maker": "a lot of water, with nothing in it at all",
    "today": "twelve boats and twelve shadows",
    "needs": "somebody to dive in and get the spoon",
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


BED = land.noise(SEED + 9, 2.6)
TOPS = R + 330.0                                                 # you have to take their word for it
SUN = W.unit(UP * 0.86 + F * 0.42 - S * 0.28)


def rise(d):
    a = math.atan2(d @ S, d @ F)
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R - 6 + 13 * math.sin(4 * r + 2 * a) + 5 * math.sin(23 * r + 2 * math.sin(3 * a))


def boat(w, c, u, f, k, n):
    """seen from the wrong side, mostly"""
    s = np.cross(u, f)
    for i in range(7):
        x = (i - 3) / 3
        h = math.sqrt(max(0.10, 1 - 0.92 * x * x))
        q = c + f * x * 84 * k + u * 9 * x * x * k
        w.part = "hull"
        w.plate(q - u * 12 * k, u, f, (19 * h * k, 7, 26 * k), W.BLUE)
        for m in (-1, 1):
            w.plate(q + s * m * 18 * h * k - u * 4 * k, W.unit(s * m * 0.7 - u), f, (20 * k, 6, 27 * k), C)
            w.plate(q + s * m * 27 * h * k + u * 10 * k, W.unit(s * m - u * 0.2), f, (17 * k, 6, 27 * k), C if i % 2 else B)
    for m in (-1, 1):                                             # an arm out each side, to stop it falling over
        for x in (-34, 34):
            w.part = "arm"
            w.plate(c + f * x * k + s * m * 58 * k + u * 18 * k, u, s, (7, 6, 56 * k), W.BLUE)
        for i in range(4):
            w.plate(c + f * (i - 1.5) * 37 * k + s * m * 88 * k + u * 7 * k, u, f, (10, 10, 35 * k), C)
    w.part = "arm"
    for h in range(3):
        w.plate(c + u * (32 + 36 * h) * k + f * 14 * k, f, u, (8, 8, 34 * k), W.BLUE)
    for j in range(4):
        w.plate(c + u * (108 - 8 * j) * k + f * (10 - 24 * j) * k, W.unit(u + f * 0.3), s, (21 * k, 5, (74 - 9 * j) * k), A if n % 3 == 0 else C)
    for m in (-1, 1) if n % 2 else (1,):                          # having a look
        person(w, c + s * m * 15 * k + f * 40 * m * k + u * 8, W.unit(u + s * m * 0.35), s * m, (B, A)[m > 0], A, (1.0, 1.0), 0.52)


def shadow(w, d, f, k):
    """a long way down, in the wrong place"""
    s = np.cross(d, f)
    w.part = "shadow"
    for i in range(7):
        x = (i - 3) / 3
        h = math.sqrt(max(0.10, 1 - 0.92 * x * x))
        q = W.unit(d * R + f * x * 100 * k)
        w.plate(q * (rise(q) + 13), q, turned(q, f), (66 * h * k, 5, 31 * k), B)
    for m in (-1, 1):
        for x in (-41, 41):
            q = W.unit(d * R + f * x * k + s * m * 58 * k)
            w.plate(q * (rise(q) + 13), q, turned(q, s), (10, 5, 42 * k), B)
        for i in range(4):
            q = W.unit(d * R + f * (i - 1.5) * 42 * k + s * m * 92 * k)
            w.plate(q * (rise(q) + 13), q, turned(q, f), (14, 5, 39 * k), B)


def bay(w):
    AT.clear()
    n = 0
    for k in range(600):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if any(d @ q > math.cos(0.66) for q in AT) and k:
            continue
        if k == 0:
            d = UP
        AT.append(d)
        n += 1
        f = turned(d, F * math.cos(2.2 * n) + S * math.sin(2.2 * n) + UP * 0.2)
        size = 1.0 + 0.16 * math.sin(3 * n)
        c = d * TOPS
        boat(w, c, d, f, size, n)
        g = W.unit(d - 0.20 * turned(d, SUN))                     # away from the sun
        shadow(w, g, turned(g, f), size)
        e = W.unit(d + 0.30 * f)                                  # you can count the links
        a, b = c + f * 92 * size - d * 6, e * (rise(e) + 20)
        m = 15
        last = a
        for i in range(1, m + 1):
            t = i / m
            q = a + (b - a) * t - d * 74 * math.sin(math.pi * t) * (0.4 + 0.6 * t)
            v = W.unit(q - last)
            o = np.cross(v, W.unit(np.cross(v, d))) if i % 2 else W.unit(np.cross(v, d))
            L = np.linalg.norm(q - last)
            for z in (-1, 1):
                w.part = "chain"
                w.plate((q + last) / 2 + o * z * 6.5, o, v, (6, 5, L * 0.80), W.BLUE)
            last = q
        w.part = "chain"                                          # and that is the anchor
        t = turned(e, f)
        r = np.cross(e, t)
        w.plate(b + t * 28 + e * 6, e, t, (9, 9, 60), C)
        for z in (-1, 1):
            w.plate(b + t * 52 + r * z * 19 + e * 10, W.unit(t - r * z * 0.6), W.unit(r + t * z * -0.5), (9, 9, 34), C)
            w.plate(b + t * 38 + r * z * 38 + e * 12, t, W.unit(r * z - t * 0.2), (17, 6, 15), C)
        w.plate(b + t * 2 + e * 8, e, r, (8, 8, 42), C)


AT = []


def fish(w):
    """at every height, like birds"""
    for n in range(26):
        z = 1 - 2 * ((n * 0.7549 + 0.41) % 1.0)
        a = math.tau * ((n * 0.5698 + 0.13) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        c = d * (R + 60 + 190 * ((n * 0.618) % 1.0))
        f = turned(d, F * math.cos(n) + S * math.sin(n) + UP * 0.3)
        s = np.cross(d, f)
        for i in range(7):
            g = 2.4 * i
            q = c + (s * math.cos(g) + d * 0.6 * math.sin(g)) * 17 * math.sqrt(i) + f * 30 * math.sin(1.7 * i)
            v = W.unit(f + s * 0.2 * math.sin(i))
            t = np.cross(d, v)
            w.part = "fish"
            w.plate(q, t, v, (17, 6, 24), A)
            w.plate(q - v * 19, t, v, (13, 4, 10), W.BLUE if n % 2 else C)


def bottom(w):
    """the light, that has come all the way down"""
    V, _ = land.ball()
    for k in range(2):
        net = land.noise(SEED + 5 + k, 7.0)(V)
        for run in land.lines(net, 0.0):
            if land.span(run) < 0.25:
                continue
            P0, G, L = land.even(run, max(3, round(land.span(run) * 470 / 34)))
            for i, (c, g, l) in enumerate(zip(P0, G, L)):
                if (i + 3 * k) % 9 == 0:
                    continue
                w.part = "light"
                w.plate(c * (rise(c) + 12), c, g, (9, 4, l * 478 * 0.93), W.BLUE)
    for i in range(5):                                            # that is the spoon
        d = spot(0.9 + 0.027 * i, 0.30)
        w.part = "chain"
        w.plate(d * (rise(d) + 22), d, turned(d, spot(1.5, 0.3)), ((26, 20, 7, 7, 9)[i], 6, 13), A)
    for n in range(9):                                            # weed, not going anywhere
        for i in range(5):
            d = spot(0.7 * n + 0.05 * math.cos(2 * i), 0.5 + 0.27 * n + 0.05 * math.sin(2 * i))
            f = turned(d, SUN)
            for h in range(4):
                w.part = "weed"
                w.plate(d * (rise(d) + 22 + 27 * h) + f * 7 * math.sin(1.4 * h + i), W.unit(np.cross(d, f) + 0.5 * f * math.sin(h + i)), W.unit(d + f * 0.35 * math.cos(1.4 * h + i)), (12 - 2 * h, 4, 27), A)

    def paint(d, i, h):
        k = float(BED(d))
        return ("sand", B if k > 1.15 else C if k < -1.1 else W.BLUE, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bay(w)
    fish(w)
    bottom(w)
    core(w)
    air.fill(w, "anchor", "shoal", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "man", "chain", "fish", "weed", "arm", "hull", "shadow", "light", "sand", "core")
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
    "whole": look(F * 660 + S * 640 + UP * 760, UP * 560, 104, UP),
    "under": look(P(-70, 40, 30), P(20, 0, 330), 104, F),
    "shadow": look(P(60, -40, 300), P(-90, 60, 0), 104, F),
    "chain": look(UP * 640 + F * 170 - S * 130, UP * 700, 104, UP),
    "between": look(spot(0.6, 0.55) * 700, spot(2.0, 0.6) * 690, 104, UP),
    "far": look(-F * 960 - S * 420 + UP * 420, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Ripples", "cytoplasm": ("Reef", "even"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chiton", "Charge", 4), ("Amphiprion", "Mass", 4), ("Hapalochlaena", "Space", 4), ("FeatherStar", "Time", 4), ("SandDollar", "Charge", 4))]
HIVES = []
