"""It is some scales and it is not about how heavy they are.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewouldnotdoitforhim"
SEED = 3340
NAME = "She Said That She Would Go Instead"
DESCRIPTION = "There was a king and he was nice to everybody, and one of the gods had to work for him for a year, for being bad, and he had been so nice to him that the god got him a present. And it was, when it is your turn to die, somebody else can go. And he said, thank you very much. And then it was his turn. And he went round and he asked. And he asked his friends, and they looked at their feet. And he asked his mum and dad, and they were ever so old, and they said, we like it here. And his wife said, I will. And so she had a wash and she put on her best things and she said goodbye to the bed. And she went. And he was so sorry about it, but he had let her. And then somebody came to stay. And it was Hercules. And the king did not want to be rude, so he said, nobody has died, come in. And Hercules had a big dinner, and he had flowers on his head and he was singing. And a man who worked there said, you might be a bit quieter. And he said, why, who is it. And he told him. And Hercules put his cup down. And he went out in the dark to where she was, and he waited behind it. And when Death came for her he got him round the middle. And he came back in the morning with a lady, and she had a veil on. And he said, you had better have a look."
SUBJECT = "Alcestis, who died in place of her husband King Admetus, in the play by Euripides: Heracles wrestles Death, Thanatos, at her tomb and brings her back under a veil"
ORIGIN = {
    "maker": "a god who was sorry",
    "today": "it does not balance",
    "needs": "a visitor with big arms",
}
LIVING, DEATH, SCALE = W.TEAMS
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
    piv = P(0, 560, -120); d = W.unit(P(1, -0.24, 0))                          # it is some scales
    for m in range(-11, 12): c = piv + d * (m * 74); wd = 74 - 4.2 * abs(m); fill(w, c + UP * (14 * math.cos(m * 0.3)), -Z, d, (wd, 46, 70), W.BLUE if m % 4 == 0 else SCALE, "it is some scales", 446, 1130)
    ball(piv - Z * 30, 78, SCALE, "it is some scales", 32, 16, lambda q: W.BLUE if q[2] < -0.75 else SCALE)
    for r, R in enumerate((480, 530)): k = 38; [fill(w, P(math.cos(a) * R, math.sin(a) * R, 10), P(math.cos(a), math.sin(a), 0) if r == 0 else Z, P(-math.sin(a), math.cos(a), 0), (40, 28, math.tau * R / k * 0.92), W.BLUE if i % 4 == 0 else SCALE, "it is some scales", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)])]
    for h in range(7): R = (56, 48, 48, 56, 100, 170, 250)[h]; y = -540 - 58 * h; k = max(8, round(math.tau * R / 62)); [fill(w, P(math.cos(a) * R, y, 40 + math.sin(a) * R), P(math.cos(a), 0.6 if h > 3 else 0, math.sin(a)), UP, (math.tau * R / k * 0.92, 28, 60 if h < 4 else 78), W.BLUE if h in (0, 3) else SCALE, "it is some scales", 446, 1130) for a in [math.tau * (i + 0.5 * (h % 2)) / k for i in range(k)]]
    for g, dom in ((-1, LIVING), (1, DEATH)):
        e = piv + d * (g * 11 * 74); pan = e - UP * (610 if g < 0 else 700); 
        for j in range(3): b = math.tau * j / 3 + 0.5; q = pan + P(math.cos(b), 0, math.sin(b)) * 196; rod(e - UP * 40, q, 11, W.BLUE, "it is not about how heavy they are", 44)
        for h, R in enumerate((60, 118, 172, 214)): k = round(math.tau * R / 60); [fill(w, pan + P(math.cos(a) * R, -56 + 0.0013 * R * R, math.sin(a) * R), UP - P(math.cos(a), 0, math.sin(a)) * 0.0028 * R, P(-math.sin(a), 0, math.cos(a)), (52, 20, math.tau * R / k * 0.92), W.BLUE if h == 3 and i % 2 else SCALE, "it is not about how heavy they are", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)]) if np.linalg.norm(pan + P(math.cos(a) * R, -56, math.sin(a) * R)) < 1120]
        if g < 0: sit(w, pan - UP * 20, P(0.7, 0, -0.7), LIVING, 2.1, ((0.9, 1.4), (0.3, 0.1)), "he had let her"); hd = pan + UP * (124 * 2.1 - 20); [fill(w, hd + P(math.cos(a) * 46, 58 + 14 * (i % 2), math.sin(a) * 46), P(math.cos(a), 0, math.sin(a)), UP, (26, 13, 44 + 20 * (i % 2)), SCALE, "he had let her", 446, 1130) for i, a in enumerate([math.tau * z / 10 for z in range(10)])]
        else:
            man(w, pan - UP * 46, UP, P(-0.5, 0, -0.85), LIVING, 2.0, ((0.3, 0.3), (0.5, 0.4)), part="and his wife said I will"); hd = pan + UP * (182 * 2 - 46)
            for h in range(8): R = 54 + 13 * h; y = 52 - 46 * h; k = round(math.tau * R / 36); [fill(w, hd + P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0.4, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.25, (30, 11, 45), DEATH if (i + h) % 4 == 0 else W.BLUE, "she had a veil on", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)]) if not (P(math.cos(a), 0, math.sin(a)) @ W.unit(P(-0.5, 0, -0.85)) > 0.62)]
    c = P(-90, -850, -600); man(w, c, UP, P(0.95, 0, -0.2), SCALE, 2.0, ((1.7, 1.0), (1.7, 0.6)), 0.9, part="Hercules got him round the middle"); hd = c + UP * 364      # and when Death came for her
    [fill(w, hd + P(math.cos(a), 0, math.sin(a)) * 60 + UP * 30, P(math.cos(a), 0.5, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (26, 14, 34), LIVING, "he had flowers on his head", 446, 1130) for a in [math.tau * i / 10 for i in range(10)]]; [fill(w, c + P(-56 - 6 * m, 300 - 46 * m, 26 * q), P(-1, 0.1, 0), UP, (25, 18, 44), W.BLUE if m == 4 else LIVING, "he had flowers on his head", 446, 1130) for m in range(5) for q in (-1, 0, 1)]
    c = P(170, -840, -590); man(w, c, W.unit(P(0.28, 1, 0)), P(-0.95, 0, -0.2), DEATH, 2.0, ((0.9, 2.1), (-0.6, 1.8)), 0.6, part="and when Death came for her")
    for g in (-1, 1):                                                         # black wings, both of them
        rt = c + P(90, 270, 30 * g)
        for i in range(9): a = -0.35 + 0.24 * i; dd = W.unit(P(0.75 * math.cos(a), math.sin(a), g * 0.42 * math.cos(a) - 0.1)); L = 210 + 170 * math.sin(math.pi * (i + 1.5) / 11); s = W.unit(np.cross(dd, P(-0.3, 0, g))); n = int(L / 48); [fill(w, rt + dd * (50 + 48 * m) + s * e * 17, np.cross(s, dd), dd + s * e * 0.25, (32, 13, 46), W.BLUE if m == n - 1 and e > 0 else DEATH, "he waited behind it", 446, 1130) for m in range(n) for e in (-1, 1) if 456 < np.linalg.norm(rt + dd * (50 + 48 * m)) < 1100]
    for i in range(140): a = i * W.GOLDEN; r = 800 * math.sqrt((i + 0.5) / 140); p = P(math.cos(a) * r, -890, math.sin(a) * r * 0.86); fill(w, p, UP, X, (86, 22, 86), W.BLUE if i % 6 == 0 else LIVING if i % 2 else DEATH, "he went out in the dark", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for n in range(5): c = P(-840 + 60 * n, -640 - 30 * n, 330 - 70 * n * 0 + 0);
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had a veil on", "he had let her", "and his wife said I will", "he had flowers on his head", "Hercules got him round the middle", "and when Death came for her", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fight": eye([120, -420, -1480], [40, -640, 0], 62),
    "her": eye([1040, 60, -1080], [560, -160, 0], 74),
    "him": eye([-1080, 200, -1040], [-520, 0, 0], 76),
}
PARTS = {"nucleus": "Crowns", "membrane": "Fairsfair", "cytoplasm": ("Amphora", "even"), "sky": "Domes"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phyllosoma", "Charge", 4), ("Colinus", "Space", 4), ("StickInsect", "Time", 2), ("Micromys", "Mass", 4), ("Panda", "Time", 2))]
HIVES = []
