"""It is a man in a big hat and he is in charge of everything.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadwrittentothequeen"
SEED = 3363
NAME = "They Let Him Have It Every Time"
DESCRIPTION = "He had lost all of his money, and it was on rice. And he went off for a bit and nobody knew where. And then he came back and he went to the newspaper, and he said, can you put this in, and it said that he was the emperor. Of all of it. And they thought it was funny and they put it in. And he had a blue coat with big gold shoulders, and it was a bit too small, and a hat with a feather in and a sword. And he went round every day and he looked at the pavements, to see if they were alright. And he made some laws. He said that everybody had to stop fighting, and he said that they should build a bridge. And nobody built it. And he printed his own money, and it had his face on, and he went in a cafe and he gave them fifty cents of it, and they said, thank you, your majesty. And they took it. And there was a new policeman, and he locked him up for being mad. And everybody in the town was so cross that they let him out, and after that all of the policemen saluted. And when his coat wore out the council bought him another one. And one night he fell down in the street in the rain. And they went to his room, and there was a walking stick and some hats, and one pound and a bit. And thirty thousand people came. And then they built the bridge, and it was just where he had said."
SUBJECT = "Emperor Norton, Joshua Abraham Norton, Emperor of the United States and Protector of Mexico: uniform with gold epaulettes, beaver hat with a peacock feather, banknotes with his portrait, sabre, proclamations, the bay bridge."
ORIGIN = {
    "maker": "the newspaper, for a joke",
    "today": "he is out looking at the pavements",
    "needs": "a bridge",
}
COAT, NOTE, GOLD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for g in (-1, 1):                                                         # it had big gold shoulders
        c = P(g * 640, -330, -30)
        for r in range(6): R = 40 + 46 * r; k = max(6, round(math.tau * R / 52)); [fill(w, c + P(math.cos(a) * R * 0.96, 70 - 0.0011 * R * R - 0, math.sin(a) * R * 1.05), P(math.cos(a) * R / 420, 1, math.sin(a) * R / 420), P(-math.sin(a), 0, math.cos(a)), (43, 24, math.tau * R / k * 0.92), W.BLUE if r == 4 else GOLD, "big gold shoulders", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
        for i in range(30): a = math.tau * i / 30; e = P(math.cos(a), 0, math.sin(a)); [fill(w, c + P(e[0] * 276, -10 - 50 * m, e[2] * 300), e, UP, (34, 34 - 4 * (m % 2), 46), W.BLUE if m == 3 else GOLD, "big gold shoulders", 446, 1130) for m in range(4) if e[0] * g > -0.55]
    for h in range(7):                                                        # he had a blue coat, and it was a bit too small
        y = -440 - 76 * h; R = 560 - 26 * h; k = round(math.tau * R / 84)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; e = P(math.cos(a), 0, math.sin(a))
            if e[2] < -0.93: continue
            fill(w, e * R * P(1.1, 1, 0.8) + UP * y, e + UP * 0.12, UP, (math.tau * R / k * 0.95, 24, 72), W.BLUE if (i + h * 2) % 9 == 0 else COAT, "a coat, and it was a bit too small", 446, 1130)
        for g in (-1, 1): ball(P(g * (150 - 6 * h), y, -462 + 21 * h), 25, GOLD, "a coat, and it was a bit too small", 18, 12); fill(w, P(g * (84 - 4 * h), y, -468 + 21 * h), -Z, UP, (60, 16, 26), W.BLUE, "a coat, and it was a bit too small", 446, 1130)
    for i in range(20): a = math.tau * i / 20; [fill(w, P(math.cos(a) * 456, -330 - 44 * r, math.sin(a) * 400) + P(0, 0, 0), P(math.cos(a), 0.4, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (40, 26, 128), GOLD if r else W.BLUE, "a coat, and it was a bit too small", 446, 1130) for r in range(2)]
    for i in range(27):                                                       # a hat, with a feather in
        a = math.tau * i / 27; e = P(math.cos(a), 0, math.sin(a)); up = 90 * abs(math.cos(a)) ** 2.5; [fill(w, e * (420 + 78 * r) + UP * (330 + up * (r + 0.4) * 0.8), UP - e * 0.35 * up / 90, P(-e[2], 0, e[0]), (74, 24, math.tau * (420 + 78 * r) / 27 * 0.93), W.BLUE if r == 2 else COAT, "a hat, with a feather in", 446, 1130) for r in range(3)]
    for h in range(6): R = 330 + 14 * abs(h - 2.5); y = 400 + 72 * h; k = 26; [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.94, 26, 68), GOLD if h == 0 else W.BLUE if (i + h) % 9 == 0 else COAT, "a hat, with a feather in", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    pts = [P(300, 420, -190), P(470, 600, -230), P(540, 790, -200), P(480, 930, -140)]; tube(w, pts, [16, 16, 14, 12], W.BLUE, "a hat, with a feather in", 5, 40, lambda t, k: W.BLUE)
    for m in range(13): t = m / 12; p = P(300 + 330 * t - 130 * t ** 3, 440 + 480 * t, -200 - 60 * math.sin(3 * t)); d = W.unit(P(0.7 - 0.9 * t, 1, 0)); s = np.cross(d, -Z); [fill(w, p + s * g * (34 + 24 * q) + d * 20 * q, -Z, d + s * g * 0.9, (20, 12, 46), NOTE if q else GOLD, "a hat, with a feather in", 446, 1130) for g in (-1, 1) for q in (0, 1, 2)]
    disc(P(420, 890, -190), -Z, 64, W.BLUE, "a hat, with a feather in", 24, 14, lambda t: GOLD if t < 0.4 else NOTE if t < 0.7 else W.BLUE)
    for i in range(23):                                                       # a beard, and he was in charge of everything
        a = math.radians(-160 + 140 * i / 22); v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (430 + 48 * m) - Z * (180 - 26 * m), v * 0.5 - Z, v + P(-v[1], v[0], 0) * 0.5 * math.sin(i * 2 + m), (40, 24, 50), W.BLUE if (i + m) % 4 == 0 else NOTE, "in charge of everything", 446, 1130) for m in range(2 + (abs(i - 11) < 5))]
    for g in (-1, 1): [fill(w, P(g * (36 + 46 * m), -100 - 13 * (m - 1.4) ** 2 + 26, -466 + 12 * m), -Z, X, (32, 24, 44), NOTE, "in charge of everything", 446, 1130) for m in range(4)]; disc(P(g * 150, 110, -445), P(g * 0.3, 0.1, -1), 42, COAT, "in charge of everything", 21, 15)
    for n in range(13):                                                       # he printed his own money and it had his face on
        a = n * W.GOLDEN + 0.6; y = -560 + 1050 * ((n * 0.618) % 1); R = 800 + 120 * ((n * 0.7549) % 1); c = P(math.cos(a) * R, y, -abs(math.sin(a)) * 620 + 60); L = np.linalg.norm(c)
        if abs(c[0]) < 560: c[0] = math.copysign(620 + 60 * (n % 4), c[0] + 0.1)
        c = c * min(1, 1000 / np.linalg.norm(c)); q0 = P(0.5 * math.sin(n * 2), 0.3 * math.cos(n * 3), -1); e = W.unit(np.cross(UP + X * 0.5 * math.sin(n), q0)); u = W.unit(np.cross(q0, e)); [fill(w, c + e * 41 * x + u * 41 * y1, q0, e, (38, 12, 38), W.BLUE if x == 0 and y1 == 0 else NOTE if abs(x) == 2 or abs(y1) == 1 else W.BLUE, "his own money, with his face on", 446, 1130) for x in range(-2, 3) for y1 in (-1, 0, 1)]; ball(c - W.unit(q0) * -26, 17, COAT, "his own money, with his face on", 13, 11)
    d = W.unit(P(0.36, -1, 0)); h0 = P(-660, -500, -430); [fill(w, h0 + P(math.cos(b) * 62, math.sin(b) * 62, 0), P(math.cos(b), math.sin(b), 0), Z, (32, 24, 46), GOLD, "and a sword", 446, 1130) for b in [math.tau * z / 12 for z in range(12)]]; rod(h0 + d * 70, h0 + d * 480, 34, W.BLUE, "and a sword", 58)
    for x in range(-9, 10):                                                   # he looked at the pavements to see if they were alright
        for z in range(-8, 9): p = P(x * 96, -985, z * 96 - 20); fill(w, p, UP, X, (89, 20, 89), W.BLUE if (x * 2 + z) % 5 == 0 else NOTE, "he looked at the pavements", 446, 1130) if np.linalg.norm(p) < 1118 else None
    for n, x in enumerate((-290, -150)): c = P(x, -960, -470 - 30 * n); ball(c + UP * 62, (52, 30, 28), (GOLD, COAT)[n], "two dogs", 22, 12); ball(c + P(56, 96, 0), 27, (GOLD, COAT)[n], "two dogs", 18, 11); [rod(c + P(a, 46, b), c + P(a, 8, b), 13, (GOLD, COAT)[n], "two dogs", 32) for a in (-34, 34) for b in (-14, 14)]; rod(c + P(-54, 74, 0), c + P(-100, 112, 0), 12, W.BLUE, "two dogs", 28)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "two dogs", "in charge of everything", "his own money, with his face on", "and a sword", "a hat, with a feather in", "big gold shoulders")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hat": eye([460, 420, -1420], [60, 160, 0], 78),
    "low": eye([-700, -520, -1260], [0, -300, 0], 80),
    "side": eye([1160, 100, -900], [60, -20, 0], 86),
}
PARTS = {"nucleus": "Theymatch", "membrane": "Highstreet", "cytoplasm": ("Scroll", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pseudobiceros", "Time", 4), ("Kingfisher", "Time", 3), ("Paddlefish", "Charge", 4), ("Quetzal", "Mass", 4), ("Axolotl", "Mass", 2))]
HIVES = []
