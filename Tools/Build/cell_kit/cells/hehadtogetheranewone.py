"""He did it when she was asleep and he thought it was funny.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtogetheranewone"
SEED = 3232
NAME = "It Is Real Gold and It Grows"
DESCRIPTION = "She had got the best hair out of everybody. It was yellow and it went all the way down, like a field. And there was one of them who could not leave things alone, and he got in when she was asleep and he cut it all off. All of it. And in the morning her husband was so angry that he was going to break every bone in him, and he is the one with the hammer. So he said, wait, wait, I will get her some new hair. And he went down under the ground where the dwarfs are, and he said nice things to them, and they made some out of gold. It was so thin that it moved when you breathed on it. And you just put it on her head and it stuck, and it grew, like the other sort. And she had a look in the mirror. And while they were at it they made a ship that folds up and goes in your pocket."
SUBJECT = "Sif's golden hair: Loki cuts off the hair of Thor's wife Sif, and the dwarfs, the sons of Ivaldi, spin her new living hair from gold; Skidbladnir the folding ship; Norse myth"
ORIGIN = {
    "maker": "four dwarfs, because he asked them nicely",
    "today": "it has got longer since breakfast",
    "needs": "a very big comb",
}
HAIR, GOWN, DWARF = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def lock(a, r0, y0, sp, wv, k, dm):                                      # it was so thin that it moved when you breathed on it
        q = None
        for m in range(40):
            t = m / 39
            y = y0 - 1450 * t ** 1.1; r = r0 + 270 * math.sin(min(1, t * 3.2) * math.pi / 2) - 30 + sp * max(0, t - 0.35) ** 1.4; b = a + wv * math.sin(7 * t + 3 * a) * t
            p = P(math.cos(b) * r, y, math.sin(b) * r); n0 = np.linalg.norm(p); p = p * min(1, 1090 / n0)
            if q is not None and np.linalg.norm(p) > 455 and np.linalg.norm(p - q) > 12:
                o = W.unit(P(math.cos(b), 0.2, math.sin(b))); fill(w, (p + q) / 2, o, W.unit(p - q), (k, 13, np.linalg.norm(p - q) * 0.96), W.BLUE if m == 39 else dm(m), "it was real gold and it grew", 446, 1130)
            q = p
    for i in range(46):
        a = -math.pi / 2 + 0.80 + (math.tau - 1.60) * i / 45
        lock(a, 260, 560, 560, 0.16, 58, lambda m: W.BLUE if (i + m // 5) % 5 == 0 else HAIR)
    for i in range(24):
        a = -math.pi / 2 + 1.0 + (math.tau - 2.0) * i / 23
        lock(a, 340, 600, 760, 0.22, 44, lambda m: GOWN if i % 6 == 0 and m % 4 == 0 else W.BLUE if i % 3 == 0 else HAIR)
    for i in range(22):                                                      # and a parting
        a = math.tau * i / 22
        for m in range(4): fill(w, P(math.cos(a) * (60 + 66 * m), 640 - 14 * m * m * 0.6, math.sin(a) * (60 + 66 * m)), UP + P(math.cos(a), 0, math.sin(a)) * 0.25 * m, P(math.cos(a), -0.2 * m, math.sin(a)), (16 + 18 * m, 15, 62), W.BLUE if (i + m) % 6 == 0 else HAIR, "it was real gold and it grew", 446, 1130)
    for i in range(20):                                                      # the band that held it on
        a = -math.pi / 2 + (i - 9.5) * 0.105; p = P(math.cos(a) * 470, 300 + 36 * math.cos((i - 9.5) * 0.32), math.sin(a) * 470); fill(w, p, P(math.cos(a), 0.3, math.sin(a)), UP, (44, 24, 46), DWARF if i % 3 else W.BLUE, "you just put it on her head and it stuck", 446, 1130)
    for e in (-1, 1):                                                        # and two plaits
        for m in range(17):
            y = 60 - 56 * m; x = e * (440 + 50 * math.sin(m * 0.22)); z = -330 - 14 * m
            for g in (-1, 1): fill(w, P(x + g * 27, y, z), -Z, UP + X * g * 0.7, (44, 40, 66), W.BLUE if m % 6 == 5 else HAIR if (m + g) % 4 else GOWN, "she had got the best hair out of everybody", 446, 1130)
        for g in range(6): fill(w, P(e * 474 + 13 * (g - 2.5), -920, -590), -Z, UP + X * 0.1 * (g - 2.5), (12.5, 13, 84), HAIR if g % 2 else W.BLUE, "she had got the best hair out of everybody", 446, 1130) if False else None
    for m in range(7):                                                       # a gown
        r = 200 + 40 * m; n = round(math.tau * r / 72)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * r * 1.2, -470 - 66 * m, v[2] * r)
            if np.linalg.norm(p) > 470: fill(w, p, v + UP * 0.4, UP - v * 0.4, (math.tau * r / n * 1.04, 48, 66), W.BLUE if m == 0 or (i + m) % 7 == 0 else GOWN, "in the morning", 446, 1130)
    lk = P(-560, -760, -420); f = W.unit(P(0.7, 0, -0.6)); s = np.cross(UP, f); man(w, lk, UP, f, GOWN, 1.75, ((0.9, 0.9), (1.0, 0.7)), 0.15, hat=DWARF, part="there was one of them who could not leave things alone")
    h = lk + f * 170 + UP * 260                                              # and he cut it all off
    for g in (-1, 1):
        d = W.unit(f * 0.7 + UP * 0.9 + s * 0.35 * g); rod(h, h + d * 230, 28, W.BLUE, "he cut it all off", 48)
        for i in range(8): a = math.tau * i / 8; fill(w, h - d * 60 + d * math.cos(a) * 42 + s * math.sin(a) * 34, d * math.cos(a) + s * math.sin(a), -d * math.sin(a) + s * math.cos(a), (16, 15, 25), DWARF, "he cut it all off", 446, 1130)
    for i in range(12): fill(w, lk + P(-60 + 22 * i, 8 + 9 * (i % 3), -130 - 13 * (i % 4)), UP, P(math.cos(i), 0, math.sin(i)), (13, 13, 84), HAIR if i % 3 else W.BLUE, "he cut it all off", 446, 1130)
    av = P(450, -760, -420)                                                  # they made some out of gold
    for m, (ww, hh) in enumerate(((120, 40), (74, 60), (170, 44))): fill(w, av + UP * (0, 52, 106)[m], UP, X, (96, hh, ww), W.BLUE if m == 1 else DWARF, "the dwarfs were under the ground and they made some out of gold", 446, 1130)
    for (dx, dz, up) in ((-170, 30, 1.3), (180, 10, 0.4), (40, -190, 1.3)):
        c = av + P(dx, 0, dz); f = W.unit(-P(dx, 0, dz)); s = np.cross(UP, f); man(w, c, UP, f, DWARF, 1.05, ((0.4, up), (0.8, 0.7)), 0.1, hat=W.BLUE, part="the dwarfs were under the ground and they made some out of gold")
        for i in range(3): fill(w, c + UP * (150 - 26 * i) + f * 44, f, UP, (52 - 14 * i, 14, 25), W.BLUE if i else GOWN, "the dwarfs were under the ground and they made some out of gold", 446, 1130)
        if up > 1: q = c + UP * 270 + f * 60; rod(q - f * 20, q + UP * 90, 15, W.BLUE, "the dwarfs were under the ground and they made some out of gold", 40); fill(w, q + UP * 108, f, np.cross(UP, f), (40, 40, 84), DWARF, "the dwarfs were under the ground and they made some out of gold", 446, 1130)
    for i in range(-13, 14):                                                 # under the ground
        for k in range(-13, 14):
            p = P(70 * i, -960 + 20 * math.sin(i * 1.7 + k), 70 * k)
            if np.linalg.norm(p) < 1112 and (i + 2 * k) % 5: fill(w, p, UP + X * 0.2 * math.sin(i + k), X, (66, 24, 66), W.BLUE if (i * k) % 5 == 2 else DWARF, "the dwarfs were under the ground and they made some out of gold", 446, 1130)
    sh = P(70, -700, -760)                                                   # a ship that folds up and goes in your pocket
    for i in range(-5, 6):
        for g in (-1, 1): fill(w, sh + X * 30 * i + P(0, 1.7 * i * i, g * (44 - 1.6 * i * i)), Z * g - UP * 0.5, X + UP * 0.10 * i, (50, 13, 28), DWARF if i % 2 else W.BLUE, "they made a ship that folds up and goes in your pocket", 446, 1130)
    rod(sh, sh + UP * 200, 15, W.BLUE, "they made a ship that folds up and goes in your pocket", 44)
    for i in range(4):
        for k in range(3): fill(w, sh + P(-66 + 44 * i, 80 + 44 * k, -26 - 8 * (1.5 - abs(i - 1.5))), -Z, UP, (41, 13, 41), GOWN if (i + k) % 2 else W.BLUE, "they made a ship that folds up and goes in your pocket", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he cut it all off", "there was one of them who could not leave things alone", "the dwarfs were under the ground and they made some out of gold", "limb", "they made a ship that folds up and goes in your pocket", "she had got the best hair out of everybody", "you just put it on her head and it stuck", "in the morning", "it was real gold and it grew")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shears": eye([-760, -420, -1190], [-300, -520, -300], 84),
    "dwarfs": eye([700, -460, -1160], [260, -640, -300], 82),
    "back": eye([420, 380, 1220], [0, 0, 0], 98),
}
PARTS = {"nucleus": "Shears", "membrane": "Knitting", "cytoplasm": ("Spark", "streams"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lepas", "Space", 4), ("VelvetWorm", "Mass", 4), ("Ailurus", "Time", 4), ("Hylobates", "Charge", 4), ("Sloth", "Mass", 2))]
HIVES = []
