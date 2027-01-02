"""There are two candlesticks and there is a man with a bag.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youforgotthese"
SEED = 3321
NAME = "He Said That He Had Given Them to Him"
DESCRIPTION = "He took one loaf, because it was for his sister's children, and they put him away for it, and he kept getting out, so it was nineteen years. And when he came out he had a yellow bit of paper, and nobody would let him in. Not even in a dog kennel. The dog was in it. And a lady said, have you tried that door. And it was a bishop, and he was having his supper, and he said, put another plate out. And they had silver ones, and they lit two candles because it was a visitor. And he had a bed with sheets on. And he woke up in the night and he had never been in a bed for so long. And he looked at the bishop, and he was asleep, and the moon was on him. And he got the forks and the spoons and he put them in his bag, and he went over the wall. And in the morning three policemen had got him by the collar. And the bishop came out, and he said, there you are. I am so pleased. But I gave you the candlesticks as well, why did you not take them. And he got them down off the shelf and he put them in his hands. And he was shaking all over. And he had them for the rest of his life. And they were on when he died, and they said, do you want a priest, and he said, I have got one. And he looked up."
SUBJECT = "Les Miserables by Victor Hugo: Jean Valjean the escaped convict steals the bishop's silver, and Bishop Myriel gives him the two silver candlesticks as well in front of the gendarmes"
ORIGIN = {
    "maker": "a silversmith, for a bishop",
    "today": "they are both alight",
    "needs": "somebody to say that it was a present",
}
SILVER, FLAME, MAN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    prof = ((0, 215, 34), (36, 190, 40), (78, 130, 44), (124, 66, 50), (176, 48, 56), (230, 84, 52), (280, 100, 50), (330, 62, 52), (386, 44, 58), (446, 40, 60), (508, 46, 60), (566, 78, 54), (616, 92, 46), (662, 56, 48), (712, 44, 54), (768, 50, 56), (822, 92, 48), (866, 128, 42), (900, 140, 30))
    for g in (-1, 1):                                                         # and he put them in his hands
        b = P(g * 640, -800, -40)
        for h, (y, R, L) in enumerate(prof):
            k = max(8, round(math.tau * R / 46))
            for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); fill(w, b + v * R + UP * y, v + UP * (0.9 if h in (1, 2, 7, 13) else -0.6 if h in (5, 11, 17) else 0), UP, (math.tau * R / k * 0.92, 18, L * 0.92), W.BLUE if h in (0, 6, 12, 18) else SILVER, "why did you not take them", 446, 1130)
        for h in range(5): [fill(w, b + P(math.cos(a) * 54, 926 + 48 * h, math.sin(a) * 54), P(math.cos(a), 0, math.sin(a)), UP, (36, 16, 45), W.BLUE if (h + i) % 3 else MAN, "they lit two because it was a visitor", 446, 1130) for i, a in enumerate([math.tau * j / 9 for j in range(9)])]
        fl = b + UP * 1190
        for h in range(8): t = h / 7; R = 74 * math.sin(math.pi * (0.12 + 0.88 * t) ** 0.62) + 6; k = max(4, round(math.tau * R / 38)); [fill(w, fl + P(math.cos(a) * R + 14 * g * t * t, 38 * h - 40, math.sin(a) * R), P(math.cos(a), 0.4 * (t - 0.3), math.sin(a)), UP, (math.tau * R / k * 0.9, 16, 37), W.BLUE if h == 1 else FLAME, "they were on when he died", 446, 1130) for a in [math.tau * (i + 0.5 * (h % 2)) / k for i in range(k)]]
        for r, k in ((170, 22), (236, 28), (306, 34)): [fill(w, fl + P(math.cos(a) * r, math.sin(a) * r + 40, 0), Z, P(math.cos(a), math.sin(a), 0), (15, 13, 44), FLAME if i % 2 else W.BLUE, "they were on when he died", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)]) if np.linalg.norm(fl + P(math.cos(a) * r, math.sin(a) * r + 40, 0)) < 1110]
    for x in range(-10, 11):                                                  # put another plate out
        for z in range(-8, 6): p = P(x * 86, -834, z * 86); fill(w, p, UP, X, (81, 20, 81), W.BLUE if x % 4 == 0 or z % 4 == 0 else MAN, "put another plate out", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for x in range(-10, 11): z = -math.sqrt(max(0, 1075 ** 2 - 834 ** 2 - (x * 86) ** 2)) if abs(x) < 8 else 0; [fill(w, P(x * 86, -866 - 50 * m, z), -Z, UP, (81, 14, 47), W.BLUE if m == 1 else MAN, "put another plate out", 446, 1130) for m in range(3) if np.linalg.norm(P(x * 86, -866 - 50 * m, z)) < 1120]
    bg = P(-330, -720, -520)                                                  # he put them in his bag
    for q in W.fibonacci(70): fill(w, bg + q * P(130, 100, 100), q / P(130, 100, 100), W.tangent_pair(W.unit(q / P(130, 100, 100)))[0], (46, 14, 46), W.BLUE if q[1] > 0.75 else FLAME, "he put them in his bag", 446, 1130) if q[0] < 0.72 else None
    for n in range(9):                                                        # he got the forks and the spoons
        c = bg + P(150 + 52 * (n % 5), -88 + 26 * (n // 5), -70 + 74 * (n % 3)); d = P(1, 0.3 * (n // 5), 0.5 - 0.3 * (n % 4)); d = W.unit(d); sd = W.unit(np.cross(UP, d)); n0 = np.cross(d, sd)
        [fill(w, c + d * (30 * m), n0, d, (13, 12, 28), SILVER, "he got the forks and the spoons", 446, 1130) for m in range(3)]
        if n % 2: [fill(w, c + d * (96 + 15 * m) + sd * 15 * q, n0, d, (13, 12, 15 if m else 14), SILVER, "he got the forks and the spoons", 446, 1130) for m in range(3) for q in (-1, 0, 1) if abs(q) + (m != 1) < 2]
        else: [fill(w, c + d * 108 + sd * 15 * q, n0, d, (10, 12, 42), SILVER, "he got the forks and the spoons", 446, 1130) for q in (-1, 0, 1)]
    man(w, P(40, -822, -600), UP, P(1, 0, -0.3), MAN, 1.65, ((0.6, 0.3), (0.7, 0.4)), 0.2, part="he was shaking all over")
    c = P(270, -822, -600); man(w, c, UP, P(-1, 0, -0.35), SILVER, 1.65, ((1.4, 0.7), (1.4, 0.7)), part="there you are I am so pleased"); hd = c + UP * 182 * 1.65
    [fill(w, hd + P(math.cos(a) * 30, 46, math.sin(a) * 30), P(math.cos(a), 0.5, math.sin(a)), UP, (30, 13, 30), W.BLUE, "there you are I am so pleased", 446, 1130) for a in [math.tau * i / 6 for i in range(6)]]
    for n in range(3): c = P(450 + 105 * n, -822, -500 + 100 * n); man(w, c, UP, P(-1, 0, -0.4), MAN, 1.35, ((0.8, 0.6), (0.2, 0.1)), part="three policemen had got him"); [fill(w, c + UP * 215 * 1.35 + P(26 * q, 14 - 7 * abs(q), 0), P(-0.4, 0.2, -1), X, (34, 34, 24), FLAME, "three policemen had got him", 446, 1130) for q in (-1, 0, 1)]
    dg = {"2": ("111", "001", "111", "100", "111"), "4": ("101", "101", "111", "001", "001"), "6": ("111", "100", "111", "101", "111"), "0": ("111", "101", "101", "101", "111"), "1": ("010", "110", "010", "010", "111")}
    for n, ch in enumerate("24601"):                                          # it was nineteen years
        a = (n - 2) * 0.235; e = P(math.cos(a), -math.sin(a), 0); u = P(math.sin(a), math.cos(a), 0); c = u * 590 + P(0, 0, -200)
        for r, row in enumerate(dg[ch]): [fill(w, c + e * (q - 1) * 33 + u * (2 - r) * 33, -Z, u, (31, 20, 31), FLAME, "it was nineteen years", 446, 1130) for q in range(3) if row[q] == "1"]
        [fill(w, c + e * q * 34 + u * (2 - r) * 34 + Z * 40, -Z, u, (33, 13, 33), W.BLUE, "a yellow bit of paper", 446, 1130) for q in (-1, 0, 1) for r in range(-1, 6) if r in (-1, 5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got the forks and the spoons", "they were on when he died", "there you are I am so pleased", "he was shaking all over", "three policemen had got him", "limb", "he put them in his bag", "it was nineteen years")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gift": eye([140, -420, -1340], [120, -560, 0], 66),
    "flame": eye([-1050, 420, -900], [-560, 280, 0], 80),
    "above": eye([500, 620, -1250], [0, -260, 0], 84),
}
PARTS = {"nucleus": "Coldfeet", "membrane": "Tracery", "cytoplasm": ("Spoon", "even"), "sky": "Nave"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Moonwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Time", 4), ("VampireSquid", "Mass", 4), ("Vipera", "Space", 4), ("StarMole", "Charge", 4), ("Wisp", "Space", 4))]
HIVES = []
