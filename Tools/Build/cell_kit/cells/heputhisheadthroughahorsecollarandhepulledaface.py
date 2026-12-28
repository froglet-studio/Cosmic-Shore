"""That is not a face. Oh. That IS a face. That is just his face.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heputhisheadthroughahorsecollarandhepulledaface"
SEED = 4046
NAME = "He Took His Teeth Out Specially and He Swallowed His Nose"
DESCRIPTION = "It is a collar and it is for a horse, and there is a man in it and he has got his bottom lip over his nose. And it is a competition and you have to pull the worst face in the world. And the fair is seven hundred and fifty years old, and it was about crab apples, and there is a man on a cart and he throws apples at everybody. And they are sour, and somebody ate one and pulled a face, and that is what it is for. And you have to put your head through the collar, it is the rule. And you may not use your hands. And if you have not got any teeth it is much better. And there was one man and he had them all pulled out on purpose, and he won it four times. And there is a cup. And there is one for ladies. And there is a greasy pole on the same day, and it has got some ribbon at the top now, it used to be a leg of mutton. And there was once a man who won it and he had only come to watch."
SUBJECT = "World Gurning Championship, Egremont Crab Fair, Cumbria, horse collar, Peter Jackman"
ORIGIN = {
    "maker": "the back of the horse, they had to take it off him",
    "today": "no hands, no HANDS, put your lip up, that is it, hold it",
    "needs": "a face like that all the time, or some teeth",
}
COLLAR, FACE, FAIR = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the collar, it is for a horse, it is like a big drop, and the core has got its face through it
    PC = "it is a horse's collar and you have to put your head through"; FY = -800
    def rim(t): b = math.tau * t; return P(math.sin(b) * (625 - 90 * math.cos(b)), 60 + 690 * math.cos(b) + (110 if math.cos(b) > 0.93 else 0), -60)
    for n in range(46):
        t = (n + 0.5) / 46; c = rim(t); d = W.unit(rim(t + 0.004) - rim(t - 0.004)); o = W.unit(np.cross(d, Z)); o = o if float(np.dot(o, c)) > 0 else -o
        for k in range(9): b = math.tau * (k + 0.5 * (n % 2)) / 9; e_ = o * math.cos(b) * 88 + Z * math.sin(b) * 112; q = c + e_; fill(w, q, W.unit(o * math.cos(b) + Z * math.sin(b) * 0.8), d, (62, 9, 82), W.BLUE if (k + n) % 9 == 0 else FAIR if n % 8 == 0 else COLLAR, PC, 446, 1130) if 505 < np.linalg.norm(q) < 1085 else None
    for e in (-1, 1): tube(w, [P(e * 150, 830, -170), P(e * 210, 930, -170), P(e * 330, 985, -170)], [34, 26, 18], FACE, "those are the brass bits and he polished them", 6, 56, lambda t, k: W.BLUE if k % 3 == 0 else FACE, th=11)
    # and that is his face, he has got his bottom lip over his nose, and his eyes have gone two different ways
    PF = "he has got his bottom lip right over his nose"
    for g in range(3):
        for i in range(9 - g): a = math.radians(-64 + 128 * (i + 0.5) / (9 - g)); q = P(math.sin(a) * 330, -230 + 120 * math.cos(a) + 62 * g, -470 - 38 * math.cos(a) - 22 * g); fill(w, q, W.unit(P(math.sin(a) * 0.6, 0.35 * g - 0.4, -1)), W.unit(P(math.cos(a), -0.36 * math.sin(a), 0.3 * math.sin(a))), (60, 24, 72), W.BLUE if g == 2 and i % 2 else FACE, PF, 446, 1130)
    ball(P(0, 60, -545), P(70, 66, 52), FACE, PF, 26, 15, lambda d: W.BLUE if d[1] > 0.6 else FACE)
    for (x, y, r, dx, dy) in ((-170, 200, 74, 22, 20), (180, 230, 54, -16, -20)): ball(P(x, y, -500), P(r, r * 0.86, 30), W.BLUE, PF, 24, 14); ball(P(x + dx, y + dy, -534), P(r * 0.36, r * 0.36, 14), COLLAR, PF, 10, 12)
    [fill(w, P(e * (90 + 62 * g), 330 + (26 * g if e > 0 else -10 * g), -480 + 16 * g), W.unit(P(0, 0.3, -1)), W.unit(P(1, 0.3 if e > 0 else 0.15, 0)), (40, 26, 60), FAIR, PF, 446, 1130) for e in (-1, 1) for g in range(4)]
    # that is the cart and the man on it throws apples, and that is the greasy pole with the ribbon on top
    PA = "he is on a cart and he throws apples at everybody"
    for i in range(5):
        for j in range(4): fill(w, P(-660 + 74 * i, FY + 120, -560 + 74 * j), UP, X, (69, 14, 69), W.BLUE if (i + j) % 4 == 0 else COLLAR, PA, 446, 1130)
    for e in (0, 1): disc(P(-600 + 180 * e, FY + 86, -610), -Z, 74, COLLAR, PA, 28, 14, lambda t: W.BLUE if t < 0.35 else COLLAR)
    c = P(-600, FY + 134, -500); f = W.unit(P(0.5, 0, -0.8)); man(w, c, UP, f, FAIR, 1.5, ((0.7, 2.0), (0.5, 0.8)), 0.2, part=PA); hd(c + UP * 294, 41, f, W.BLUE, COLLAR, PA, False)
    for i in range(16): t = (i + 0.5) / 16; b = i * W.GOLDEN; q = c + P(100, 330, -60) + P(620 * t + 60 * math.sin(b), 240 * math.sin(math.pi * t) - 260 * t * t + 40 * math.cos(b), -170 * t + 90 * math.sin(2 * b)); ball(q, P(25, 24, 25), FAIR if i % 3 else FACE, "they are crab apples and they are ever so sour", 10, 11) if 520 < np.linalg.norm(q) < 1080 else None
    px, pz = 640, -420; [fill(w, q, P(math.cos(b), 0, math.sin(b)), UP, (38, 12, 79), W.BLUE if (m + n) % 5 == 0 else FAIR, "that is the greasy pole and there used to be a leg of mutton", 446, 1130) for m in range(17) for n in range(4) for b in [math.tau * n / 4 + 0.4] for q in [P(px + 26 * math.cos(b), FY + 56 + 82 * m, pz + 26 * math.sin(b))] if np.linalg.norm(q) < 1080]
    c = P(px - 96, FY + 330, pz - 20); man(w, c, UP, P(1, 0, 0), FACE, 1.4, ((1.0, 1.8), (0.9, 1.3)), 0.3, part="he has got half way and he is coming down again"); hd(c + UP * 274, 38, W.unit(P(0.6, 0.6, -0.5)), W.BLUE, COLLAR, "he has got half way and he is coming down again", False)

    for i in range(9):
        a = math.radians(14 + (166 - (14)) * i / max(1, 9 - 1)); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (FACE, FAIR)[i % len((FACE, FAIR))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.35, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="some of them had only come to watch"); hd(c + UP * 1.35 * 196, 27 * 1.35, W.unit(f + UP * 0.3), W.BLUE, (FACE, FAIR)[(i + 1) % len((FACE, FAIR))], "some of them had only come to watch", i % 3 == 0)

    floors.lay(w, "stones", FY - 6, "it is seven hundred and fifty years old and it is on the grass", FACE, FAIR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he has got his bottom lip right over his nose", "it is a horse's collar and you have to put your head through", "he is on a cart and he throws apples at everybody")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gurner": eye([-60, 90, -1950], [0, 40, 0], 84),
    "face": eye([260, 260, -1750], [0, 60, -400], 44),
    "cart": eye([-300, -300, -1950], [-480, -480, -520], 46),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Festmasks", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Time", 2), ("Brittlestar", "Time", 4), ("Flounder", "Space", 4), ("Aurelia", "Mass", 4), ("Guitarfish", "Charge", 4))]
HIVES = []
