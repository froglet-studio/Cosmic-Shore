"""There are some footprints and he is standing in them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "standexactlywhereistood"
SEED = 3266
NAME = "Put Your Feet Where I Put Mine"
DESCRIPTION = "It was the day after Christmas, and the king was looking out. And the snow was all round, and it was deep, and it was crisp, and it was even. And there was a man out there, all by himself in the moonlight, and he was picking up sticks. And the king said to the boy, come here, who is that. And the boy said, he lives miles away, right up against the forest, by the fountain. And the king said, get some meat. Get some wine. Get some logs. We are going to go round there. And the boy thought that he meant in the morning. And they went out, just the two of them, and the wind was really bad and it was getting dark. And the boy said, sir, I do not know what it is but I cannot go any more. And the king did not say anything cross. He said, walk behind me. Put your feet in where mine were. And he did, and they were warm. The snow had gone soft where he had trodden. It was like standing on a stove. And they got there, and the man had just got his fire going."
SUBJECT = "Good King Wenceslas, the Christmas carol: the king and his page on the feast of Stephen, deep crisp snow, giant glowing footprints with heat in the very sod, the page carrying flesh, wine and pine logs, the peasant gathering winter fuel under the moon by Saint Agnes' fountain"
ORIGIN = {
    "maker": "a boy who had been told where to put his feet",
    "today": "they are nearly at the fountain",
    "needs": "a hat for the boy",
}
CLOAK, WARM, SNOW = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for i in range(48):                                                      # in the moonlight
        a = math.tau * i / 48; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (474 + 60 * g) + Z * (60 + 20 * g), -Z + v * 0.3, P(-v[1], v[0], 0), (50 - 12 * g, 18, math.tau * (474 + 60 * g) / 48 * (0.95 if g == 0 else 0.55)), W.BLUE if (i + g) % 2 else WARM, "he was all by himself in the moonlight", 446, 1130) for g in range(3)]
    for j in range(7):                                                       # and the wind was really bad
        a0 = 0.35 + 0.42 * j; R = 640 + 46 * (j % 4)
        for i in range(16 + 3 * (j % 3)): a = a0 + 0.075 * i; r = R + 30 * math.sin(0.5 * i + j); p = P(math.cos(a) * r, math.sin(a) * r, 130 - 60 * (j % 3)); fill(w, p, -Z, P(-math.sin(a), math.cos(a), 0) + P(math.cos(a), math.sin(a), 0) * 0.3 * math.cos(0.5 * i + j), (24, 14, 46), W.BLUE if i % 4 == 0 else SNOW, "the wind was really bad", 446, 1130) if p[1] > 60 and np.linalg.norm(p) < 1100 else None
    foot = lambda c, d, k, col, part: [fill(w, c + d * (x * k) + np.cross(UP, d) * (z * k) + UP * 12, UP, d, (sx * k, 22, sz * k), W.BLUE if (x, z) == (0, 0) else col, part, 446, 1130) for (x, z, sx, sz) in ((-46, 0, 56, 40), (-4, 0, 48, 38), (38, 0, 60, 40), (78, 0, 54, 34))]
    gy = lambda x, z: -790 + 34 * math.sin(0.005 * x + 0.6) + 26 * math.sin(0.0062 * z)
    for i in range(-16, 17):                                                 # and it was deep, and it was crisp, and it was even
        for k in range(-16, 17):
            x, z = 64 * i, 64 * k; p = P(x, gy(x, z), z)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (60, 15, 60), W.BLUE if (i + 2 * k) % 5 == 0 else SNOW, "it was deep and it was crisp and it was even", 446, 1130)
            if np.linalg.norm(p - UP * 60) < 1112 and (i + k) % 2: fill(w, p - UP * 56, UP, X, (58, 14, 58), SNOW, "it was deep and it was crisp and it was even", 446, 1130)
    for i in range(17):                                                      # put your feet where I put mine
        t = i / 16; a = -math.pi / 2 + 0.72 - 1.35 * math.pi * t; R = 700; c = P(math.cos(a) * R, 0, math.sin(a) * R); c = c + UP * (gy(c[0], c[2]) + 14); d = W.unit(P(math.sin(a) * -1, 0, math.cos(a))) ; side = np.cross(UP, d) * 62 * (-1) ** i
        foot(c + side, d, 1.15, WARM, "he said to put your feet where I put mine")
        for m in range(3): fill(w, c + side + UP * (70 + 52 * m) + d * 13 * math.sin(m + i), d, UP + np.cross(UP, d) * 0.4 * math.sin(2 * m + i), (22 - 4 * m, 13, 44), W.BLUE if m == 2 else WARM, "they were warm", 446, 1130) if i % 2 else None
    a = -math.pi / 2 + 0.72; kg = P(math.cos(a) * 690, 0, math.sin(a) * 690); kg = kg + UP * (gy(kg[0], kg[2]) + 26); f = W.unit(P(0.86, 0, 0.5)); s = np.cross(UP, f)      # the king said we are going to go round there
    f = W.unit(P(-math.sin(a), 0, math.cos(a)))
    s = np.cross(UP, f)
    for m in range(10):                                                      # with a big cloak
        r = 206 - 14 * m; n = round(math.tau * r / 56)
        for i in range(n): b = math.tau * (i + 0.5 * (m % 2)) / n; v = f * math.cos(b) + s * math.sin(b); lag = -f * max(0, -math.cos(b)) * (130 - 13 * m); fill(w, kg + v * r + lag + UP * (36 + 52 * m), v + UP * 0.2, UP, (math.tau * r / n * 0.98, 20, 55), W.BLUE if m == 0 or abs(math.cos(b)) > 0.95 and math.cos(b) > 0 else CLOAK, "the king said we are going to go round there", 446, 1130)
    hd = kg + UP * 620 + f * 26; ball(hd, (72, 84, 72), W.BLUE, "the king said we are going to go round there", 34, 14, lambda q: SNOW if q @ f > 0.2 and q[1] < -0.1 else W.BLUE)
    for i in range(12): b = math.tau * i / 12; v = f * math.cos(b) + s * math.sin(b); [fill(w, hd + v * 76 + UP * (64 + 40 * m), v, UP, (36 - 16 * m, 18, 38), WARM, "the king said we are going to go round there", 446, 1130) for m in range(1 + (i % 2 == 0))]
    T.limb(w, [kg + UP * 470 + s * 120, kg + UP * 440 + s * 190 + f * 90, kg + UP * 520 + s * 150 + f * 210], 38, CLOAK, 44); st = kg + s * 150 + f * 216; rod(st + UP * 10, st + UP * 720, 20, WARM, "the king said we are going to go round there", 48, 5)
    fill(w, kg + f * 150 + UP * 0, UP, f, (70, 26, 110), WARM, "the king said we are going to go round there", 446, 1130)
    a = -math.pi / 2 + 0.72 - 0.98; pg = P(math.cos(a) * 690, 0, math.sin(a) * 690); pg = pg + UP * (gy(pg[0], pg[2]) + 30); f = W.unit(P(-math.sin(a), 0, math.cos(a)))      # the boy thought that he meant in the morning
    man(w, pg, UP, f, WARM, 1.9, ((0.7, 1.2), (0.7, 1.2)), 0.4, hat=CLOAK, part="the boy said sir I cannot go any more")
    for i in range(3):
        for k in range(2): rod(pg + UP * (330 + 44 * k) - f * (96 + 0 * i) + np.cross(UP, f) * (-150), pg + UP * (330 + 44 * k) - f * 96 + np.cross(UP, f) * 150, 34, CLOAK if (i + k) % 2 else W.BLUE, "get some meat, get some wine, get some logs", 50) if i == 0 else None
    pc = P(-720, 0, 190); pc = pc + UP * (gy(-720, 190) + 24); man(w, pc, UP, W.unit(P(0.7, 0, -0.7)), CLOAK, 1.35, ((0.9, 0.7), (0.9, 0.7)), 0.15, hat=None, part="there was a man and he was picking up sticks"); [rod(pc + P(60 + 13 * j, 40 + 20 * j, -70), pc + P(190 + 9 * j, 70 + 26 * j, -150), 15, WARM if j % 2 else W.BLUE, "there was a man and he was picking up sticks", 40) for j in range(5)]
    fn = P(-600, gy(-600, -330) + 20, -330)                                  # by the fountain
    for (r, y, n) in ((112, 20, 14), (112, 66, 14), (56, 130, 8), (24, 190, 6)): [fill(w, fn + P(math.cos(b), 0, math.sin(b)) * r + UP * y, P(math.cos(b), 0.2, math.sin(b)), UP, (math.tau * r / n * 0.95, 20, 44), W.BLUE if j % 3 == 0 else CLOAK, "he lives by the fountain", 446, 1130) for j, b in enumerate([math.tau * j / n for j in range(n)])]
    for j in range(8): b = math.tau * j / 8; [fill(w, fn + P(math.cos(b), 0, math.sin(b)) * (20 + 24 * m) + UP * (236 - 13 * m * m), P(math.cos(b), 0.4 * m, math.sin(b)), UP - P(math.cos(b), 0, math.sin(b)) * 0.3 * m, (15, 14, 40), SNOW if m < 2 else W.BLUE, "he lives by the fountain", 446, 1130) for m in range(3)]
    for n in range(17):                                                      # right up against the forest
        a = 0.02 + (math.pi - 0.04) * n / 16; R = 880 - 90 * (n % 2); c = P(math.cos(a) * R, 0, math.sin(a) * R); c = c + UP * (gy(c[0], c[2]) + 20); c = c if np.linalg.norm(c) < 1100 else c * 0.9; hh = 6 + (n * 5) % 4
        for m in range(hh):
            r = (112 - 9 * m) * (1 - m / (hh + 1.5)) + 26; y = 60 + 62 * m; nn = 9
            for i in range(nn): b = math.tau * (i + 0.5 * (m % 2)) / nn; v = P(math.cos(b), 0, math.sin(b)); q = c + v * r + UP * y; fill(w, q, v * 0.6 + UP, v - UP * 0.6, (math.tau * r / nn * 0.9, 16, 58), W.BLUE if (i + m) % 3 == 0 else CLOAK if n % 2 else SNOW, "right up against the forest", 446, 1130) if np.linalg.norm(q) < 1104 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the king said we are going to go round there", "the boy said sir I cannot go any more", "get some meat, get some wine, get some logs", "there was a man and he was picking up sticks", "he said to put your feet where I put mine", "they were warm", "limb", "he lives by the fountain", "he was all by himself in the moonlight", "the wind was really bad", "right up against the forest", "it was deep and it was crisp and it was even")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "page": eye([-560, -240, -1200], [-160, -480, -300], 82),
    "king": eye([980, -200, -820], [360, -420, -300], 84),
    "above": eye([-420, 880, -640], [0, -120, 0], 94),
}
PARTS = {"nucleus": "Narwhals", "membrane": "Pines", "cytoplasm": ("Elementary", "streams"), "sky": "Redwoods"}
FLORA = [
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waxwing", "Space", 3), ("Owl", "Space", 2), ("YetiCrab", "Time", 4), ("Elasmotherium", "Mass", 2), ("Actias", "Charge", 4))]
HIVES = []
