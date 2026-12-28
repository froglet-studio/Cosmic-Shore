"""Somebody's nose has gone all the way through the wall.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hisnosewentoutthewindow"
SEED = 3201
NAME = "He Said It Was Not Boasting if It Was True"
DESCRIPTION = "He lives on the mountain and he is red. And he has got wings and he has got shoes that are only one block high in the middle. And his nose is as long as my arm. And he has a fan made of feathers, and if you fan one way your nose gets longer and if you fan the other way it goes back in. And there was a boy who had a bit of bamboo and he looked down it and he said, wow, I can see the whole city. And you could not. It was just a bit of bamboo. And the red one said, let me have a go, and the boy said, only if I can have your cloak. And that is a cloak that makes you be not there. So he swapped. And he looked down the bamboo and it was just a hole. And the boy was already gone. And you could hear him laughing, but going away. And I think that he was not cross about the cloak. I think he really wanted to see the city."
SUBJECT = "Tengu, Japanese long-nosed mountain goblin, tricked out of his straw cloak of invisibility by a boy with a bamboo spyglass, feather fan"
ORIGIN = {
    "maker": "the mountain",
    "today": "he has only got a bit of bamboo",
    "needs": "to know what the boy could see",
}
ROBE, RED, FAN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(420):                                                     # he lives on the mountain and he is red
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 420; r = math.sqrt(1 - y * y)
        q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.42 and abs(q[1] + 0.02) < 0.60 and abs(q[0]) < 0.74: continue
        if q[1] < -0.86: continue
        p = q * P(520, 560, 520)
        fill(w, p, q, W.tangent_pair(q)[0], (66, 16, 66), W.BLUE if i % 11 == 0 else RED, "he lives on the mountain and he is red", 446, 1130)
    def nose(t): return P(60 + 830 * t, -30 + 330 * t ** 1.3, -505 + 60 * t - 60 * math.sin(math.pi * t))
    tube(w, [nose(i / 9) for i in range(10)], [118 - 5.2 * i for i in range(10)], RED, "his nose is as long as my arm", 13, 50, lambda t, g: W.BLUE if int(t * 3) % 6 == 5 else RED)
    e0 = nose(1.0); ball(e0, 78, RED, "his nose is as long as my arm", 34, 14, lambda q: W.BLUE if q[0] > 0.85 else RED)
    wc = nose(0.62); ax = W.unit(nose(0.7) - nose(0.54)); wu = W.unit(UP - ax * ax[1]); ws = np.cross(ax, wu)      # and it went out of the window
    for i in range(-5, 6):
        for j in range(-5, 6):
            p = wc + ws * 58 * i + wu * 58 * j; r = math.hypot(58 * i, 58 * j)
            if r < 118 or not 480 < np.linalg.norm(p) < 1112: continue
            edge = max(abs(i), abs(j)) == 5
            if edge or i % 2 == 0 or j % 2 == 0:
                fill(w, p, ax, wu if edge or i % 2 == 0 else ws, (30 if not edge else 52, 20 if not edge else 34, 57), ROBE if edge or r > 260 else W.BLUE, "it went all the way through", 446, 1130)
    for i in range(16):                                                      # and paper, torn
        a = math.tau * i / 16; d = ws * math.cos(a) + wu * math.sin(a)
        fill(w, wc + d * 128 + ax * 24, ax + d * 0.5, d, (44, 13, 52), W.BLUE, "it went all the way through", 446, 1130)
    for e in (-1, 1):                                                        # his eyebrows are like brushes
        for i in range(9):
            t = i / 8; p = P(e * (70 + 330 * t), 300 + 190 * math.sin(1.9 * t), -500 + 210 * t * t)
            for m in range(2):
                fill(w, p + UP * 40 * m, -Z + X * e * 0.4 * t, UP * (0.4 + t) + X * e, (40, 26, 84), W.BLUE if m else FAN, "he looked down it", 446, 1130)
        ball(P(e * 235, 175, -470), 66, W.BLUE, "he looked down it", 28, 14, lambda q: FAN if q[2] < -0.72 else W.BLUE)
        for i in range(9):                                                   # and a white moustache
            for m in range(3):
                t = i / 8; p = P(e * (60 + 300 * t), -170 - 70 * m - 330 * t * t, -540 + 120 * t + 14 * m)
                fill(w, p, -Z, X * e - UP * (0.2 + 2.0 * t), (44, 18, 62), W.BLUE if m != 1 else FAN, "he said it was not boasting if it was true", 446, 1130)
        for r in range(4):                                                   # and he has got wings
            for i in range(11):
                t = i / 10; root = P(e * (430 + 150 * t + 10 * r), 60 + 240 * math.sin(2.2 * t), 330 + 50 * r)
                d = W.unit(P(e * (0.25 + 0.85 * t), -0.85 + 1.45 * t, 0.05))
                for k in range(2 + r):
                    p = root + d * (40 + 66 * k + 44 * r)
                    if 520 < np.linalg.norm(p) < 1112:
                        fill(w, p, Z, d, (62, 14, 64), W.BLUE if k == 1 + r else FAN if r % 2 else ROBE, "he has got wings", 446, 1130)
    for i in range(6):                                                       # and a very small hat
        a = math.tau * i / 6; p = P(math.cos(a) * 80, 620, -150 + math.sin(a) * 80)
        fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (84, 24, 90), W.BLUE if i % 2 else ROBE, "he has got a very small hat", 446, 1130)
    fill(w, P(0, 676, -150), UP, X, (130, 20, 130), ROBE, "he has got a very small hat", 446, 1130)
    for m in range(13):                                                      # he is as big as the mountain
        r = 330 + 38 * m; y = -520 - 34 * m; n = round(math.tau * r / 76)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * (y - 10 * math.cos(5 * a))
            if 560 < np.linalg.norm(p) < 1112:
                fill(w, p, v * 0.7 + UP * 0.8, UP - v, (math.tau * r / n * 0.92, 18, 52), W.BLUE if (i + 2 * m) % 13 == 0 or m == 12 else ROBE if (i // 3 + m // 2) % 2 else FAN, "he put his cloak round it", 446, 1130)
    b = P(-590, -760, -520); f = W.unit(P(0.55, 0.25, 0.2)); f = W.unit(P(0.6, 0, -0.15))              # and there was a boy
    man(w, b, UP, f, FAN, 1.75, ((0.75, 1.05), (0.85, 0.95)), 0.25, hat=ROBE, part="there was a boy who had a bit of bamboo")
    h = b + UP * 1.75 * 186 + f * 62; d = W.unit(f + UP * 0.35)
    for i in range(7):
        p = h + d * 44 * i
        for a in range(6):
            x, y = W.tangent_pair(d); v = x * math.cos(a * math.tau / 6) + y * math.sin(a * math.tau / 6)
            fill(w, p + v * 26, v, d, (26, 13, 42), W.BLUE if i % 3 == 2 else RED, "there was a boy who had a bit of bamboo", 446, 1130)
    fc = P(330, -560, -640)                                                  # and he has a fan made of feathers
    rod(fc - UP * 190 - X * 60, fc, 30, RED, "he has a fan made of feathers", 44)
    for i in range(9):
        a = -1.25 + 2.5 * i / 8; d = UP * math.cos(a) + X * math.sin(a)
        for k in range(4):
            p = fc + d * (48 + 52 * k)
            if 520 < np.linalg.norm(p) < 1112:
                fill(w, p, -Z, d, (24 + 13 * k, 14, 50), W.BLUE if k == 3 or i == 4 else FAN, "he has a fan made of feathers", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his nose is as long as my arm", "it went all the way through", "he looked down it", "he said it was not boasting if it was true", "he has a fan made of feathers", "there was a boy who had a bit of bamboo", "limb", "he has got a very small hat", "he has got wings", "he lives on the mountain and he is red", "he put his cloak round it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([-160, -300, -1300], [-420, -480, -400], 84),
    "nose": eye([1080, 420, -640], [420, 100, -400], 92),
    "side": eye([-980, 240, -760], [0, 60, 0], 98),
}
PARTS = {"nucleus": "Masks", "membrane": "Bamboo", "cytoplasm": ("Feather", "even"), "sky": "Notafish"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clubmoss", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kentrosaurus", "Charge", 2), ("Nyctosaurus", "Time", 4), ("Rupicola", "Mass", 4), ("Hobby", "Time", 3), ("Rhamphorhynchus", "Space", 4))]
HIVES = []
