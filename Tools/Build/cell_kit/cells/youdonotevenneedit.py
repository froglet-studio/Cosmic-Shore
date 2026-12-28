"""A man in grey is rolling it up and he is being ever so careful.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youdonotevenneedit"
SEED = 3291
NAME = "He Folded It at the Feet and He Put It in His Pocket"
DESCRIPTION = "There was a party, and there was a thin man in a grey coat, and whatever anybody wanted, it was in his pocket. Somebody wanted a plaster. Somebody wanted a telescope. And then he got out a carpet, and it was twenty feet long. And then he got out a tent. And then he got out three horses. And nobody thought that was funny. And he came up, and he was ever so shy, and he said, excuse me, I could not help noticing your lovely shadow. Would you sell it. And he had a purse, and whenever you put your hand in it there were ten gold coins. And he said, done. And the man knelt down and he got it off the grass, starting at the head, and he rolled it up. And it was sunny. And an old lady said, young man, you have dropped your shadow. And then all of the children saw. And he could only go out when it was cloudy, and he had to have a servant with a big wide one to stand in front of him. And there was a girl. And her dad said, you have got three days to find one. And the man in grey came back, and he said, you can have it. I only want one more thing."
SUBJECT = "Peter Schlemihl by Adelbert von Chamisso: the man who sold his shadow to the grey man, the devil rolling it up off the lawn, for the bottomless purse of Fortunatus with its gold coins, later seven league boots"
ORIGIN = {
    "maker": "the sun, and a man standing in it",
    "today": "he has got as far as the knees",
    "needs": "a cloudy day",
}
SHADOW, COIN, LAWN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    ax = P(0.50, 0, 0.866); go = P(0.866, 0, -0.50); n = 170                                                                   # and he rolled it up
    for i in range(n):
        a = 0.6 + i * 0.118; R = 470 + 9.0 * a * 1.55; v = go * -math.sin(a) - UP * math.cos(a); d = go * -math.cos(a) + UP * math.sin(a)
        for j in range(-6, 7):
            if R > 700 or (j in (-6, 6) and i % 3 == 0): continue
            fill(w, ax * j * 74 + v * R + UP * 40, v, d, (69, 13 if i % 2 else 15, R * 0.118 * 0.92), W.BLUE if abs(j) == 6 else COIN if int(a / math.tau + 0.4) % 3 == 1 else SHADOW, "he rolled it up", 446, 1130)
    fl = -560
    body = ["..####..", ".######.", ".######.", ".######.", "..####..", "...##...", ".######.", "########", "########", "##.##.##", "##.##.##", "##.##.##", "...##...", "..####..", "..#..#..", "..#..#..", "..#..#..", ".##..##."]
    for r, row in enumerate(body):                                            # excuse me, I could not help noticing your lovely shadow
        z = -120 - 52 * r + 0
        for q, ch in enumerate(row):
            p = ax * (3.5 - q) * 92 + go * (40 + 52 * r) + UP * (fl - 0.12 * (r * 52))
            if ch == "#" and np.linalg.norm(p) < 1115: fill(w, p, UP + go * 0.12, ax, (49, 20, 87), SHADOW, "excuse me I could not help noticing your lovely shadow", 446, 1130)
    for i in range(-8, 9):                                                    # and he got it off the grass
        for k in range(-7, 8):
            p = P(i * 118, -770 + 26 * math.sin(i * 0.9 + k), k * 118)
            if np.linalg.norm(p) < 1085: fill(w, p, UP, X, (112, 34, 112), W.BLUE if (i * 3 + k * 5) % 9 == 0 else (LAWN, COIN)[(i + k) % 2], "he got it off the grass", 446, 1130); [fill(w, p + P(20 * m - 20, 38, 24 * math.sin(i * m + k)), -Z, UP + X * 0.3 * (m - 1), (12, 10, 52), LAWN if m else COIN, "he got it off the grass", 446, 1130) for m in range(3)] if (i + k) % 3 == 0 and abs(p[0]) > 400 else None
    c = P(-300, -720, -600); man(w, c, UP, W.unit(P(0.6, 0, 0.8)), W.BLUE, 1.5, ((1.2, 0.3), (1.0, 0.4)), 0.4, hat=SHADOW, part="there was a thin man in a grey coat"); [fill(w, c + P(-30 - 26 * m, 150 - 46 * m, 30 * g), W.unit(P(-1, 0.4, 0)), W.unit(P(-0.4, -1, 0)), (50, 14, 54), SHADOW if m == 3 else W.BLUE, "there was a thin man in a grey coat", 446, 1130) for m in range(4) for g in (-1, 1)]
    c = P(690, -640, -430); man(w, c, UP, W.unit(P(-0.6, 0, -0.7)), COIN, 1.75, ((1.5, 0.2), (0.4, 0.8)), 0.1, hat=LAWN, part="would you sell it")
    pu = P(560, -170, -560)                                                   # and whenever you put your hand in it there were ten gold coins
    ball(pu, (96, 88, 84), LAWN, "he had a purse", 34, 14, lambda q: W.BLUE if q[1] > 0.7 else LAWN)
    for i in range(46): t = i / 45; a = 2.3 * i; p = pu + P(math.cos(a) * (20 + 190 * t), 110 + 330 * math.sin(t * 2.6) - 60 * t, math.sin(a) * (20 + 90 * t) - 40); ax = W.unit(P(math.sin(i * 1.7), math.cos(i * 1.1), -0.8)); [fill(w, p + (W.tangent_pair(ax)[0] * math.cos(b) + W.tangent_pair(ax)[1] * math.sin(b)) * 15, ax, W.tangent_pair(ax)[0] * math.cos(b) + W.tangent_pair(ax)[1] * math.sin(b), (28, 14, 28), COIN if i % 6 else W.BLUE, "there were ten gold coins", 446, 1130) for b in (0, math.pi)] if np.linalg.norm(p) < 1090 else None
    s = P(0, 900, 120)                                                        # and it was sunny
    ball(s, (130, 130, 110), COIN, "and it was sunny", 46, 16); [fill(w, s + P(math.cos(b), math.sin(b), 0) * (170 + 46 * m), -Z, P(math.cos(b), math.sin(b), 0), (30 - 8 * m, 16, 42), W.BLUE if m else COIN, "and it was sunny", 446, 1130) for j, b in enumerate([math.tau * k / 16 for k in range(16)]) for m in range(2) if np.linalg.norm(s + P(math.cos(b), math.sin(b), 0) * (200 + 46 * m)) < 1110]
    for i, (x, dm) in enumerate(((-800, LAWN), (-690, COIN), (760, LAWN), (850, COIN))): man(w, P(x, -720, 90 + 60 * (i % 2)), UP, W.unit(P(-x, 0, -500)), dm, 1.05, ((1.6, 0.2), (0.4, 0.5)), 0.0, hat=(COIN, LAWN)[i % 2], part="and then all of the children saw") if np.hypot(x, 720) < 1060 else None
    for g in (-1, 1):                                                         # and then he got out a tent, and nobody thought that was funny
        [fill(w, P(660 * 1 + g * (28 + 48 * m), 560 - 62 * m, 300 + 90 * k), W.unit(P(g * 0.8, 0.6, 0)), P(-g * 0.6, 0.8, 0), (86, 16, 76), W.BLUE if (m + k) % 3 == 0 else (SHADOW, LAWN)[k % 2], "then he got out a tent", 446, 1130) for m in range(5) for k in (-1, 0, 1)]
    beast(w, P(-700, 330, 330), UP, W.unit(P(-0.8, 0, -0.5)), LAWN, 1.05, trim=W.BLUE, part="and then he got out three horses")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "excuse me I could not help noticing your lovely shadow", "there was a thin man in a grey coat", "would you sell it", "there were ten gold coins", "he had a purse", "then he got out a tent", "and then he got out three horses", "and it was sunny", "and then all of the children saw", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shadow": eye([700, 430, -900], [430, -560, -250], 92),
    "end": eye([-560, 120, -1020], [0, 0, 0], 92),
    "purse": eye([620, 60, -1060], [240, -180, 0], 82),
}
PARTS = {"nucleus": "Lamp", "membrane": "Paperdolls", "cytoplasm": ("Coin", "even"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("VampireSquid", "Charge", 4), ("Whale", "Mass", 2), ("MoonMoth", "Space", 4), ("Lemur", "Mass", 3), ("Zeus", "Time", 4))]
HIVES = []
