"""It is for the meat, you hold it still with it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycalledhimfurciferandhestilldidit"
SEED = 3883
NAME = "He Came Home With a Fork and They All Laughed at Him"
DESCRIPTION = "It is a fork and nobody has ever seen one. And he had walked all the way to Venice and all the way back, it was two thousand miles, and he had only got one pair of shoes. And he said that in Italy they do not put their fingers in it. And he sat down to his dinner at home, and he got it out, and he stuck it in the beef. And everybody stopped. And then they laughed so much. And one of his friends had got a rude name for him, it was in Latin, and it was about forks. And he did not mind. And he said that people do not all have clean hands. And he had written a book about where he had been, and it was called Crudities. And he hung his shoes up in the church, and they were still there a hundred years later."
SUBJECT = "Thomas Coryat brings the table fork to England from Venice 1608, Coryat's Crudities, furcifer, his shoes hung in Odcombe church"
ORIGIN = {
    "maker": "Thomas, who had walked to Venice",
    "today": "it is so that you do not put your fingers in",
    "needs": "your hands, are they clean, show me",
}
BEEF, FORK, GUESTS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a fork and it goes right in, and the core is the beef
    for i in range(4):
        x = (i - 1.5) * 150; [fill(w, q, W.unit(P(0, 0, -1)), UP, (44 if r > 1 else 26 + 9 * r, 24, 70), W.BLUE if r % 5 == 0 else FORK, "nobody had ever seen one", 446, 1130) for r in range(8) for q in [P(x * (1 + 0.0 * r), 90 + 74 * r, -math.sqrt(max(0, 500 ** 2 - x * x - (90 + 74 * r) ** 2)) - 6 if (x * x + (90 + 74 * r) ** 2) < 490 ** 2 else -40)] if np.linalg.norm(q) > 455]
    for r in range(3): [fill(w, P((i - 3) * 92, 676 + 62 * r, -40 + 0 * r), -Z, X, (57, 26, 87), W.BLUE if (i + r) % 4 == 0 else FORK, "nobody had ever seen one", 446, 1130) for i in range(7) if abs(i - 3) < 3.2 - 0.9 * max(0, r - 1)]
    [fill(w, P(0, 880 + 62 * r, -40), -Z, UP, (74 + 10 * (r % 2), 34, 58), W.BLUE if r == 1 else FORK, "nobody had ever seen one", 446, 1130) for r in range(3)]
    for r in range(9):
        ph = 0.55 - 0.215 * r; k = max(9, round(math.tau * 478 * math.cos(ph) / 78))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph) * 1.16, math.sin(ph), math.sin(a) * math.cos(ph)); q = d * 484; q[1] = max(q[1], -470)
            if d[2] < -0.35 and abs(d[0]) < 0.62 and -0.42 < d[1] < 0.5: continue
            fill(w, q, W.unit(P(d[0] / 1.3, d[1], d[2])), W.unit(UP - W.unit(d) * W.unit(d)[1]), (math.tau * 478 * math.cos(ph) / k * 1.0, 12, 92), W.BLUE if r == 0 or (n + r) % 8 == 0 else GUESTS if abs(d[1] - 0.12) < 0.09 else BEEF, "he stuck it in the beef", 446, 1130) if np.linalg.norm(q) > 455 else None
    for n in range(26): b = math.radians(-52 + 104 * (n % 13) / 12) + (math.pi if n > 12 else 0); 
    for m in range(2): R = 660 + 74 * m; [fill(w, P(math.cos(a) * R, -498 + 22 * m, math.sin(a) * R * 0.94), W.unit(P(-math.cos(a) * 0.3, 1, -math.sin(a) * 0.3)), P(-math.sin(a), 0, math.cos(a)), (70, 14, math.tau * R / 44 * 0.9), W.BLUE if m and n % 4 == 0 else FORK, "it was on the best plate", 446, 1130) for n in range(44) for a in [math.tau * n / 44]]
    for i in range(14): a = math.tau * i / 14; ball(P(math.cos(a) * 600, -470, math.sin(a) * 570), P(44, 36, 38), GUESTS if i % 3 else W.BLUE, "there were some onions round it", 25, 10)
    # they are all laughing, and he does not mind
    FY = -640
    for r in range(4): R = 560 + 92 * r; k = round(math.tau * R / 100); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 11, math.tau * R / k * 0.9), W.BLUE if n % 5 == 0 else BEEF if (n + r) % 2 else GUESTS, "everybody stopped and then they laughed", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1105] if r < 3 else None
    for i in range(11):
        a = math.radians(-90 + 32.7 * i); c = P(math.cos(a) * 700, -858, math.sin(a) * 700); f = W.unit(P(-c[0], 0, -c[2])); C = GUESTS if i % 2 else BEEF
        if np.linalg.norm(c) > 1112: c = c * (1108 / np.linalg.norm(c))
        me = i == 0; C = FORK if me else C; k = 1.35 if me else 1.0; c0 = c + UP * 40; 
        c1 = P(c[0], FY + 26, c[2]) if False else c0
    for i in range(12):
        a = math.radians(-75 + 30 * i); R = 830; c = P(math.cos(a) * R, -640, math.sin(a) * R); f = W.unit(P(-c[0], 0, -c[2])); C = (GUESTS, BEEF)[i % 2]
        sit(w, c, f, C, 1.25, ((0.5, 0.9), (0.4, 1.9)), "everybody stopped and then they laughed"); h = c + UP * 153; hd(h, 35, f, W.BLUE, C, "everybody stopped and then they laughed", i % 3 == 0); [fill(w, c + UP * (126 - 9 * m) + (f * math.cos(b) + W.unit(np.cross(UP, f)) * math.sin(b)) * (38 + 15 * m), UP, W.unit(-f * math.sin(b) + W.unit(np.cross(UP, f)) * math.cos(b)), (22, 9, math.tau * (38 + 15 * m) / 10 * 0.86), W.BLUE if (n + m) % 2 else FORK, "everybody stopped and then they laughed", 446, 1130) for m in range(2) for n in range(10) for b in [math.tau * n / 10]]
    c = P(-140, -858, -560); f = W.unit(P(0.25, 0, -1)); man(w, c, UP, f, FORK, 1.35, ((0.6, 2.4), (0.5, 0.4)), 0.2, part="he had walked all the way to Venice and back"); hd(c + UP * 264, 40, f, W.BLUE, FORK, "he had walked all the way to Venice and back", False); [ball(c + UP * (234 - 16 * m) + f * 40, P(20 - 4 * m, 13, 14), BEEF, "he had walked all the way to Venice and back", 12, 9) for m in range(2)]
    # those are his shoes, he hung them up in the church
    for e in (-1, 1): c = P(430 + 90 * e, -880 + 0 * e, -480); tube(w, [c + P(0, 90, 70), c + P(0, 40, 50), c + P(0, 24, -20), c + P(0, 20, -110)], [42, 44, 42, 30], BEEF, "he had only got one pair of shoes", 9, 38, lambda t, k: W.BLUE if 0.3 < t < 0.45 else BEEF)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had walked all the way to Venice and back", "he had only got one pair of shoes", "everybody stopped and then they laughed", "nobody had ever seen one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "beef": eye([0, 250, -1950], [0, 0, 0], 66),
    "thomas": eye([150, -450, -1700], [-60, -640, -500], 46),
    "guests": eye([1000, 550, -1200], [0, -350, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Chandeliers", "cytoplasm": ("Fork", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Time", 4), ("Macaw", "Time", 3), ("ViolinBeetle", "Charge", 4), ("Spoonbill", "Space", 5), ("LaceBug", "Mass", 4))]
HIVES = []
