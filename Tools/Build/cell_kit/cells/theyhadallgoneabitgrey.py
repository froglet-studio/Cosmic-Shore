"""It is a nut and she is in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadallgoneabitgrey"
SEED = 3371
NAME = "He Is Carrying Her in His Feet"
DESCRIPTION = "There was a lady who looked after some apples. And if you were a god and you felt a bit old, then you had one, and you were fine again. And nobody thought about it. And one of them had got himself stuck to an eagle, and it was his own fault, and the eagle said, I will let you off if you get me the lady. And it was not an eagle, it was a giant. And so he said to her, I have seen some apples in the wood just like yours, bring yours and we can see. And she went out of the gate, with her basket. And there was a big shadow. And in a week they were all sat about. One of them could not hear. And one had got a stick, and the one with the hammer could not pick it up. And they said, who was the last person to see her. And they all looked at him. And he said, alright. So he borrowed a coat, and it was made of feathers, and he was a hawk. And the giant was out fishing. And she was on her own in a big cold house. And he said some words, and he turned her into a nut, and he got the nut in his feet, and he went. And the giant came home. And he put his eagle on. And you could hear him coming, it was like a storm. And all of the old gods had come out on the wall, and they were holding each other up, and they had got a heap of shavings. And they said, not yet. Not yet. And the hawk went over. And they said, now."
SUBJECT = "Idun and the apples of youth, Norse myth: Loki as a falcon carries the goddess Idunn as a nut, chased by the giant Thiazi in eagle shape, the gods grow old, wood shavings set on fire at the wall of Asgard."
ORIGIN = {
    "maker": "a lady who looks after some apples",
    "today": "there is something big coming up behind",
    "needs": "to get over the wall",
}
HAWK, FIRE, OLD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for h in range(7):                                                        # it is a nut and she is in it
        el = math.radians(-86 + 15 * h); R = 520 * math.cos(el); y = 545 * math.sin(el); k = max(6, round(math.tau * R / 76)); [fill(w, P(math.cos(a) * R, y + 16 * math.sin(a * 5) * (h == 6), math.sin(a) * R), P(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)), P(-math.sin(a), 0, math.cos(a)), (128, 30, math.tau * R / k * 0.93), W.BLUE if h == 6 else FIRE if (i * 3 + h) % 7 else OLD, "it is a nut", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)])]
    for g in (-1, 1):                                                         # he got the nut in his feet
        for q in range(3): a = math.radians(90 + g * (22 + 0) + 0) ; e = P(g * (150 + 110 * (q - 1) * 0.6), 0, (-1, 0, 1)[q] * 1.0); tube(w, [P(g * 170, 590, 0), P(g * (250 + 60 * (q == 1)), 500, (q - 1) * 230), P(g * (400 + 60 * (q == 1)), 330, (q - 1) * 330), P(g * (440 + 70 * (q == 1)), 190, (q - 1) * 350)], [46, 40, 32, 18], OLD, "in his feet", 8, 44, lambda t, k: W.BLUE if t > 0.85 else OLD)
    tube(w, [P(0, 640, 420), P(0, 690, 220), P(0, 720, 0), P(0, 680, -200), P(0, 590, -350)], [90, 150, 176, 150, 104], HAWK, "he was a hawk", 17, 58, lambda t, k: W.BLUE if k % 4 == 1 else HAWK)
    hd = P(0, 545, -470); ball(hd, 116, HAWK, "he was a hawk", 40, 14, lambda q: W.BLUE if q[1] < -0.5 else HAWK); tube(w, [hd - Z * 90, hd + P(0, -26, -160), hd + P(0, -84, -190)], [54, 36, 14], FIRE, "he was a hawk", 8, 34, lambda t, k: FIRE); [ball(hd + P(g * 78, 34, -76), 26, FIRE, "he was a hawk", 17, 12) for g in (-1, 1)]
    for g in (-1, 1):                                                         # he borrowed a coat and it was made of feathers
        for i in range(15):
            t = i / 14; b = P(g * (170 + 600 * t), 700 + 60 * math.sin(math.pi * t) - 190 * t * t, -150 + 60 * t); L = 330 + 330 * math.sin(math.pi * (0.25 + 0.6 * t)); d = W.unit(P(g * (0.62 - 0.1 * t), -0.55 - 0.5 * t, 0.42 - 0.45 * t))
            for m in range(9):
                p = b + d * L * (m + 0.4) / 8.5
                if 455 < np.linalg.norm(p) < 1105: fill(w, p, P(0.15 * g, 0.35, -1), d, (74 - 3 * m, 15, L / 8.5 * 0.93), W.BLUE if m == 7 or m == 0 else OLD if m == 4 else HAWK, "it was made of feathers", 446, 1130)
            fill(w, b + UP * 26, UP, P(g, -0.6 * t, 0), (66, 40, 60), HAWK, "it was made of feathers", 446, 1130)
    for q in range(-2, 3): [fill(w, P(q * (44 + 16 * m), 640 - 26 * m, 480 + 74 * m), P(0, 1, 0.3), P(q * 0.2, -0.3, 1), (50 + 10 * m, 15, 70), W.BLUE if m == 4 else HAWK, "it was made of feathers", 446, 1130) for m in range(6) if np.linalg.norm(P(q * (44 + 16 * m), 640 - 26 * m, 480 + 74 * m)) < 1090]
    for x in range(-10, 11):                                                  # all of the old gods had come out on the wall
        for h in range(4): p = P(x * 88 + 44 * (h % 2), -930 + 62 * h, -330 - 0.0004 * (x * 88) ** 2 * -1); fill(w, p, -Z, X, (83, 60, 58), W.BLUE if (x * 3 + h * 5) % 8 == 0 else OLD, "out on the wall", 446, 1130) if np.linalg.norm(p) < 1105 else None
        [fill(w, P(x * 88, -712, -330 + 78 * z), UP, X, (83, 22, 74), W.BLUE if (x + z) % 3 == 0 else OLD, "out on the wall", 446, 1130) for z in range(4) if np.linalg.norm(P(x * 88, -712, -330 + 78 * z)) < 1100]; fill(w, P(x * 88, -664, -350), -Z, UP, (50, 40, 66), W.BLUE if x % 4 == 0 else HAWK, "out on the wall", 446, 1130) if x % 2 and np.linalg.norm(P(x * 88, -664, -350)) < 1100 else None
    for n in range(8):                                                        # and they had all gone a bit grey
        x = -640 + 175 * n + (90 if n > 3 else -30); c = P(x, -700, -240); lean = 0.25 * math.sin(n * 2)
        if abs(x) > 830: continue
        man(w, c, W.unit(UP + X * lean), P(-x / 900, 0, -1), (OLD, HAWK)[n % 2], 1.2, ((0.9, 0.2), (0.5, 0.1)), 0.1, part="holding each other up"); hd = c + W.unit(UP + X * lean) * 218; [fill(w, hd + P(q * 17, -36 - 30 * m, -46 - 4 * m), -Z, UP, (16, 13, 28), W.BLUE, "they had all gone a bit grey", 446, 1130) for q in (-1, 0, 1) for m in range(3 - abs(q))]; rod(c + P(60, 0, -60), c + P(66, 160, -60), 14, FIRE, "holding each other up", 40)
    for i in range(26): a = i * W.GOLDEN; r = 150 * math.sqrt((i + 0.5) / 26); p = P(60 + math.cos(a) * r, -900 + 80 * (1 - r / 150), -560 + math.sin(a) * r); fill(w, p, P(math.cos(i), 1, math.sin(i)), P(math.sin(i), 0.3, math.cos(i)), (24, 12, 74), HAWK if i % 3 else W.BLUE, "a heap of shavings", 446, 1130)
    for i in range(9): a = math.tau * i / 9; e = P(math.cos(a), 0, math.sin(a)); b = P(60, -840, -560) + e * 76; tube(w, [b, b + e * 24 + UP * 110, b - e * 20 + UP * 210, b - e * 40 + UP * (270 + 50 * (i % 3))], [30, 36, 24, 10], FIRE, "and they said now", 5, 40, lambda t, k: W.BLUE if k == 0 else FIRE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had all gone a bit grey", "holding each other up", "limb", "and they said now", "in his feet", "he was a hawk", "it was made of feathers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gods": eye([-60, -420, -1520], [0, -640, 0], 62),
    "hawk": eye([640, 660, -1240], [0, 330, 0], 84),
    "side": eye([1160, 0, -900], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Acorns", "membrane": "Plumage", "cytoplasm": ("Apple", "even"), "sky": "Cloudtops"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 6), ("Lantern", "Charge", 3))]
HIVES = []
