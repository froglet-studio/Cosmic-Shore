"""It is a boat like a shell and it is indoors.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadacaveputinandhewentroundandroundinit"
SEED = 3636
NAME = "They Had to Shovel Coal All Day to Make It Blue"
DESCRIPTION = "There was a king and he did not like talking to anybody. And he liked operas, and there was one that had a cave in it, and it was under a hill, and there was a lake. And he said, I want that one. And they said, sir, we have not got a hill. And he said, make one. And so they did, and it was in the garden, and it was made of iron and canvas and cement, and it had all the stone things hanging down. And there was a rock and you could knock on it and it opened. And inside there was a lake, and there was a waterfall, and there was a machine that made waves. And there was a boat, and it was all gold, and it was a shell. And he got in it. And there were some swans, and he fed them. And it had to be the right blue, and it never was. And there were twenty four dynamos, and it was the first electricity in the whole country. And they changed the glass, and it went red, and it went green, and it went blue. And there were men outside with seven stoves to keep it warm. And he went round. And he did it at night. And there was nobody else there, and that was how he liked it."
SUBJECT = "King Ludwig II of Bavaria's Venus Grotto at Linderhof, 1877, the artificial cave with a lake, wave machine, gilded shell boat and coloured electric light."
ORIGIN = {
    "maker": "a king who wanted it to be under a hill",
    "today": "it is blue, at last",
    "needs": "nobody else to come",
}
ROCK, BOAT, LAKE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    for i in range(560):                                                      # and he said make one, and so they did: you are inside, and the core is the light he could not get right
        d = W.fibonacci(560)[i]
        if d[2] < -0.42 or d[1] < -0.38: continue
        R = 960 + 74 * math.sin(3.1 * d[0] + 5 * d[1]) * math.cos(4 * d[2]); t1, t2 = W.tangent_pair(d); fill(w, d * R, W.unit(-d + 0.5 * t1 * math.sin(i * 1.7) + 0.4 * t2 * math.cos(i * 2.3)), t1 * math.cos(i) + t2 * math.sin(i), (118, 10, 128), W.BLUE if i % 5 == 0 else ROCK, "it was made of iron and canvas and cement", 446, 1130)
    for n in range(30):                                                       # and it had all the stone things hanging down
        a = 2.399 * n; r = 180 + 640 * ((n * 0.7549) % 1); x, z = math.cos(a) * r, math.sin(a) * r * 0.8 + 40; top = math.sqrt(max(0, 940 ** 2 - x * x - z * z)); L = 190 + 230 * ((n * 0.5698) % 1); k = 5
        for m in range(k):
            q = P(x, top - 30 - L * m / k, z); s0 = 66 * (1 - m / k) + 10; (fill(w, q, W.unit(P(math.cos(n + m), 0, math.sin(n + m))), UP, (s0, s0 * 0.8, L / k * 0.94), W.BLUE if m == k - 1 else BOAT if n % 3 == 0 else LAKE if n % 4 == 1 else ROCK, "it had all the stone things hanging down", 446, 1130) if 500 < np.linalg.norm(q) < 1090 else None)
    for r in range(11):                                                       # and there was a machine that made waves
        R = 90 + 92 * r; k = max(6, round(math.tau * R / 108)); [fill(w, P(math.cos(a) * R, -560 + 34 * math.sin(R / 88) * 1.0 - 0.00008 * R * R, math.sin(a) * R), P(-0.34 * math.cos(R / 88) * math.cos(a), 1, -0.34 * math.cos(R / 88) * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (84, 14, math.tau * R / k * 0.93), W.BLUE if (j + r) % 3 == 0 else LAKE, "there was a machine that made waves", 446, 1130) for j in range(k) for a in [math.tau * j / k] if 500 < np.linalg.norm(P(math.cos(a) * R, -560, math.sin(a) * R)) < 1090]
    bt = P(0, -500, -690)                                                     # and there was a boat, and it was all gold, and it was a shell
    for i in range(-6, 7):
        t = i / 6.4; ry = 128 * math.sqrt(1 - t * t); [fill(w, bt + P(290 * t, -math.sin(q) * ry * 0.8 + 90 * t * t, math.cos(q) * ry), P(0.5 * t, -math.sin(q), math.cos(q)), X + UP * 0.6 * t, (44, 34, 52), W.BLUE if i % 3 == 0 else BOAT, "there was a boat and it was all gold and it was a shell", 446, 1130) for q in np.linspace(0.1, math.pi - 0.1, 6) if 495 < np.linalg.norm(bt + P(290 * t, -math.sin(q) * ry * 0.8 + 90 * t * t, math.cos(q) * ry)) < 1100]
    for n in range(11): a = math.radians(-6 + 192 * n / 10); o = P(math.cos(a), math.sin(a), 0); [fill(w, bt + P(330, 150, 10) + o * (40 + 62 * m) + Z * 14 * m, P(-0.4, 0, -1), o, (24 + 15 * m, 38, 60), W.BLUE if n % 2 and m == 1 else BOAT, "there was a boat and it was all gold and it was a shell", 446, 1130) for m in range(3) if np.linalg.norm(bt + P(330, 150, 10) + o * (40 + 62 * m)) < 1090]
    kg = bt + P(-40, 0, 0); sit(w, kg, W.unit(P(-0.6, 0.2, -0.8)), BOAT, 1.7, ((1.2, 1.4), (0.6, 0.4)), "there was nobody else there and that was how he liked it"); hd(kg + UP * 240, 58, P(-0.6, 0.1, -0.8), W.BLUE, ROCK, "there was nobody else there and that was how he liked it", 1.1); fill(w, kg + UP * 316, UP, X, (76, 44, 76), BOAT, "there was nobody else there and that was how he liked it", 446, 1130)
    for n, (x, z) in enumerate(((-420, -600), (-620, -330), (560, -420), (700, 40))):   # and there were some swans, and he fed them
        e = 1 if x < 0 else -1; c = P(x, -520, z); ball(c, (124, 66, 76), LAKE, "there were some swans and he fed them", 32, 15, lambda q: W.BLUE if q[1] > 0.2 else LAKE); tube(w, [c + P(96 * e, 20, 0), c + P(150 * e, 110, 0), c + P(112 * e, 200, 0), c + P(150 * e, 256, 0), c + P(196 * e, 236, 0)], [34, 26, 23, 27, 17], LAKE, "there were some swans and he fed them", 7, 42, lambda t, k: BOAT if t > 0.9 else W.BLUE if k % 3 == 0 else LAKE)
        [fill(w, c + P(-e * (30 + 36 * m), 66 + 30 * m, 50 * q), P(0, 0.2, q), P(-e, 0.8, 0), (52, 13, 70), W.BLUE if m else LAKE, "there were some swans and he fed them", 446, 1130) for m in range(2) for q in (-1, 1)]
    for n in range(12): c = P(-760 + 24 * math.sin(n), 330 - 76 * n, 250 - 12 * n); [fill(w, c + P(60 * v, 0, 14 * math.sin(n + v)), P(0.7, 0.2, -0.7), UP, (52, 15, 72), W.BLUE if (n + v) % 2 else LAKE, "there was a waterfall", 446, 1130) for v in (-1, 0, 1) if 500 < np.linalg.norm(c + P(60 * v, 0, 0)) < 1000]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was nobody else there and that was how he liked it", "there was a boat and it was all gold and it was a shell", "there were some swans and he fed them", "there was a waterfall", "there was a machine that made waves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cave": eye([0, 100, -1950], [0, -60, 0], 84),
    "boat": eye([-520, -160, -1550], [0, -360, -300], 64),
    "roof": eye([420, -260, -1300], [0, 260, 60], 80),
}
PARTS = {"nucleus": "Swings", "membrane": "Stalactites", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Euprymna", "Mass", 4), ("Triceratops", "Mass", 2), ("Weta", "Space", 4), ("Parthenope", "Charge", 4), ("Torpedo", "Time", 4))]
HIVES = []
