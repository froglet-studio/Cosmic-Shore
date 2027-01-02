"""You have got to be quick, he has got a hundred to do.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "yougotagoldonewithanangelonit"
SEED = 3888
NAME = "He Had to Touch Everybody and You Got a Coin on a Ribbon"
DESCRIPTION = "It is the king and he is touching people, that is what it is for. And if you had got a bad neck the king could make it better, he only had to put his hand on it. And they came from everywhere. And they stood in a queue all the way out of the door, and they knelt down, and he touched them on both cheeks. And somebody read a bit out. And then they went round again and he put a ribbon over their heads and there was a gold coin on it with an angel on. And he did nearly a hundred thousand of them. And some of them came back for another go because of the coin. And the next king but one said that it was silly, and he only did it once. And he said to the man, God give you better health, and more sense."
SUBJECT = "touching for the King's Evil, Charles II and scrofula, touch pieces gold angel coins on white ribbon, Banqueting House queue, William III more sense"
ORIGIN = {
    "maker": "a boy with a bad neck who has come a long way",
    "today": "keep still, he is only going to touch it",
    "needs": "a gold one with an angel on, do not lose it",
}
KING, QUEUE, GOLD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the king's hands and he has got to touch everybody
    for e in (-1, 1):
        for i in range(5):
            ph = (0.62, 0.36, 0.10, -0.16, -0.50)[i]; th = i == 4; pts = []
            for t in (0.0, 0.25, 0.5, 0.75, 1.0): a = math.radians(-14 + (70 if not th else 48) * t); pts.append(P(e * math.cos(a) * math.cos(ph), math.sin(ph) + 0.10 * t, -math.sin(a) * math.cos(ph) ) * (520 + 10 * math.sin(math.pi * t)))
            tube(w, pts, [66, 62, 58, 54, 40] if not th else [76, 70, 62, 54, 42], KING, "he had to touch everybody", 10, 54, lambda t, k: W.BLUE if t > 0.90 or 0.46 < t < 0.52 else KING)
        tube(w, [P(e * 505, 40, 90), P(e * 640, 10, 190), P(e * 790, -60, 260), P(e * 900, -180, 300)], [190, 160, 150, 172], KING, "he had to touch everybody", 15, 62, lambda t, k: GOLD if t > 0.62 and int(t * 30) % 2 else W.BLUE if 0.36 < t < 0.46 else QUEUE if t > 0.46 else KING)
        [fill(w, P(e * 700, -20, 220) + P(0.3 * e * math.cos(b) * 90, math.cos(b) * 200, math.sin(b) * 200), P(0, math.cos(b), math.sin(b)), P(0, -math.sin(b), math.cos(b)), (56, 11, 72), W.BLUE, "he had lace on", 446, 1130) for b in [math.tau * n / 17 for n in range(17)] if np.linalg.norm(P(e * 700, -20, 220)) < 1090]
    # there is a coin on a ribbon and it has got an angel on it
    for e in (-1, 1): [fill(w, q, W.unit(q), W.unit(P(-e * 0.6, -1, 0)), (44, 13, 61), W.BLUE, "you got a coin on a ribbon", 446, 1130) for t in [(j_ + 0.5) / 9 for j_ in range(9)] for q in [P(e * 330 * (1 - t) ** 0.8, 420 - 880 * t, 0) + P(0, 0, -math.sqrt(max(60 ** 2, 530 ** 2 - (330 * (1 - t) ** 0.8) ** 2 - (420 - 880 * t) ** 2)))] if np.linalg.norm(q) > 456]
    c = P(0, -590, -330); [fill(w, c + P(math.cos(b), math.sin(b), 0) * R, -Z, P(-math.sin(b), math.cos(b), 0), (34, 24, math.tau * max(R, 10) / k * 0.88), W.BLUE if R == 114 and n % 2 else GOLD, "it had got an angel on it", 446, 1130) for (R, k) in ((11, 3), (44, 8), (79, 13), (114, 18), (150, 24)) for n in range(k) for b in [math.tau * n / k]]
    [fill(w, c + P(0, 10 - 34 * m, -22), -Z, UP, (26 + 12 * m, 13, 30), KING, "it had got an angel on it", 446, 1130) for m in range(3)]; ball(c + P(0, 54, -26), P(17, 17, 13), KING, "it had got an angel on it", 13, 9); [fill(w, c + P(e * (28 + 21 * m), 24 + 17 * m, -22), -Z, W.unit(P(e, 0.9, 0)), (24, 13, 34), QUEUE, "it had got an angel on it", 446, 1130) for m in range(3) for e in (-1, 1)]
    # they are in a queue, and it goes all the way round and out of the door
    FY = -850
    for r in range(8): R = 60 + 94 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (88, 10, math.tau * R / k * 0.9), W.BLUE if (n + r) % 2 else GOLD if r % 3 == 0 else QUEUE if r % 3 == 1 else KING, "it was in a very grand room", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i in range(24): t = i / 23; a = math.radians(-64 - 400 * t); R = 330 + 290 * t; c = P(math.cos(a) * R, FY + 8, math.sin(a) * R - 90 * (1 - t)); f = W.unit(P(math.sin(a), 0, -math.cos(a))) * (1 if i else 1); C = QUEUE if i % 4 else GOLD; k = 0.8 + 0.25 * ((i * 0.618) % 1); (man(w, c, UP, f, C, k, ((0.5, 0.4), (0.5, 0.6)), 0.15, part="they came from everywhere and they stood in a queue"), hd(c + UP * 196 * k, 28, f, W.BLUE, C, "they came from everywhere and they stood in a queue", i % 3 == 0)) if np.linalg.norm(c) < 1095 else None
    # and this one is up on the top and he is having a rest in his crown
    for n in range(26): b = math.tau * n / 26; d = P(math.cos(b), 0, math.sin(b)); [fill(w, d * 330 + UP * (560 + 56 * m), d, UP, (math.tau * 330 / 26 * 0.9, 17, 52), W.BLUE if m == 0 and n % 2 else GOLD, "it was the king", 446, 1130) for m in range(2 + 2 * (n % 2 == 0) + (n % 4 == 0))]
    for i in range(4): b = math.pi * i / 4; d = P(math.cos(b), 0, math.sin(b)); [fill(w, d * 330 * math.cos(p_) + UP * (740 + 220 * math.sin(p_)), W.unit(d * math.cos(p_) + UP * math.sin(p_)), W.unit(-d * math.sin(p_) * 1.5 + UP * math.cos(p_)), (40, 15, 76), W.BLUE if j_ % 3 == 1 else GOLD, "it was the king", 446, 1130) for j_ in range(12) for p_ in [math.pi * (j_ + 0.5) / 12] if np.linalg.norm(d * 330 * math.cos(p_) + UP * (740 + 220 * math.sin(p_))) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you got a coin on a ribbon", "it had got an angel on it", "they came from everywhere and they stood in a queue", "he had lace on", "it was the king")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hands": eye([0, 150, -1950], [0, 0, 0], 66),
    "coin": eye([-250, -450, -1600], [0, -580, -330], 40),
    "crown": eye([900, 950, -1250], [0, 300, 0], 54),
}
PARTS = {"nucleus": "Druse", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Space", 4), ("WeaverBird", "Time", 4), ("Silverfish", "Mass", 5), ("Greyhound", "Charge", 4), ("Corgi", "Time", 4))]
HIVES = []
