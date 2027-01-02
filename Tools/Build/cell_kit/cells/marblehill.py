"""A mountain with white steps as big as houses cut out of it, which is where all of the statues come from.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "marblehill"
SEED = 4043
NAME = "They Are All Still in There"
DESCRIPTION = "They saw it with a wire and let it down the hill on soapy logs. The man who carves them says that he does nothing much. He says the horse was in there the whole time, and all he did was take off the bits that were not a horse."
ORIGIN = {
    "maker": "a great many shells, squashed",
    "today": "a mountain, with a corner missing",
    "needs": "a man with a small hammer and a good eye",
}
G0 = 456.0
H = W.frame([0.30, 0.88, 0.36], [0.70, 0.06, 0.71])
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
R = 466.0
L, H = 11, 72.0
Y0 = 96.0


def half(j):
    return 560 - 43 * j


SIDES = ((S1, S2), (S2, -S1), (-S1, -S2), (-S2, S1))
FACE = 0                                                          # the side with everything on it


def seam(p):
    """The grey goes through all of it, on a slant."""
    v = math.sin(0.013 * (p @ UP) + 0.009 * (p @ S1) - 0.006 * (p @ S2)) + 0.4 * math.sin(0.021 * (p @ S2) + 1)
    return A if v > 0.95 else B if v < -1.0 else W.BLUE


def hill(w):
    for j in range(L):
        s, y = half(j), Y0 + H * j
        for q, (o, f) in enumerate(SIDES):
            n = max(2, round(2 * s / 92))
            for i in range(n):
                x = -s + 2 * s * (i + 0.5) / n
                if q == FACE and abs(x) < 74 and j < L - 1:        # that is the slide
                    continue
                if q == FACE and 1 <= j <= 4 and 120 < x < 330:     # that is where he was
                    continue
                k = (i * 7 + j * 5 + q * 3) % 11
                out = 26 if k == 0 else -8 if k == 4 else 0
                c = o * (s + out) + f * x + UP * (y + H / 2)
                w.part = "face"
                w.plate(c - o * 14, o, UP, (2 * s / n * 0.955, 28, H * 0.95), C if k == 0 else seam(c))
            n = max(2, round(2 * s / 92))
            for i in range(n):
                x = -s + 2 * s * (i + 0.5) / n
                if q == FACE and abs(x) < 74:
                    continue
                w.part = "step"
                c = o * (s - 21) + f * x * 0.95 + UP * (y + H + 5)
                w.plate(c, UP, f, (36, 8, 2 * s / n * 0.86), seam(c * 1.03))
                if (i * 3 + j + q) % 4 == 0 and j < L - 2:
                    w.sow(c + UP * 5, UP, W.LEDGE)
    w.part = "face"
    s = half(L - 1) - 32
    for m in (-1, 1):
        for k in (-1, 1):
            w.plate(UP * (Y0 + H * L - 4) + S1 * m * s / 2 + S2 * k * s / 2, UP, S1, (s * 0.94, 12, s * 0.94), W.BLUE)


def him(w):
    """Nearly out. Only the boots to do, and the horse."""
    o, f = SIDES[FACE]
    c = o * 455 + f * 225 + UP * (Y0 + H - 6)
    w.part = "statue"
    person(w, c, UP, o, A, A, (2.75, 0.8), 2.9)
    for k in range(9):                                            # the rock that he is still wearing
        b = math.pi * k / 8
        w.part = "rough"
        w.plate(c - o * 62 + f * 88 * math.cos(b) + UP * (90 + 175 * math.sin(b)), W.unit(o + f * 0.35 * math.cos(b)), W.unit(UP * math.cos(b) - f * math.sin(b)), (64, 44, 72), W.BLUE if k % 2 else B)
    for m in (-1, 1):                                             # ladders
        w.part = "ladder"
        p, q = c + o * 120 + f * (m * 60 - 16), c + o * 45 + f * (m * 50 - 16) + UP * 190
        for z in (0, 32):
            bar(w, p + f * z, q + f * z, 3, 7, C)
        for j in range(8):
            g = p + (q - p) * (j + 0.5) / 8
            w.plate(g + f * 16, UP, f, (7, 6, 26), C)
        w.part = "carver"
        person(w, p + (q - p) * 0.62 + o * 14 + f * 16, UP, -o, C, B, (2.5, 1.5), 0.62)


def slide(w):
    """Soap. A great deal of soap."""
    o, f = SIDES[FACE]
    p = o * half(L - 1) + UP * (Y0 + H * L - 20)
    q = o * (half(0) + 34) + UP * (Y0 + 4)
    v = W.unit(q - p)
    u = turned(v, UP)
    D = np.linalg.norm(q - p)
    n = 26
    for i in range(n):
        c = p + v * D * (i + 0.5) / n
        w.part = "slide"
        w.plate(c, u, f, (D / n * 0.6, 15, 128), C if i % 2 else B)
    for t, K in ((0.40, 1.0), (0.80, 0.72)):
        c = p + v * D * t + u * (12 + 46 * K)
        w.part = "block"
        for m in (-1, 1):
            w.plate(c + f * m * 23 * K, u, v, (44 * K, 86 * K, 116 * K), W.BLUE if K == 1 else A)
        for m in (-1, 1):
            w.part = "line"
            bar(w, c - v * 58 * K + f * m * 30 * K, p + f * m * 46 + u * 60, 5 if K == 1 else 8, 7, A)
            for j in range(2):
                w.part = "gang"
                g = p + v * D * (t + (0.16 + 0.055 * j) * 1) + f * m * (36 + 14 * j) + u * 9
                if t < 0.7:
                    person(w, g, W.unit(UP + v * -0.2), W.unit(turned(W.unit(UP + v * -0.2), -o)), (C, A)[j], B, (2.6, 2.6), 0.66)
    for m in (-1, 1):
        w.part = "gang"
        w.plate(p + u * 34 + f * m * 46, o, UP, (18, 18, 70), C)
    w.part = "saw"                                                # the wire, and the wheel that it goes round
    o, f = SIDES[3]
    for j in range(3):
        y = Y0 + H * (2 + 2 * j) + 38
        s = half(2 + 2 * j) + 48
        for i in range(8):
            w.plate(o * s + f * (-s + 2 * s * (i + 0.5) / 8) + UP * y, o, f, (6, 6, 2 * s / 8 * 0.97), C)
        for m in (-1, 1):
            for k in range(8):
                b = math.tau * k / 8
                x = f * math.cos(b) + UP * math.sin(b)
                w.plate(o * s + f * m * (s + 30) + UP * y + x * 28, x, np.cross(o, x), (10, 8, 20), A)


def finished(w):
    """These ones are out."""
    k = 0
    for i in range(46):
        z = -0.02 - 0.96 * (i + 0.5) / 46
        b = 2.399963 * i
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        f = turned(d, S1 * math.sin(i) + S2 * math.cos(i))
        s = np.cross(d, f)
        for h in range(2):
            w.part = "plinth"
            w.plate(d * (R + 12 + 26 * h), d, f, (62 - 16 * h, 24, 62 - 16 * h), B if h else W.BLUE)
        w.part = "statue"
        if i % 6 == 0:                                            # a lion. Everybody wants a lion
            c = d * (R + 52)
            w.plate(c + d * 20, d, f, (28, 26, 62), A)
            for m in (-1, 1):
                w.plate(c + f * 30 + s * m * 10 + d * 4, d, f, (9, 9, 34), A)
            for j in range(8):
                e = math.tau * j / 8
                x = s * math.cos(e) + d * math.sin(e)
                w.plate(c + f * 34 + d * 46 + x * 21, f, x, (17, 11, 17), C)
            w.plate(c + f * 42 + d * 46, f, d, (24, 18, 24), A)
        else:
            person(w, d * (R + 52), d, f, (A, W.BLUE, C)[i % 3], (A, W.BLUE, C)[i % 3], ((2.7, 0.6), (1.5, 0.6), (0.5, 0.5), (2.2, 2.2))[i % 4], 0.94)


def foot(w):
    def paint(d, i, h):
        if d @ UP > 0.40:
            return None
        return ("chips", W.BLUE if (i + h) % 3 else B, (i * 3 + h) % 4 == 0, 0)
    ground(w, lambda d: R - 5, 36, paint)
    for q, (o, f) in enumerate(SIDES):
        for i in range(12):
            w.part = "step"
            w.plate(o * 512 + f * (-560 + 1120 * (i + 0.5) / 12) * 0.92 + UP * (Y0 + 2), UP, f, (96, 9, 86), B if (i + q) % 2 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    him(w)
    slide(w)
    finished(w)
    hill(w)
    foot(w)
    core(w)
    air.fill(w, "bucket", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "carver", "gang", "statue", "ladder", "line", "block", "rough", "saw", "slide", "plinth", "face", "step", "chips", "core")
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
    "whole": look(S1 * 900 + UP * 720 + S2 * 260, UP * 380, 104, UP),
    "him": look(S1 * 800 + S2 * 60 + UP * 340, S1 * 440 + S2 * 235 + UP * 330, 104, UP),
    "slide": look(S1 * 260 + UP * 960 - S2 * 40, S1 * 500 + UP * 250, 104, UP),
    "saw": look(-S2 * 640 + S1 * 620 + UP * 520, -S2 * 420 - S1 * 120 + UP * 420, 104, UP),
    "finished": look(S1 * 560 - UP * 330 + S2 * 60, S1 * 250 - UP * 460 + S2 * 340, 104, S1),
    "far": look(-S1 * 860 + UP * 300 - S2 * 640, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Sittinggiant", "cytoplasm": ("Nofootholds", "even"), "sky": "Threeriddles"}
FLORA = [
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kentrosaurus", "Space", 2), ("Styracosaurus", "Charge", 2), ("Stegosaur", "Time", 2), ("Dimetrodon", "Mass", 2), ("Tyrannosaurus", "Time", 2))]
HIVES = []
