"""It is a cow and it has got its pyjamas on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadmadethemherself"
SEED = 3467
NAME = "You Do Not Often See One of Those in a Vest"
DESCRIPTION = "There was an old lady, and she had got a cow, and she loved it like a daughter. And you could not go and see her without hearing about the milk. And everybody in the town knew the cow, and they said good morning to it. And one day it fell in the lime pit. And it made such a noise that they heard it and they got it out. But all of its hair had come off. And it stood there and it was bare. And it was cold, and it looked very sorry for itself. And some people wanted to laugh, and they did not like to. And she cried. And she thought that she would try it in a bath of oil. And she asked the captain, because he was a man and he might know. And he said, get her a flannel waistcoat, ma'am, and flannel drawers, if you want to keep her alive. But my advice is, kill the poor thing at once. And he thought that was the end of it. And she dried her eyes, and she said thank you very much. And she got some grey flannel, and she sat up. And then everybody was looking out of the window. And there was the cow, going down the road to the field, in its flannels. And nobody has ever heard of it anywhere else."
SUBJECT = "Cranford by Elizabeth Gaskell, 1851: Miss Betsy Barker's Alderney cow falls into a lime-pit, loses its hair, and goes to pasture in dark grey flannel waistcoat and drawers on Captain Brown's advice, with Miss Matty and Miss Deborah Jenkyns."
ORIGIN = {
    "maker": "the lime pit, it was very sorry",
    "today": "she has just gone out of the gate in them",
    "needs": "it to be cold enough for the hat as well",
}
COW, FLANNEL, LADIES = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    B = np.array([660, 500, 500])                                              # she got some grey flannel, and she sat up
    rows(P(-40, 0, 0), B, 78, 17, "in its flannels", lambda q, m, i: W.BLUE if m % 4 == 3 or abs(q[1] + 0.05) < 0.04 else COW if abs(q[0]) > 0.9 else FLANNEL, lambda q: not (q[2] < 0 and math.hypot(q[0] * 660 - 40, q[1] * 500) < 436) and np.linalg.norm(P(-40, 0, 0) + q * B) > 460)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 462, math.sin(a) * 456, -440 + 80 * abs(math.cos(a)) ** 3 + 80 * abs(math.sin(a)) ** 3), -Z, P(-math.sin(a), math.cos(a), 0), (50, 34, 58), W.BLUE if i % 2 else LADIES, "in its flannels", 446, 1130)
    for m in range(6): x = -560 + 214 * m; y = math.sqrt(max(0, 1 - ((x + 40) / 660) ** 2)) * 500 + 20; disc(P(x, y * 0.96, -110), P((x + 40) / 900, 1, -0.4), 42, LADIES if m % 2 else W.BLUE, "she had sewn the buttons on", 24, 18) if np.linalg.norm(P(x, y, -110)) > 470 else None
    nk = [P(500, 180, 0), P(650, 330, 0), P(740, 430, 0)]; tube(w, nk, [250, 190, 160], FLANNEL, "in its flannels", 18, 62, lambda t, k: W.BLUE if 0.35 < t < 0.5 else FLANNEL); [fill(w, P(700, 400, 0) + P(0.75 * math.cos(q) * -150, 0.66 * math.cos(q) * 190, math.sin(q) * 196), P(-0.75 * math.cos(q), 0.66 * math.cos(q), math.sin(q)), P(0.66, 0.75, 0), (58, 40, 50), W.BLUE if i % 2 else LADIES, "in its flannels", 446, 1130) for i, q in enumerate([math.tau * z / 20 for z in range(20)]) if np.linalg.norm(P(700, 400, 0) + P(0.75 * math.cos(q) * -150, 0.66 * math.cos(q) * 190, math.sin(q) * 196)) < 1080]
    tube(w, [P(720, 540, 0), P(810, 460, 0), P(890, 350, 0), P(930, 280, 0)], [128, 124, 100, 92], COW, "it was very sorry for itself", 15, 46, lambda t, k: W.BLUE if t > 0.8 else COW); ball(P(690, 560, 0), (110, 104, 120), COW, "it was very sorry for itself", 38, 14, lambda q: W.BLUE if q[0] > 0.5 and abs(q[2]) < 0.3 else COW); [ball(P(780, 560, 116 * g), 25, W.BLUE, "it was very sorry for itself", 14, 13) for g in (-1, 1)]; [ball(P(960, 300, 34 * g), 13, LADIES, "it was very sorry for itself", 11, 10) for g in (-1, 1)]
    for g in (-1, 1): tube(w, [P(670, 640, 60 * g), P(690, 720, 120 * g), P(740, 800, 110 * g)], [28, 21, 9], W.BLUE, "it was very sorry for itself", 6, 38); [fill(w, P(630 - 10 * m, 590 - 14 * m, (150 + 40 * m) * g), P(0, 0.5, 0.2 * g), P(0, -0.3, g), (64 - 10 * m, 14, 44), COW if m != 1 else W.BLUE, "it was very sorry for itself", 446, 1130) for m in range(3)]
    for x, d, z in ((-430, -40, -220), (-370, 50, 220), (330, 60, -220), (390, -30, 220)): tube(w, [P(x, -360, z), P(x + d, -540, z), P(x + d * 1.5, -700, z), P(x + d * 1.5, -760, z)], [140, 104, 88, 96], FLANNEL, "and flannel drawers", 13, 56, lambda t, k: W.BLUE if t > 0.82 or k % 6 == 0 else FLANNEL); tube(w, [P(x + d * 1.5, -780, z), P(x + d * 1.5, -860, z), P(x + d * 1.5, -905, z)], [46, 44, 62], COW, "and flannel drawers", 8, 44, lambda t, k: W.BLUE if t > 0.75 else COW)
    ball(P(-150, -560, 0), (130, 84, 110), COW, "you could not go and see her without hearing about the milk", 38, 13); [rod(P(-150 + 60 * a, -630, 50 * b), P(-150 + 66 * a, -690, 54 * b), 26, LADIES, "you could not go and see her without hearing about the milk") for a in (-1, 1) for b in (-1, 1)]
    tube(w, [P(-690, 180, 0), P(-800, 190, 0), P(-850, 20, 0), P(-840, -220, 0)], [40, 34, 26, 22], COW, "it had got its tail out", 7, 50); ball(P(-838, -290, 0), (44, 76, 44), W.BLUE, "it had got its tail out", 27, 13)
    ms = P(-560, -900, -500); f = W.unit(P(0.8, 0, -0.5)); man(w, ms, UP, f, LADIES, 2.3, ((1.2, 1.4), (1.0, 1.0)), 0.2, part="she loved it like a daughter"); [fill(w, ms + P(math.cos(q) * (70 + 24 * m), 200 - 60 * m, math.sin(q) * (70 + 24 * m)), P(math.cos(q), 0.4, math.sin(q)), UP, (50 + 14 * m, 12, 56), W.BLUE if (i + m) % 4 == 0 else LADIES, "she loved it like a daughter", 446, 1130) for m in range(3) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]; [fill(w, ms + UP * 440 + P(math.cos(q) * 62, 14 * math.sin(q), math.sin(q) * 62) - f * 6, P(math.cos(q), 0.8, math.sin(q)), UP, (40, 12, 60), W.BLUE, "she loved it like a daughter", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]]
    cp = P(620, -900, -440); man(w, cp, UP, W.unit(P(-0.9, 0, -0.4)), LADIES, 1.9, ((1.0, 1.9), (0.7, 0.9)), 0.4, hat=COW, part="he thought that was the end of it")
    for n in range(7): a = math.radians(15 + 25 * n); c = P(math.cos(a) * 900, -520, math.sin(a) * 700 + 60); s_ = P(-math.sin(a), 0, math.cos(a)); n_ = P(-math.cos(a), 0, -math.sin(a)); [fill(w, c + s_ * 72 * x + UP * 76 * h, n_, UP, (68, 20, 72), W.BLUE if (x == 0 and h == 1) else LADIES if (n + h) % 2 else COW, "everybody was looking out of the window", 446, 1130) for x in (-1, 0, 1) for h in range(-3, 3) if np.linalg.norm(c + s_ * 72 * x + UP * 76 * h) < 1090]; [fill(w, c + UP * (244 + 30 * abs(x) * -1) + s_ * 62 * x, n_, s_ - UP * 0.5 * x, (30, 90, 84), W.BLUE, "everybody was looking out of the window", 446, 1130) for x in (-1, 0, 1) if np.linalg.norm(c + UP * 244) < 1090]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 12, 83), W.BLUE if (x + z * 2) % 5 == 0 else FLANNEL if (x + z) % 2 else COW, "going down the road to the field", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was very sorry for itself", "she had sewn the buttons on", "she loved it like a daughter", "you could not go and see her without hearing about the milk", "and flannel drawers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cow": eye([180, 140, -1840], [100, 0, 0], 68),
    "face": eye([1300, 420, -1040], [260, 140, 0], 76),
    "lady": eye([-700, -480, -1560], [-140, -300, 0], 72),
}
PARTS = {"nucleus": "Cattle", "membrane": "Sunflowers", "cytoplasm": ("Button", "even"), "sky": "Didyouhearthat"}
FLORA = [
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("LeafInsect", "Mass", 4), ("Spirobranchus", "Space", 4), ("OrchidMantis", "Charge", 4), ("Alucita", "Mass", 4))]
HIVES = []
