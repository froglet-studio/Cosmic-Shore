"""It is a hill and it has got a hat on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadthoughtthatitwasahill"
SEED = 3415
NAME = "It Said Go Round Me and He Went Up Its Nose"
DESCRIPTION = "He was going along on his horse in the night, and there had been a battle there, but it was a long time ago, and it was all bones and helmets with grass coming up through them. And in the middle there was a hill. And the moon came out. And the hill was breathing. And it had got a helmet on with feathers, and it had got eyes and they were shut. It was a head. It was only a head, there was not any more of it. So he tickled it up the nose with his spear. And it sneezed, and all the owls came out of its eyebrows, and his horse sat down. And it said, go away. And it blew, and he went backwards over two fields. And he was cross, and he came back and he hit it on the cheek with his glove, and it rolled over. And there was a sword under it. It had been lying on it the whole time. And it said, well, that is that, it was my brother who did this. He was very small and he had a very long beard. And I was the tall one. And he said, take it, it is for him."
SUBJECT = "Ruslan and Lyudmila by Pushkin, opera by Glinka: the giant's living severed head asleep on the old battlefield, helmet with plumes, owls, the sword beneath it, Chernomor the dwarf brother with the long beard."
ORIGIN = {
    "maker": "his brother, who was very small",
    "today": "somebody has been up its nose with a spear",
    "needs": "to be left alone, or a handkerchief",
}
FACE, HELM, GRASS = W.TEAMS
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
    rows(P(0, 60, 60), (760, 800, 640), 80, 20, "it was only a head", lambda q, m, i: W.BLUE if (m * 5 + i * 3) % 23 == 0 else FACE, lambda q: q[1] < 0.60 and not (q[2] < 0 and math.hypot(q[0] / 0.58, (q[1] + 0.08) / 0.40) < 1))
    rows(P(0, 540, 60), (805, 460, 685), 80, 24, "it had got a helmet on with feathers", lambda q, m, i: W.BLUE if m == 4 else GRASS if i % 9 == 0 else HELM, lambda q: 0.14 < q[1] < 0.97)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.sin(a) * 815, 586 + 34 * max(0, math.cos(a)) ** 6, 60 - math.cos(a) * 695), P(math.sin(a), 0, -math.cos(a)), UP, (100, 34, 88), W.BLUE if i % 2 else HELM, "it had got a helmet on with feathers", 446, 1130)
    fill(w, P(0, 520, -660), -Z, UP, (58, 26, 110), HELM, "it had got a helmet on with feathers", 446, 1130); fill(w, P(0, 430, -650), -Z, UP, (44, 26, 54), W.BLUE, "it had got a helmet on with feathers", 446, 1130)
    for g in (-1, 1):
        for f_ in range(3): e = P(g * (560 + 90 * f_), 760 - 210 * f_, 190 + 30 * f_); tube(w, [P(g * 60, 980, 40), P(g * (200 + 30 * f_), 1035 - 12 * f_, 60), P(g * (420 + 40 * f_), 950 - 70 * f_, 130), e], [30, 58, 64, 26], GRASS, "it had got a helmet on with feathers", 8, 52, lambda t, k, f_=f_: W.BLUE if (k + f_) % 4 == 0 else GRASS)
        ec = P(g * 330, 400, -540); ball(ec, (136, 78, 62), W.BLUE, "it had got eyes and they were shut", 40, 14, lambda q: HELM if q[1] < -0.35 else W.BLUE)
        for m in range(9): a = math.radians(196 + 148 * m / 8); fill(w, ec + P(math.cos(a) * 148, math.sin(a) * 92, -40), P(0.2 * g, 0.2, -1), P(math.cos(a), math.sin(a) - 0.4, -0.3), (30, 18, 62), HELM, "it had got eyes and they were shut", 446, 1130)
        for m in range(6): fill(w, P(g * (190 + 66 * m), 536 - 5 * (m - 2) ** 2, -676 + 28 * m), P(0.3 * g, 0.2, -1), P(g, 0.1, 0.35), (62, 40, 62), GRASS if m % 3 else W.BLUE, "all the owls came out of its eyebrows", 446, 1130)
        tube(w, [P(g * 50, -372, -560), P(g * 230, -380, -580), P(g * 420, -470, -510), P(g * 560, -640, -400), P(g * 640, -800, -330)], [46, 66, 60, 46, 18], HELM, "I was the tall one", 9, 48, lambda t, k: W.BLUE if k % 4 == 2 else HELM)
        er = P(g * 800, 60, 20); disc(er, P(g, 0, -0.75), 138, FACE, "it was only a head", 44, 20, lambda t: W.BLUE if 0.3 < t < 0.7 else FACE)
    for m in range(3): c = P(0, -520 - 20 * m, -590 - 56 * m); R = 60 + 20 * m; k = 10 + 2 * m; [fill(w, c + P(math.cos(a) * R, math.sin(a) * R * 0.62, 0), P(math.cos(a), math.sin(a), 0.4), P(-math.sin(a), math.cos(a), 0), (30, 13, math.tau * R / k * 0.8), W.BLUE if m % 2 else FACE, "and it blew", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    for n, (x, y, z) in enumerate(((-560, 640, -640), (-300, 700, -720), (300, 740, -690), (590, 620, -650), (-790, 440, -560), (800, 400, -560))): c = P(x, y, z); ball(c, (36, 50, 34), GRASS, "all the owls came out of its eyebrows", 21, 11, lambda q: W.BLUE if q[2] < -0.5 and q[1] > 0.1 else GRASS); [fill(w, c + P(g * (56 + 44 * m), 14 + 22 * m, 0), P(0, 0.2, -1), P(g, 0.4, 0), (56 - 16 * m, 11, 46), HELM if m else GRASS, "all the owls came out of its eyebrows", 446, 1130) for g in (-1, 1) for m in range(2)]
    hs = P(-520, -850, -500); f = W.unit(P(0.9, 0, -0.1)); beast(w, hs, UP, f, HELM, 1.5, part="his horse sat down"); kn = hs + UP * 165; man(w, kn, UP, f, FACE, 1.25, ((1.2, 1.7), (0.9, 0.7)), 0.7, hat=GRASS, part="he tickled it up the nose"); rod(kn + P(70, 130, -20), P(-90, -330, -610), 16, GRASS, "he tickled it up the nose", 50, 4)
    [fill(w, P(60 + 74 * m, -872, -560 + 6 * m), P(0, 0.7, -1), X, (66 if m < 9 else 40, 17, 71), W.BLUE if m % 3 else HELM, "there was a sword under it", 446, 1130) for m in range(10) if np.linalg.norm(P(60 + 74 * m, -872, -560)) < 1090]; [fill(w, P(24, -872 + 58 * z, -566), -Z, UP, (30, 30, 55), GRASS, "there was a sword under it", 446, 1130) for z in (-1, 0, 1)]; ball(P(-60, -872, -566), 34, GRASS, "there was a sword under it", 19, 12)
    for i in range(210): a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, -950, math.sin(a) * r); fill(w, p, UP, P(math.cos(i), 0, math.sin(i)), (84, 16, 84), W.BLUE if i % 6 == 0 else HELM if i % 3 == 0 else GRASS, "grass coming up through them", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for n in range(12):
        a = math.tau * n / 12 + 0.2; c = P(math.cos(a) * 830, -900, math.sin(a) * 760)
        if np.linalg.norm(c) < 1090 and not (c[2] < -200 and abs(c[0] + 100) < 640): ball(c, 60, HELM if n % 2 else FACE, "it was all bones and helmets", 28, 13, lambda q: W.BLUE if abs(q[0]) < 0.14 else (HELM if n % 2 else FACE), lambda q: q[1] > -0.2); [rod(c + UP * 40 + P(20 * z, 0, 0), c + UP * 150 + P(50 * z, 0, 20 * z), 11, GRASS, "grass coming up through them", 36) for z in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got eyes and they were shut", "he tickled it up the nose", "his horse sat down", "all the owls came out of its eyebrows", "there was a sword under it", "I was the tall one", "and it blew", "it had got a helmet on with feathers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "up": eye([-420, -520, -1500], [0, 120, 0], 74),
    "knight": eye([-420, -700, -1640], [-240, -640, 0], 60),
    "side": eye([1180, 240, -760], [0, 60, 0], 92),
}
PARTS = {"nucleus": "Marchers", "membrane": "Tussock", "cytoplasm": ("Quill", "streams"), "sky": "Nearmoon"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Diplodocus", "Space", 2), ("Ankylosaur", "Mass", 2), ("Kentrosaurus", "Charge", 2), ("Pachycephalosaurus", "Time", 2), ("Dimetrodon", "Space", 2))]
HIVES = []
