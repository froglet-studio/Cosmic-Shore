"""It is a dog and it has got very big eyes.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "asbigasatower"
SEED = 3138
NAME = "He Only Wanted the Lighter"
DESCRIPTION = "There was a witch, and she had got a lip that hung right down, and she met a soldier. And she said, do you want some money? Go down that tree. And there were three doors. And there was a dog on a box in each one, and the first had eyes as big as teacups. And the second one had eyes as big as the wheels on a mill. And the third had eyes as big as a tower, and they went round and round. And he put them on her apron, and then they were good. He said, do not look at me like that, you will strain your eyes. And he got all of the gold. And she said that she only wanted the lighter. It was her gran's, she had left it down there. And he said, why do you want it? And she would not say. And he chopped her head off! And nobody says anything about that. He is the one who you are meant to like. And he spent it all in about a week. And then he lit it for a bit of candle, and the dog came. And he got the princess and he got to be the king, and the dogs sat at the table at the wedding and they looked at everything. And the man who wrote it was poor, and it was the first one that he did. And somebody said in the paper that it was no good for children because it did not teach them anything. And he kept on. There really is a tower. You can go up it, and there are no stairs, it is all just a slope so that a horse can."
SUBJECT = "The Tinderbox by Hans Christian Andersen, dog with eyes as big as the Round Tower, soldier, witch, chests of coins"
ORIGIN = {
    "maker": "a witch, who had left her lighter down there",
    "today": "he has just been put down on her apron",
    "needs": "him to stop looking like that",
}
DOG, COIN, WITCH = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    n0 = W.unit(P(-0.10, 0, -1))                                             # it has got eyes as big as a tower
    def eyeat(c, R, part, core):
        for m in range(3 if core else 5):
            r = R * (1.0 - 0.0 * m) + 58 * m if core else R - 42 * m
            n = max(8, round(math.tau * r / 62))
            for i in range(n):
                a = math.tau * i / n
                o = P(math.cos(a), math.sin(a), 0)
                sp = (int(8 * (a / math.tau) + 0.42 * m) % 2) == 0            # and they went round and round
                fill(w, c + o * r - Z * (30 * m if not core else 90 - 34 * m), -Z + o * (0.5 if core else -0.1), P(-math.sin(a), math.cos(a), 0), (52 if core else 39, 18, math.tau * r / n * 0.92), COIN if sp else W.BLUE, part, 446, 1130)
    eyeat(P(0, 0, 0), 462, "as big as a tower", True)
    eyeat(P(-800, 90, -340), 200, "as big as a tower", False)
    for i in range(-15, 11):                                                 # he is a very big dog
        for j in range(-9, 12):
            x, y = 70 * i + 35 * (j % 2), 66 * j
            e = ((x + 170) / 900) ** 2 + ((y - 90) / 640) ** 2
            if e > 1 or math.hypot(x, y) < 606 or math.hypot(x + 800, y - 90) < 226:
                continue
            q = P(x, y, -330 + 330 * e * e)
            if 440 < np.linalg.norm(q) < 1085:
                fill(w, q, P(1.1 * (x + 170) / 900 * e, 1.1 * (y - 90) / 640 * e, -1), UP, (67, 17, 63), W.BLUE if (i * 5 + j * 3) % 13 == 0 else DOG, "a very big dog", 446, 1130)
    nose = P(-470, -470, -560)
    for q in W.fibonacci(150):
        fill(w, nose + q * P(250, 190, 230), q / P(250, 190, 230), UP - q * q[1] + X * 0.01, (62, 16, 62), DOG if q[1] < 0.6 or q[2] > -0.2 else W.BLUE, "that is his nose", 446, 1130)
    ball(nose + P(-10, 100, -200), (105, 74, 70), WITCH, "that is his nose", 36, 18)
    for e in (-1, 1):
        for i in range(5):
            fill(w, nose + P(e * (36 + 40 * i), -30 - 40 * math.sin(i * 0.7), -236 + 16 * i), -Z, X * e - UP * 0.6 * math.cos(i * 0.7), (22, 15, 44), W.BLUE, "that is his nose", 446, 1130)
    for i in range(6):                                                       # he has got his tongue out
        fill(w, nose + P(-20, -150 - 46 * i, -205 + 6 * i * i), -Z, UP, (120 - 7 * i, 18, 44), WITCH if i % 5 else W.BLUE, "that is his nose", 446, 1130)
    for i, q in enumerate(W.fibonacci(520)):                                 # he is a very big dog
        v = q * P(1000, 720, 560) + P(-250, 60, 330)
        if q[2] < 0.1 or np.linalg.norm(v) > 1085 or np.linalg.norm(v) < 520 or q[2] < 0.1 and (math.hypot(v[0], v[1]) < 640 or math.hypot(v[0] + 900, v[1] - 60) < 260):
            continue
        fill(w, v, q / P(1000, 720, 560), UP - q * q[1] + X * 0.01, (86, 15, 86), W.BLUE if i % 9 == 0 else DOG, "a very big dog", 446, 1130)
    for (x, sg, z) in ((560, 1, -100), (-800, -1, 60)):                      # and ears that flop
        for m in range(9):
            for i in range(-2, 3):
                q = P(x + sg * (40 + 46 * m - 3.6 * m * m) + i * 14, 560 + 60 * math.sin(m * 0.55) - 56 * m * (m > 2) + 60 * (m > 2) * 2, z - 60 + 56 * i)
                if np.linalg.norm(q) < 1085:
                    fill(w, q, P(sg, 0.35, 0), P(sg * (1 - 0.15 * m), -0.8 if m > 2 else 0.6, 0), (52, 17, 60), W.BLUE if m == 8 or abs(i) == 2 and m % 3 == 0 else DOG, "his ears", 446, 1130)
    for i in range(-10, 11):                                                 # so he put him on her apron
        for k in range(-8, 5):
            q = P(66 * i - 120, -770 + 16 * math.sin(i * 0.8 + k), 66 * k - 240)
            if np.linalg.norm(q) < 1095:
                fill(w, q, UP + X * 0.15 * math.cos(i * 0.8 + k), X, (62, 13, 62), W.BLUE if (i % 3 == 0) ^ (k % 3 == 0) else WITCH, "her apron", 446, 1130)
    def little(c, f, k, R):                                                  # the first had eyes as big as teacups
        f = W.unit(f); s = np.cross(UP, f)
        for q in W.fibonacci(60):
            fill(w, c + (UP * 100 + f * (q @ f) * 78 + s * (q @ s) * 78 + UP * q[1] * 112) * k, q, UP - q * q[1] + f * 0.01, (39 * k, 14, 39 * k), W.BLUE if q @ f > 0.75 else DOG, "the other two", 446, 1130)
        h = c + (UP * 246 + f * 34) * k
        for q in W.fibonacci(34):
            fill(w, h + q * 66 * k, q, UP - q * q[1] + f * 0.01, (36 * k, 13, 36 * k), DOG, "the other two", 446, 1130)
        ball(h + (f * 72 - UP * 22) * k, 28 * k, W.BLUE, "the other two", 20, 13)
        for e in (-1, 1):
            for i in range(10):
                g = math.tau * i / 10
                fill(w, h + (f * 66 + UP * 26) * k + s * e * (R + 10) + (s * math.cos(g) + UP * math.sin(g)) * R, f, -s * math.sin(g) + UP * math.cos(g), (R * 0.5, 14, R * 0.58), COIN if i % 2 else W.BLUE, "the other two", 446, 1130)
            for i in range(3):
                fill(w, h + (s * e * (62 + 9 * i) + UP * (30 - 34 * i)) * k, s * e, UP, (40 * k, 13, 31 * k), W.BLUE if i == 2 else DOG, "the other two", 446, 1130)
        for j in range(3):
            for n, a in ((f, s), (-f, s), (s, f), (-s, f)):
                for i in (-1, 0, 1):
                    fill(w, c + n * 112 * k + a * 74 * k * i - UP * (28 + 46 * j), n, UP, (69 * k, 16, 43), W.BLUE if j == 0 else COIN, "the money is in there", 446, 1130)
    little(P(560, -640, -560), P(-0.5, 0, -0.8), 1.35, 58)
    little(P(790, -560, -120), P(-0.6, 0, -0.75), 1.15, 34)
    c = P(170, -755, -650)                                                   # he only wanted the lighter
    f = W.unit(P(-0.75, 0, 0.35))
    man(w, c, UP, f, WITCH, 1.9, ((0.9, 1.0), (0.5, 0.2)), 0.35, part="a soldier")
    s = np.cross(UP, f); hd = c + UP * 1.9 * 184
    for m in range(4):
        for i in range(10):
            g = math.tau * i / 10
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, hd + v * 58 + UP * (44 + 34 * m), v, UP, (34, 13, 32), W.BLUE if m in (0, 3) else WITCH, "a soldier", 446, 1130)
    for i in range(3):
        for j in range(3):
            fill(w, c - f * (78 + 26 * i) + UP * (170 + 44 * j), s, UP, (96, 24, 41), COIN if j < 2 else W.BLUE, "a soldier", 446, 1130)
    for i in range(80):                                                      # he got all of the gold
        a = i * W.GOLDEN; r = 230 + 560 * ((i * 0.7549) % 1)
        q = P(math.cos(a) * r, -735 + 8 * (i % 3), -abs(math.sin(a)) * r * 0.9 - 80)
        if np.linalg.norm(q) < 1090:
            fill(w, q, UP + X * 0.4 * math.sin(i), Z, (46, 19, 46), W.BLUE if i % 5 == 0 else COIN, "all of the gold", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "as big as a tower", "that is his nose", "a soldier", "limb", "the other two", "the money is in there", "his ears", "a very big dog", "all of the gold", "her apron")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([60, -420, -1170], [120, -560, -600], 90),
    "others": eye([420, -220, -1160], [620, -480, -300], 90),
    "far": eye([-900, 420, -680], [0, 0, 0], 102),
}
PARTS = {"nucleus": "Fortuneteller", "membrane": "Shehasletitgrow", "cytoplasm": ("Walkies", "even"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Alucita", "Time", 4), ("Dynastes", "Mass", 4), ("Dryocopus", "Space", 4), ("Badger", "Charge", 4), ("OrchidMantis", "Mass", 4))]
HIVES = []
