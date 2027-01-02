"""It is a sack and there is somebody in it who is not dead.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwassupposedtobethepriest"
SEED = 3338
NAME = "They Did Not Bury People There"
DESCRIPTION = "He was going to be a captain, and it was the day he was getting married, and three people wrote a letter. And he was in there for fourteen years. And it was on a rock in the sea and it had only got a slit. And he had stopped talking. And then there was a scratching noise. And it got nearer. And the floor came up, and it was an old man with a beard and he was covered in dust. And he said, oh no. He had been digging for years and he had dug the wrong way. So after that they had somebody to talk to. And he taught him all the languages, and sums, and he said, there is some treasure. And then the old man died. And they sewed him up in a sack. And they went to get the thing to carry him on. And the young one thought, there is only one way that people ever go out of here. So he undid it, and he put his friend in his own bed with his face to the wall. And he got in, and he sewed it up from the inside. And they came back and they said, he is heavy, for an old man. And they carried him up some steps, and it was windy. And he thought that it would be a hole. He had got a knife, for when they had put the soil on. And they swung him. One. Two. And he could hear the sea. And they had tied something to his feet. Three."
SUBJECT = "The Count of Monte Cristo: Edmond Dantes escapes the Chateau d'If sewn in the dead Abbe Faria's burial sack, thrown off the cliff into the sea with a cannonball tied to his feet"
ORIGIN = {
    "maker": "a sailmaker, but it is sewn from the inside",
    "today": "he can hear the sea",
    "needs": "a very good pair of lungs",
}
SACK, SEA, ROCK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    ax = W.unit(P(0.34, 1, -0.05)); e1, e2 = W.tangent_pair(ax); e1 = W.unit(P(ax[1], -ax[0], 0)); e2 = np.cross(ax, e1); e2 = e2 if e2[2] < 0 else -e2      # they sewed him up in a sack
    for h in range(-9, 12):
        y = h * 66; t = (y + 60) / 720; R = 520 * max(0.05, 1 - abs(t) ** 2.7) ** 0.5 + 18 * math.sin(h * 1.3); R = max(R, 92 if h > 8 else 60)
        k = max(8, round(math.tau * R / 74))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; a = (a + math.pi) % math.tau - math.pi; v = e2 * math.cos(a) + e1 * math.sin(a); RR = R + 20 * math.cos(5 * a + h * 0.4); p = ax * y + v * RR
            if abs(a - 0.1 * h / 5) < 0.42 * max(0.0, 1 - ((y + 20) / 400) ** 2) and np.linalg.norm(p) < 700: continue
            if 456 < np.linalg.norm(p) < 1120: fill(w, p, v + ax * 0.6 * t, ax, (math.tau * RR / k * 0.94, 18, 62), W.BLUE if (i * 3 + h) % 10 == 0 else SACK, "they sewed him up in a sack", 446, 1130)
    for g in (-1, 1):                                                         # he undid it
        for m in range(-5, 6): y = m * 76 - 20; a = g * (0.46 * max(0.0, 1 - ((y + 20) / 430) ** 2) + 0.03) + 0.02 * m; v = e2 * math.cos(a) + e1 * math.sin(a); fill(w, ax * y + v * 556, v, ax - e1 * g * 0.9 * (y / 430) * 0.5, (30, 26, 74), W.BLUE, "he undid it", 446, 1130); fill(w, ax * (y + 30) + v * 566 + e1 * g * 34, v, e1 * g + ax * 0.3, (13, 16, 64), ROCK, "he sewed it up from the inside", 446, 1130)
    for r in range(2): k = 13; [fill(w, ax * (640 + 34 * r) + (e2 * math.cos(a) + e1 * math.sin(a)) * 156, e2 * math.cos(a) + e1 * math.sin(a), e1 * math.cos(a) - e2 * math.sin(a), (30, 30, 68), ROCK, "they swung him one two", 446, 1130) for a in [math.tau * i / k for i in range(k)]]
    kn = ax * 40 + e2 * 600; [fill(w, kn + (P(0.5, 0.86, -0.1)) * (30 * m - 40) - Z * 6, -Z, P(0.5, 0.86, 0), (34 - 5 * m if m > 1 else 22, 14, 29), ROCK if m < 2 else W.BLUE, "he had got a knife", 446, 1130) for m in range(7)]
    b = ax * -790                                                             # and they had tied something to his feet
    for m in range(5): c = ax * (-660 - 30 * m) + e1 * 0; [fill(w, c + (e1 * math.cos(a) + (e2 if m % 2 else ax * 0.0 + Z * 0.2) * math.sin(a) + ax * 0.6 * math.sin(a)) * 28, e2 if m % 2 else e1, -e1 * math.sin(a) + ax * math.cos(a), (13, 13, 20), W.BLUE, "they had tied something to his feet", 446, 1130) for a in [math.tau * i / 7 for i in range(7)]]
    ball(ax * -900 + P(20, 20, 0), 110, ROCK, "they had tied something to his feet", 40, 18)
    for i in range(-2, 9):                                                    # it was on a rock in the sea
        for j in range(-9, 8):
            x = -560 - 58 * i + 34 * math.sin(j * 1.7); y = j * 84 - 60; z = 60 + 100 * math.sin(i * 0.9 + 0.5 * j) - 40 * i
            if x < -960 or (i < 1 and j % 3): continue
            p = P(x - 0.10 * (y + 700) * -0.2, y, z + 130 * (i < 3)); fill(w, p, P(0.7, 0.25 * math.sin(j), -0.7 + 0.4 * math.sin(i + j)), UP + X * 0.2 * math.sin(j + i), (72, 40, 82), W.BLUE if (i * 2 + j) % 9 == 0 else ROCK, "it was on a rock in the sea", 446, 1130) if 470 < np.linalg.norm(p) < 1105 and p[1] < 520 else None
    for n, (x, z) in enumerate(((-640, -170), (-800, 10))): c = P(x, 540, z); man(w, c, UP, P(0.95, 0, -0.3), SEA, 1.25, ((1.7, 1.7), (1.6, 1.5)), 0.5, part="they carried him up some steps")
    lt = P(-700, 540, -300); [fill(w, lt + P(math.cos(a) * 24, 170, math.sin(a) * 24), P(math.cos(a), 0, math.sin(a)), UP, (22, 11, 50), ROCK if i % 2 else W.BLUE, "they carried him up some steps", 446, 1130) for i, a in enumerate([math.tau * j / 6 for j in range(6)])]
    for r in range(8):                                                        # and he could hear the sea
        z = -780 + 170 * r; [fill(w, P(x * 86, -850 + 60 * math.sin(x * 0.8 + r * 2.1), z), P(-0.6 * math.cos(x * 0.8 + r * 2.1), 1, 0), X + UP * 0.56 * math.cos(x * 0.8 + r * 2.1), (112, 22, 90), W.BLUE if math.sin(x * 0.8 + r * 2.1) > 0.78 else SEA, "he could hear the sea", 446, 1130) for x in range(-8, 10) if np.linalg.norm(P(x * 86, -850 + 60, z)) < 1090 and math.hypot(x * 86 + 300, z) > 170]
    for i in range(26): a = math.tau * i / 26; R = 200 + 40 * (i % 3); c = P(-300, -830, 0); [fill(w, c + P(math.cos(a) * (R + 26 * m), 50 + 74 * m - 9 * m * m, math.sin(a) * (R + 26 * m)), P(math.cos(a), 0, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.3 * m, (34 - 5 * m, 13, 66), W.BLUE if m == 3 else SEA, "he could hear the sea", 446, 1130) for m in range(4) if (i + m) % 3 or m < 2]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a knife", "he sewed it up from the inside", "he undid it", "they had tied something to his feet", "limb", "they carried him up some steps")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sack": eye([260, 40, -1420], [0, 0, 0], 70),
    "cliff": eye([-960, 700, -1040], [-460, 260, 0], 80),
    "sea": eye([500, -420, -1300], [-120, -560, 0], 84),
}
PARTS = {"nucleus": "Padlocks", "membrane": "Breakers", "cytoplasm": ("Bottle", "even"), "sky": "Fjord"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DesertRose", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flyingfish", "Charge", 5), ("Cowfish", "Mass", 4), ("Lybia", "Time", 4), ("Guitarfish", "Space", 4), ("Uca", "Mass", 4))]
HIVES = []
