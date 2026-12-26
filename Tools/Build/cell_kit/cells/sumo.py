"""Four hours of throwing salt, and then about nine seconds of the other thing.
"""
import math

import numpy as np

import land
import world as W

KEY = "sumo"
SEED = 2029
NAME = "There Went the Champion"
DESCRIPTION = "Six wrestling rings stand round the core, each on its block of clay under a hanging roof with four great tassels. The wrestlers crouch, and crash together, and lean, and one of them is on the way out over the rope with his feet in the air. Everybody has thrown their cushions. Fly in under a roof between the tassels, and mind the referee."
ORIGIN = {
    "maker": "a rope laid in a circle, and two people who both want to stay inside it",
    "today": "nothing here wrestles but the vines",
    "needs": "a ring on the ground that means something",
}
G0 = 456.0
H = W.frame([0.32, 0.84, 0.44], [0.90, -0.40, 0.08])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.06, 0.08), (-1, 0.08, 0.05), (0.07, 1, 0.05), (0.05, -1, 0.08), (0.08, 0.05, 1), (0.05, 0.09, -1))]
TOP = G0 + 62                                                    # of the clay
SIDE = 172                                                       # half as wide as the block


def frame_at(k):
    u = SPOTS[k]
    a, b = W.tangent_pair(u)
    t = 0.35 + 0.9 * k
    f = a * math.cos(t) + b * math.sin(t)
    return u, f, np.cross(u, f)


def turned(w, at, axis, x, y, profile, rows, m, hue, belt=None, belted=()):
    """Something round, in hoops. profile is (height, radius) in the units that `at` takes."""
    P = np.array(profile, float)
    h0, h1 = P[0, 0], P[-1, 0]
    c0, c1 = at(0, 0, 0), at(0, 0, 1)
    q = np.linalg.norm(c1 - c0)
    for j in range(rows):
        h = h0 + (h1 - h0) * (j + 0.5) / rows
        r = float(np.interp(h, P[:, 0], P[:, 1]))
        d = (float(np.interp(h + 1, P[:, 0], P[:, 1])) - float(np.interp(h - 1, P[:, 0], P[:, 1]))) / 2
        long_ = (h1 - h0) / rows * math.hypot(1, d) * q
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(at(0, 0, h) + o * r * q, W.unit(o - axis * d), W.unit(axis + o * d), (math.tau * r * q / m * 0.86, 7, long_ * 0.86), belt if j in belted else hue)


def tube(w, p, q, r0, r1, hue):
    """A limb, and a solid one."""
    v = q - p
    n = np.linalg.norm(v)
    v = v / n
    a, b = W.tangent_pair(v)
    m = 6
    for i in range(m):
        o = a * math.cos(math.tau * i / m) + b * math.sin(math.tau * i / m)
        r = (r0 + r1) / 2
        w.plate((p + q) / 2 + o * r * 0.90, W.unit(o - v * (r1 - r0) / n), v, (r * 0.78, 6, n * 0.92), hue)


#        lean forward, hips up, feet (right, left) as (out, ahead, up), hands (right, left) the same
POSES = {
    "crouch": (0.70, 40, ((36, 4, 0), (-36, 4, 0)), ((20, 62, 4), (-24, 40, 34))),
    "charge": (0.62, 46, ((28, -34, 0), (-26, 18, 0)), ((22, 62, 66), (-22, 62, 74))),
    "lean": (0.50, 44, ((30, -30, 0), (-32, 6, 0)), ((26, 48, 50), (-26, 52, 58))),
    "stamp": (-0.12, 50, ((30, 0, 0), (-66, 8, 42)), ((30, 20, 44), (-46, 14, 58))),
    "win": (0.10, 48, ((26, -16, 0), (-26, 14, 0)), ((30, 52, 84), (-30, 54, 88))),
    "fly": (-1.15, 46, ((34, 40, 74), (-28, 58, 58)), ((56, -28, 86), (-56, -20, 92))),
}


def wrestler(w, base, u, f, tall, hue, belt, pose):
    lean, hip, feet, hands = POSES[pose]
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    c, n = math.cos(lean), math.sin(lean)
    T = lambda x, y, z: P(x, y * c + z * n, hip + z * c - y * n)     # from the hips, tipped forward
    tu, tf = u * c + f * n, f * c - u * n
    w.part = "wrestler"
    turned(w, T, tu, s, tf, ((-9, 15), (-2, 25), (8, 28), (20, 29.5), (32, 27), (42, 18)), 6, 13, hue, belt, (1,))
    turned(w, T, tu, s, tf, ((46, 8), (52, 12), (58, 12.5), (64, 9)), 3, 8, hue)
    w.part = "belt"
    w.plate(T(0, 30, -9), tf, tu, (17 * q, 5 * q, 20 * q), belt)
    w.plate(T(0, -31, 3), tf, tu, (15 * q, 7 * q, 15 * q), belt)
    w.part = "hair"
    w.plate(T(0, -3, 67), tu, tf, (19 * q, 7 * q, 21 * q), W.TEAMS[1] if hue != W.TEAMS[1] else W.TEAMS[0])
    w.plate(T(0, 3, 73), tu, tf, (8 * q, 6 * q, 17 * q), W.TEAMS[1] if hue != W.TEAMS[1] else W.TEAMS[0])
    w.part = "face"
    for x in (-4.6, 4.6):
        w.plate(T(x, 14.5, 58), tf, s, (3.4 * q, 3 * q, 6 * q), W.BLUE)
    w.part = "limb"
    for x, (ox, oy, oz) in zip((19, -19), feet):
        a, b = P(x, 3, hip - 15), P(ox, oy, oz + 5)
        k = (a + b) / 2 + (s * np.sign(ox) * 9 + f * 9) * q
        tube(w, a, k, 13 * q, 11.5 * q, hue)
        tube(w, k, b, 11 * q, 8 * q, hue)
        w.plate(b + f * 5 * q - u * 1 * q, u, f, (13 * q, 8 * q, 24 * q), hue)
    for x, (ox, oy, oz) in zip((33, -33), hands):
        a, b = T(x, 4, 36), P(ox, oy, oz)
        k = (a + b) / 2 + (s * np.sign(x) * 11 - u * 5) * q
        tube(w, a, k, 9 * q, 7.5 * q, hue)
        tube(w, k, b, 7.5 * q, 6 * q, hue)
        w.plate(b, u, f, (11 * q, 9 * q, 12 * q), hue)


BOUTS = (("charge", "charge"), ("win", "fly"), ("crouch", "crouch"), ("lean", "lean"), ("stamp", "stamp"), ("win", "fly"))


def bouts(w):
    for k, (one, two) in enumerate(BOUTS):
        u, f, s = frame_at(k)
        gap = {"charge": 98, "crouch": 136, "lean": 96, "stamp": 100, "win": 62, "fly": 196}
        A, C, B = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
        tall = 212
        floor = u * (TOP + 5)
        wrestler(w, floor - f * gap[one], u, f, tall, A, B, one)
        up = 26 if two == "fly" else 0
        wrestler(w, floor + f * gap[two] + u * up, u, -f, tall, C, B, two)
        w.part = "referee"                                       # robes, a hat, and a fan
        r = floor + s * 138 - f * 10
        g = -s
        side = f if k % 2 else -f
        q = 1.05
        for h, wide in ((15, 48), (42, 40), (69, 46)):
            w.plate(r + u * h * q, g, u, (wide, 24, 25), B if h != 42 else W.BLUE)
        for z in (-1, 1):
            w.plate(r + u * 72 + f * z * 36, g, W.unit(f * z - u * 0.5), (32, 12, 40), B)
        w.plate(r + u * 94, g, u, (17, 17, 19), W.BLUE)
        w.plate(r + u * 112 - g * 3, g, u, (13, 14, 19), W.TEAMS[1])
        for i in range(5):
            w.plate(r + side * 62 + u * (72 + 11 * i) + g * 12, g, u, ((9, 20, 34, 38, 24)[i], 5, 10), W.TEAMS[2])


def rings(w):
    for k in range(6):
        u, f, s = frame_at(k)
        w.part = "rope"                                          # twenty bales, a little sunk
        for i in range(20):
            e = math.tau * i / 20
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(u * (TOP + 5) + o * 152, u, np.cross(u, o), (17, 12, 44), W.TEAMS[2])
        w.part = "clay"
        n = 9
        d = 2 * SIDE / n
        for i in range(n):
            for j in range(n):
                x, y = (i - (n - 1) / 2) * d, (j - (n - 1) / 2) * d
                w.plate(u * (TOP - 4) + f * x + s * y, u, f, (d * 0.95, 8, d * 0.95), W.BLUE)
        for x in (-1, 1):
            w.plate(u * (TOP + 2) + f * x * 24, u, s, (9, 6, 42), W.TEAMS[1])
        for q in range(4):
            o = (f, s, -f, -s)[q]
            t = np.cross(u, o)
            for j in range(3):
                for i in range(6):
                    out = SIDE + 7 + 13 * j
                    w.plate(u * (TOP - 18 - 24 * j) + o * out + t * (i - 2.5) * (2 * out / 6), W.unit(o + u * 0.55), t, (23, 8, 2 * out / 6 * 0.94), W.TEAMS[1] if (i + j) % 4 == 0 else W.BLUE)
            for h in range(3):                                   # steps up
                w.plate(u * (TOP - 14 - 22 * h) + o * (SIDE + 30 + 15 * h), u, t, (18, 12, 56), W.TEAMS[2])
        roof(w, k, u, f, s)


def roof(w, k, u, f, s):
    """Hung from nowhere, like a shrine that has lost its walls."""
    eave = TOP + 292
    A = W.TEAMS[k % 3]
    w.part = "roof"
    rows, cols = 5, 9
    for z in (-1, 1):
        for j in range(rows):
            t = (j + 0.5) / rows
            out = 178 * (1 - t) + 4
            rise = 112 * t ** 1.35
            n = W.unit(s * z * 0.62 + u * (0.95 - 0.35 * t))
            long_ = 2 * (196 - 26 * t)
            for i in range(cols):
                p = u * (eave + rise + 7 * abs((i - 4) / 4) ** 3) + s * z * out + f * (i - 4) * long_ / cols
                w.plate(p, n, f, (41, 8, long_ / cols * 0.94), A if (j % 2 == 0) else W.BLUE)
    for i in range(10):
        w.plate(u * (eave + 122) + f * (i - 4.5) * 38, u, f, (20, 20, 36), W.TEAMS[(k + 1) % 3])
        w.plate(u * (eave + 140) + f * (i - 4.5) * 38, f, s, (9, 13, 34), W.TEAMS[(k + 1) % 3])
    for x in (-1, 1):                                            # crossed boards at the ends
        for z in (-1, 1):
            w.plate(u * (eave + 146) + f * x * 178 + s * z * 17, f, W.unit(u + s * z * 0.75), (14, 9, 84), W.TEAMS[(k + 1) % 3])
    w.part = "curtain"
    for q in range(4):
        o = (f, s, -f, -s)[q]
        t = np.cross(u, o)
        for i in range(8):
            w.plate(u * (eave - 19) + o * 163 + t * (i - 3.5) * 40, o, t, (28, 6, 38), W.TEAMS[(k + 1) % 3] if i % 2 else W.BLUE)
    w.part = "tassel"
    for i, (x, y) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        c = u * (eave - 34) + (f * x + s * y) * 158
        hue = W.TEAMS[i] if i < 3 else W.BLUE
        w.plate(c, u, f, (26, 22, 26), hue)
        for j in range(8):
            e = math.tau * j / 8
            o = f * math.cos(e) + s * math.sin(e)
            for h in range(3):
                w.plate(c - u * (28 + 31 * h) + o * (13 + 3 * h), o, u, (11, 6, 29), hue)


def crowd(w):
    """Everybody has a cushion, or had one."""
    n = 0
    for i, d in enumerate(W.fibonacci(430)):
        k = max(range(6), key=lambda q: SPOTS[q] @ d)
        u, f, s = frame_at(k)
        p = d * G0
        x, y = p @ f, p @ s
        if max(abs(x), abs(y)) < SIDE + 74:
            continue
        g = W.unit((u - d * (u @ d)))
        r = np.cross(d, g)
        hue = W.TEAMS[(i * 7 + i // 5) % 3]
        gone = i % 4 == 1
        if not gone:
            w.part = "seat"
            w.plate(d * (G0 + 5), d, g, (50, 11, 50), hue)
        w.part = "crowd"
        c = d * (G0 + 11)
        w.plate(c + d * 9 + g * 5, d, g, (30, 15, 34), W.BLUE)
        w.plate(c + d * 32, g, d, (25, 15, 30), W.TEAMS[(i + i // 7) % 3])
        w.plate(c + d * 57, g, d, (15, 15, 17), W.BLUE)
        if gone or i % 3 == 0:
            for z in (-1, 1):
                w.plate(c + d * 56 + r * z * 18, g, W.unit(d + r * z * 0.45), (7, 7, 32), W.BLUE)
        if i % 4 == 2:
            w.sow(d * (G0 + 3) + r * 34, d, (W.BED, W.CLIMB, W.LEDGE)[(i // 4) % 3])
        if gone:
            w.part = "cushion"
            a = 2.4 * n
            q = SPOTS[1] if n % 2 else SPOTS[5]
            b = W.unit(d + q * 0.35)
            b1, b2 = W.tangent_pair(b)
            N = W.unit(b + b1 * math.cos(a) + b2 * math.sin(a))
            V = W.tangent_pair(N)[0]
            m = b * (G0 + 160 + (n * 97) % 420)
            w.plate(m, N, V, (52, 13, 52), hue)
            w.plate(m + N * 9, N, V, (12, 6, 12), W.TEAMS[((i * 7 + i // 5) + 1) % 3])
            n += 1


def mats(w):
    w.part = "mat"
    m = 26
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 82))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            w.plate(d * (G0 - 16), d, g, (51, 8, math.tau * r / n * 0.95), W.BLUE)


def build(w):
    bouts(w)
    rings(w)
    crowd(w)
    mats(w)
    land.first(w, "face", "hair", "belt", "wrestler", "limb", "referee", "rope", "tassel", "roof", "curtain", "clay", "cushion", "seat", "crowd", "mat")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def ringside(k, along, across, h, th=140, fov=84):
    u, f, s = frame_at(k)
    return look(u * (G0 + h) + f * along + s * across, u * (G0 + th), fov, u)


SHOTS = {
    "whole": {"azimuth": 75, "elevation": 40, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "charge": ringside(0, 40, -320, 185, 160),
    "thrown": ringside(1, 60, -345, 190, 165),
    "crouch": ringside(2, 20, -300, 170, 145),
    "stamp": ringside(4, -30, -310, 190, 165),
    "above": ringside(5, -470, -330, 470, 200),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Veins", "cytoplasm": ("Grain", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crane", "Space", 4), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Dragonfly", "Time", 5))]
HIVES = []
