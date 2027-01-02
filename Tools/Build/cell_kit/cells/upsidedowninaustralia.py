"""It is a rabbit and it is on the moon, and it is very busy.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "upsidedowninaustralia"
SEED = 3127
NAME = "It Has Got a Big Hammer and Some Rice"
DESCRIPTION = "It is not a man. My friend showed me. She said look at the dark bits, those are the ears, and that is its back, and there, that is the bucket. And I had never seen it. And now I can not see the face any more! It is making rice cakes. It has got a big wooden hammer and it bangs it in the tub, and it goes all sticky. And in her mum's one it is not cakes, it is medicine, it is so that somebody can live for ever. And it got there because there was an old man who was hungry, and all the animals brought him something. The monkey got fruit, and the otter got some fish. And the rabbit can only get grass. So it said, make a fire. And it was going to jump in, for him to have. And he was not an old man really. And he picked it up and he drew it on the moon so that everybody would always know. And there is a story in Mexico and it is nearly the same, there is a rabbit and he is hungry and it goes on the moon. And they had never met! There is a whole sea. And my friend's auntie lives in Australia and hers is the other way up. She has got a rabbit on its head. And it was some hot rock, it came up and it filled in the holes, and it went dark, and it has not moved for three thousand million years. So it was a rabbit before there were rabbits. It was just up there and it was waiting for somebody to say."
SUBJECT = "Moon rabbit pounding mochi, lunar maria, Chang'e's jade rabbit, pareidolia, Aztec rabbit in the moon"
ORIGIN = {
    "maker": "an old man, who was not really one",
    "today": "it is only half way up with the hammer",
    "needs": "somebody to say, that is its ears",
}
MOON, RABBIT, RICE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    for i, q in enumerate(W.fibonacci(470)):                                 # it is on the moon
        if q[2] < -0.55 and q[1] > -0.50:
            continue
        dark = math.sin(3.1 * q[0] + 1.1) * math.sin(3.7 * q[1] + 0.4) + 0.5 * math.sin(5 * q[2]) > 0.38
        fill(w, q * (512 if dark else 530), q, W.tangent_pair(q)[0], (72, 11, 72), W.BLUE if dark else MOON, "the moon", 446, 1130)
    for i in range(44):
        a = math.tau * i / 44
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 462 - Z * 285, o * 0.7 - Z, P(-o[1], o[0], 0), (60, 18, 62), MOON if i % 4 else W.BLUE, "the moon", 446, 1130)
    for k in range(7):
        a = 0.35 + 0.9 * k
        c = P(math.cos(a), math.sin(a), 0.1 * math.sin(3 * k)) * 556
        o = W.unit(c)
        t1, t2 = W.tangent_pair(o)
        for i in range(12):
            g = math.tau * i / 12
            v = t1 * math.cos(g) + t2 * math.sin(g)
            fill(w, c + v * (54 + 12 * (k % 3)), v + o * 0.6, np.cross(o, v), (26, 18, 33), MOON if i % 3 else W.BLUE, "some holes", 446, 1130)
    def bunny(c, f, k, part, arms):
        f = W.unit(f); s = np.cross(UP, f)
        for q in W.fibonacci(int(110 * k)):
            fill(w, c + UP * 95 * k + (f * (q @ f) * 86 + UP * q[1] * 108 + s * (q @ s) * 84) * k, q, UP - q * q[1] + f * 0.01, (28 * k, 24, 28 * k), W.BLUE if q @ f > 0.72 else RABBIT, part, 446, 1130)
        hd = c + (UP * 236 + f * 24) * k
        for q in W.fibonacci(46):
            fill(w, hd + q * P(62, 56, 62) * k, q, W.tangent_pair(q)[0], (27 * k, 22, 27 * k), W.BLUE if q @ f > 0.85 else RABBIT, part, 446, 1130)
        for e in (-1, 1):
            for i in range(7):
                fill(w, hd + (s * e * (24 + 5 * i) + UP * (62 + 27 * i) - f * (3 * i + (1.6 * i * i if e > 0 else 0))) * k, f, UP + s * e * 0.18, ((36 - 3 * abs(i - 3)) * k, 22, 26 * k), W.BLUE if 0 < i < 5 else RABBIT, part, 446, 1130)
            fill(w, hd + (f * 56 + s * e * 32 + UP * 10) * k, f + s * e * 0.5, UP, (14 * k, 13, 17 * k), RICE, part, 446, 1130)
            fill(w, c + (f * 60 + s * e * 48 + UP * 12) * k, UP, f, (40 * k, 28 * k, 104 * k), RABBIT, part, 446, 1130)
            x, y = arms[0 if e < 0 else 1]
            T.limb(w, [c + (UP * 170 + s * e * 66) * k, c + (UP * (170 + 30 * y) + s * e * 82 + f * 50 * x) * k, c + (UP * (170 + 95 * y) + s * e * 40 + f * 112 * x) * k], 17 * k, RABBIT, 24 * k)
        ball(c + (UP * 40 - f * 96) * k, 32 * k, W.BLUE, part, 22, 11)
        return hd, f, s
    c = P(430, -680, -520)                                                   # and it is very busy
    hd, f, s = bunny(c, P(-0.80, 0, -0.42), 1.75, "a rabbit", ((0.9, 1.15), (0.9, 1.15)))
    g0 = c + (UP * 279 + f * 112) * 1.75 * 1.0
    d = W.unit(f * 0.75 + UP * 0.72)
    rod(g0 - d * 170, g0 + d * 250, 24, W.BLUE, "a big hammer", 42)          # it has got a big wooden hammer
    n = W.unit(np.cross(np.cross(d, f), d))
    n = W.unit(f * 0.72 - UP * 0.75)
    for i in range(-4, 5):
        for k in range(9):
            a = math.tau * k / 9
            v = d * math.cos(a) + np.cross(n, d) * math.sin(a)
            r = 74
            fill(w, g0 + d * 262 + n * 36 * i + v * r, v, n, (math.tau * r / 9 * 0.92, 14, 34), W.BLUE if abs(i) == 3 else MOON, "a big hammer", 446, 1130)
        if abs(i) == 4:
            disc(g0 + d * 262 + n * 38 * i, n, 56, RICE, "a big hammer", 34, 12)
    c = P(20, -790, -640)                                                    # that is the bucket
    for m in range(7):
        r = 128 + 11 * m - (40 if m == 2 else 0) - (22 if m in (1, 3) else 0)
        nn = 18
        for i in range(nn):
            a = math.tau * i / nn
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, c + UP * (40 * m) + v * r, v, UP, (math.tau * r / nn * 0.94, 16, 37), W.BLUE if m in (2, 6) else MOON, "the bucket", 446, 1130)
    ball(c + UP * 262, (150, 58, 150), RICE, "it goes all sticky", 40, 15, None, lambda q: q[1] > -0.35)
    for i in range(6):
        a = 2.0 + 0.35 * i
        for h in range(1 + i % 3):
            fill(w, c + UP * (296 + 44 * h) + P(math.cos(a) * (70 - 12 * h), 0, math.sin(a) * 60), Z, UP + X * 0.2 * math.sin(i), (30 - 8 * h, 24 - 6 * h, 41), RICE if h < 2 else W.BLUE, "it goes all sticky", 446, 1130)
    c = P(-440, -690, -560)
    bunny(c, P(0.86, 0, -0.35), 1.35, "and another one", ((0.95, -0.1), (0.95, 0.0)))
    for k in range(3):                                                       # it is making rice cakes
        o = P(-300 + 92 * k, -800, -790 + 24 * abs(k - 1))
        for j in range(3 - abs(k - 1)):
            ball(o + UP * 60 * j, (44, 32, 44), RICE, "rice cakes", 26, 13, lambda q: W.BLUE if q[1] > 0.7 else RICE)
    for i in range(-15, 16):
        for k in range(-14, 12):
            x, z = 62 * i, 62 * k
            r = math.hypot(x, z)
            q = P(x, -845 + 26 * math.sin(x / 110 + 1) * math.sin(z / 130), z)
            if np.linalg.norm(q) < 1095 and r > 60:
                hole = math.sin(x / 150) * math.sin(z / 140 + 1) > 0.6
                fill(w, q, UP, X + Z * 0.2, (58, 13, 58), W.BLUE if hole or (i + k) % 5 == 0 else RICE, "it was some hot rock", 446, 1130)
    c = P(-690, 560, 330)                                                    # there is a whole sea
    ball(c, 190, W.BLUE, "a whole sea", 46, 14, lambda q: RICE if math.sin(4 * q[0] + 1) * math.sin(5 * q[1]) > 0.25 else W.BLUE)
    for i in range(26):
        a = math.tau * i / 26
        v = P(math.cos(a), 0.35 * math.sin(a), math.sin(a))
        fill(w, c + v * 262, UP, np.cross(UP, W.unit(v)), (24, 11, 50), RABBIT if i % 3 else W.BLUE, "a whole sea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a big hammer", "a rabbit", "and another one", "limb", "it goes all sticky", "rice cakes", "the bucket", "some holes", "the moon", "a whole sea", "it was some hot rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "rabbit": eye([240, -220, -1140], [240, -380, -520], 90),
    "other": eye([-560, -360, -1060], [-300, -560, -580], 88),
    "above": eye([-420, 980, -560], [-60, 0, 0], 104),
}
PARTS = {"nucleus": "Countdown", "membrane": "Cleanover", "cytoplasm": ("Warren", "even"), "sky": "Joeys"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Whale", "Mass", 2), ("Wisp", "Space", 4), ("Nightjar", "Space", 3), ("Comet", "Time", 4), ("Tarsier", "Charge", 4))]
HIVES = []
