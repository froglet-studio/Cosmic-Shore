"""Left a bit. Left a bit. No, your other left. That was your uncle.
"""
import math

import numpy as np

import land
import world as W

KEY = "pinata"
SEED = 2027
NAME = "Left a Bit, Left a Bit"
DESCRIPTION = "A paper donkey as big as a world, hung up by a rope and stuffed with sweets. Somebody in a blindfold has finally hit it. Come up the stream of toffees pouring out of its side, go in by the hole, and fly right round the heap inside between the sweets and the paper. A leg is hollow all the way down to the hoof, and so is the head."
ORIGIN = {
    "maker": "somebody's aunt, with newspaper and paste and an unreasonable quantity of fringe",
    "today": "whatever has a core inside it here grew round it",
    "needs": "a skin of paper that is made in order to be broken",
}
H = W.frame([0.20, 0.93, 0.30], [0.95, -0.25, 0.10])
F, U = H[:, 0], H[:, 1]
S = np.cross(U, F)                                               # right, for the donkey
B = lambda x, y, z: F * x + U * y + S * z
L, R = 725.0, 588.0
HOLE = W.unit(np.array([0.10, -0.10, 1.0]))
BANDS = (W.TEAMS[2], W.TEAMS[0], W.BLUE, W.TEAMS[1])


def fringe(w, c, n, along, wide, deep, hue, j):
    """One strip of cut paper: stuck down at the top, standing off at the bottom."""
    w.plate(c + n * 5, W.unit(n - along * 0.28), along, (wide * 0.93, 5, deep * 0.90), hue)


def body(w):
    w.part = "body"
    rows = 30
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        x, r = L * math.cos(t), R * math.sin(t) ** 0.86
        t1 = t + 0.02
        s = W.unit(np.array([L * math.cos(t1) - x, R * math.sin(t1) ** 0.86 - r, 0]))
        deep = math.hypot(L * math.sin(t), R * math.cos(t)) * math.pi / rows
        m = max(8, round(math.tau * r / 64))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = np.array([0, math.cos(e), math.sin(e)])
            q = W.unit(np.array([x, r * o[1], r * o[2]]))
            ang = math.acos(max(-1, min(1, float(q @ HOLE))))
            if ang < 0.43 + 0.07 * math.sin(5 * e + 7 * x / L * 2) or (o[1] > 0.985 and abs(x) < 70):
                continue
            n = W.unit(B(-s[1], s[0] * o[1], s[0] * o[2]))
            n = n if n @ B(0, o[1], o[2]) > 0 else -n
            along = B(s[0], s[1] * o[1], s[1] * o[2])
            hue = BANDS[(j // 2) % 4]
            fringe(w, B(x, r * o[1], r * o[2]), n, along, math.tau * r / m, deep, hue, j)
            if (3 * i + 5 * j) % 41 == 0:
                w.sow(B(x, r * o[1], r * o[2]) + n * 14, n, (W.CLIMB, W.LEDGE, W.BED)[(i + j) % 3])
    w.part = "torn"                                              # the edge of it, bent outward
    a, b = W.tangent_pair(HOLE)
    for i in range(20):
        e = math.tau * i / 20
        q = HOLE * math.cos(0.47) + (a * math.cos(e) + b * math.sin(e)) * math.sin(0.47)
        k = 1 / math.sqrt((q[0] / L) ** 2 + (q[1] ** 2 + q[2] ** 2) / R ** 2)
        o = W.unit(q - HOLE * (q @ HOLE))
        c = q * k + HOLE * 62
        long_ = 78 + 34 * (i % 3)
        w.plate(B(*c), B(*W.unit(o - HOLE * 0.3)), B(*W.unit(HOLE + o * 0.45)), (44, 6, long_), BANDS[(i // 2) % 4])


def sleeve(w, pts, radii, seed, step=42, part="limb", tip=None, plain=None):
    """A tube of fringed paper along some points."""
    P = np.array(pts, float)
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(3, round(seg[-1] / step))
    at = lambda q: np.array([np.interp(q, seg, P[:, i]) for i in range(3)])
    w.part = part
    for j in range(n):
        q = seg[-1] * (j + 0.5) / n
        c, v = at(q), W.unit(at(min(seg[-1], q + 12)) - at(max(0, q - 12)))
        r = float(np.interp(q, seg, radii))
        x = W.unit(np.cross(v, S))
        y = np.cross(v, x)
        m = max(6, round(math.tau * r / 48))
        hue = tip if tip is not None and j >= n - 2 else plain if plain is not None else BANDS[((j + seed) // 2) % 4]
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = x * math.cos(e) + y * math.sin(e)
            fringe(w, c + o * r, o, v, math.tau * r / m, seg[-1] / n, hue, j)


def donkey(w):
    for k, (x, z) in enumerate(((395, 235), (395, -235), (-395, 235), (-395, -235))):
        kick = 46 if k in (0, 3) else -26
        sleeve(w, [B(x, -345, z), B(x + kick * 0.4, -560, z * 1.02), B(x + kick, -740, z * 1.04), B(x + kick * 0.6, -985, z * 1.05)], [132, 118, 100, 88], k, tip=W.TEAMS[1])
    sleeve(w, [B(520, 270, 0), B(620, 440, 0), B(660, 590, 0)], [205, 172, 156], 1, part="neck")
    sleeve(w, [B(640, 672, 0), B(745, 590, 0), B(838, 484, 0), B(892, 404, 0)], [140, 150, 118, 100], 2, 40, "head", W.BLUE, W.TEAMS[0])
    w.part = "face"
    v = W.unit(B(270, -282, 0))
    up = W.unit(np.cross(S, v))
    up = up if up @ U > 0 else -up
    for z in (-1, 1):
        c = B(757, 606, z * 157)
        w.plate(c, S * z, up, (92, 8, 92), W.BLUE)
        w.plate(c + S * z * 9 - up * 6, S * z, up, (48, 9, 58), W.TEAMS[1])
        w.plate(c + S * z * 8 + up * 60, S * z, W.unit(v + up * 0.2), (20, 9, 104), W.TEAMS[1])
        n = B(905, 392, z * 46)
        w.plate(n + v * 12, v, up, (30, 8, 34), W.TEAMS[1])
        for i in range(5):                                       # the ears, which are most of a donkey
            t = i / 4
            r = 58 * math.sin(math.pi * (0.22 + 0.70 * t))
            c = B(600 - 70 * t, 800 + 178 * t, z * (88 + 42 * t))
            w.plate(c, W.unit(F * 0.6 + S * z), W.unit(B(-78, 178, z * 46)), (2 * r, 8, 46), W.TEAMS[0])
            w.plate(c + W.unit(F * 0.6 + S * z) * 10, W.unit(F * 0.6 + S * z), W.unit(B(-78, 178, z * 46)), (r, 6, 42), W.TEAMS[2])
    w.part = "mane"
    for i in range(11):
        t = i / 10
        c = B(392 + 180 * t, 510 + 290 * t, 0)
        for z in (-1, 0, 1):
            w.plate(c + S * z * 26, W.unit(F + U * 0.3 + S * z * 0.4), W.unit(B(-0.75, 0.62, z * 0.35)), (24, 9, 82), W.TEAMS[1])
    w.part = "tail"
    T = W.resample(np.array([B(-690 - 200 * t, 170 + 60 * math.sin(3 * t) - 330 * t * t, 60 * math.sin(2 * t)) for t in np.linspace(0, 1, 30)]), 30)
    for i, (p, q) in enumerate(zip(T[:-1], T[1:])):
        w.plate((p + q) / 2, S, q - p, (30, 30, np.linalg.norm(q - p) * 0.95), BANDS[(i // 2) % 4])
    for i in range(12):
        e = 2.4 * i
        o = B(math.cos(e), 0, math.sin(e))
        w.plate(T[-1] + o * 26 - U * 46, o, W.unit(-U + o * 0.35), (22, 6, 92), W.TEAMS[1])


def rope(w):
    w.part = "rope"
    for i in range(24):                                          # two strands, laid
        y = 610 + 23 * i
        if y > 1130:
            break
        for k in range(2):
            e = 0.8 * i + math.pi * k
            o = B(math.cos(e), 0, math.sin(e))
            w.plate(U * y + o * 13, o, W.unit(U + np.cross(U, o) * 0.6), (18, 14, 25), W.TEAMS[2] if k else W.BLUE)
    for i in range(16):
        e = math.tau * i / 16
        o = B(math.cos(e), 0, math.sin(e))
        w.plate(U * 604 + o * 42, U, np.cross(U, o), (15, 15, 15), W.TEAMS[1])


def sweet(w, c, n, along, size, k):
    """Twisted up at both ends."""
    s = np.cross(n, along)
    A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.plate(c, n, along, (size * 0.50, size * 0.40, size * 0.24), A)
    for z in (-1, 1):
        w.plate(c + along * z * size * 0.215, n, along, (size * 0.48, size * 0.38, size * 0.15), W.BLUE if k % 2 else C)
        w.plate(c + along * z * size * 0.47, n, W.unit(along * z + s * 0.12), (size * 0.44, size * 0.06, size * 0.26), A)


def sweets(w):
    w.part = "sweets"
    for k, d in enumerate(W.fibonacci(270)):
        a, b = W.tangent_pair(d)
        e = 2.4 * k
        n = W.unit(d + 0.35 * (a * math.cos(1.7 * k) + b * math.sin(1.7 * k)))
        v = a * math.cos(e) + b * math.sin(e)
        sweet(w, d * (444 + 10 * (k % 3)), n, W.unit(v - n * (v @ n)), 92, k)
    w.part = "stream"
    h = B(*HOLE)
    a, b = W.tangent_pair(h)
    for k in range(60):
        t = ((k + 0.5) / 60) ** 0.8
        e = 2.4 * k
        r = (60 + 150 * t) * math.sqrt(((k * 0.618) % 1) + 0.08)
        d = 640 + 370 * t
        c = h * d + (a * math.cos(e) + b * math.sin(e)) * r - U * (40 + 230 * t * t)
        if np.linalg.norm(c) > 1140:
            continue
        v = W.unit(h * math.cos(k) + a * math.sin(1.3 * k) + b * math.cos(2.1 * k))
        n = W.tangent_pair(v)[0]
        sweet(w, c, n, v, 62, k)


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 58), f, u, (24 * q, 14 * q, 29 * q), hue)
    w.plate(P(0, 0, 88), f, u, (19 * q, 18 * q, 20 * q), W.BLUE)
    w.plate(P(0, 0, 103), u, f, (22 * q, 7 * q, 22 * q), trim)
    w.plate(P(0, 0, 114), f, u, (12 * q, 12 * q, 13 * q), trim)       # a paper hat
    for x, sign in ((7, 1), (-7, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 43) - v * 19 * q, np.cross(v, s), v, (11 * q, 11 * q, 36 * q), trim)
    for x, a in ((18, reach[0]), (-18, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 71) + v * 16 * q, np.cross(v, s), v, (9 * q, 9 * q, 31 * q), hue)
    return P


def children(w):
    """All of them in the air at once."""
    h = B(*HOLE)
    f0 = W.unit(h - U * (h @ U))
    side = np.cross(U, f0)
    w.part = "child"
    for k, (x, y, z) in enumerate(((255, -250, 900), (-310, -210, 880), (330, 60, 930), (-395, 90, 880), (120, -470, 900), (-150, -480, 900), (420, -420, 820), (-470, -380, 800))):
        c = side * x + U * y + f0 * z
        f = W.unit(-(side * x) * 0.9 - f0 * 0.55)
        f = W.unit(f - U * (f @ U))
        person(w, c - U * 80, W.unit(U + side * 0.12 * (-1) ** k), W.unit(f - W.unit(U + side * 0.12 * (-1) ** k) * (f @ W.unit(U + side * 0.12 * (-1) ** k))), 150, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], 0.35 + 0.15 * (k % 3), (2.6, 2.3 + 0.2 * (k % 3)))
    base = side * 610 + U * -190 + f0 * 640                       # the one who did it
    f = W.unit(-side * 0.85 - f0 * 0.1)
    P = person(w, base, U, f, 210, W.TEAMS[2], W.TEAMS[1], 0.5, (1.9, 1.6))
    s = np.cross(U, f)
    w.plate(P(0, 0, 89), f, s, (8, 44, 44), W.TEAMS[0])           # no peeping
    for z in (-1, 1):
        w.plate(P(6 * z, -17, 84), s, W.unit(-U + s * 0.4 * z - f * 0.4), (16, 5, 46), W.TEAMS[0])
    v = W.unit(f * 0.8 + U * 0.75)
    hand = P(0, 32, 76)
    for i in range(8):
        w.plate(hand + v * (31 * i), s, v, (15, 15, 29), W.BLUE if i % 2 else W.TEAMS[2])


def build(w):
    donkey(w)
    children(w)
    rope(w)
    sweets(w)
    body(w)
    land.first(w, "face", "child", "mane", "head", "neck", "torn", "limb", "tail", "rope", "body", "stream", "sweets")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": np.asarray(U if up is None else up).tolist()}


SHOTS = {
    "whole": {"pos": B(330, 160, 1130).tolist(), "target": B(60, 20, 0).tolist(), "fov": 104, "up": U.tolist()},
    "hole": look(B(330, 60, 1130), B(20, -60, 560), 90),
    "head": look(B(960, 520, 440), B(690, 600, 0), 96),
    "inside": look(B(-470, 60, 330), B(140, 40, 560), 95),
    "stick": look(B(250, 20, 1130), W.unit(B(1, 0, 0)) * 100 + B(520, -60, 560), 92),
    "leg": look(B(740, -640, 640), B(330, -620, 120), 90),
}
PARTS = {"nucleus": "Balloons", "membrane": "PaperChains", "cytoplasm": ("Star", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Space", 6), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5), ("Swallow", "Time", 5))]
HIVES = []
