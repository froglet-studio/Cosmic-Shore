"""It is a field of flowers and they have all got the same thing on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhavetogivehimyourword"
SEED = 3374
NAME = "He Promised Not to Take It Off"
DESCRIPTION = "He heard a tapping noise in the hedge, and it was a very small man, and he was doing a shoe. And you must not look away. So he got hold of him and he did not look away, and he said, where is it. And the little man said, where is what. And he said, you know what. And the little man said, there are bees behind you. And he said, no there are not. So he had to show him. And it was in a field, and the field was all yellow flowers, taller than your middle, and there were about a million of them and it was the same flower. And the little man said, it is under that one. And he had not got a spade. And he thought, I will never find it again. So he took his garter off, and it was a red one. And he tied it on the flower, and he pulled it tight. And he said, promise me that you will not take that off. And the little man said, I promise. And he said, say it again. And he said, I give you my word that I will not lay a finger on it, and can I go now, I have got a shoe to do. And he let him go. And he ran all of the way home, and he got the spade, and he ran all of the way back. And it was still there. Nobody had touched it. And there was one on the next flower. And there was one on the one after that. They were red, and they were very nicely tied. And he had not told him a lie."
SUBJECT = "The Field of Boliauns, Irish folk tale: Tom Fitzpatrick catches a leprechaun, ties his red garter to a ragwort where the pot of gold is buried, returns with a spade to find a red garter on every ragwort, cluricaune cobbler."
ORIGIN = {
    "maker": "a very small man who mends shoes",
    "today": "somebody has gone to get a spade",
    "needs": "to be dug up",
}
PETAL, GARTER, LEAF = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for q in range(2):                                                        # it was the same flower
        for n in range(13):
            a = math.tau * (n + 0.5 * q) / 13; e = P(math.cos(a), math.sin(a), 0); s = P(-e[1], e[0], 0)
            for m in range(8 - q):
                t = m / 7; r = 500 + 68 * m; wd = (94 if q == 0 else 78) * math.sin(math.pi * (0.24 + 0.66 * t)) + 8; dr = -110 * t * t + (90 if q else -30); p = e * r + Z * (dr + 20)
                if np.linalg.norm(p) > 1085 or (e[1] < -0.55 and r > 700): continue
                [fill(w, p + s * g * wd * 0.52, -Z + s * g * 0.35 + e * 0.3 * t, e, (wd, 12, 64), W.BLUE if m == 0 or (q and g > 0) else PETAL, "all yellow flowers", 446, 1130) for g in (-1, 1)]
    for i in range(30): a = math.tau * i / 30; e = P(math.cos(a), math.sin(a), 0); fill(w, e * 470 - Z * 60, e - Z, P(-e[1], e[0], 0), (44, 30, 92), W.BLUE if i % 3 == 0 else LEAF, "all yellow flowers", 446, 1130)
    tube(w, [P(0, -480, 40), P(16, -640, 20), P(-10, -800, 10), P(0, -960, 0)], [66, 58, 60, 70], LEAF, "under that one", 11, 52, lambda t, k: W.BLUE if k % 4 == 0 else LEAF)      # under that one
    for h in range(2): [fill(w, P(math.cos(a) * 88, -640 - 44 * h, 14 + math.sin(a) * 88), P(math.cos(a), 0, math.sin(a)), UP, (42, 40, 41), GARTER, "it was a red one", 446, 1130) for a in [math.tau * z / 12 for z in range(12)]]      # he took his garter off and it was a red one
    for g in (-1, 1):
        c = P(g * 150, -640, -130); [fill(w, c + P(g * math.cos(b) * 120, math.sin(b) * 84 + g * 0, -12 * math.cos(b)), P(g * math.cos(b), math.sin(b), 0), Z, (56, 46, 62), W.BLUE if i % 4 == 0 else GARTER, "it was a red one", 446, 1130) for i, b in enumerate([math.tau * z / 16 for z in range(16)])]; tube(w, [P(g * 30, -670, -120), P(g * 100, -770, -160), P(g * 190, -850, -150)], [34, 42, 50], GARTER, "it was a red one", 6, 38, lambda t, k: W.BLUE if t > 0.85 else GARTER)
    ball(P(0, -650, -130), 46, GARTER, "it was a red one", 25, 14)
    for g in (-1, 1): tube(w, [P(0, -800, 10), P(g * 210, -690, 60), P(g * 430, -640, 60), P(g * 610, -700, 30)], [18, 60, 66, 14], LEAF, "under that one", 6, 52, lambda t, k: W.BLUE if k % 3 == 0 else LEAF)
    for n in range(44):                                                       # there were about a million of them
        a = n * W.GOLDEN; r = 340 + 520 * math.sqrt((n * 0.7549) % 1); b = P(math.cos(a) * r, -915, math.sin(a) * r); H = 190 + 170 * ((n * 0.5698) % 1) * (1 if b[2] > -350 else 0.55)
        if np.linalg.norm(b) > 1080 or (abs(b[0]) < 340 and b[2] < 40) or np.linalg.norm(b + UP * H) < 540: continue
        tp = b + UP * H; rod(b, tp, 15, LEAF, "a million of them", 50); [fill(w, tp + P(math.cos(q) * 44, 8, math.sin(q) * 44), UP + P(math.cos(q), 0, math.sin(q)) * -0.4, P(math.cos(q), 0.2, math.sin(q)), (24, 12, 54), PETAL, "a million of them", 446, 1130) for q in [math.tau * z / 7 + n for z in range(7)]]; fill(w, tp + UP * 14, UP, X, (30, 16, 30), W.BLUE, "a million of them", 446, 1130)
        gt = b + UP * H * 0.55; [fill(w, gt + P(g * 24, 0, -20), -Z, X + UP * 0.4 * g, (30, 24, 40), GARTER, "there was one on the next flower", 446, 1130) for g in (-1, 1)]; fill(w, gt - Z * 22, -Z, UP, (16, 16, 18), W.BLUE, "there was one on the next flower", 446, 1130)
    c = P(-190, -905, -610); man(w, c, UP, P(0.8, 0, -0.5), GARTER, 1.7, ((0.9, 0.9), (1.0, 0.3)), 0.6, LEAF, part="he ran all of the way back"); h0 = c + P(110, 200, -60); rod(h0 + UP * 160, h0 - UP * 90, 18, W.BLUE, "he had got the spade", 46); [fill(w, h0 - UP * (120 + 44 * m) + X * 30 * q, -Z, UP, (28, 14, 42), LEAF if m == 0 else W.BLUE, "he had got the spade", 446, 1130) for m in range(2) for q in (-1, 0, 1)]
    c = P(210, -905, -540); sit(w, c + UP * 40, P(-0.4, 0, -1), LEAF, 1.05, ((1.2, 0.3), (1.0, 0.8)), "he was doing a shoe"); disc(c + UP * 20, UP, 66, PETAL, "he was doing a shoe", 30, 24); hd = c + UP * (40 + 130); [fill(w, hd + UP * (32 + 24 * h) + P(math.cos(a), 0, math.sin(a)) * (30 if h else 48), P(math.cos(a), 0 if h else 1, math.sin(a)), UP, (24, 13, 23), W.BLUE if h == 1 else LEAF, "he was doing a shoe", 446, 1130) for h in range(4) for a in [math.tau * z / 7 for z in range(7)]]; fill(w, c + P(-40, 96, -78), UP, X, (30, 22, 62), GARTER, "he was doing a shoe", 446, 1130)
    for i in range(230): a = i * W.GOLDEN; r = 850 * math.sqrt((i + 0.5) / 230); p = P(math.cos(a) * r, -935, math.sin(a) * r * 0.98); fill(w, p, UP + P(0.3 * math.sin(i * 3), 0, 0.3 * math.cos(i * 2)), P(math.cos(i), 0, math.sin(i)), (76, 13, 76), W.BLUE if i % 4 == 0 else LEAF, "in a field", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got the spade", "he was doing a shoe", "there was one on the next flower", "he ran all of the way back", "limb", "it was a red one", "a million of them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "men": eye([-60, -520, -1500], [0, -740, 0], 58),
    "flower": eye([700, 340, -1260], [0, 0, 0], 84),
    "above": eye([-560, 700, -1100], [0, -160, 0], 84),
}
PARTS = {"nucleus": "Sunheads", "membrane": "Butterflies", "cytoplasm": ("Bowler", "even"), "sky": "Wildflowers"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 5), ("Hare", "Time", 3), ("Swift", "Space", 2))]
HIVES = []
