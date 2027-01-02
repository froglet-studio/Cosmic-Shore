"""It is a monster and he does not like red.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyputthechildrenintheloft"
SEED = 3339
NAME = "It Turned Out That It Was Noise"
DESCRIPTION = "He lived at the bottom of the sea all year. And he came out on the last night, and he had a head like a lion and a horn, and he was as big as the hill, and he ate everything. He ate what was in the shed. And then he ate the cow. And if you were small you had to be careful as well. So every year they all went up the mountain with the hens under their arms, and they locked the doors, and they stopped there until he had gone. And there was an old man with a white beard who came by, and he had a stick, and he said, can I stop at your house. And the granny said, you can not, it is tonight. And he said, that is all right. So she gave him some dumplings and she went. And it came down the road in the dark and it got to the last house. And there was red paper on the door. And there were candles in every window. And it did not like that, it shook all over. And it went up to it anyway. And then there was a bang. And it was bamboo, he had put it on the fire. And then there were a hundred bangs. And the door opened, and he had got a red coat on and he was laughing. And it ran. It went right past the sea, it did not stop to look. And everybody came home, and nothing had been eaten. So now they do it every year."
SUBJECT = "Nian, the monster of Chinese New Year folklore with a lion's head and a horn: frightened off by red paper on the doors, candles in every window and exploding bamboo firecrackers, the old man in the red coat"
ORIGIN = {
    "maker": "the bottom of the sea, on the last night of the year",
    "today": "he has seen the door",
    "needs": "ear muffs",
}
RED, HOUSE, BEAST = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for g in (-1, 1):                                                         # he had a head like a lion
        for r in range(4):
            th = 0.5 + 0.17 * r; [fill(w, P(math.cos(a) * math.sin(th) * 560, (math.sin(a) * math.sin(th) * 470 + 60) * 1.0, -math.cos(th) * 560 * (0.9 if r < 1 else 1)), P(math.cos(a) * 0.4, math.sin(a), -0.6), P(-math.sin(a), math.cos(a), 0), (74, 26, 66), W.BLUE if (i + r) % 6 == 0 else BEAST, "he had a head like a lion", 446, 1130) for i, a in enumerate([math.radians(g * 90 + (j - 5.5) * 13) for j in range(12)]) if False]
    for r, (R, z) in enumerate(((500, -230), (560, -160), (620, -80))):       # and he ate everything
        k = 40
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; p = P(math.cos(a) * R, math.sin(a) * R * 0.92 + 10, z); fill(w, p, P(math.cos(a) * (0.2 + 0.4 * r), math.sin(a) * (0.2 + 0.4 * r), -1), P(-math.sin(a), math.cos(a), 0), (62, 30, math.tau * R / k * 0.93), W.BLUE if r == 0 else RED if r == 1 and i % 2 else BEAST, "and he ate everything", 446, 1130)
    for i in range(18):
        a = math.tau * (i + 0.5) / 18; v = P(math.cos(a), math.sin(a) * 0.92, 0); n = 5 if i % 9 in (3, 5, 4) and False else 4 if abs(math.sin(a)) > 0.55 else 3
        [fill(w, v * (478 - 0 * m) + P(0, 10, -262 - 34 * m) - v * 22 * m * 0.8, v, P(0, 0, -1) - v * 0.7, (58 - 12 * m, 40 - 8 * m, 37), W.BLUE if m == 0 else HOUSE, "he had all of his teeth", 446, 1130) for m in range(n)]
    for g in (-1, 1):
        e = P(g * 270, 560, -300); ball(e, 104, BEAST, "it shook all over", 38, 16, lambda q: W.BLUE if q[2] < -0.45 else BEAST); disc(e + P(0, -6, -112), -Z, 50, RED, "it shook all over", 26, 20); fill(w, e + P(0, -6, -134), -Z, UP, (20, 14, 56), HOUSE, "it shook all over", 446, 1130)
        for m in range(6): fill(w, e + P(g * (-90 + 44 * m), 116 + 16 * math.sin(m) - 5 * m, -60), P(0, 0.5, -1), P(1, -0.2 * g, 0), (44, 34, 43), RED if m % 2 else W.BLUE, "it shook all over", 446, 1130)
    ball(P(0, 540, -430), (96, 60, 60), BEAST, "it shook all over", 34, 14); [fill(w, P(g * 40, 530, -496), -Z, UP, (26, 16, 26), HOUSE, "it shook all over", 446, 1130) for g in (-1, 1)]
    tube(w, [P(0, 680, -200), P(0, 780, -240), P(20, 880, -300), P(60, 960, -390)], [64, 50, 34, 14], RED, "and a horn", 11, 40, lambda t, k: W.BLUE if k % 2 else RED)
    for i in range(34):                                                       # a mane that is all curls
        a = math.radians(-58 + 296 * i / 33); r = 760 + 60 * (i % 2); c = P(math.cos(a) * r, math.sin(a) * r * 0.92 + 40, 60 + 50 * (i % 2)); 
        if np.linalg.norm(c) > 1010: c = c * 1010 / np.linalg.norm(c)
        for m in range(13): b = a + 0.62 * m * (1 if math.cos(a) > 0 else -1); q = 88 - 6 * m; fill(w, c + P(math.cos(b) * q, math.sin(b) * q, 0), -Z, P(-math.sin(b), math.cos(b), 0), (24, 30, max(16, q * 0.56)), W.BLUE if m > 9 else HOUSE if i % 3 == 0 else BEAST, "he was as big as the hill", 446, 1130)
    hs = P(30, -800, -500)                                                    # there was red paper on the door
    for x in range(-4, 5):
        for y in range(4): fill(w, hs + P(x * 60, y * 58, -90), -Z, UP, (56, 18, 54), RED if abs(x) < 2 and y < 3 else W.BLUE if abs(x) == 3 and y in (1, 2) else HOUSE, "there was red paper on the door", 446, 1130) if np.linalg.norm(hs + P(x * 60, y * 58, -90)) < 1120 else None
        for r in range(4): fill(w, hs + P(x * 68, 236 + 34 * r + 5 * abs(x) ** 1.6 * (r < 2), -130 + 62 * r), P(0, 0.9, -0.5), X, (68, 22, 64), W.BLUE if r == 0 and x % 2 else HOUSE, "it got to the last house", 446, 1130)
    for g in (-1, 1): [fill(w, hs + P(g * 262, y * 58, z * 62), X, UP, (58, 18, 54), HOUSE, "it got to the last house", 446, 1130) for y in range(4) for z in range(-1, 2) if np.linalg.norm(hs + P(g * 262, y * 58, z * 62)) < 1120]; ball(hs + P(g * 330, 190, -150), (42, 50, 42), RED, "candles in every window", 24, 12, lambda q: W.BLUE if abs(q[1]) > 0.8 else RED)
    c = P(-370, -830, -560); man(w, c, UP, P(0.3, 0, -1), RED, 1.35, ((0.8, 2.0), (0.7, 1.9)), part="he had got a red coat on and he was laughing"); [fill(w, c + UP * (150 - 20 * m) * 1.35 + P(0.28, 0, -0.95) * 46 + X * 18 * q, P(0.3, 0, -1), UP, (17, 13, 26), W.BLUE, "he had got a red coat on and he was laughing", 446, 1130) for m in range(3) for q in (-1, 0, 1)]
    for g in (-1, 1):                                                         # and then there were a hundred bangs
        for m in range(22): t = m / 21; p = P(g * (440 + 470 * math.sin(math.pi * t * 0.5)), -780 + 640 * t, -560 + 420 * t); p = p + P(20 * math.sin(m), 0, 0); [fill(w, p + P(q * 34, -10, 0), Z, P(q * 0.9, -1, 0), (22, 22, 50), RED if (m + q) % 3 else W.BLUE, "and then there were a hundred bangs", 446, 1130) for q in (-1, 1)] if np.linalg.norm(p) < 1080 else None
        for n in range(3): c = P(g * (560 + 130 * n), -760 + 210 * n, -520 + 130 * n); c = c * min(1, 1000 / np.linalg.norm(c)); [fill(w, c + v * r, W.tangent_pair(v)[0], v, (15, 15, 44), RED if r > 80 else W.BLUE, "and then there were a hundred bangs", 446, 1130) for v in W.fibonacci(14) for r in (56, 104) if 456 < np.linalg.norm(c + v * r) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it shook all over", "he had all of his teeth", "he had got a red coat on and he was laughing", "limb", "candles in every window", "there was red paper on the door", "and a horn")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-380, 200, -1400], [0, 120, 0], 74),
    "house": eye([200, -480, -1460], [0, -640, 0], 60),
    "mane": eye([1100, 380, -1000], [200, 60, 0], 84),
}
PARTS = {"nucleus": "Campfires", "membrane": "Paperdragon", "cytoplasm": ("Skyrocket", "even"), "sky": "Pagodas"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Mass", 3), ("Badger", "Space", 4), ("Fox", "Time", 2), ("Greyhound", "Charge", 4), ("Chelmon", "Mass", 4))]
HIVES = []
