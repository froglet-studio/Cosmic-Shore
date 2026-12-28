"""It is a baby and she has got hold of his foot.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheshouldhavedonehimtwice"
SEED = 3481
NAME = "She Did All of Him Except for the Bit That She Was Holding"
DESCRIPTION = "She was from the sea, and she had married a man, and it was not her idea. And she had a baby. And somebody told her that he was going to be the best one there was, and that it would not be for very long. So she thought about that. And there was a river, a long way down, and you were not supposed to go in it. And if you did then nothing could ever hurt you. So she took him down there in the night. And it was black, and it was freezing. And the boat man was looking the other way. And she got hold of him by the heel, and she put him in, upside down. And he went right under. And he did not like that at all. And he came up, and he was roaring. And she gave him a rub, and she tried it with a pin, and it bent. And she tried his ears and she tried his knees. And she was so pleased. And she wrapped him up and she went home. And he grew up, and he was the best one that there was. And they threw things at him, and they just fell off. And she never said. But she had thought of it, on the way back up the stairs. And she had looked at her hand. And it was dry in the middle."
SUBJECT = "Thetis dips the infant Achilles in the river Styx, holding him by the heel, which stays dry and is his one weak spot: Statius, Charon the ferryman, Peleus, the arrow of Paris at Troy."
ORIGIN = {
    "maker": "a lady from the sea, and it was not her idea",
    "today": "he is upside down and he is roaring",
    "needs": "somebody to do his foot as well",
}
MOTHER, BABY, RIVER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    B = np.array([540, 560, 520])                                              # she put him in, upside down
    rows(P(0, 0, 0), B, 72, 15, "she put him in, upside down", lambda q, m, i: MOTHER if q[1] > 0.52 else W.BLUE if (m * 5 + i * 3) % 19 == 0 or abs(q[1] - 0.52) < 0.07 else BABY, lambda q: not (q[2] < 0 and math.hypot(q[0] * 540, q[1] * 560) < 440) and np.linalg.norm(q * B) > 460)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 464, math.sin(a) * 458, -420), -Z, P(-math.sin(a), math.cos(a), 0), (46, 30, 58), W.BLUE if i % 2 else MOTHER, "she put him in, upside down", 446, 1130)
    tube(w, [P(-210, 520, 0), P(-260, 660, -20), P(-190, 800, -30), P(-150, 880, -30)], [130, 104, 78, 58], BABY, "she was holding him by the heel", 14, 50, lambda t, k: W.BLUE if 0.44 < t < 0.52 else BABY); tube(w, [P(-150, 900, -30), P(-130, 930, -120), P(-120, 900, -210)], [54, 46, 40], BABY, "she was holding him by the heel", 10, 40); [ball(P(-170 + 24 * v, 900 + 6 * v, -252 + 5 * v), 19, W.BLUE if v == 0 else BABY, "she was holding him by the heel", 13, 11) for v in range(4)]
    tube(w, [P(230, 510, 0), P(420, 620, -60), P(560, 520, -190), P(600, 420, -250)], [130, 110, 78, 56], BABY, "he was roaring", 14, 50, lambda t, k: W.BLUE if 0.44 < t < 0.5 else BABY); tube(w, [P(608, 400, -262), P(660, 420, -340), P(690, 470, -390)], [54, 46, 36], BABY, "he was roaring", 9, 40)
    tube(w, [P(-700, 780, 330), P(-520, 870, 160), P(-340, 930, 30)], [120, 100, 76], MOTHER, "she got hold of him", 13, 56, lambda t, k: W.BLUE if 0.5 < t < 0.62 else MOTHER); [tube(w, [P(-300, 930 - 38 * v, 0), P(-240, 950 - 38 * v, -100), P(-150, 950 - 38 * v, -128), P(-70, 930 - 38 * v, -90)], [24, 23, 21, 15], MOTHER, "she got hold of him", 7, 36, lambda t, k: W.BLUE if t > 0.86 else MOTHER) for v in range(4)]
    for g in (-1, 1): tube(w, [P(500 * g, -160, 0), P(720 * g, -90, -110), P(800 * g, 110, -220)], [92, 78, 56], BABY, "he did not like that at all", 12, 48, lambda t, k: W.BLUE if 0.5 < t < 0.58 else BABY); ball(P(815 * g, 180, -250), (64, 66, 56), BABY, "he did not like that at all", 28, 12); [ball(P((770 + 32 * v) * g, 246, -262), 20, W.BLUE if v == 1 else BABY, "he did not like that at all", 13, 11) for v in range(4)]
    hd = P(0, -740, -60); rows(hd, (230, 210, 220), 54, 15, "he was roaring", lambda q, m, i: W.BLUE if q[1] < -0.55 else BABY, lambda q: np.linalg.norm(hd + q * 220) < 1110); [ball(hd + P(84 * g, -10, -206), (34, 40, 18), W.BLUE, "he was roaring", 16, 13, lambda q: RIVER if math.hypot(q[0], q[1]) < 0.5 else W.BLUE) for g in (-1, 1)]; [fill(w, hd + P(math.cos(q) * 62, 104 + math.sin(q) * 44, -196), -Z, P(-math.sin(q), math.cos(q), 0), (24, 22, 40), MOTHER, "he was roaring", 446, 1130) for q in [math.tau * z / 10 for z in range(10)]]; [ball(hd + P(226 * g, 10, -10), 44, BABY, "he was roaring", 20, 12) for g in (-1, 1)]
    for r in range(7):                                                        # and it was black, and it was freezing
        R = 610 + 66 * r; k = round(math.tau * R / 92)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; p = P(math.cos(a) * R, -330 + 22 * math.cos(r * 1.8) + 0.42 * min(0, math.sin(a) * R + 0), math.sin(a) * R)
            if np.linalg.norm(p) > 1080 or (i * 5 + r) % 9 == 0 or (p[2] < 0 and abs(p[0]) < 330 - 20 * r): continue
            fill(w, p, P(0.3 * math.cos(a) * math.sin(r * 1.8), 1, -0.42 if p[2] < 0 else 0), P(-math.sin(a), 0, math.cos(a)), (60, 13, 86), W.BLUE if r % 3 == 1 and i % 2 else MOTHER if (i + r) % 8 == 0 else RIVER, "it was black, and it was freezing", 446, 1130)
    for n in range(15): a = math.tau * n / 15; tube(w, [P(math.cos(a) * 590, -330, math.sin(a) * 590), P(math.cos(a) * 690, -190 + 50 * (n % 3), math.sin(a) * 690), P(math.cos(a) * 770, -230, math.sin(a) * 770)], [26, 19, 9], RIVER, "it was black, and it was freezing", 5, 44, lambda t, k: W.BLUE if t > 0.7 else RIVER) if not (math.sin(a) < -0.3 and abs(math.cos(a)) < 0.6) else None
    bt = P(760, -330, 420); [fill(w, bt + P(70 * x, 40 * (abs(x) == 3) + 44 * m, 60 * g), P(0, -0.3, g), X, (42, 14, 66), W.BLUE if m else MOTHER, "the boat man was looking the other way", 446, 1130) for x in range(-3, 4) for g in (-1, 1) for m in (0, 1)]; man(w, bt + UP * 10, UP, W.unit(P(0.8, 0, 0.6)), RIVER, 1.7, ((1.0, 1.4), (1.0, 1.0)), 0.2, hat=W.BLUE, part="the boat man was looking the other way")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was holding him by the heel", "she got hold of him", "he was roaring", "he did not like that at all", "the boat man was looking the other way")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "baby": eye([0, 60, -1920], [0, 0, 0], 72),
    "heel": eye([-640, 960, -1240], [-120, 420, 0], 72),
    "face": eye([260, -720, -1500], [0, -560, 0], 62),
}
PARTS = {"nucleus": "Bud", "membrane": "Ducklings", "cytoplasm": ("Drop", "even"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cowfish", "Charge", 4), ("Puffin", "Charge", 4), ("Murex", "Space", 4), ("Eel", "Charge", 2), ("Minnow", "Time", 5))]
HIVES = []
