"""It is a wolf and those are not her children.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywereinabasketandtheywerecold"
SEED = 3497
NAME = "She Had Come Down for a Drink and There Were Two of Them"
DESCRIPTION = "Their uncle did not want them, because they were going to be kings and he already was one. So he told somebody to put them in the river. And it was a cold night, and the man did not like it at all. And the river had come right up, and it was all over the grass, and he could not get to the proper bit. So he put them in a basket, and he put the basket on the water, and he went home. And it went round and round, and it stopped at a tree. And the water went down again. And they were on the mud, and they were yelling. And a wolf had come down for a drink. And she had a look. And she had some of her own at home, and they were very small ones. And she licked them. And she had got a big rough tongue, and they stopped. And they thought that it was tea time, and it was. And there was a woodpecker, and he had been watching. And he went and got them some crumbs. And a man came along who had lost a pig, and he saw it. And he stood very still. And the wolf looked at him, and she was not in a hurry, and she went back up to her cave. And they grew up, and they had an argument about a wall. But she never knew about that."
SUBJECT = "Romulus and Remus, the twins set adrift on the Tiber and suckled by the she-wolf in the Lupercal beneath the fig tree Ruminalis, fed by a woodpecker, found by the shepherd Faustulus: the Capitoline Wolf, Rome."
ORIGIN = {
    "maker": "their uncle, and he had told somebody else to do it",
    "today": "she has come down for a drink",
    "needs": "a dry basket",
}
WOLF, RIVER, TREE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    bd = [P(-520, 560, 40), P(-280, 640, 60), P(40, 620, 70), P(340, 640, 60), P(560, 590, 40)]        # and a wolf had come down for a drink
    tube(w, bd, [150, 176, 150, 168, 120], WOLF, "a wolf had come down for a drink", 23, 62, lambda t, k: W.BLUE if (k * 3 + int(t * 19) * 7) % 23 == 0 else TREE if 4 < k < 8 and int(t * 19) % 3 else WOLF)
    for x, z, k_ in ((-470, -110, 1), (-400, 190, 1), (520, -110, -1), (470, 190, -1)): tube(w, [P(x, 520, z), P(x + 40 * k_, 220, z * 1.3), P(x - 60 * k_ - 60, -120, z * 1.35), P(x - 20 * k_ - 60, -520, z * 1.35), P(x - 100 * k_ - 60, -640, z * 1.5 - 30)], [104, 82, 54, 42, 54], WOLF, "she was not in a hurry", 13, 58, lambda t, k: W.BLUE if t > 0.9 else TREE if 0.45 < t < 0.6 and k % 3 == 0 else WOLF)
    tube(w, [P(-560, 600, 0), P(-720, 700, -110), P(-760, 720, -230)], [136, 120, 104], WOLF, "she had a look", 17, 54, lambda t, k: W.BLUE if (k + int(t * 9)) % 7 == 0 else WOLF); hc = P(-740, 680, -330); f = W.unit(P(0.5, -0.45, -0.75)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
    ball(hc, 132, WOLF, "she had a look", 42, 13); tube(w, [hc + f * 96 - u_ * 10, hc + f * 190 - u_ * 34, hc + f * 270 - u_ * 44], [76, 54, 38], WOLF, "she had a look", 11, 38, lambda t, k: W.BLUE if k % 4 == 0 else WOLF); ball(hc + f * 288 - u_ * 26, 28, TREE, "she had a look", 16, 12)
    for e in (-1, 1): ball(hc + f * 108 + s_ * 66 * e + u_ * 54, 23, W.BLUE, "she had a look", 14, 12); [fill(w, hc + s_ * (84 * e + 8 * e * m) + u_ * (116 + 44 * m), f, u_ + s_ * 0.25 * e, (76 - 24 * m, 26, 46), TREE if m == 2 else WOLF, "she had a look", 446, 1130) for m in range(3)]
    [fill(w, hc + f * (230 + 40 * m) - u_ * (86 + 26 * m), u_ + f * 0.4, f, (44 - 8 * m, 13, 42), W.BLUE if m else RIVER, "she had got a big rough tongue", 446, 1130) for m in range(3)]
    tube(w, [P(610, 600, 60), P(790, 560, 40), P(880, 380, 0), P(860, 190, -40)], [44, 72, 76, 20], WOLF, "she was not in a hurry", 11, 50, lambda t, k: W.BLUE if t > 0.75 else WOLF)
    for g in (-1, 1):                                                         # and there were two of them
        c = P(180 * g - 20, -700, -420); f = W.unit(P(-0.35 * g, 0.5, -0.8)); ball(c + UP * 74, (92, 100, 84), TREE, "it was tea time", 38, 13, lambda q: W.BLUE if q[1] < -0.3 else TREE); hd(c + UP * 232, 84, f, TREE, RIVER, "it was tea time"); [tube(w, [c + P(76 * e, 120, -10), c + P(130 * e, 210, -40), c + P(120 * e, 320, -50)], [28, 25, 24], TREE, "it was tea time", 8, 32) for e in (-1, 1)]; [tube(w, [c + P(50 * e, 14, -50), c + P(96 * e, 6, -140), c + P(80 * e, 30, -190)], [38, 32, 24], TREE, "it was tea time", 9, 34, lambda t, k: W.BLUE if t > 0.8 else TREE) for e in (-1, 1)]
    for i in range(30): a = math.tau * i / 30; [fill(w, P(-20 + math.cos(a) * (350 + 26 * h), -800 + 58 * h, -420 + math.sin(a) * (200 + 22 * h)), P(math.cos(a), 0.3, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (52, 18, 72), W.BLUE if (i + h) % 4 == 0 else WOLF if (i + h) % 2 else TREE, "he put them in a basket", 446, 1130) for h in range(2)]
    for r in range(8):                                                        # and the river had come right up
        for i in range(26): x = -1000 + 80 * i; z = -640 + 150 * r; y = -870 + 28 * math.sin(i * 0.8 + r * 1.3); p = P(x, y, z); fill(w, p, P(-0.35 * math.cos(i * 0.8 + r * 1.3), 1, 0), X, (138, 15, 76), W.BLUE if math.sin(i * 0.8 + r * 1.3) > 0.82 else RIVER, "it was all over the grass", 446, 1130) if np.linalg.norm(p) < 1100 else None
    tube(w, [P(640, -840, 380), P(600, -300, 420), P(660, 200, 440), P(560, 620, 420), P(420, 860, 330)], [120, 84, 76, 62, 34], TREE, "it stopped at a tree", 13, 72, lambda t, k: W.BLUE if (k * 2 + int(t * 21)) % 9 == 0 else TREE)
    for n in range(46): a = n * W.GOLDEN; r = 420 * math.sqrt((n + 0.5) / 46); c = P(300 + math.cos(a) * r * 1.5, 900 - 0.0007 * r * r + 40 * math.sin(n), 240 + math.sin(a) * r); [fill(w, c + P(24 * v, -8 * abs(v), 20 * (v == 0)), P(0.3 * v, 1, -0.4), P(0.6 * v, -0.2, -1), (30, 11, 80 - 18 * abs(v)), W.BLUE if n % 5 == 0 else RIVER, "it stopped at a tree", 446, 1130) for v in (-1, 0, 1)] if 500 < np.linalg.norm(c) < 1030 else None
    wp = P(505, 100, 330); ball(wp + P(0, 0, -20), (40, 72, 40), RIVER, "there was a woodpecker", 26, 11); ball(wp + P(10, 86, -30), 34, W.BLUE, "there was a woodpecker", 18, 11); rod(wp + P(36, 90, -30), wp + P(84, 96, -30), 13, TREE, "there was a woodpecker", 24)
    fm = P(-700, -780, 160); man(w, fm, UP, W.unit(P(0.7, 0, -0.6)), RIVER, 2.0, ((1.0, 1.2), (0.8, 0.8)), 0.1, hat=W.BLUE, part="a man came along who had lost a pig")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had a look", "she had got a big rough tongue", "it was tea time", "he put them in a basket", "there was a woodpecker", "a man came along who had lost a pig", "she was not in a hurry")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wolf": eye([0, 160, -2000], [0, 0, 0], 74),
    "twins": eye([-260, -420, -1500], [-20, -380, -100], 70),
    "face": eye([-300, 820, -1400], [-420, 420, -120], 70),
}
PARTS = {"nucleus": "Cone", "membrane": "Baretrees", "cytoplasm": ("Acorn", "even"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stag", "Time", 2), ("Caddis", "Charge", 4), ("Clawfish", "Space", 4), ("Axolotl", "Mass", 2), ("Paddlefish", "Charge", 4))]
HIVES = []
