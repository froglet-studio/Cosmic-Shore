"""A puppet has got feelings and nobody asked for that.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasonlysawdust"
SEED = 3202
NAME = "The Man Shook Him to Show Everybody"
DESCRIPTION = "There was a fair and it was snowing. And there was a little theatre with a blue curtain, and the man played a flute and the three of them started to dance, and they were not on any strings. There was one who was a dancer and one with a big sword and one who was sad. And the sad one had a room and it was all black and it had got a picture of the man on the wall, looking at him. And he banged on the wall until there was a hole. And he liked the dancer, and she was scared of him. And then he ran out into the fair, in front of everybody, and the one with the sword ran after him, and he fell down in the snow. And everybody said, call the police. And the man came and he picked him up and he shook him, and it was all just sawdust. So they went home. And then there was a noise, and he was on the roof of the theatre and he was shouting at the man. And I do not know which one was the real one."
SUBJECT = "Petrushka, Stravinsky ballet, the straw puppet with a soul at the Shrovetide fair, Ballerina and Moor, ghost on the booth roof"
ORIGIN = {
    "maker": "a man with a flute",
    "today": "he has fallen down in the snow",
    "needs": "to know which one was the real one",
}
BOOTH, BLUE, HIM = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for e in (-1, 1):                                                        # there was a little theatre
        for m in range(26):
            for k in range(3):
                y = -780 + 58 * m; p = P(e * (640 + 58 * k), y, 40 + 30 * k)
                if np.linalg.norm(p) < 1112:
                    fill(w, p, -Z, UP, (56, 60, 55), W.BLUE if (m + k) % 4 == 0 else BOOTH if (m + k) % 4 < 3 else HIM, "there was a little theatre", 446, 1130)
        for i in range(8):                                                   # with a blue curtain
            for m in range(20):
                u = i / 7; v = m / 19
                pull = 1 - 0.62 * math.sin(math.pi * min(1, v * 1.25)) ** 1.5
                x = 600 - 210 * u * pull; y = 640 - 1330 * v; fold = math.sin(9 * u)
                p = P(e * x, y, -60 - 34 * fold - 120 * v)
                if 480 < np.linalg.norm(p) < 1112 and math.hypot(p[0], p[1]) > 430:
                    fill(w, p, P(e * 0.5 * math.cos(9 * u), 0, -1), UP, (34, 15, 66), W.BLUE if fold > 0.8 or m == 14 else BLUE, "it had a blue curtain", 446, 1130)
    for i in range(-12, 13):
        for m in range(4):
            y = 700 + 56 * m + 90 * math.cos(i * 0.13) * (m > 0)
            p = P(60 * i, y - (0 if m else 26 * (i % 2)), -20)
            if np.linalg.norm(p) < 1112 and abs(60 * i) < 780 - 150 * m:
                fill(w, p, -Z, UP, (57, 50, 54), W.BLUE if m == 3 else BLUE if m == 0 else (BOOTH if i % 2 else W.BLUE), "there was a little theatre", 446, 1130)
    hc = P(-110, 545, -250)                                                  # there was one who was sad
    ball(hc, (118, 134, 112), W.BLUE, "he was only straw", 44, 15, lambda q: HIM if q[1] > 0.45 or q[2] > 0.5 else W.BLUE)
    for e in (-1, 1):
        for m in (-1, 1):
            fill(w, hc + P(e * 46, 30, -112), -Z, X * m + UP, (16, 26, 58), HIM, "one who was sad", 446, 1130)                                   # crossed eyes
        fill(w, hc + P(e * 50, 84, -104), -Z, X * e - UP * 0.6, (16, 22, 54), BLUE, "one who was sad", 446, 1130)
    for i in range(5):
        fill(w, hc + P(-44 + 22 * i, -72 + 4 * (2 - abs(i - 2)) * 5 - 20, -102), -Z, X, (24, 24, 16), BOOTH, "one who was sad", 446, 1130)
    tube(w, [hc + P(0, 110, 0), hc + P(-80, 230, 0), hc + P(-210, 260, -30), hc + P(-290, 170, -60)], [100, 66, 40, 22], HIM, "one who was sad", 9, 44, lambda t, g: W.BLUE if g % 3 == 0 else HIM)
    ball(hc + P(-300, 130, -66), 38, BOOTH, "one who was sad", 18, 13)
    for i in range(18):                                                      # a big ruff
        a = math.tau * i / 18
        fill(w, P(-60 + math.cos(a) * 250, 410 + 30 * (i % 2), -120 + math.sin(a) * 210), UP, P(math.cos(a), 0, math.sin(a)), (78, 18, 120), W.BLUE if i % 2 else HIM, "one who was sad", 446, 1130)
    for e in (-1, 1):                                                        # and his arms just hung
        s0 = P(e * 330, 330, -230)
        pts = [s0, P(e * 500, 130, -330), P(e * 520, -120, -400), P(e * (390 if e > 0 else 560), -330, -500)]
        tube(w, pts, [84, 80, 74, 84], HIM, "they were not on any strings", 10, 50, lambda t, g: W.BLUE if g % 5 == 0 else HIM)
        fill(w, pts[-1] + P(0, -60, -20), -Z, UP, (90, 34, 80), W.BLUE, "they were not on any strings", 446, 1130)
        l0 = P(e * 190, -420, -190)
        pts = [l0, P(e * 300, -600, -330), P(e * 210, -790, -370), P(e * 330, -900, -470)]
        tube(w, pts, [92, 84, 74, 66], HIM, "they were not on any strings", 10, 50, lambda t, g: W.BLUE if g % 5 == 2 else HIM)
        for i in range(3):
            fill(w, pts[-1] + P(e * (40 + 40 * i), -14, -30 - 20 * i), UP, X * e, (60 - 10 * i, 46 - 8 * i, 40), BOOTH, "they were not on any strings", 446, 1130)
    for i in range(44):                                                      # it was all just sawdust
        a = i * W.GOLDEN; r = 418 + 40 * ((i * 0.7549) % 1)
        p = P(math.cos(a) * r, 20 + math.sin(a) * r, -170 - 60 * ((i * 0.5698) % 1))
        if np.linalg.norm(p) > 480:
            fill(w, p, P(math.cos(a), math.sin(a), -0.7), P(-math.sin(a), math.cos(a), 0), (46, 24, 78), W.BLUE if i % 5 == 0 else HIM, "he was only straw", 446, 1130)
    for i in range(70):
        t = ((i * 0.7549) % 1); a = i * W.GOLDEN
        p = P(-10 + 170 * math.cos(a) * (0.3 + t), -470 - 400 * t, -330 + 150 * math.sin(a) * t)
        fill(w, p, P(math.cos(a), 0.4, math.sin(a)), UP + X * math.sin(i), (13, 13, 60), BOOTH if i % 3 else W.BLUE, "it was all just sawdust", 446, 1130)
    def skirt(c, f, dom, k, part):
        s = np.cross(UP, f)
        for m in range(3):
            for i in range(12):
                a = math.tau * (i + 0.5 * (m % 2)) / 12; v = f * math.cos(a) + s * math.sin(a)
                fill(w, c + UP * (108 - 12 * m) * k + v * (30 + 24 * m) * k, UP + v * 0.4, v, (math.tau * (30 + 24 * m) * k / 12 * 0.9, 13, 24 * k), W.BLUE if (i + m) % 3 == 0 else dom, part, 446, 1130)
    f = W.unit(P(-0.35, 0, -1)); c = P(560, -790, -470)                      # one who was a dancer
    man(w, c, UP, f, W.BLUE, 1.6, ((0.2, 1.5), (0.2, 1.5)), 0.2, hat=BLUE, part="one who was a dancer"); skirt(c, f, BLUE, 1.6, "one who was a dancer")
    c = P(-620, -790, -400); f = W.unit(P(0.4, 0, -1))                       # and one with a big sword
    man(w, c, UP, f, BOOTH, 1.7, ((0.5, 1.3), (0.6, 0.2)), 0.4, hat=W.BLUE, part="one with a big sword")
    for i in range(8):
        a = -0.3 + 0.17 * i; p = c + P(-40, 400, -80) + P(-math.sin(a) * 40 * i * 0.7, 40 * i * math.cos(a), 0)
        if np.linalg.norm(p) < 1112: fill(w, p, -Z, UP * math.cos(a) - X * math.sin(a), (26 + 4 * i, 14, 42), W.BLUE, "one with a big sword", 446, 1130)
    c = P(150, -890, -640); f = W.unit(P(-0.3, 0, 1))                         # the man played a flute
    man(w, c, UP, f, BLUE, 1.45, ((0.5, 0.9), (0.6, 0.85)), 0.1, hat=BLUE, part="the man played a flute")
    for i in range(6): fill(w, c + UP * 262 + f * 60 + np.cross(UP, f) * (30 * i - 20), UP, np.cross(UP, f), (15, 15, 29), BOOTH, "the man played a flute", 446, 1130)
    c = P(330, 915, -60)                                                     # and he was on the roof
    man(w, c - UP * 60, UP, P(-0.2, 0, -1), HIM, 0.95, ((0.2, 1.5), (0.7, 1.0)), 0.2, hat=W.BLUE, part="he was on the roof of the theatre")
    for i in range(-14, 15):                                                 # and it was snowing
        for k in range(-13, 12):
            p = P(66 * i, -905 + 14 * math.sin(i * 0.7 + k), 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (62, 18, 62), W.BLUE if (i * 3 + k * 5) % 4 else BLUE if i % 2 else BOOTH, "it was snowing", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one who was sad", "he was only straw", "they were not on any strings", "one with a big sword", "one who was a dancer", "the man played a flute", "limb", "he was on the roof of the theatre", "it was all just sawdust", "it had a blue curtain", "there was a little theatre", "it was snowing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 520, -1180], [-60, 420, -200], 78),
    "sword": eye([-900, -480, -920], [-300, -520, -200], 88),
    "roof": eye([640, 860, -640], [60, 480, 0], 98),
}
PARTS = {"nucleus": "Anyonein", "membrane": "Paperdolls", "cytoplasm": ("Snowflake", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Carnotaurus", "Charge", 2), ("Theraphosa", "Time", 4), ("Toucan", "Mass", 4), ("Wolf", "Space", 2), ("Tiger", "Mass", 2))]
HIVES = []
