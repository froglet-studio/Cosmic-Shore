"""Men jumping off a tall tower of sticks, with vines round their ankles that are exactly the right length.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "touchesthegrass"
SEED = 4176
NAME = "His Hair Has to Touch the Grass"
DESCRIPTION = "They build the tower every year out of branches, with no nails in it, on a hill, and it takes them five weeks. Everybody chooses their own vines, and an old man looks at them to see that they are not too dry and not too long. The little boys go off the bottom and the best one goes off the top. Then the ground has been dug over so that it is soft, and if his hair just brushes it there will be good yams this year. Everybody is down there singing and stamping. Go up the inside of the tower, stand on the top plank, and come down beside him."
ORIGIN = {
    "maker": "a hill, and a tower on it with no nails in",
    "today": "vines as long as the drop, less one man",
    "needs": "good yams",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.94, 0.02, 0.34])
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


H = 450.0


def corner(j, h):
    """where the poles of the tower are, this far up"""
    k = 1 - 0.62 * h / H
    x = (-64 - 78 * k, 64 * k - 32)[j in (1, 2)]
    z = (-1, 1)[j in (2, 3)] * 132 * k
    return P(x + 0.09 * h, z, h)


def axle(h):
    return sum(corner(j, h) for j in range(4)) / 4


def tower(w):
    n = 11
    g = H / n
    for i in range(n):
        for j in range(4):
            a, b = corner(j, i * g), corner(j, (i + 1) * g)
            c, d = corner((j + 1) % 4, i * g), corner((j + 1) % 4, (i + 1) * g)
            w.part = "pole"
            stick(w, a, b, 17, 17, B)
            w.part = "stick"
            for t in (0.33, 0.67):
                stick(w, a * (1 - t) + c * t, b * (1 - t) + d * t, 10, 10, W.BLUE)
            w.part = "rung"
            if j != 1 or i % 2:
                stick(w, b, d, 11, 14, B if i % 2 else C, 0.88)
            if j != 1:
                w.part = "brace"
                m = (a + b + c + d) / 4
                x = m - axle(i * g + g / 2)
                stick(w, a * 0.9 + d * 0.1 + W.unit(x) * 17, a * 0.1 + d * 0.9 + W.unit(x) * 17, 7, 8, W.BLUE, 0.9)


def plank(w, h, z, L):
    """somewhere to stand, for a moment"""
    p = (corner(1, h) + corner(2, h)) / 2 + S * z
    for i in range(3):
        w.part = "plank"
        w.plate(p + F * (18 + L / 3 * (i + 0.1)), UP, F, (32, 8, L / 3 * 0.95), C)
    w.part = "stick"
    stick(w, p - UP * 62 + F * 6, p + F * L * 0.72 - UP * 8, 8, 8, W.BLUE)
    return p + F * (L - 4)


def man(w, c, u, f, col, arms, K=1.0):
    s = np.cross(u, f)
    w.part = "man"
    for m in (-1, 1):
        w.plate(c + (u * 18 + s * m * 8) * K, f, u, (13 * K, 14 * K, 35 * K), W.BLUE)
        w.plate(c + (u * (62 + 15 * arms) + s * m * 27) * K, f, W.unit(s * m + u * (arms * 2.2 - 0.6)), (10 * K, 10 * K, 38 * K), W.BLUE)
    w.plate(c + u * 53 * K, f, u, (28 * K, 18 * K, 32 * K), col)
    w.plate(c + u * 81 * K, f, u, (17 * K, 17 * K, 18 * K), W.BLUE)


def vine(w, p, q, sag, n):
    a = p
    for i in range(n):
        t = (i + 1) / n
        b = p * (1 - t) + q * t + F * sag * math.sin(math.pi * t)
        w.part = "vine"
        stick(w, a, b, 6, 6, A, 1.0)
        a = b


def jumpers(w):
    e = plank(w, 432, 0, 150)                                     # the best one goes off the top
    c = P(190, 0, 0)
    man(w, c + UP * 118 - F * 6, -UP, F, A, 1.0, 1.25)
    for m in (-1, 1):
        vine(w, e + S * m * 8, c + UP * 124 + S * m * 10, 34, 10)
    e = plank(w, 330, -52, 130)                                   # just gone
    man(w, e + F * 70 - UP * 10 - S * 4, W.unit(F * 0.8 - UP * 0.6), W.unit(-UP * 0.8 - F * 0.6), A, 1.0, 1.15)
    vine(w, e, e + F * 62 - UP * 6, -4, 3)
    e = plank(w, 250, 58, 120)                                    # not gone yet
    man(w, e - F * 18 + UP * 6, UP, F, A, 1.0, 1.15)
    vine(w, e - F * 40 - UP * 4, e - F * 60 - UP * 90, 26, 4)
    e = plank(w, 165, -66, 110)
    man(w, e - F * 16 + UP * 6, UP, F, A, 0.0, 0.95)
    e = plank(w, 100, 70, 105)                                    # he is six
    man(w, e - F * 14 + UP * 6, UP, F, A, 1.0, 0.7)
    for h, z in ((432, 34), (330, 40), (250, -36)):
        man(w, (corner(1, h) + corner(2, h)) / 2 + S * z + UP * 8 + F * 8, UP, F, C, 0.0, 0.9)


def dug(w):
    for i in range(5):
        for j in range(7):
            w.part = "soft"
            x, z = 112 + 40 * i, (j - 3) * 40
            w.plate(P(x, z, 9 - (x * x + z * z) / 1100 + 8 * ((i + j) % 2)), W.unit(UP + F * x / R + S * z / R + F * 0.35 * (-1) ** i), S, (35, 15, 37), C)


def dancers(w):
    for h in range(5):
        r = 0.56 + 0.085 * h
        n = round(math.tau * math.sin(r) * R / 58)
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            if abs(math.sin(a)) < 0.16 and math.cos(a) > 0:
                continue
            d = spot(a, r)
            f = turned(d, UP)
            hop = 16 if (i + h) % 2 else 2
            man(w, d * (R + 4 + hop), d, f, (B, C)[h % 2], 1.0 if (i + h) % 2 else 0.2, 0.86)
            w.part = "skirt"
            for m in (-1, 1):
                w.plate(d * (R + 32 + hop) + f * m * 15, W.unit(f * m + d * 0.5), d, (34, 5, 26), C if h % 2 else W.BLUE)


def gardens(w):
    SEEN.clear()
    for k in range(330):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.44 or any(d @ q > math.cos(0.235) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if n % 3 == 0:                                            # a house, down to the ground
            for m in (-1, 1):
                for h in range(3):
                    w.part = "thatch"
                    w.plate(c + d * (18 + 32 * h) + f * m * (54 - 22 * h), W.unit(f * m + d * 0.68), s, (37, 9, 118 - 8 * h), C)
        else:                                                     # palms
            v = W.unit(d + s * 0.24 * (-1) ** n)
            for h in range(5):
                w.part = "trunk"
                w.plate(c + v * (17 + 33 * h), f, v, (14, 14, 31), W.BLUE)
            t = c + v * 178
            for j in range(7):
                g = math.tau * j / 7 + n
                o = f * math.cos(g) + s * math.sin(g)
                for i in range(2):
                    q = W.unit(o + d * (0.35 - 0.85 * i))
                    w.part = "frond"
                    w.plate(t + o * (28 + 34 * i) + d * (8 - 9 * i), W.unit(np.cross(q, np.cross(d, o))), q, (21 - 5 * i, 5, 36), A if n % 2 else W.BLUE)

    def paint(d, i, h):
        z = d @ UP
        if z > 0.42:
            return ("green", A if (i + 2 * h) % 4 == 0 else W.BLUE, False, 0)
        return ("bush", (B, W.BLUE, C, B)[(i // 2 + h) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    jumpers(w)
    tower(w)
    dug(w)
    dancers(w)
    gardens(w)
    core(w)
    air.fill(w, "tree", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="leaf")
    land.first(w, "man", "vine", "plank", "pole", "rung", "stick", "brace", "skirt", "soft", "thatch", "frond", "trunk", "green", "bush", "core")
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
    "whole": look(F * 900 - S * 420 + UP * 800, UP * 640, 104, UP),
    "below": look(P(330, 30, 60), P(70, 0, 260), 104, UP),
    "up": look(P(-20, 0, 40), P(18, 0, 460), 104, F),
    "plank": look(P(-40, -26, 545), P(260, 6, 40), 104, UP),
    "landing": look(P(300, -190, 130), P(150, 20, 90), 104, UP),
    "far": look(-F * 700 + S * 760 + UP * 420, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Kingofthecity", "cytoplasm": ("Bounce", "layers"), "sky": "Redwoods"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Space", 4), ("Paradisaea", "Time", 4), ("PeacockSpider", "Mass", 4), ("Lampris", "Charge", 4), ("Pseudobiceros", "Time", 4))]
HIVES = []
