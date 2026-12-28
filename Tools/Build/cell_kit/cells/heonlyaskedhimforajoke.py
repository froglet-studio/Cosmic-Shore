"""He is made of stone and he has come to tea.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heonlyaskedhimforajoke"
SEED = 3305
NAME = "It Is Rude Not to Shake Hands When Somebody Has Come"
DESCRIPTION = "He has had a thousand and three girlfriends just in Spain, and his servant has got them all in a book, and it folds out. And one night there was a dad, and he came down in his nightshirt with a sword, and he got killed. So they put up a big statue of him. And the two of them were hiding in the graveyard and they were laughing. And somebody said, you will have finished laughing before the morning. And there was nobody there. There was only the statue. So he said to his servant, go on, ask him if he wants to come to supper. And the servant asked him. And the statue nodded. And that night there was a table with a pheasant on it, and there was a band, and it was playing one of their own tunes. And there was a knock, and it was a really slow one. Ta. Ta. Ta. Ta. And the servant got under the table. And he was as white as anything and he shook the floor. And he said, you asked me and I have come. Now you have to come to mine. Give me your hand. And he did. And it was so cold. And he would not let go. And he said, say that you are sorry. And he said no. And he said it again. And he said no. And then the floor opened. And everybody else went and had their supper."
SUBJECT = "Don Giovanni by Mozart: the stone statue of the Commendatore comes to supper and takes his hand, Leporello under the table with the catalogue of a thousand and three, flames through the floor"
ORIGIN = {
    "maker": "a mason, for a graveyard",
    "today": "he is stood in the dining room",
    "needs": "somebody to say sorry",
}
STONE, SUPPER, FIRE = W.TEAMS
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 14, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for h in range(17):                                                       # so they put up a big statue of him
        t = h / 16; y = -560 + 66 * h; wd = 470 + 90 * math.sin(math.pi * min(1, t * 1.05)) - (230 * max(0, t - 0.80) / 0.20); k = 24
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * wd, y, 70 + v[2] * wd * 0.82)
            if v[2] < -0.2 and abs(p[0]) < 400 and abs(y) < 400: continue
            if np.linalg.norm(p) < 455: p = p * 456 / np.linalg.norm(p)
            fd = 0.35 * math.sin(i * 2.6); fill(w, p, v + P(-v[2], 0, v[0]) * fd, UP, (math.tau * wd / k * 0.88, 26, 61), W.BLUE if (i * 3 + h * 5) % 13 == 0 else STONE, "so they put up a big statue of him", 446, 1130)
    hd = P(0, 730, -40)
    ball(hd, (124, 146, 128), STONE, "and the statue nodded", 38, 20, lambda q: W.BLUE if q[1] < -0.3 and q[2] < -0.3 else STONE, lambda q: q[1] > -0.86 and not (abs(abs(q[0]) - 0.34) < 0.15 and 0.0 < q[1] < 0.30 and q[2] < 0))
    for g in (-1, 1): fill(w, hd + P(42 * g, 20, -100), -Z, X, (34, 18, 30), FIRE, "and the statue nodded", 446, 1130)
    for i in range(20): a = math.tau * i / 20; fill(w, hd + P(math.cos(a) * 146, 72, math.sin(a) * 146), UP + P(math.cos(a), 0, math.sin(a)) * 0.3, P(-math.sin(a), 0, math.cos(a)), (76, 22, 43), W.BLUE if i % 5 == 0 else STONE, "and the statue nodded", 446, 1130)
    for m in range(8): fill(w, hd + P(0, 176 + 26 * math.sin(m * 0.45), -130 + 40 * m), UP, Z, (16, 84, 38), STONE if m % 3 else W.BLUE, "and the statue nodded", 446, 1130)
    for m in range(5): [fill(w, hd + P(q * (30 - 4 * m), -110 - 34 * m, -126 - 4 * m), -Z, UP, (27 - 3 * m, 18, 32), W.BLUE if m % 2 else STONE, "and the statue nodded", 446, 1130) for q in (-1, 0, 1)]
    tube(w, [P(420, 350, 0), P(600, 200, -210), P(570, 60, -450), P(420, -40, -640)], [128, 112, 88, 74], STONE, "give me your hand", 12, 52, lambda t, k: W.BLUE if k in (5, 6) and t > 0.4 else STONE)
    hn = P(350, -90, -720); [fill(w, hn + P(-34 + 0, 36 - 30 * j, -10) + W.unit(P(-0.9, -0.35, -0.1)) * 44 * m, UP * 0.4 - Z, W.unit(P(-0.9, -0.35, -0.1)), (27, 42, 42), W.BLUE if m == 2 else STONE, "give me your hand", 446, 1130) for j in range(4) for m in range(3)]; [fill(w, hn + P(10 - 30 * m, 70 + 10 * m, -30), -Z, P(-1, 0.3, 0), (34, 40, 36), STONE, "give me your hand", 446, 1130) for m in range(3)]
    tube(w, [P(-420, 350, 0), P(-560, 160, -120), P(-540, -60, -260), P(-470, -250, -400)], [128, 108, 86, 66], STONE, "so they put up a big statue of him", 12, 52, lambda t, k: W.BLUE if k in (5, 6) and t > 0.4 else STONE)
    for m in range(20): fill(w, P(-470 - 5 * m, -170 - 44 * m, -430 - 10 * m), -Z, UP, (26 if m > 3 else 34, 24, 42), W.BLUE if m % 4 else STONE, "with a sword", 446, 1130) if np.linalg.norm(P(-470 - 5 * m, -170 - 44 * m, -430 - 10 * m)) < 1095 else None
    [fill(w, P(-470 + 34 * m, -290, -434), -Z, X, (28, 26, 32), FIRE, "with a sword", 446, 1130) for m in range(-3, 4)]
    man(w, P(120, -540, -760), UP, W.unit(P(0.95, 0, 0.1)), FIRE, 1.75, ((1.75, 0.15), (2.7, 0.9)), 0.35, hat=W.BLUE, part="and he would not let go"); [fill(w, P(70 - 14 * m, -240 - 40 * m, -760 + 40 * q), P(-1, 0.25, 0), UP, (38 + 4 * m, 14, 38), W.BLUE if m == 5 else SUPPER, "and he would not let go", 446, 1130) for m in range(6) for q in (-1, 0, 1)]
    for i in range(-5, 6):                                                    # there was a table with a pheasant on it
        for j in range(-2, 3): fill(w, P(-80 + i * 82, -556, -660 + 78 * j - 0), UP, X, (74, 24, 78), W.BLUE if (i + j) % 2 else SUPPER, "there was a table with a pheasant on it", 446, 1130) if np.linalg.norm(P(-80 + i * 82, -556, -660 + 78 * j)) < 1090 else None
        for m in range(3): fill(w, P(-80 + i * 82, -606 - 68 * m, -862 - 12 * math.cos(i * 2.0)), -Z + X * 0.3 * math.sin(i * 2.0), UP, (76, 16, 64), W.BLUE if m == 2 else SUPPER, "there was a table with a pheasant on it", 446, 1130)
    ph = P(-300, -490, -700); ball(ph, (92, 54, 62), FIRE, "there was a table with a pheasant on it", 32, 14); [fill(w, ph + P(-90 - 34 * m, 20 + 24 * m + 10 * q, 16 * q), -Z, P(-1, 0.7 + 0.2 * q, 0), (16, 16, 36), W.BLUE if m == 3 else FIRE, "there was a table with a pheasant on it", 446, 1130) for m in range(5) for q in (-1, 0, 1)]
    for x in (-420, -160, 300): [fill(w, P(x, -520 + 40 * m, -600), -Z, UP, (18, 18, 36), W.BLUE if m < 4 else FIRE, "there was a table with a pheasant on it", 446, 1130) for m in range(6)]
    lp = P(-130, -860, -560); sit(w, lp, W.unit(P(-0.2, 0, -1)), SUPPER, 1.25, ((2.6, 0.6), (2.6, 0.6)), "and the servant got under the table")
    for m in range(17): x = 330 + 46 * m; p = P(x * 0.96, -760 - 6 * m, -560 + 38 * m); fill(w, p, W.unit(P(0.55 * (1 if m % 2 else -1), 0.1, -1)), UP, (47, 13, 92), W.BLUE if m % 3 else SUPPER, "he has got them all in a book and it folds out", 446, 1130) if np.linalg.norm(p) < 1090 else None
    for n in range(30):                                                       # and then the floor opened
        a = math.tau * n / 30; r0 = 640 + 70 * math.sin(n * 2.4); L = 5 + (n * 7) % 5; b = P(math.cos(a) * r0, -900, math.sin(a) * r0 * 0.9)
        if b[2] < -470: continue
        for m in range(L): p = b + UP * 76 * m + P(math.sin(n + m * 0.9), 0, math.cos(n * 2 + m)) * 22; fill(w, p, P(math.cos(a), 0, math.sin(a)), UP + P(-math.sin(a), 0, math.cos(a)) * 0.5 * math.cos(n + m), (92 - 13 * m, 26, 74), W.BLUE if m == L - 1 else FIRE, "and then the floor opened", 446, 1130) if 452 < np.linalg.norm(p) < 1100 else None
    for i in range(130): a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 130); p = P(math.cos(a) * r, -940 + 22 * (i % 3), math.sin(a) * r); fill(w, p, UP + P(math.sin(i * 3), 0, math.cos(i * 5)) * 0.25, P(math.cos(a), 0, math.sin(a)), (84, 24, 78), FIRE if r > 560 and i % 2 else W.BLUE if i % 5 == 0 else SUPPER, "and then the floor opened", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for n in range(3): c = P(640 + 60 * n, -250 - 60 * n, 260 + 110 * n); man(w, c - UP * 330, UP, W.unit(P(-0.7, 0, -0.7)), SUPPER, 1.2, ((1.8, 0.9), (1.4, 0.7)), 0.0, hat=(FIRE, W.BLUE, FIRE)[n], part="there was a band")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "give me your hand", "and he would not let go", "and the statue nodded", "with a sword", "and the servant got under the table", "there was a table with a pheasant on it", "he has got them all in a book and it folds out", "there was a band", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hand": eye([720, -60, -1200], [260, -160, -200], 80),
    "table": eye([-640, -440, -1160], [-120, -500, -200], 82),
    "above": eye([-560, 900, -720], [0, 260, 0], 90),
}
PARTS = {"nucleus": "Candles", "membrane": "Symphony", "cytoplasm": ("Note", "even"), "sky": "Bonfires"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Opisthocomus", "Mass", 4), ("Parasaurolophus", "Charge", 2), ("Kangaroo", "Time", 2), ("Corythosaurus", "Time", 2))]
HIVES = []
