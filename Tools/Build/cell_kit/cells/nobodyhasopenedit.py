"""It is a river and you must not drink it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyhasopenedit"
SEED = 3226
NAME = "They Know Where It Is but They Are Leaving It Alone"
DESCRIPTION = "There is a hill and it is a very neat hill, and it is because there is somebody in it. He was the first one, the first emperor. And he did not want to die, he sent people off in boats to look for a medicine, and they did not come back. So he had a whole country made under the ground. And it had got rivers in it, and they were made of mercury, that is the silver stuff that goes into balls, and there was a machine to make it go round and round. And there was a sky, and it had got pearls for all of the stars. And the candles were made of fish oil so that they would never go out. And there were crossbows, and if you opened the door they would shoot you, all by themselves. And they planted grass on the top. And the people who had made the crossbows were still inside when they shut it. And there are eight thousand soldiers next door but nobody has ever opened this one. They put a thing in the soil and it said, yes, there is a lot of mercury. So it might all be true. It might be still going round."
SUBJECT = "Tomb of the First Emperor Qin Shi Huang, rivers of flowing mercury, ceiling of pearls for stars, automatic crossbows, unopened mound"
ORIGIN = {
    "maker": "a man who did not want to die",
    "today": "it might be still going round",
    "needs": "nobody to open the door",
}
EARTH, KING, RIVER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(-6, 7):                                                   # he was the first emperor
        for k in range(-9, 10):
            p = P(52 * i, 520 - 0.05 * 52 * k, 62 * k - 20); fill(w, p, UP, Z, (50, 26, 60), W.BLUE if abs(i) == 6 or abs(k) == 9 else KING, "he was the first emperor", 446, 1130)
    for e in (-1,):                                                          # and there were beads
        for i in range(-6, 7):
            for m in range(6 + (abs(i) % 2)):
                p = P(48 * i, 476 - 44 * m, e * 565 - 20)
                if np.linalg.norm(p) > 480: ball(p, 14, RIVER if (m + i) % 3 == 0 else W.BLUE, "it had got pearls for all of the stars", 6, 13)
    for i in range(26):
        a = math.tau * i / 26; fill(w, P(math.cos(a) * 400, 400, math.sin(a) * 400), P(math.cos(a), 0, math.sin(a)), UP, (92, 24, 150), W.BLUE if i % 4 == 0 else EARTH, "he was the first emperor", 446, 1130)
    for e in (-1, 1): 
        for m in range(3): fill(w, P(e * 455, 330 - 60 * m, -40), X * e, UP, (60, 40, 57), W.BLUE if m == 1 else KING, "he was the first emperor", 446, 1130)
        tube(w, [P(e * 340, -430, 40), P(e * 700, -480, -60), P(e * 745, -630, -335), P(e * 330, -660, -575)], [140, 150, 150, 130], KING, "he had a whole country made under the ground", 13, 54, lambda t, g: W.BLUE if t > 2.7 or 1.4 < t < 1.55 else EARTH if g % 4 == 0 else KING)
    for i in range(-5, 6):                                                   # his front, with a dragon on it
        for m in range(6):
            a = -math.pi / 2 + i * 0.15; p = P(math.cos(a) * (440 + 26 * m), -430 - 62 * m, math.sin(a) * (400 + 34 * m))
            if np.linalg.norm(p) > 480: fill(w, p, P(math.cos(a), 0.15, math.sin(a)), UP, (72, 20, 59), W.BLUE if i in (-1, 1) else RIVER if abs(i + 2 * math.sin(m * 1.3)) < 1 else KING, "he had a whole country made under the ground", 446, 1130)
    def rv(t, k):                                                            # and it had got rivers in it
        a = 2.35 * math.tau * t; r = 560 + 420 * t + 34 * math.sin(5 * a) + k * 40; y = -560 - 330 * t
        p = P(math.cos(a) * r, y, math.sin(a) * r); q = np.linalg.norm(p); return p * min(1, 1090 / q)
    for i in range(210):
        for k in range(-1, 2):
            t = (i + 0.5) / 210; p = rv(t, k); d = W.unit(rv(t + 0.002, k) - rv(t - 0.002, k))
            if 500 < np.linalg.norm(p) < 1112: fill(w, p, UP + d * 0.25 * math.sin(i), np.cross(UP, d), (np.linalg.norm(rv(t + 0.0048, k) - p) * 0.92, 18, 38), W.BLUE if (i + k) % 4 == 0 else RIVER, "it had got rivers in it and they were made of mercury", 446, 1130)
        if i % 3 == 0:                                                       # with hills in between
            p = rv((i + 0.5) / 210, 0); o = W.unit(P(p[0], 0, p[2])); p = p + o * 98 + UP * 10
            if np.linalg.norm(p) < 1100: fill(w, p + UP * 14, o + UP * 0.8, UP, (58, 40, 60 + 26 * (i % 2)), W.BLUE if i % 4 == 0 else EARTH, "he had a whole country made under the ground", 446, 1130)
    for m in range(11):                                                      # there is a hill and it is a very neat hill
        s0 = 980 - 74 * m; y = 60 + 88 * m
        for e, ax in ((1, 0), (-1, 0), (1, 1)):
            n = int(s0 / 78)
            for i in range(-n, n + 1):
                x, z = (e * s0 * 0.86, 78 * i * 0.86) if ax == 0 else (78 * i * 0.86, s0 * 0.86); p = P(x, y, z)
                if 540 < np.linalg.norm(p) < 1112: fill(w, p, (X * e if ax == 0 else Z) + UP * 0.8, UP - (X * e if ax == 0 else Z) * 0.8, (64, 22, 106), W.BLUE if (i + 2 * m) % 9 == 0 else RIVER if m % 4 == 3 else EARTH, "there is a hill and it is a very neat hill", 446, 1130)
    for n in range(8):                                                       # and there were crossbows
        a = -math.pi / 2 + (n - 3.5) * 0.44; c = P(math.cos(a) * 850, -420 - 50 * (n % 2), math.sin(a) * 850); f = P(math.cos(a), 0.1, math.sin(a)); s = W.unit(np.cross(UP, f))
        if abs(n - 3.5) < 1: c = c - UP * 330; c = c * min(1, 1000 / np.linalg.norm(c))
        for i in range(-2, 3): fill(w, c + f * 38 * i, UP, f, (22, 24, 36), KING if i % 2 else W.BLUE, "there were crossbows and they would shoot you", 446, 1130)
        for i in range(-4, 5): 
            p = c + f * (70 - 6 * i * i) + s * 30 * i; fill(w, p, UP, s - f * 0.4 * i, (18, 22, 31), W.BLUE if abs(i) == 4 else KING, "there were crossbows and they would shoot you", 446, 1130)
        for i in range(3): fill(w, c + f * (40 + 38 * i) + UP * 24, UP, f, (13, 13, 36), RIVER if i == 2 else W.BLUE, "there were crossbows and they would shoot you", 446, 1130)
    for n in range(7):                                                       # the candles were made of fish oil
        a = -math.pi / 2 + (n - 3) * 0.5; c = P(math.cos(a) * 690, -860, math.sin(a) * 640)
        for m in range(4): fill(w, c + UP * 44 * m, P(math.cos(a), 0, math.sin(a)), UP, (34 if m else 66, 34 if m else 66, 42), W.BLUE if m % 2 else EARTH, "the candles were made of fish oil", 446, 1130)
        for g in range(4): b = math.tau * g / 4; fill(w, c + UP * 196 + P(math.cos(b), 0, math.sin(b)) * 14, P(math.cos(b), 0, math.sin(b)), UP, (18, 13, 58), KING if g % 2 else W.BLUE, "the candles were made of fish oil", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were crossbows and they would shoot you", "it had got pearls for all of the stars", "the candles were made of fish oil", "he was the first emperor", "limb", "he had a whole country made under the ground", "it had got rivers in it and they were made of mercury", "there is a hill and it is a very neat hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "beads": eye([-360, 160, -1290], [0, 220, -200], 82),
    "river": eye([860, -260, -960], [100, -480, -100], 92),
    "bow": eye([-1060, -360, -420], [-200, -300, 0], 90),
}
PARTS = {"nucleus": "Andbreathe", "membrane": "Beads", "cytoplasm": ("Quietafternoon", "even"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.59},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Mass", 4), ("Badger", "Time", 4), ("Podiceps", "Space", 4), ("Swan", "Mass", 3), ("Cyanea", "Charge", 4))]
HIVES = []
