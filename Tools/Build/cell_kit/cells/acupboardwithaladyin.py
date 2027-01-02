"""Two men are carrying a cupboard and there is a lady in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "acupboardwithaladyin"
SEED = 3020
NAME = "Her Hair Would Not Go In"
DESCRIPTION = "It is a cupboard with a chair in, and it has got windows with curtains, and it has not got any wheels. It has got two poles, and there is a man at the front and there is a man at the back, and they run. And they shout have care! have care! and you have to get against the wall. And she can not stand up in there. And her hair is so tall that they had to make the roof open, like a boiled egg, and it came out of the top. It had a ship in it. And she could get in it in her own bedroom! They came right up the stairs and they got her, and they put her down again in somebody else's hall, and her shoes never touched anything. It was all mud, and worse. The one at the back can not see where he is going. All that he has ever seen of the whole of Bath is the back of a cupboard. And there was one where the bottom fell out. And they did not notice, because she was too polite to say. So she had to run as well, inside it, all the way to the dance."
SUBJECT = "a sedan chair carried by two chairmen on poles, a lady with a towering wig and the roof hinged open, eighteenth century Bath"
ORIGIN = {
    "maker": "a lot of mud, and worse",
    "today": "the bottom has fallen out, and she is too polite to say",
    "needs": "to get to the dance",
}
CHAIR, MEN, LADY = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    B, D = 440, 430
    ys = [-500 + 48 * j for j in range(21)]
    for q in range(4):                                                       # it is a cupboard with a chair in
        g = math.pi / 2 * q
        o = P(math.cos(g), 0, math.sin(g))
        s = P(-math.sin(g), 0, math.cos(g))
        far, half = (B, D) if q % 2 == 0 else (D, B)
        n = 19
        for i in range(n):
            x = (2 * (i + 0.5) / n - 1) * half
            for j, y in enumerate(ys):
                a = abs(i - n // 2)
                window = a <= 6 and 6 <= j <= 17 - (1 if a >= 5 else 0) - (1 if a == 6 else 0)
                if window:
                    continue
                rim = a in (7,) and 5 <= j <= 18 or j in (5, 18) and a <= 7
                bulge = 24 * math.sin(math.pi * j / 20)
                fill(w, o * (far + bulge) + s * x + UP * y, o, UP, (2 * half / n * 0.94, 15, 45), W.BLUE if rim or j == 0 else CHAIR, "cupboard", 424, 1172)
        for e in (-1, 1):                                                    # and it has got curtains
            for j in range(11):
                t = j / 10
                x = e * half * (0.68 - 0.30 * abs(t - 0.35) ** 1.0 * 1.2)
                for k in range(3):
                    fill(w, o * (far - 6) + s * (x - e * 34 * k * (0.5 + t)) + UP * (-200 + 48 * j + 20), o, UP, (30 * (0.5 + t), 13, 46), LADY, "curtains", 424, 1172)
    for k in (-1, 1):                                                        # they had to make the roof open, like a boiled egg
        for i in range(9):
            for j in range(17):
                z = (2 * (j + 0.5) / 17 - 1) * (D + 20)
                a = 1.05
                q = P(k * (B - 20) + k * 47 * i * math.cos(a) * 0.9, 520 + 47 * i * math.sin(a), z)
                fill(w, q, P(-k * math.sin(a), math.cos(a), 0), Z, (44, 16, 2 * (D + 20) / 17 * 0.93), W.BLUE if i == 8 or j in (0, 16) else CHAIR, "roof", 424, 1172)
    for m in range(13):                                                      # her hair would not go in
        t = m / 12
        r = 236 + 66 * math.sin(math.pi * t) - 40 * t
        y = 440 + 41 * m
        c = max(8, round(math.tau * r / 50))
        for i in range(c):
            g = math.tau * (i + 0.5 * (m % 2)) / c
            o = P(math.cos(g), 0, math.sin(g))
            lump = 10 * math.cos(8 * g)
            fill(w, o * (r + lump) + UP * y, o + UP * 0.4 * (t - 0.5), UP, (math.tau * r / c * 0.9, 26, 38), W.BLUE if (i + m) % 5 == 0 else LADY, "her hair", 424, 1172)
    for e in (-1, 1):                                                        # big fat curls
        for m in range(4):
            c = P(e * 310, 520 + 92 * m, -90)
            for i in range(11):
                g = math.tau * i / 11
                for k in range(2):
                    fill(w, c + P(0, 38 * math.cos(g), 38 * math.sin(g)) + X * e * 30 * (k - 0.5), P(0, math.cos(g), math.sin(g)), X, (20, 13, 28), LADY, "curls", 424, 1172)
    for m in range(4):
        for i in range(15):                                                  # it had a ship in it
            u = (i - 7) / 7
            hw = 62 * math.sqrt(max(0, 1 - abs(u) ** 2.4)) * (0.45 + 0.18 * m)
            for e in (-1, 1):
                fill(w, P(26 * (i - 7), 972 + 24 * m + 24 * abs(u) ** 2.5, e * hw - 20), Z * e, X, (22, 13, 24), MEN if m < 3 else W.BLUE, "ship", 424, 1172)
    for k in range(3):
        x = -100 + 100 * k
        for j in range(3):
            for i in range(-2 + (j == 2), 3 - (j == 2)):
                y = 1068 + 26 * j
                fill(w, P(x + 0, y, -20 + 17 * i), X, UP, (16, 9, 24), W.BLUE, "ship", 424, 1174)
    G = -670.0
    for e in (-1, 1):                                                        # so she had to run as well, inside it
        tube(w, [P(70 * e, -470, -40 * e), P(70 * e + 90 * e, -570, -40 * e), P(130 * e - 40, G + 40, -40 * e)], [46, 38, 28], W.BLUE, "her legs", 9, 36, lambda u, g: W.BLUE if int(u * 6) % 3 else LADY)
        for i in range(4):
            fill(w, P(130 * e - 60 - 26 * i, G + 24, -40 * e), UP, X, (44 - 7 * i, 30, 24), LADY, "her shoes", 424, 1172)
    for z in (-1, 1):                                                        # it has got two poles
        for i in range(-19, 20):
            x = 54.0 * i
            if abs(x) > 1040:
                continue
            fill(w, P(x, -210, z * (D + 62)), Z, X, (40, 40, 50), W.BLUE if i % 6 == 0 else MEN, "poles", 424, 1172)
    for e in (-1, 1):                                                        # and there is one at the front, and there is one at the back
        c = P(890 * e, G + 12, -190)
        f = -X
        K = 2.5
        s = np.cross(UP, f)
        h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * K
        tube(w, [h(0, 84), h(6, 116), h(14, 154)], [62, 76, 64], MEN, "chairmen", 13, 36, lambda u, a: W.BLUE if 0.85 < u < 1.15 else MEN)
        for q in W.fibonacci(48):
            fill(w, h(20, 196) + q * 58, q, W.tangent_pair(q)[0], (26, 13, 26), W.BLUE if q @ f > 0.05 else MEN, "heads", 424, 1172)
        for k in range(3):                                                   # with a hat with three corners
            for i in range(5):
                g = math.tau * k / 3 + 1.0472 * (i - 2) / 2
                d = f * math.cos(g) + s * math.sin(g)
                r = 78 / max(0.5, math.cos(1.0472 * (i - 2) / 2)) * 0.8
                fill(w, h(20, 218) + d * r, d, UP, (38, 13, 40), CHAIR, "hats", 424, 1172)
        for q in (-1, 1):
            tube(w, [h(0, 84, 12 * q), h(26 * q, 48, 13 * q), h(36 * q - 8, 6 + (14 if q < 0 else 0), 13 * q)], [38, 32, 26], MEN, "legs", 8, 36, lambda u, a: W.BLUE if u > 1 else MEN)
            hand = P(h(0, 0)[0] - 40, -210, q * (D + 20))
            tube(w, [h(10, 150, 24 * q), (h(10, 150, 24 * q) + hand) / 2 - UP * 40, hand], [30, 26, 20], MEN, "arms", 8, 36)
        for i in range(3):                                                   # have care!
            for a in range(5):
                g = 0.5 * (a - 2) / 2
                d = f * math.cos(g) + UP * math.sin(g)
                if e < 0:
                    fill(w, h(20, 190) + d * (100 + 34 * i), d, np.cross(d, Z), (18, 14, 26 + 7 * i), CHAIR, "have care", 424, 1172)
    for i in range(-18, 19):
        for j in range(-9, 10):
            x, z = 60.0 * i, 60.0 * j
            puddle = math.sin(x / 130) * math.cos(z / 110) > 0.55
            fill(w, P(x, G - 14 + 10 * math.sin(3.3 * i + 2.1 * j), z), P(0.15 * math.sin(i * 1.7), 1, 0.15 * math.cos(j * 2.1)), X, (55, 12, 55), W.BLUE if puddle else CHAIR, "mud", 424, 1172)
    for k in range(60):
        e = (-1) ** k
        t = (k * 0.7549) % 1
        g = math.tau * ((k * 0.5698) % 1)
        base = P((890 * e, 0)[k % 3 == 0], G + 20, -190)
        d = P(math.cos(g), 1.0, math.sin(g))
        fill(w, base + d * P(1, 0.7, 1) * (90 + 170 * t), d, np.cross(d, X) + 0.01 * Z, (22, 15, 27), CHAIR if k % 4 else W.BLUE, "splash", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ship", "her hair", "curls", "her shoes", "her legs", "hats", "heads", "chairmen", "poles", "arms", "legs", "curtains", "cupboard", "roof", "have care", "splash", "mud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 60, -1165], [0, 20, 0], 118),
    "hair": eye([-420, 900, -760], [0, 640, 0], 100),
    "feet": eye([330, -640, -1000], [0, -480, 0], 104),
    "man": eye([-1050, 40, -520], [-300, -160, 0], 104),
}
PARTS = {"nucleus": "Plumes", "membrane": "Shutitquickly", "cytoplasm": ("Cleanandjerk", "even"), "sky": "Likeitnoted"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Time", 4), ("Symphysodon", "Mass", 4), ("Poodle", "Space", 4), ("Jacana", "Charge", 4), ("Peafowl", "Mass", 4))]
HIVES = []
