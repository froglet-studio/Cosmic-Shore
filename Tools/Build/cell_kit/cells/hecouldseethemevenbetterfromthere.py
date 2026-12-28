"""It is a well and there is somebody in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecouldseethemevenbetterfromthere"
SEED = 3473
NAME = "She Said That He Knew All about Up There and Not His Feet"
DESCRIPTION = "He was the first clever man that there was. There had been some before, but he was the first one that they wrote down. And he said that everything was made of water. And he worked out how high the pyramid was, and he did it with a stick, and he did not even have to go up. And he told them that the sun was going to go out, and it did, and there was a war on and they were all so frightened that they stopped. And he was out one night for a walk, and it was very clear. And he had got his head right back. And he was looking at the stars, and he was going along like that. And there was a well. And there was a girl coming to get some water, and she saw him, and she was going to say something. And then he was not there. And there was a splash. And she looked over the edge. And she was very funny about it. She said, you want to know what is going on up in the sky, and you cannot see what is in front of your own feet. And she told everybody. And he did not say anything for a bit. And he said, everything is made of water. And then he looked up. And it was dark, and it was round, and it was full of stars, and they were all just for him."
SUBJECT = "Thales of Miletus, who fell into a well while gazing at the stars and was laughed at by a Thracian servant girl, from Plato's Theaetetus: the eclipse of 585 BC, the height of the pyramid by its shadow."
ORIGIN = {
    "maker": "nobody had put a lid on it",
    "today": "he can see them even better from down here",
    "needs": "somebody to stop laughing and get a rope",
}
WELL, STARS, THALES = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for h in range(17):                                                       # and there was a well
        y = -800 + 74 * h; R = 590 + 10 * math.sin(h * 2.1) if h < 15 else 640; k = 46
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; p = P(math.cos(a) * R, y, math.sin(a) * R)
            if (p[2] < -0.12 * R and h < 14 and abs(p[0]) < 500 + 30 * math.sin(h * 2.6)) or not 458 < np.linalg.norm(p) < 1100: continue
            fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.93, 9 if h > 13 else 6, 70), W.BLUE if h > 14 and i % 2 else STARS if h < 9 and (i + h) % 3 == 0 else W.BLUE if (i * 5 + h * 3) % 17 == 0 else WELL, "there was a well", 446, 1130)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 470, math.sin(a) * 466, -380), -Z, P(-math.sin(a), math.cos(a), 0), (44, 26, 58), W.BLUE if i % 2 else STARS, "it was dark, and it was round", 446, 1130)
    def star(c, n, R, d, part):
        n = W.unit(np.array(n, float)); a_, b_ = W.tangent_pair(n)
        for q in range(5): e = math.tau * q / 5 + c[0]; v = a_ * math.cos(e) + b_ * math.sin(e); fill(w, c + v * R * 0.66, n, v, (R * 0.4, 14, R * 0.74), d, part, 446, 1130)
        fill(w, c, n, a_, (R * 0.52, 18, R * 0.52), W.BLUE, part, 446, 1130)
    for n in range(27): a = n * W.GOLDEN; t = (n + 0.5) / 27; r = 900 * math.sqrt(t) * 0.94; y = 960 - 0.00072 * r * r; c = P(math.cos(a) * r, y, math.sin(a) * r); star(c, P(-c[0], -c[1] * 1.0, -c[2]), 66 + 46 * ((n * 0.7549) % 1), STARS if n % 4 else W.BLUE, "it was full of stars") if np.linalg.norm(c) < 1040 else None
    [rod(P(*a), P(*b), 11, W.BLUE, "it was full of stars", 60) for a, b in (((-420, 850, -330), (-180, 900, -280)), ((-180, 900, -280), (60, 860, -330)), ((60, 860, -330), (200, 760, -420)), ((200, 760, -420), (430, 740, -400)), ((430, 740, -400), (420, 860, -250)), ((420, 860, -250), (200, 760, -420)))]; [star(P(*c), P(0, -0.3, -1), 60, THALES, "it was full of stars") for c in ((-420, 850, -340), (-180, 900, -290), (60, 860, -340), (200, 760, -430), (430, 740, -410), (420, 860, -260))]
    th = P(0, -780, -160); sit(w, th, W.unit(P(0.1, 0, -1)), THALES, 2.3, ((0.7, 2.2), (0.8, 2.1)), "he had got his head right back"); [fill(w, th + P(22 * v, 226 - 36 * m, -70 - 12 * m), P(0, 0.4, -1), UP, (24, 14, 44), W.BLUE, "he had got his head right back", 446, 1130) for v in (-1, 0, 1) for m in range(3)]
    for r in range(4): R = 190 + 104 * r; k = round(math.tau * R / 84); [fill(w, P(math.cos(a) * R, -850 + 18 * (r % 2), math.sin(a) * R), P(0.2 * math.cos(a), 1, 0.2 * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (84, 15, 78), W.BLUE if (i + r) % 3 == 0 else STARS, "everything is made of water", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]; [fill(w, P(math.cos(q) * (440 + 26 * h), -770 + 78 * h, math.sin(q) * (440 + 26 * h)), P(math.cos(q), -0.3, math.sin(q)), UP + P(math.cos(q), 0, math.sin(q)) * 0.35, (62 - 20 * h, 13, 70), W.BLUE if (i + h) % 3 == 0 else STARS, "there was a splash", 446, 1130) for i, q in enumerate([math.tau * z / 19 for z in range(19)]) for h in range(1 + (i % 3)) if r == 0]
    gl = P(700, 400, -240); man(w, gl, UP, W.unit(P(-0.85, -0.25, -0.4)), THALES, 2.1, ((1.0, 2.2), (1.1, 1.2)), 0.3, part="she was very funny about it"); [fill(w, gl + P(math.cos(q) * 84, 100 - 44 * m, math.sin(q) * 84), P(math.cos(q), 0.4, math.sin(q)), UP, (56, 13, 50), W.BLUE if (i + m) % 3 == 0 else THALES, "she was very funny about it", 446, 1130) for m in range(3) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
    for g in (-1, 1): rod(P(610 * g, 440, 120), P(560 * g, 760, 120), 40, WELL, "she was coming to get some water", 66, 4)
    tube(w, [P(-560, 700, 120), P(0, 716, 120), P(540, 700, 120)], [34, 40, 34], WELL, "she was coming to get some water", 9, 62, lambda t, k: W.BLUE if 0.3 < t < 0.6 and int(t * 40) % 2 else WELL); rod(P(-300, 690, 80), P(-300, 420, 60), 13, W.BLUE, "she was coming to get some water", 44);
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got his head right back", "she was very funny about it", "it was full of stars", "there was a splash", "she was coming to get some water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "well": eye([0, 40, -1900], [0, -20, 0], 68),
    "down": eye([320, 1180, -1120], [0, -60, 0], 76),
    "thales": eye([-260, -460, -1600], [0, -420, 0], 66),
}
PARTS = {"nucleus": "Orrery", "membrane": "Constellation", "cytoplasm": ("Star", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("TreeFrog", "Space", 4), ("SeaAngel", "Charge", 4), ("Flittermouse", "Space", 3), ("Argyroneta", "Mass", 4), ("Catfish", "Time", 4))]
HIVES = []
