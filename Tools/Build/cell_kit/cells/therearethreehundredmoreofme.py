"""He has put his hand in the fire and he has left it there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therearethreehundredmoreofme"
SEED = 3379
NAME = "You Could Have Just Said"
DESCRIPTION = "There was a king and he had got his army all the way round the town, and nobody could get out, and there was not a lot left to eat. So a young man swam over the river in the night with a knife under his coat. And he walked into the camp. And it was pay day. And there were two men sitting at a table and they had both got very good clothes on. And everybody was going up to one of them. And he did not like to ask. So he picked. And he picked the one who did the wages. And they all got hold of him, and they took him to the king, who was the other one. And the king said, you are going to tell me everything, or I will put you on that fire. And the young man looked at the fire. And he said, what, this one. And he put his hand in it. And he did not take it out again. And he just went on talking, about how there were three hundred more at home, and they had all put their names down, and he had only got to go first. And there was a smell. And the king had gone a very funny colour. And he said, take it out, please take it out, go home, you can have your knife back. And then he thought about the three hundred. And he packed up all of his tents. And they called the young man Lefty after that. It was a present, he said, and he did not mind it."
SUBJECT = "Gaius Mucius Scaevola before Lars Porsena: Roman youth holds his right hand in the altar fire, kills the paymaster secretary by mistake, siege of Rome, name means left handed."
ORIGIN = {
    "maker": "a young man who does not mind which hand",
    "today": "there is a smell",
    "needs": "everybody to stop looking at him",
}
FIRE, ARM, TENT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for n in range(22):                                                       # and he did not take it out again
        a = n * W.GOLDEN; e = P(math.cos(a), 0, math.sin(a)); r = 470 + 60 * ((n * 0.7549) % 1); H = 420 + 420 * ((n * 0.5698) % 1); H = H * (0.62 if e[2] < -0.35 else 1.0)
        tube(w, [e * r - UP * 330 + e * 10, e * (r + 74) - UP * (330 - H * 0.35), e * (r + 30) - UP * (330 - H * 0.72) + P(-e[2], 0, e[0]) * 40, e * (r + 60) - UP * (330 - H)], [60, 66, 40, 12], FIRE, "you will tell me or I will put you on that fire", 7, 48, lambda t, k: W.BLUE if k == 0 or t < 0.12 else FIRE)
    for h in range(6):                                                        # it was only for keeping warm
        el = math.radians(-82 + 11 * h); R = 610 * math.cos(el); y = 180 + 640 * math.sin(el) - 40; k = max(8, round(math.tau * R / 80)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)), P(-math.sin(a), 0, math.cos(a)), (112, 24, math.tau * R / k * 0.94), W.BLUE if h == 5 else TENT if (i // 2) % 3 else FIRE, "it was only for keeping warm", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)])]
    for n in range(3): a = math.radians(-90 + 120 * n + 60); e = P(math.cos(a), 0, math.sin(a)); tube(w, [e * 420 - UP * 420, e * 520 - UP * 620, e * 470 - UP * 780, e * 600 - UP * 900], [44, 38, 34, 46], TENT, "it was only for keeping warm", 8, 46, lambda t, k: W.BLUE if 0.4 < t < 0.52 else TENT)
    sh = P(-900, 610, -170); wr = P(-420, 440, -330)                          # so he put his hand in it
    tube(w, [sh, P(-720, 590, -230), P(-560, 520, -290), wr], [150, 140, 118, 92], ARM, "so he put his hand in it", 16, 56, lambda t, k: W.BLUE if t < 0.12 or 0.2 < t < 0.26 else ARM)
    d = W.unit(P(0.80, -0.42, -0.10)); n0 = W.unit(P(0.35, 0.85, -0.4)); n0 = W.unit(n0 - d * (n0 @ d)); s0 = np.cross(d, n0); pm = wr + d * 90
    for g in (-1, 1): [fill(w, pm + d * 62 * m + s0 * 54 * q + n0 * g * 44, n0 * g, d, (51, 18, 59), ARM, "so he put his hand in it", 446, 1130) for m in range(-1, 3) for q in (-1.5, -0.5, 0.5, 1.5)]
    for q in range(4): b = pm + d * 150 + s0 * (54 * (q - 1.5)); sp = 0.24 * (q - 1.5); f1 = W.unit(d + s0 * sp); tube(w, [b, b + f1 * 100 + n0 * 24, b + f1 * (200 + 24 * (q in (1, 2))) + n0 * 10, b + f1 * (280 + 34 * (q in (1, 2))) - n0 * 24], [32, 33, 30, 22], ARM, "he was just talking", 8, 40, lambda t, k: W.BLUE if t > 0.88 else ARM)
    tube(w, [pm - s0 * 80, pm - s0 * 150 + d * 60 + n0 * 40, pm - s0 * 180 + d * 150 + n0 * 40], [34, 34, 24], ARM, "he was just talking", 8, 40, lambda t, k: W.BLUE if t > 0.85 else ARM)
    c = P(470, -900, -470); sit(w, c + UP * 90, P(-0.7, 0, -0.6), ARM, 1.7, ((0.9, 1.2), (0.7, 1.3)), "the king had gone a very funny colour"); [fill(w, c + UP * (40 + 52 * h) + P(q * 48 + 30, 0, 80), -Z, UP, (45, 24, 48), W.BLUE if h == 7 else FIRE, "the king had gone a very funny colour", 446, 1130) for h in range(8) for q in range(-2, 3)]; [fill(w, c + UP * 50 + P(q * 48, -26 * r, -20 - 40 * r), UP, X, (45, 60, 45), FIRE if r else TENT, "the king had gone a very funny colour", 446, 1130) for q in range(-1, 2) for r in range(2)]; [fill(w, c + UP * (90 + 124 * 1.7 + 62) + P(math.cos(a), 0, math.sin(a)) * 46, P(math.cos(a), 0, math.sin(a)), UP, (24, 13, 50 if i % 2 else 28), W.BLUE if i % 2 else FIRE, "the king had gone a very funny colour", 446, 1130) for i, a in enumerate([math.tau * z / 10 for z in range(10)])]
    c = P(-150, -905, -600); [fill(w, c + P(56 * q, 84, 30 * r), UP, X, (53, 16, 28), TENT, "it was pay day", 446, 1130) for q in range(-2, 3) for r in range(-1, 2)]; [fill(w, c + P(112 * g, 40, 0), X, UP, (60, 16, 70), TENT, "it was pay day", 446, 1130) for g in (-1, 1)]; [fill(w, c + P(-100 + 42 * q, 98 + 11 * h, -10), UP, X, (28, 9, 28), W.BLUE if h % 2 else FIRE, "it was pay day", 446, 1130) for q in range(5) for h in range(2 + (q * 3) % 5)]
    tube(w, [c + P(-20, 100, 40), c + P(20, 118, 40), c + P(120, 90, 40), c + P(190, 20, 30)], [30, 40, 36, 24], ARM, "he picked the wrong one", 8, 38, lambda t, k: W.BLUE if k == 0 else ARM)
    for n in range(12):                                                       # he had got his army all the way round
        a = math.radians(-2 + 184 * n / 11); r = 860; b = P(math.cos(a) * r, -760 + 26 * (n % 3), math.sin(a) * r * 0.92)
        for h in range(5): t = (h + 0.5) / 5; RR = 150 * (1 - t) + 10; k = max(4, round(math.tau * RR / 66)); [fill(w, b + UP * 270 * t + P(math.cos(q), 0, math.sin(q)) * RR, P(math.cos(q), 0.55, math.sin(q)), UP - P(math.cos(q), 0, math.sin(q)) * 0.5, (math.tau * RR / k * 0.93, 18, 58), W.BLUE if i % 4 == 0 else (TENT, ARM)[n % 2], "his army all the way round", 446, 1130) for i, q in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(b + UP * 270 * t + P(math.cos(q), 0, math.sin(q)) * RR) < 1105]
    for i in range(220): a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 220); p = P(math.cos(a) * r, -935 + 0.00022 * r * r * (math.sin(a) > -0.3), math.sin(a) * r); fill(w, p, UP - P(math.cos(a), 0, math.sin(a)) * 0.3, P(math.cos(i), 0, math.sin(i)), (84, 18, 84), W.BLUE if i % 4 == 0 else TENT if i % 3 else ARM, "he walked into the camp", 446, 1130) if np.linalg.norm(p) < 1110 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was pay day", "he picked the wrong one", "the king had gone a very funny colour", "he was just talking", "limb", "so he put his hand in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([160, -480, -1560], [120, -740, 0], 60),
    "hand": eye([-760, 760, -1180], [-160, 180, 0], 82),
    "side": eye([1120, 240, -920], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Campfires", "membrane": "Swords", "cytoplasm": ("Dart", "even"), "sky": "Tipis"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.2},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Axolotl", "Mass", 2), ("Ailurus", "Charge", 4), ("Caprella", "Space", 4), ("Platypus", "Mass", 1), ("Shoebill", "Time", 4))]
HIVES = []
