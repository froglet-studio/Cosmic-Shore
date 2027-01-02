"""It is a pigeon and he has got a letter.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "forheavenssakestopit"
SEED = 3389
NAME = "He Was the Last One in the Basket"
DESCRIPTION = "There were five hundred of them and they were down in a dip, and there were other people all the way round the top. And nobody knew where they were. And they had got some pigeons in a basket. So they wrote a letter on very thin paper, and they put it in a little tin on a pigeon's leg, and they let him go. And he did not get far. And then their own side started firing, and it was all landing on them, because nobody had told them. And there were two pigeons. And the man got one out, and he was shaking, and it flew off without a letter. So there was one. And they wrote, we are on the road, you are shooting at us, for heaven's sake stop it. And they threw him up, and he went and sat in a tree. And he had a wash. And they all shouted at him and they threw sticks, and somebody climbed up and shook the branch. And then he went. And everybody up at the top could see him, and they were all shooting at him, thousands of them. And they saw him come down. And they thought, well, that was that. And he got up again. And it was twenty five miles and he did it in twenty five minutes. And he fell in at his little door and the bell rang. And he had only got one eye, and the tin was hanging on by a bit of string, and so was the leg. And it stopped. And they made him a wooden leg, and the general came to see him off at the boat. And it turned out that he may have been a girl."
SUBJECT = "Cher Ami, homing pigeon of the Lost Battalion, Argonne Forest, October 1918: Major Whittlesey's message, wounded messenger bird with a missing leg, awarded the Croix de Guerre."
ORIGIN = {
    "maker": "two soldiers with a basket",
    "today": "nobody knows where they are",
    "needs": "it to stop",
}
SHOT, PIGEON, HILL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    up = W.unit(P(-0.10, 1, 0)); f = -Z; s = W.unit(np.cross(up, f)); s = X      # he was the last one in the basket
    for m in range(13):
        t = -0.94 + 1.88 * (m + 0.5) / 13; r = math.sqrt(1 - t * t) ** 0.8; k = max(8, round(math.tau * r * 500 / 74))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; o = up * math.sin(a) * 510 + s * math.cos(a) * 500; p = f * t * 560 + o * r; nv = f * t * 0.8 + up * math.sin(a) + s * math.cos(a)
            if t > 0.40 and math.hypot(p[0], p[1]) < 400: continue
            fill(w, p, nv, f, (math.tau * r * 505 / k * 0.95, 10, 90), W.BLUE if (m + (i % 2)) % 5 == 0 else PIGEON, "there was only him left", 446, 1130)
    hd = f * 250 + up * 730; g1 = W.unit(P(-0.85, -0.05, -0.5)); tube(w, [f * 190 + up * 430, f * 240 + up * 590, hd], [230, 160, 120], PIGEON, "there was only him left", 15, 50, lambda t, k: HILL if t > 0.35 and k % 2 else PIGEON); ball(hd, 128, PIGEON, "he had only got one eye", 40, 14); tube(w, [hd + g1 * 110, hd + g1 * 180 - up * 14, hd + g1 * 236 - up * 44], [38, 26, 10], SHOT, "he had only got one eye", 8, 32); ball(hd + g1 * 112 + up * 34, 34, W.BLUE, "he had only got one eye", 20, 11)
    s1 = W.unit(np.cross(UP, g1)); s1 = s1 if s1[2] < 0 else -s1; disc(hd + s1 * 124 + g1 * 30 + up * 20, s1, 44, SHOT, "he had only got one eye", 22, 14, lambda t: W.BLUE if t < 0.45 else SHOT); [fill(w, hd - s1 * 124 + g1 * 30 + up * 20, s1, up * q + g1, (22, 14, 84), W.BLUE, "he had only got one eye", 446, 1130) for q in (-1, 1)]
    for g in (-1, 1):                                                         # and he got up again
        for i in range(17):
            t = i / 16; b = s * g * (400 + 330 * t) + up * (330 + 250 * math.sin(math.pi * 0.8 * t)) - Z * (60 - 120 * t); L = 300 + 210 * math.sin(math.pi * (0.2 + 0.62 * t)); d = W.unit(s * g * (0.62 + 0.45 * t) - up * (0.95 - 0.75 * t) + Z * 0.12)
            for m in range(8):
                p = b + d * L * (m + 0.4) / 7.5
                if 452 < np.linalg.norm(p) < 1100: fill(w, p, P(0.15 * g, 0.25, -1), d, (74 - 3 * m, 10, L / 7.5 * 0.94), W.BLUE if m == 7 else HILL if m in (4, 5) else PIGEON, "and he got up again", 446, 1130)
    for q in range(-3, 4): [fill(w, -f * (430 + 40 * m) + s * q * (44 + 19 * m) - up * (330 + 62 * m), -Z, -up + s * 0.2 * q, (54 + 8 * m, 14, 60), W.BLUE if m == 5 else HILL if m == 4 else PIGEON, "and he got up again", 446, 1130) for m in range(6) if np.linalg.norm(-f * (430 + 40 * m) + s * q * (44 + 19 * m) - up * (330 + 62 * m)) < 1100]
    lg = -up * 500 + f * 160 - s * 130; tube(w, [lg, lg - up * 90 - f * 30, lg - up * 170 - f * 10], [46, 26, 20], SHOT, "it was hanging on by a bit of string", 8, 36); tn = lg - up * 240 - f * 20; tube(w, [tn + up * 56, tn, tn - up * 56], [34, 36, 34], SHOT, "it was hanging on by a bit of string", 10, 34, lambda t, k: W.BLUE if 0.3 < t < 0.7 else SHOT); [fill(w, tn - up * (76 + 26 * m) + f * 12 * m, s, up, (40, 9, 24), W.BLUE, "it was hanging on by a bit of string", 446, 1130) for m in range(3)]
    for n in range(34):                                                       # they were all shooting at him
        a = n * W.GOLDEN; r = 640 + 300 * ((n * 0.7549) % 1); b = P(math.cos(a) * r, -560 + 1050 * ((n * 0.5698) % 1), math.sin(a) * r * 0.9); d = W.unit(P(0, 260, 0) - b + P(120 * math.sin(n), 200, 0)); [fill(w, b + d * 46 * m, W.tangent_pair(d)[0], d, (24, 24, 40), W.BLUE if m == 0 else SHOT, "they were all shooting at him", 446, 1130) for m in range(4) if 520 < np.linalg.norm(b + d * 46 * m) < 1090]
    hy = lambda x, z: -900 + 330 * min(1, math.hypot(x, z * 1.05) / 900) ** 2.4 + 20 * math.sin(x * 0.02 + z * 0.013)      # they were down in a dip
    for x in range(-12, 13): [fill(w, P(x * 78, hy(x * 78, z * 78), z * 78), P(-0.9 * x / 12, 1, -0.9 * z / 12), X, (74, 9, 74), W.BLUE if (x * 2 + z * 3) % 6 == 0 else HILL, "they were down in a dip", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 78, hy(x * 78, z * 78), z * 78)) < 1105 and math.hypot(x, z) < 11.5]
    for n in range(14): c = P(-330 + 60 * (n % 7) + 34 * (n // 7), 0, -560 + 90 * (n // 7)); c[1] = hy(c[0], c[2]) + 12; man(w, c, UP, P(math.sin(n * 2), 0, -1), SHOT if n % 3 == 0 else HILL, 0.95, ((0.5, 1.4), (0.4, 1.35)) if n % 2 else ((0.4, 0.2), (0.6, 0.6)), 0.2, HILL, part="there were five hundred of them") if n not in (3, 10) else None
    bk = P(230, -870, -590); [fill(w, bk + UP * (26 + 44 * h) + P(math.cos(q) * 1.3, 0, math.sin(q)) * 80, P(math.cos(q), 0, math.sin(q)), UP, (52, 32, 41), W.BLUE if (h + i) % 3 == 0 else SHOT, "they had got some pigeons in a basket", 446, 1130) for h in range(3) for i, q in enumerate([math.tau * z / 11 for z in range(11)])]; [fill(w, bk + P(-90 + 44 * m, 200 + 30 * m, 40), P(0.4, -0.6, -0.4), X, (42, 14, 90), SHOT, "they had got some pigeons in a basket", 446, 1130) for m in range(3)]
    for n in range(16): a = math.radians(-200 + 220 * n / 15); r = 880; x, z = math.cos(a) * r, -math.sin(a) * r * 0.95; b = P(x, hy(x, z) + 10, z); rod(b, b + UP * 170, 26, SHOT if n % 2 else HILL, "there were other people all the way round the top", 46) if np.linalg.norm(b + UP * 170) < 1090 else None; [rod(b + UP * (90 + 40 * q), b + UP * (140 + 40 * q) + P(math.cos(n + q * 2), 0, math.sin(n + q * 2)) * 70, 14, HILL, "there were other people all the way round the top", 36) for q in range(2) if np.linalg.norm(b + UP * 200) < 1060]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was hanging on by a bit of string", "there were five hundred of them", "he had only got one eye", "limb", "they had got some pigeons in a basket", "there was only him left", "and he got up again")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dip": eye([-60, -440, -1600], [0, -680, 0], 62),
    "eye": eye([-1140, 460, -1060], [-260, 160, 0], 80),
    "side": eye([1140, 260, -920], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Baretrees", "cytoplasm": ("Envelope", "even"), "sky": "Thelastoneup"}
FLORA = [
    {"species": "SpiderLily", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Mass", 2), ("Manatee", "Space", 2), ("Cygnus", "Charge", 4), ("Egret", "Time", 4), ("Catfish", "Time", 4))]
HIVES = []
