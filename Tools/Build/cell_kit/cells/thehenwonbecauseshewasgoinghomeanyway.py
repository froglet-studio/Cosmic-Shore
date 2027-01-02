"""On your marks. No, that way. THAT way. She is having a sit.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "thehenwonbecauseshewasgoinghomeanyway"
SEED = 4118
NAME = "They Are Not Allowed to Fly and Nobody Has Told Them"
DESCRIPTION = "It is a race and it is for hens, and it is the world one. And there is a lane drawn on the car park of a pub, and it is twenty yards, and the hens go at one end, and everybody shouts at the other end. And one of the hens has gone to talk to a lady. And one of them has found a chip. And one of them is asleep. And you are not allowed to touch them, and you are not allowed to push them, and you can shake a box of corn, and you can sing. And there was a boy and he had trained his for a whole year, she had a little weight on each leg, and she went the wrong way. And there was an old man and he had brought his in a hat. And he did not do anything. And he sat down at the end with a cup of tea. And she looked at him, and she came running, with her skirt up, as fast as anything. And everybody said, how did you do it? And he said, it is her tea time. And there was a cup, and she sat in it. And she laid an egg."
SUBJECT = "World Hen Racing Championship, Barley Mow pub, Bonsall Derbyshire"
ORIGIN = {
    "maker": "the hen, she is going home, it is tea time",
    "today": "buk, buk, buk, BUKAAAK, clap, clap",
    "needs": "a map for the hens, and a smaller cup",
}
HEN, LANE, CROWD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the hen, she has won, she is round the core, the core is the cup, and that is her tail, it is up
    PH = "that is the hen and she is going home for her tea"; FY = -800; c0 = P(40, 40, 60)
    for (j, d) in enumerate(W.fibonacci(420)):
        R = 600 + 60 * max(0, -d[0]) + 40 * max(0, d[1]) * abs(d[0]); q = c0 + d * P(R, 575, 590)
        if d[2] < -0.70 or d[1] > 0.80 or np.linalg.norm(q) < 508 or np.linalg.norm(q) > 1090: continue
        al = W.unit(P(1, -0.35, 0) - d * float(np.dot(P(1, -0.35, 0), d)))
        fill(w, q, W.unit(d + al * 0.22), al, (74, 13, 100), W.BLUE if j % 13 == 0 else LANE if d[0] > 0.2 and j % 4 == 0 else HEN, PH, 446, 1130)
    tube(w, [P(-430, 400, -60), P(-560, 560, -80), P(-610, 700, -100)], [150, 118, 100], HEN, PH, 11, 82, lambda t, k: W.BLUE if k % 5 == 0 else HEN, th=13); h = P(-640, 800, -130); ball(h, P(122, 112, 104), HEN, PH, 34, 14)
    fill(w, h + P(-30, 26, -118), W.unit(P(-0.3, 0, -1)), UP, (56, 13, 56), W.BLUE, PH, 446, 1130); fill(w, h + P(-32, 24, -142), W.unit(P(-0.3, 0, -1)), UP, (24, 12, 26), CROWD, PH, 446, 1130); [fill(w, h + P(-134 - 24 * g, -10 - 8 * g, -14), Z, X, (48 - 20 * g, 40 - 16 * g, 34), LANE, PH, 446, 1130) for g in range(2)]
    [fill(w, h + P(-60 + 48 * g, 128 + 22 * math.sin(1.1 * g), 0), Z, UP, (42, 20, 74), LANE, "and that is her hat and it is part of her", 446, 1130) for g in range(4)]; [fill(w, h + P(-104, -84 - 44 * g, -40), -Z, UP, (34, 14, 40), LANE, "and that is her hat and it is part of her", 446, 1130) for g in range(2)]
    for n in range(7): a = math.radians(14 + 15 * n); d = P(math.cos(a), math.sin(a), 0); [fill(w, P(480, 260, 40) + d * (120 + 92 * g) + Z * (22 if n % 2 else -22), W.unit(P(0, 0, -1) + d * 0.1), d, (76 - 5 * g, 13, 88), W.BLUE if g == 3 else HEN if n % 2 else CROWD, "that is her tail and she is holding it up", 446, 1130) for g in range(5) if 508 < np.linalg.norm(P(480, 260, 40) + d * (120 + 92 * g)) < 1085]
    for (x, z) in ((-170, -330), (210, 330)): [fill(w, P(x + 10 * g, -560 - 64 * g, z), Z, UP, (36, 36, 60), LANE, "and those are her feet and they are very quick", 446, 1130) for g in range(3)]; [fill(w, P(x - 70 * math.cos(b), -770, z + 70 * math.sin(b)), UP, P(-math.cos(b), 0, math.sin(b)), (28, 24, 78), LANE, "and those are her feet and they are very quick", 446, 1130) for b in (-0.6, 0, 0.6, math.pi)]
    # those are the other hens, that one has found a chip, that one is asleep, and that is the old man with his tea
    PO = "those are the other ones and that one has found a chip"
    for (i, (x, z, s_)) in enumerate(((-60, -790, 1), (210, -740, -1), (440, -640, 1), (-330, -740, -1))):
        c = P(x, FY + 80, z); ball(c, P(74, 56, 52), CROWD if i % 2 else HEN, PO, 20, 12); g = c + P(s_ * 72, 74 if i != 1 else -20, 0); ball(g, P(30, 30, 28), CROWD if i % 2 else HEN, PO, 14, 11); fill(w, g + P(s_ * 40, -4, 0), Z, X, (18, 16, 30), W.BLUE, PO, 446, 1130); fill(w, g + UP * 40, Z, X, (26, 14, 38), LANE, PO, 446, 1130); [fill(w, c + P(-s_ * (74 + 22 * m), 36 + 26 * m, 0), Z, W.unit(P(-s_ * 0.6, 1, 0)), (38, 16, 46), W.BLUE if m else LANE, PO, 446, 1130) for m in range(2)]
    PM = "that is the old man and he has not done anything"; c = P(-610, FY + 80, -470); f = W.unit(P(0.7, 0, -0.6)); sit(w, c, f, LANE, 2.1, ((0.9, 1.5), (0.6, 0.8)), PM); hd(c + UP * 256, 57, f, W.BLUE, CROWD, PM, False); [fill(w, c + UP * (314 + 22 * g), UP, X, (130 - 60 * g, 19, 130 - 60 * g), CROWD, PM, 446, 1130) for g in range(2)]; [fill(w, c + f * 150 + P(math.cos(b) * 30, 190, math.sin(b) * 30), P(math.cos(b), 0, math.sin(b)), UP, (30, 11, 52), W.BLUE, PM, 446, 1130) for n in range(6) for b in [math.tau * n / 6]]

    for i in range(17):
        a = math.radians(-24 + (162 - (-24)) * i / max(1, 17 - 1)); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (CROWD, LANE, CROWD, HEN)[i % len((CROWD, LANE, CROWD, HEN))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.35, ((0.7, 2.6), (0.5, 2.5)), 0.15, part="and those are all the people and they are shouting come on"); hd(c + UP * 1.35 * 196, 27 * 1.35, W.unit(f + UP * 0.3), W.BLUE, (CROWD, LANE, CROWD, HEN)[(i + 1) % len((CROWD, LANE, CROWD, HEN))], "and those are all the people and they are shouting come on", i % 3 == 0)

    floors.lay(w, "sunflower", FY - 6, "that is the lane and she is in the wrong one", CROWD, LANE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the other ones and that one has found a chip", "that is the old man and he has not done anything", "and those are her feet and they are very quick")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hen": eye([-60, 160, -1950], [0, 90, 0], 92),
    "others": eye([60, -330, -1950], [40, -660, -720], 46),
    "old man": eye([-700, -250, -1850], [-560, -600, -480], 40),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Birdcages", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kangaroo", "Time", 2), ("Myrmecobius", "Charge", 4), ("Zebra", "Space", 2), ("Panda", "Mass", 2), ("ViolinBeetle", "Charge", 4))]
HIVES = []
