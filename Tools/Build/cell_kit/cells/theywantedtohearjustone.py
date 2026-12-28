"""It is a dolphin and it has stopped to listen.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywantedtohearjustone"
SEED = 3418
NAME = "He Asked If He Could Do One More Before He Went"
DESCRIPTION = "He played the harp and he sang, and he was the best there was. And he went to a competition over the sea and he won all of it. And he came home on a ship with all of his prizes in a box. And the sailors looked at the box, and they looked at each other. And they said, you can jump off or we can push you off. And he said, can I do a song first. And they had never heard him, and it was usually a lot of money. So they all went down to the back end of the ship and they sat in a row. And he put on his best things, the long one with the gold edge. And he stood up at the front and he did a very high one. And then he jumped, in all of it, with the harp. And there had been some dolphins going along beside, and they had come up to hear. And one of them went under him and it came up, and he was sitting on it. And it took him all the way home. And he got there before the ship did. And the sailors came in and they said, he is very well, he liked it there, he is stopping on. And he came out from behind the curtain."
SUBJECT = "Arion of Lesbos, the lyre player saved by a dolphin, Herodotus: robbed by the sailors of Corinth, sings on the stern in his robes and leaps, Periander, Taenarum."
ORIGIN = {
    "maker": "a competition, and he won all of it",
    "today": "there is a row of sailors who have never heard him",
    "needs": "to do one more",
}
SEA, DOLPHIN, LYRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for g in (-1, 1):                                                         # he played the harp
        tube(w, [P(210 * g, -430, -330), P(420 * g, -330, -330), P(600 * g, -110, -310), P(640 * g, 160, -290), P(560 * g, 420, -290), P(530 * g, 640, -290), P(640 * g, 800, -290)], [62, 74, 74, 66, 56, 52, 26], LYRE, "he played the harp", 11, 50, lambda t, k: W.BLUE if k % 6 == 5 else DOLPHIN if k % 6 == 2 else LYRE, 18); ball(P(560 * g, 600, -290), 84, LYRE, "he played the harp", 30, 15, lambda q: W.BLUE if abs(q[1]) < 0.16 else LYRE)
    for x in range(-9, 10): fill(w, P(x * 58, 600 + 0.00012 * (x * 58) ** 2, -300), P(0, 0, -1), X, (62, 52, 55), W.BLUE if x % 3 == 0 else LYRE, "he played the harp", 446, 1130)
    ball(P(0, -540, -330), (330, 146, 130), LYRE, "the long one with the gold edge", 50, 18, lambda q: W.BLUE if (abs(q[0] * 5) % 2 < 0.36 or abs(q[1]) < 0.12) else DOLPHIN if q[1] < -0.55 else LYRE)
    for s_ in range(7): x = (s_ - 3) * 82; [fill(w, P(x * (0.72 + 0.28 * t), -390 + 950 * t, -462 + 90 * t * t), -Z, P(x * 0.0003, 1, 0.1), (13, 13, 60), W.BLUE if (m + s_) % 5 else DOLPHIN, "and he did a very high one", 446, 1130) for m, t in enumerate([z / 15 for z in range(16)])]
    bk = [P(-900, -330, -60), P(-740, -560, -130), P(-440, -770, -190), P(-60, -850, -210), P(330, -800, -210), P(640, -640, -210), P(800, -520, -220)]
    tube(w, bk, [28, 66, 132, 168, 170, 140, 104], DOLPHIN, "one of them went under him", 17, 52, lambda t, k: W.BLUE if k % 7 == 6 else DOLPHIN, 18); tube(w, [P(800, -520, -220), P(890, -460, -230), P(970, -430, -240)], [84, 40, 24], DOLPHIN, "one of them went under him", 9, 38, lambda t, k: W.BLUE if t > 0.7 else DOLPHIN); ball(P(800, -470, -330), 20, W.BLUE, "one of them went under him", 13, 11)
    for g in (-1, 1): [fill(w, P(-930 - 26 * m, -270 + 34 * m, -60 + g * (50 + 58 * m)), P(0.8, 1, 0), P(-0.3, 0.4, g), (100 - 22 * m, 16, 60), W.BLUE if m == 2 else DOLPHIN, "one of them went under him", 446, 1130) for m in range(3)]
    [fill(w, P(300 - 30 * m, -880 - 26 * m, -400 - 48 * m), P(0.2, 1, -0.4), P(-0.4, -0.4, -1), (96 - 22 * m, 15, 56), DOLPHIN, "one of them went under him", 446, 1130) for m in range(3) if np.linalg.norm(P(300 - 30 * m, -880 - 26 * m, -400 - 48 * m)) < 1100]
    ar = P(500, -560, -240); sit(w, ar, W.unit(P(0.7, 0, -0.7)), LYRE, 1.75, ((0.9, 1.9), (1.1, 1.6)), "he was sitting on it"); [fill(w, ar + P(-40 - 44 * m, 170 - 34 * m + 8 * math.sin(m), 40 + 12 * m), P(0.4, 1, -0.3), P(-1, -0.5, 0.2), (92 - 6 * m, 13, 48), W.BLUE if m == 4 else LYRE, "he was sitting on it", 446, 1130) for m in range(5)]
    for n, (a, R) in enumerate(((205, 860), (170, 900), (128, 880), (92, 900), (52, 880), (12, 900), (-22, 880))):  # some dolphins going along beside
        a = math.radians(a); c = P(math.cos(a) * R, math.sin(a) * R * 0.92, 120 + 90 * math.sin(n * 2)); d = P(-math.sin(a), math.cos(a), 0) * -1; o = P(math.cos(a), math.sin(a), 0); k = 0.94; tube(w, [c - d * 190 - o * 80, c - d * 90 + o * 4, c + d * 20 + o * 24, c + d * 120 - o * 6, c + d * 200 - o * 60], [12, 44, 62, 50, 14], DOLPHIN if n % 2 else SEA, "there had been some dolphins going along beside", 9, 42, lambda t, q, n=n: W.BLUE if q == 7 or q == 0 else DOLPHIN if n % 2 else SEA); fill(w, c + o * 96, d, W.unit(o - d * 0.6), (14, 50, 62), W.BLUE, "there had been some dolphins going along beside", 446, 1130)
    sh = P(-640, -500, 420)                                                   # they all went down to the back end of the ship
    for h in range(5):
        for x in range(-5, 6): q = x / 5.4; hw = 150 * math.sqrt(1 - q * q); [fill(w, sh + P(x * 74, 60 * h + 120 * abs(q) ** 3, g * hw * (0.5 + 0.13 * h)), P(0.4 * q, -0.3, g), X, (57, 18, 78), W.BLUE if h == 4 else LYRE if h == 2 and x % 2 else SEA, "they all went down to the back end of the ship", 446, 1130) for g in (-1, 1)]
    rod(sh + P(0, 60, 0), sh + P(0, 760, 0), 26, SEA, "they all went down to the back end of the ship", 60, 4); [fill(w, sh + P(66 * x, 420 + 66 * y, -30 - 46 * math.cos(x * 0.45) * math.cos(y * 0.5)), P(0.2 * x, 0, -1), UP, (63, 14, 63), W.BLUE if y % 3 == 0 else LYRE if x % 2 else SEA, "they all went down to the back end of the ship", 446, 1130) for x in range(-3, 4) for y in range(-2, 4)]; [man(w, sh + P(-260 + 104 * n, 270, -90), UP, W.unit(P(0.4, 0, -1)), (LYRE, DOLPHIN, SEA)[n % 3], 0.95, ((0.8, 1.8 if n % 2 else 0.4), (0.7, 0.4)), 0.0, hat=(W.BLUE if n % 2 else None), part="and they sat in a row") for n in range(6)]
    bx = P(560, -330, 560); [fill(w, bx + P(x * 62, y * 62, z * 62), P(x, y, z) if abs(x) + abs(y) + abs(z) == 1 else UP, X if abs(x) != 1 or y or z else UP, (59, 59, 59), W.BLUE if y == 1 else LYRE, "all of his prizes in a box", 446, 1130) for x in (-1, 0, 1) for y in (0, 1) for z in (-1, 0)]
    for x in range(-13, 14):                                                  # over the sea
        for z in range(-12, 13):
            p = P(x * 82, -960 + 46 * math.sin(x * 0.9 + z * 0.55) + 20 * math.sin(z * 1.3), z * 82)
            if np.linalg.norm(p) < 1120: fill(w, p, UP + P(-0.4 * math.cos(x * 0.9 + z * 0.55), 0, -0.2 * math.cos(z * 1.3)), X, (78, 20, 78), W.BLUE if math.sin(x * 0.9 + z * 0.55) > 0.86 else SEA, "over the sea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was sitting on it", "and he did a very high one", "and they sat in a row", "he played the harp", "all of his prizes in a box", "there had been some dolphins going along beside", "one of them went under him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "rider": eye([640, -380, -1560], [160, -380, 0], 68),
    "strings": eye([-620, 420, -1240], [0, 80, 0], 82),
    "back": eye([-760, 260, 1160], [0, -120, 0], 88),
}
PARTS = {"nucleus": "Lastoneleft", "membrane": "Breakers", "cytoplasm": ("Note", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3))]
HIVES = []
