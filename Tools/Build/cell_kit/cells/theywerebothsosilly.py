"""She has got the brush and it will be too short.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywerebothsosilly"
SEED = 3211
NAME = "She Had Got the Longest Hair and He Had Got a Watch"
DESCRIPTION = "It was the day before Christmas and she had got one dollar and eighty-seven cents. And she had counted it three times. And they had only got two nice things. He had got a gold watch, that was his grandad's, and it did not have a chain, so he looked at it when nobody was looking. And she had got hair that went down past her knees. So she went out and she sold it. She sold her hair, and the lady cut it all off, and she got twenty dollars. And she bought him a chain. And he came home and he just looked at her. He did not look cross, he just looked. And he had got her some combs. They were the ones from the window, with the jewels round the edge. And she said, it grows really fast. And she gave him the chain. And he sat down on the sofa and he put his hands behind his head and he said, I sold the watch. To get the combs. And then they had their tea. And my teacher said that they were the clever ones, and I had to think about that."
SUBJECT = "The Gift of the Magi, O. Henry, Della sells her long hair for a watch chain, Jim sells his watch for the combs"
ORIGIN = {
    "maker": "one dollar and eighty-seven cents",
    "today": "he has got the combs in his pocket",
    "needs": "it to grow really fast",
}
HAIR, WATCH, THEM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for m in range(3):                                                       # he had got a gold watch
        r = (500, 560, 520)[m]; z = (-150, 0, 130)[m]; n = round(math.tau * r / 66)
        for i in range(n):
            a = math.tau * i / n; v = P(math.cos(a), math.sin(a), 0)
            fill(w, v * r + Z * z, v - Z * (0.7, 0, -0.7)[m], P(-math.sin(a), math.cos(a), 0), (120, 34, 62), W.BLUE if i % 6 == 0 else WATCH, "he had got a gold watch", 446, 1130)
    for i in range(12):                                                      # the numbers
        a = math.tau * i / 12; v = P(math.cos(a), math.sin(a), 0)
        for g in ((0,) if i % 3 else (-1, 0, 1)): fill(w, v * 446 + P(-math.sin(a), math.cos(a), 0) * 26 * g - Z * 236, -Z, v, (18, 24, 76), W.BLUE if i % 3 == 0 else WATCH, "he looked at it when nobody was looking", 446, 1130)
    for i in range(60):
        a = math.tau * i / 60
        if i % 5: fill(w, P(math.cos(a) * 470, math.sin(a) * 470, -226), -Z, P(math.cos(a), math.sin(a), 0), (13, 18, 30), WATCH, "he looked at it when nobody was looking", 446, 1130)
    for m in range(4): fill(w, P(0, 610 + 38 * m, 0), Z, UP, (110 - 16 * m, 80, 36), W.BLUE if m % 2 else WATCH, "he had got a gold watch", 446, 1130)
    for i in range(18):
        a = math.tau * i / 18; fill(w, P(math.cos(a) * 118, 850 + math.sin(a) * 104, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (36, 36, 42), W.BLUE if i % 5 == 0 else WATCH, "he had got a gold watch", 446, 1130)
    c0 = []                                                                  # and she had got hair that went down past her knees
    for i in range(76):                                                      # it goes through the ring, where the chain should be
        t = i / 75; a = 0.92 + 0.42 * math.sin(2.6 * math.pi * t) * min(1, 3 * t)
        r = 60 + 690 * math.sin(math.pi * min(1, t * 0.62 + 0.02)) ** 0.8
        p = P(-math.sin(a) * r * 1.0, 900 - 1640 * t ** 1.05, -60 - 0 * t - math.cos(a) * r * 0.86)
        q = np.linalg.norm(p); p = p * (min(1, 1010 / q) if q > 700 else 700 / q); c0.append(p)
    for s0 in range(3):
        pts = []; 
        for i, p in enumerate(c0):
            d = W.unit(c0[min(i + 1, 75)] - c0[max(i - 1, 0)]); x = W.unit(np.cross(d, W.unit(p))); y = W.unit(p)
            b = 0.62 * i + math.tau * s0 / 3; k = 0.55 + 0.45 * min(1, 5 * i / 75)
            pts.append(p + (x * math.cos(b) * 92 + y * math.sin(2 * b) * 30) * k)
        tube(w, pts, [54 * (0.55 + 0.45 * min(1, 5 * i / 75)) for i in range(76)], HAIR, "she had got hair that went down past her knees", 7, 46, lambda t, g: W.BLUE if g == s0 else HAIR)
    e0 = c0[-1]; d0 = W.unit(c0[-1] - c0[-3])                                # the lady cut it all off
    for i in range(40):
        g = i * W.GOLDEN; x, y = W.tangent_pair(d0); v = x * math.cos(g) + y * math.sin(g); r = 13 * math.sqrt(i + 0.5)
        for j in range(3):
            p = e0 + v * r * (1 + 0.45 * j) + d0 * (30 + 58 * j)
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, v, d0 + v * 0.4, (16, 14, 56), W.BLUE if i % 4 == 0 else HAIR, "the lady cut it all off", 446, 1130)
    rb = c0[-5]
    for i in range(14):
        a = math.tau * i / 14; x, y = W.tangent_pair(d0); v = x * math.cos(a) + y * math.sin(a)
        fill(w, rb + v * 112, v, np.cross(d0, v), (74, 18, 52), THEM if i % 3 else W.BLUE, "the lady cut it all off", 446, 1130)
    for e, base in ((-1, P(560, 520, -330)), (1, P(690, -120, -420))):       # he had got her some combs
        u = W.unit(P(0.25 * e, 1, 0)); s = W.unit(np.cross(u, W.unit(base))); n0 = W.unit(base); base = n0 * max(np.linalg.norm(base), 800)
        for i in range(-6, 7):
            b = base + s * 36 * i + u * (40 - 1.5 * i * i)
            if np.linalg.norm(b) < 1100:
                fill(w, b, n0, s, (62, 26, 37), THEM if i % 3 else W.BLUE, "the ones with the jewels round the edge", 446, 1130)
                if i % 2 == 0: ball(b + u * 52, 21, WATCH, "the ones with the jewels round the edge", 9, 13)
                for j in range(4): fill(w, b - u * (52 + 44 * j), n0, u, (18 - 3 * j, 20, 43), W.BLUE if j == 3 else THEM, "the ones with the jewels round the edge", 446, 1130)
    sf = P(0, -800, -420)                                                    # and he sat down on the sofa
    for i in range(-6, 7):
        x = 58 * i
        for k in range(3): fill(w, sf + P(x, 0, -56 + 56 * k), UP, X, (54, 52, 55), W.BLUE if (i + k) % 4 == 0 else THEM, "he sat down on the sofa", 446, 1130)
        for m in range(4): fill(w, sf + P(x, 50 + 48 * m, 128 + 10 * m), -Z, UP, (55, 40, 46), W.BLUE if m == 3 or (i % 3 == 0 and m == 1) else THEM, "he sat down on the sofa", 446, 1130)
    for g in (-1, 1):
        for m in range(4):
            for k in range(3): fill(w, sf + P(g * 410, -10 + 44 * m, -56 + 58 * k), X * g, UP, (56, 44, 42), W.BLUE if m == 3 else THEM, "he sat down on the sofa", 446, 1130)
    sit(w, sf + P(150, 60, 10), W.unit(P(-0.35, 0, -1)), WATCH, 1.9, ((0.2, 1.4), (0.2, 1.4)), "he put his hands behind his head")
    h2 = sit(w, sf + P(-170, 60, 10), W.unit(P(0.45, 0, -1)), HAIR, 1.8, ((0.7, 0.6), (0.6, 0.4)), "she said it grows really fast")
    for i in range(18):
        g = i * W.GOLDEN; y = 1 - 1.1 * (i + 0.5) / 18; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        fill(w, h2 + q * 62, q, W.tangent_pair(q)[0], (24, 14, 34), W.BLUE if i % 4 == 0 else HAIR, "she said it grows really fast", 446, 1130)
    for i in range(16):                                                      # and she gave him the chain
        t = i / 15; p = sf + P(-110 + 230 * t, 185 - 90 * math.sin(math.pi * t), -140)
        fill(w, p, UP if i % 2 else Z, X - UP * 0.9 * math.cos(math.pi * t), (22, 13, 24), WATCH if i % 3 else W.BLUE, "she gave him the chain", 446, 1130)
    for m in range(4):                                                       # it was the day before Christmas
        c = P(560, -830 + 95 * m, -560); r = 150 - 34 * m; n = round(math.tau * r * 0.62 / 50)
        for i in range(n):
            a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); p = c + v * r * 0.62
            if np.linalg.norm(p) < 1112: fill(w, p, v + UP * 0.9, UP - v * 0.9, (40, 15, 110 - 14 * m), W.BLUE if i % 4 == m % 4 else THEM, "it was the day before Christmas", 446, 1130)
    fill(w, P(560, -430, -560), Z, UP, (44, 18, 60), WATCH, "it was the day before Christmas", 446, 1130)
    for i in range(-12, 13):
        for k in range(-13, 10):
            p = P(66 * i, -885, 66 * k)
            if np.linalg.norm(p) < 1112 and (i * 2 + k) % 9: fill(w, p, UP, X, (61, 18, 62), W.BLUE if max(abs(i), abs(k)) % 3 == 0 else THEM if (i + k) % 2 else HAIR, "they had their tea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the lady cut it all off", "she had got hair that went down past her knees", "he had got a gold watch", "he looked at it when nobody was looking", "the ones with the jewels round the edge", "she gave him the chain", "she said it grows really fast", "he put his hands behind his head", "limb", "he sat down on the sofa", "it was the day before Christmas", "they had their tea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sofa": eye([60, -420, -1290], [0, -620, -300], 82),
    "ends": eye([-1000, 120, -780], [-200, 0, -100], 96),
    "comb": eye([1020, 240, -720], [360, -60, -160], 92),
}
PARTS = {"nucleus": "Itcanwait", "membrane": "PaperChains", "cytoplasm": ("Snowflake", "even"), "sky": "Leadlight"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Time", 4), ("Caprella", "Mass", 4), ("Pseudobiceros", "Space", 4), ("Lampris", "Charge", 4), ("Poodle", "Mass", 4))]
HIVES = []
