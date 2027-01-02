"""It is a cup and they have both had some.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itsaysdonotdrinkthis"
SEED = 3327
NAME = "It Was in the Wrong Bottle"
DESCRIPTION = "He was only bringing her on the boat, for his uncle. She was going to marry his uncle. And she had never seen him, and she did not want to, and she hated this one as well, because of something with a sword. And she had a box from her mum with bottles in. And one is for if you are poorly, and one is for if you want to be dead. And she said to the maid, get that one. And the maid could not do it. So she looked along the row and she got a different one. And it was the one for the wedding night, so that she would like the old man. And they had half each. And they stood there, and they waited to be dead. And they looked at each other. And they went on not being dead. And then somebody shouted that they could see the land. And everybody was putting their hats on, and there were trumpets, and these two did not know what day it was. And he said, what king. And after that it went wrong for years. And in the end he is very poorly and he is waiting for her ship, and if she is on it then it will have a white sail, and if she is not it will be black. And it was white. And his wife was looking out of the window. And she said, it is black."
SUBJECT = "Tristan and Isolde: the love potion drunk by mistake on the ship to Cornwall, Brangane's casket of phials, one goblet between them, the white sail and the black sail"
ORIGIN = {
    "maker": "her mum, who was good at medicine",
    "today": "there was none left in it",
    "needs": "the right bottle",
}
SHIP, SEA, SAIL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i in range(-10, 11):                                                  # it will have a white sail, or it will be black
        for j in range(-6, 9):
            x = i * 80 * (1 - 0.012 * (j + 6)); y = j * 74 + 30; z = 430 - 0.00042 * x * x - 0.0005 * (y - 60) ** 2
            if abs(x) > 830 - 14 * (j + 6): continue
            n = P(-0.00084 * x, -0.001 * (y - 60), -1); p = P(x, y, z)
            if 456 < np.linalg.norm(p) < 1100: fill(w, p, n, UP, (75, 20, 69), SAIL if i > 0 or (i == 0 and j % 2) else SHIP if j in (-6, 8) else W.BLUE, "she said it is black" if i > 0 else "and it was white", 446, 1130)
    rod(P(-880, 640, 400), P(880, 640, 400), 34, SHIP, "it will have a white sail", 60, 5); rod(P(-760, -470, 380), P(760, -470, 380), 30, SHIP, "it will have a white sail", 60, 5)
    for g in (-1, 1): [rod(P(g * (800 - 30 * q), 620, 380), P(g * (520 + 60 * q), -520, 60 - 90 * q), 10, SHIP, "it will have a white sail", 60) for q in range(3)]
    half = lambda t: 470 * max(0.02, 1 - abs(t) ** 2.6) ** 0.6                # he was only bringing her on the boat
    for i in range(-13, 14):
        t = i / 13.4; b = half(t); lift = 170 * abs(t) ** 2.6
        for r in range(6):
            q = 1 - 0.13 * r - 0.028 * r * r
            for g in (-1, 1): p = P(t * 900 * (1 - 0.03 * r), -560 - 62 * r + lift, g * b * q - 60); fill(w, p, P(0.9 * t, -0.3 - 0.1 * r, g), P(1, 0.35 * t * abs(t), -g * 0.5 * t * abs(t)), (58, 22, 68), W.BLUE if r == 1 or (i % 5 == 0 and r == 0) else SAIL if r == 0 else SHIP, "she was only going on the boat", 446, 1130) if np.linalg.norm(p) < 1115 else None
        for z in range(-5, 6): fill(w, P(t * 900, -600 + 0.6 * lift, z * 76 - 60), UP, X, (70, 20, 62), W.BLUE if z % 3 == 0 else SHIP, "she was only going on the boat", 446, 1130) if abs(z * 76) < b - 40 and abs(t) < 0.9 else None
    for m in range(6): [fill(w, P(-900 - 12 * m + 40 * (m > 3), -330 + 62 * m, -60 + 24 * q), P(-1, 0.2, 0), UP, (22, 40, 58), W.BLUE if m == 5 else SAIL, "she was only going on the boat", 446, 1130) for q in (-1, 0, 1)]
    for x, f0, d in ((-170, 1, SAIL), (190, -1, SEA)):                        # they had half each
        c = P(x, -586, -415); man(w, c, UP, P(f0, 0, -0.25), d, 1.75, ((1.5, 1.1), (0.4, 0.5)), part="they looked at each other")
        [fill(w, c + UP * 182 * 1.75 + P(-f0 * (40 + 8 * m), 30 - 34 * m, q * 22), P(-f0, 0.4, 0), UP, (21, 15, 33), W.BLUE if m == 4 else SHIP if d is SAIL else d, "they looked at each other", 446, 1130) for m in range(5 if d is SAIL else 2) for q in (-1, 0, 1)]
    cu = P(10, -290, -520)                                                    # and they had both had some
    for h, (y, R) in enumerate(((-86, 44), (-70, 20), (-44, 13), (-18, 24), (8, 48), (36, 60), (64, 66))): k = max(6, round(math.tau * R / 24)); [fill(w, cu + P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), -0.5 if h in (3, 4) else 0.1, math.sin(a)), UP, (math.tau * R / k * 0.9, 13, 26), W.BLUE if h == 6 or h == 2 else SHIP, "they had half each", 446, 1130) for a in [math.tau * i / k for i in range(k)]]
    for m in range(9): fill(w, cu + P(18 * math.sin(m * 0.9), 110 + 30 * m, 14 * math.cos(m)), -Z, P(0.6 * math.cos(m * 0.9), 1, 0), (20 - m, 12, 29), W.BLUE if m % 3 == 2 else SEA, "they had half each", 446, 1130)
    bx = P(520, -560, -300)                                                   # a box from her mum with bottles in
    for q in range(4):
        [fill(w, bx + P(-108 + 72 * q, 4, -56 * g), Z, X, (56, 14, 68), W.BLUE if q % 2 else SAIL, "with bottles in", 446, 1130) for g in (-1, 1)]
        for h, (y, R) in enumerate(((20, 24), (48, 26), (76, 22), (98, 10), (116, 12))): [fill(w, bx + P(-108 + 72 * q, y, 0) + P(math.cos(a) * R, 0, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (R * 0.95, 11, 25 if h < 3 else 18), W.BLUE if h == 4 else (SEA, SHIP, SEA, SAIL)[q], "with bottles in", 446, 1130) for a in [math.tau * i / 6 for i in range(6)]] if q != 2 else None
    c = P(700, -520, -170); man(w, c, UP, P(-0.8, 0, -0.5), SEA, 1.4, ((0.9, 1.6), (0.8, 1.6)), part="the maid could not do it")
    for r in range(7):                                                        # somebody shouted that they could see the land
        z = -760 + 190 * r; [fill(w, P(x * 88, -850 + 46 * math.sin(x * 0.9 + r * 1.7), z), P(-0.45 * math.cos(x * 0.9 + r * 1.7), 1, 0), X, (120, 22, 86), W.BLUE if math.sin(x * 0.9 + r * 1.7) > 0.72 else SEA, "somebody shouted that they could see", 446, 1130) for x in range(-9, 10) if np.linalg.norm(P(x * 88, -850, z)) < 1100 and abs(z + 60) > 0]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "with bottles in", "they had half each", "they looked at each other", "limb", "the maid could not do it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "them": eye([-60, -160, -1340], [0, -420, 0], 62),
    "sail": eye([-900, 260, -1160], [0, 60, 0], 84),
    "box": eye([960, -260, -1040], [360, -460, 0], 74),
}
PARTS = {"nucleus": "Hearts", "membrane": "Shipanddolphins", "cytoplasm": ("Wineglass", "even"), "sky": "Verycarefulnow"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CoconutCrab", "Time", 4), ("Solaster", "Charge", 4), ("Puffer", "Mass", 4), ("Chelmon", "Space", 4), ("Thunnus", "Space", 4))]
HIVES = []
