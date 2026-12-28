"""It is a boat and a swan is pulling it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasgoingtoaskhim"
SEED = 3318
NAME = "He Said That She Could Ask Him Anything but That"
DESCRIPTION = "There was a girl, and her brother had gone, and a man said that she had drowned him. And they said, who is going to fight for you, then. And she said, I had a dream about somebody. And they blew the trumpets and there was nobody. And they blew them again. And then somebody said, look at the river. And there was a swan coming, and it had a gold chain on, and it was pulling a little boat, and there was a man stood up in it, all in silver. And he got out and he said thank you to the swan. And he said, I will fight him, and I will marry you. But you must not ever ask me what I am called. Or where I come from. And she said, all right. And he won. And they had a wedding, and it has got that tune, the one that everybody has. And there was a nasty lady, and she said, that is funny, is it not. What if he goes away again. And that night they were on their own for the first time, and she did ever so well, and then she said it. What is your name. And he looked so sad. And he told everybody, in the morning, by the river. And the swan was back. And it was not a swan, it was her brother, he had got a spell on him. And a tenor once missed it, and it went without him, and he said, what time is the next swan."
SUBJECT = "Lohengrin by Wagner: the knight of the Holy Grail in silver armour arrives on the river Scheldt in a boat drawn by a swan on a golden chain, and Elsa must never ask his name"
ORIGIN = {
    "maker": "his dad, who looks after a cup",
    "today": "it is her brother and nobody has said",
    "needs": "somebody who can keep a secret",
}
RIVER, SWAN, KNIGHT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for m in range(-8, 9):                                                    # it was pulling a little boat
        t = m / 8; x = 60 + 78 * m; up0 = 300 * abs(t) ** 3.2; wd = 330 * math.sqrt(max(0.0, 1 - abs(t) ** 2.4)) + 26
        for r in range(8):
            b = -math.pi / 2 + (r - 3.5) / 3.5 * 1.36; p = P(x, -560 + up0 + 0 * r + (1 + math.sin(b)) * 250, math.cos(b) * wd * (1 if True else 0)); 
            fill(w, p, P(0.9 * t * abs(t), math.sin(b), math.cos(b) * 0.8), X + UP * 0.9 * t * abs(t) * 2, (62, 26, 74), W.BLUE if r in (0, 7) and m % 2 else KNIGHT if r in (0, 1, 6, 7) else W.BLUE if (m + r) % 6 == 0 else SWAN if r in (3, 4) else KNIGHT, "it was pulling a little boat", 446, 1130) if 454 < np.linalg.norm(p) < 1100 else None
    for g, x0 in ((-1, -590), (1, 710)): tube(w, [P(x0, -260, 0), P(x0 + 50 * g, -90, 0), P(x0 + 30 * g, 50, 0), P(x0 - 50 * g, 90, 0), P(x0 - 70 * g, 10, 0)], [52, 46, 40, 34, 26], KNIGHT, "it was pulling a little boat", 9, 42, lambda t, k: W.BLUE if k % 5 == 0 else KNIGHT)
    sb = P(-860, -430, -280)                                                  # there was a swan coming
    for q in W.fibonacci(120): fill(w, sb + q * P(210, 124, 138), q / P(210, 124, 138), W.unit(X + UP * 0.2 * q[0]), (44, 16, 50), W.BLUE if (q[1] < -0.55 or (int(q[0] * 9) % 3 == 0 and q[1] > 0.2)) else SWAN, "there was a swan coming", 446, 1130) if np.linalg.norm(sb + q * P(210, 124, 138)) < 1105 else None
    tube(w, [sb + P(-120, 60, 0), sb + P(-176, 190, 0), sb + P(-110, 330, 0), sb + P(0, 450, 0), sb + P(-10, 580, 0), sb + P(-110, 640, 0)], [70, 52, 44, 42, 42, 48], SWAN, "there was a swan coming", 10, 40, lambda t, k: W.BLUE if k % 5 == 4 else SWAN)
    [fill(w, sb + P(-160 - 34 * m, 632 - 12 * m, 0), UP, X, (32 - 8 * m, 28 - 6 * m, 38), KNIGHT if m else RIVER, "there was a swan coming", 446, 1130) for m in range(4) if np.linalg.norm(sb + P(-160 - 34 * m, 632, 0)) < 1100]; [fill(w, sb + P(-120, 660, 42 * g), P(0, 0, g), X, (15, 14, 15), RIVER, "there was a swan coming", 446, 1130) for g in (-1, 1)]
    for g in (-1, 1):
        for i in range(6): [fill(w, sb + P(-60 + 52 * i + 26 * r, 90 + 62 * r - 6 * i * r * 0.6, g * (120 + 22 * r)), P(0, 0.2, g), P(0.6 + 0.08 * i, 1, 0), (44, 14, 64), W.BLUE if r == 2 else SWAN, "there was a swan coming", 446, 1130) for r in range(3) if np.linalg.norm(sb + P(-60 + 52 * i, 90 + 62 * r, g * 130)) > 452]
    for i in range(10): b = math.tau * i / 10; fill(w, sb + P(-150 + 50 * math.cos(b), 150 + 20 * math.sin(b), 58 * math.sin(b)), P(math.cos(b), 0.3, math.sin(b)), P(-math.sin(b), 0, math.cos(b)), (24, 18, 30), KNIGHT, "it had a gold chain on", 446, 1130)
    for m in range(12): t = m / 11; p = (sb + P(-90, 130, 0)) * (1 - t) + P(-600, 20, 0) * t + UP * -70 * math.sin(math.pi * t) + P(0, 0, -60 * math.sin(math.pi * t)); fill(w, p, -Z if m % 2 else UP, P(0.9, 0.2, 0.5), (32, 14, 40), KNIGHT if m % 3 else W.BLUE, "it had a gold chain on", 446, 1130) if np.linalg.norm(p) > 454 else None
    c = P(590, -330, -30); f = W.unit(P(-0.75, 0, -0.66)); man(w, c, UP, f, SWAN, 2.7, ((1.0, 0.3), (0.8, 0.8)), 0.1, hat=None, part="there was a man stood up in it")    # all in silver
    hd = c + UP * 182 * 2.7; ball(hd + UP * 14, (90, 96, 90), W.BLUE, "all in silver", 34, 14, lambda q: SWAN if q[1] > 0.55 else W.BLUE, lambda q: q[1] > -0.5 and q @ f < 0.8)
    for g in (-1, 1): [fill(w, hd + UP * (90 + 34 * m) + np.cross(UP, f) * g * (50 + 22 * m), f, UP * 0.9 + np.cross(UP, f) * g * 0.4, (30, 14, 64 - 10 * m), W.BLUE if m == 2 else SWAN, "all in silver", 446, 1130) for m in range(3) if np.linalg.norm(hd + UP * (90 + 34 * m)) < 1090]
    sc = c + UP * 250 + f * 190 + P(80, -20, 60) * 0 ; [fill(w, sc + np.cross(UP, f) * 44 * i + UP * 46 * j + f * -0.004 * (44 * i) ** 2, f, UP, (41, 18, 43), W.BLUE if i == 0 or j == 1 else RIVER, "all in silver", 446, 1130) for i in range(-2, 3) for j in range(-3, 3) if abs(i) < 1.2 + 0.7 * (j + 3)]
    for m in range(9): [fill(w, c + UP * (330 - 46 * m) - f * (74 + 9 * m) + np.cross(UP, f) * 46 * q, -f, UP, (44, 13, 43), W.BLUE if m == 8 else RIVER if (m + q) % 4 else KNIGHT, "all in silver", 446, 1130) for q in (-1, 0, 1) if 454 < np.linalg.norm(c + UP * (330 - 46 * m) - f * 90)]
    bk = P(330, -800, -640)                                                   # she was going to ask him
    for i in range(70): a = i * W.GOLDEN; r = 330 * math.sqrt((i + 0.5) / 70); p = bk + P(math.cos(a) * r * 1.5, -30 - 40 * (r / 330) ** 2, math.sin(a) * r * 0.7); fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.3, P(-math.sin(a), 0, math.cos(a)), (74, 24, 72), W.BLUE if i % 6 == 0 else KNIGHT, "she was going to ask him", 446, 1130) if np.linalg.norm(p) < 1100 else None
    man(w, bk + P(-60, 0, 20), UP, W.unit(P(-0.1, 0.3, 1)), SWAN, 1.65, ((1.5, 1.4), (1.2, 1.0)), 0.1, hat=None, part="she was going to ask him"); [fill(w, bk + P(-60, 170 - 25 * m, 20) + P(math.cos(q), 0, math.sin(q)) * (40 + 15 * m), P(math.cos(q), 0.4, math.sin(q)), UP, (30 + 9 * m, 14, 30), RIVER if m == 5 else SWAN if (m + j) % 3 else W.BLUE, "she was going to ask him", 446, 1130) for m in range(7) for j, q in enumerate([math.tau * z / 9 for z in range(9)])]
    for n in range(5): c2 = bk + P(140 + 74 * n, -10 - 14 * n, 30 * (n % 2)); man(w, c2, UP, W.unit(P(-0.4, 0, 0.8)), (RIVER, KNIGHT)[n % 2], 1.2, ((1.4, 1.2), (0.5, 0.5)), 0.0, hat=W.BLUE, part="and somebody said look at the river") if np.linalg.norm(c2 + UP * 0) < 1090 else None
    for i in range(300):                                                      # look at the river
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 300); x, z = math.cos(a) * r, math.sin(a) * r; ph = 0.022 * z + 0.6 * math.sin(x * 0.008); p = P(x, -640 - 0 * r + 24 * math.sin(ph * 2), z)
        if 456 < np.linalg.norm(p) < 1105 and not (abs(x - 60) < 560 and abs(z) < 300): fill(w, p, UP + Z * 0.4 * math.cos(ph * 2), X, (58, 18, 110), W.BLUE if math.sin(ph * 2) > 0.8 else RIVER, "look at the river", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a swan coming", "it had a gold chain on", "all in silver", "there was a man stood up in it", "she was going to ask him", "and somebody said look at the river", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "swan": eye([-1000, 60, -1180], [-560, -160, 0], 80),
    "knight": eye([820, 160, -1180], [360, 0, 0], 78),
    "bank": eye([260, -520, -1320], [120, -420, 0], 78),
}
PARTS = {"nucleus": "Abitofftheside", "membrane": "Swans", "cytoplasm": ("Backwardsonpurpose", "even"), "sky": "Toedancers"}
FLORA = [
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Apalone", "Charge", 4), ("Macrochelys", "Time", 4), ("Phoenicopterus", "Space", 4), ("Salamander", "Mass", 4), ("Caddis", "Mass", 4))]
HIVES = []
