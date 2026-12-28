"""It is a washerwoman and he has got whiskers.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadlefthismoneyinhisotherwaistcoat"
SEED = 3526
NAME = "He Had Got a Bonnet On and Nobody Said a Word"
DESCRIPTION = "He was a toad, and he was very rich, and he had gone and pinched a car. And he was in prison for twenty years, and it was mostly for being cheeky. And the girl felt sorry for him. And she had got an aunty, and she did the washing, and she was about the same shape. So he put her frock on, and he had her shawl and her bonnet, and he tied it under his chin. And he went out. And there were ever so many doors, and at every one there was somebody, and they had a joke with him. And he had to have a joke back. And he got to the station. And he went to get his ticket, and he put his hand where his pocket was, and there was not one. It was all frock. And his money, and his watch, and his matches, and his keys, they were all in his waistcoat. And that was in prison. And he had a cry. And the man who drove the engine said, what is the matter, missus. And he said, I am a poor washerwoman, and I have lost all my money. And he said, well, you wash my shirts and I will take you. And then there was another engine coming behind. And it was full of policemen, and they were all waving, and they were all shouting, stop, stop, stop."
SUBJECT = "Toad escaping from gaol dressed as a washerwoman in The Wind in the Willows by Kenneth Grahame, 1908: the gaoler's daughter, the engine driver, the pursuing locomotive full of policemen."
ORIGIN = {
    "maker": "a girl whose aunty did the washing",
    "today": "he is just on his way out",
    "needs": "some money, and it is in his other clothes",
}
SHAWL, ENGINE, TOAD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(40):                                                       # he had her shawl and her bonnet
        a = math.radians(-52 + 284 * i / 39)
        for v in range(5): R = 500 + 74 * v; wv = 46 * math.sin(i * math.pi / 2 + 0.4) * (v / 4) ** 1.5; p = P(math.cos(a) * R * 1.08, math.sin(a) * R + 30, -170 - 44 * v + wv + 110 * (v == 0)); fill(w, p, P(0.5 * math.cos(a), 0.5 * math.sin(a), 1 + 0.02 * wv), P(math.cos(a), math.sin(a), -0.6), (R * 0.116, 15, 76), W.BLUE if v == 4 or (v == 2 and i % 3 == 0) else SHAWL, "her bonnet", 446, 1130)
    rows(P(0, 40, 210), (680, 660, 620), 86, 20, "her bonnet", lambda q, m, i: W.BLUE if (i * 3 + m) % 9 == 0 else ENGINE if (i + m) % 6 == 0 else SHAWL, lambda q: q[2] > 0.05 and q[1] > -0.5)
    for i in range(30):                                                       # and he had got whiskers
        a = math.tau * i / 30; [fill(w, P(math.cos(a) * (440 + 60 * v), math.sin(a) * (430 + 56 * v) - 10, -240 + 90 * v), P(math.cos(a), math.sin(a), -1.4), P(-math.sin(a), math.cos(a), 0), (60, 26, 92), W.BLUE if v == 0 and i % 2 and 17 < i < 28 else TOAD, "he was a toad", 446, 1130) for v in (0, 1)]
    for e in (-1, 1): c = P(250 * e, 470, -330); ball(c, (138, 126, 116), TOAD, "he was a toad", 40, 14); disc(c + P(-8 * e, -4, -122), P(0, 0, -1), 70, W.BLUE, "he was a toad", 32, 15); fill(w, c + P(-14 * e, -10, -146), P(0, 0, -1), X, (30, 15, 74), SHAWL, "he was a toad", 446, 1130); [fill(w, c + P(e * (160 + 0 * m), -90 - 66 * m, -40 - 10 * m), P(0, 0, -1), UP, (28 - 3 * m, 22, 40), W.BLUE, "he had a cry", 446, 1130) for m in range(3)]
    for e in (-1, 1): [rod(P(e * 470, -80 - 50 * m, -350), P(e * (760 + 20 * m), -40 - 110 * m, -400), 12, W.BLUE, "he had got whiskers", 54) for m in range(3)]
    for e in (-1, 1): tube(w, [P(e * 30, -560, -380), P(e * 170, -500, -420), P(e * 280, -560, -420), P(e * 170, -640, -410), P(e * 30, -580, -390)], [24, 46, 50, 44, 24], SHAWL, "he tied it under his chin", 7, 44, lambda t, k: W.BLUE if k % 3 == 0 else SHAWL); tube(w, [P(e * 40, -590, -400), P(e * 110, -720, -430), P(e * 90, -840, -440)], [26, 34, 38], SHAWL, "he tied it under his chin", 6, 42)
    ball(P(0, -572, -400), 44, ENGINE, "he tied it under his chin", 26, 13)
    for i in range(26):                                                       # and then there was another engine coming behind
        a = math.tau * i / 26; [fill(w, P(math.cos(a) * R, -770, math.sin(a) * R), P(0, 1, 0), P(-math.sin(a), 0, math.cos(a)), (24, 22, R * 0.225), W.BLUE, "there was another engine coming behind", 446, 1130) for R in (760, 880)]; fill(w, P(math.cos(a) * 820, -800, math.sin(a) * 820), UP, P(math.cos(a), 0, math.sin(a)), (54, 18, 220), ENGINE if i % 2 else TOAD, "there was another engine coming behind", 446, 1130)
    def engine(a, dom, tr, wh):
        q_ = lambda da, y, s=0: P(math.cos(a + da) * (820 + s), -740 + y, math.sin(a + da) * (820 + s))
        tube(w, [q_(-0.20, 130), q_(-0.06, 130), q_(0.10, 130), q_(0.22, 130)], [74, 78, 78, 74], dom, wh, 14, 46, lambda t, k: W.BLUE if int(t * 9) % 4 == 3 else dom); tube(w, [q_(0.17, 200), q_(0.17, 280), q_(0.17, 330)], [28, 30, 50], tr, wh, 9, 36, lambda t, k: W.BLUE if t > 0.8 else tr); ball(q_(0.02, 214), 38, tr, wh, 24, 12)
        for s in (-86, 86): [disc(q_(da, 62, s), P(math.cos(a), 0, math.sin(a)) * (1 if s > 0 else -1), 60, tr, wh, 28, 16, lambda t: W.BLUE if t < 0.4 else tr) for da in (-0.20, -0.02, 0.16)]
        [fill(w, q_(-0.30 - 0.0 * m, 90 + 66 * m, s), P(math.cos(a), 0, math.sin(a)), UP, (120, 18, 60), W.BLUE if m == 2 else tr, wh, 446, 1130) for m in range(4) for s in (-80, 80)]; [fill(w, q_(-0.30, 360, 70 * s), UP, P(math.cos(a), 0, math.sin(a)), (140, 20, 64), dom, wh, 446, 1130) for s in (-1, 0, 1)]; return q_
    q_ = engine(math.radians(-52), ENGINE, TOAD, "you wash my shirts and I will take you"); [ball(q_(0.17 - 0.14 * m, 390 + 40 * m, 30 * m), 34 + 8 * m, W.BLUE if m % 2 else SHAWL, "you wash my shirts and I will take you", 24, 12) for m in range(4)]
    q2 = engine(math.radians(-138), ENGINE, SHAWL, "it was full of policemen")
    for n in range(4): p = q2(-0.42 - 0.12 * n, 60 + 10 * (n % 2)); man(w, p, UP, W.unit(P(0.6, 0.2, -0.7)), SHAWL if n % 2 else TOAD, 1.25, ((1.0, 2.6), (1.1, 2.1)), 0.2, hat=ENGINE, part="they were all waving")
    [fill(w, q2(-0.42 - 0.12 * n + 0.03 * v, 26), UP, P(math.cos(math.radians(-138) - 0.42 - 0.12 * n), 0, math.sin(math.radians(-138) - 0.42 - 0.12 * n)), (22, 26, 150), W.BLUE if v == 0 else ENGINE, "they were all waving", 446, 1130) for n in range(4) for v in (-1, 0, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he tied it under his chin", "he had a cry", "he had got whiskers", "they were all waving", "it was full of policemen", "you wash my shirts and I will take you", "he was a toad")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "toad": eye([0, 60, -2000], [0, -30, 0], 76),
    "engine": eye([780, -260, -1550], [160, -260, 0], 72),
    "policemen": eye([-820, -220, -1500], [-180, -260, 0], 72),
}
PARTS = {"nucleus": "Washingline", "membrane": "Washing", "cytoplasm": ("Sock", "even"), "sky": "Longviaduct"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
