"""Gee up, Nanny. Mind the lady. Mind the lady!
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hetiedthemtoachairandhewentthroughtheparty"
SEED = 4008
NAME = "There Was a Party and Two Goats Went Right Through It"
DESCRIPTION = "It is a very big room with a chandelier and there are two goats coming, and they are pulling a chair, and there is a boy on it. And his father was the president, and there was a war, and he was ever so sad. And he liked the goats. And they were called Nanny and Nanko, and they slept on the boy's bed. And they had cost five dollars each. And there were some ladies, they had come from Boston, and they were having a look at the East Room. And the doors went bang. And they came right through the middle, and the ladies picked up their skirts, and they went round, and they went out of the other door. And he had got his father's glasses on. And his father laughed, and nobody had seen him do it for weeks. And when they went away he sent a letter, and it said, tell him that his father and the goats are well, especially the goats."
SUBJECT = "Tad Lincoln's goats Nanny and Nanko, kitchen chair sled through the East Room of the White House, Boston ladies"
ORIGIN = {
    "maker": "a boy with his father's glasses on",
    "today": "gee up, gee up, left a bit, LEFT",
    "needs": "two carrots, and a letter to say they are both well",
}
CHAIR, LADY, GOAT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the chair, it is only a kitchen one, and the core is sitting on it
    PC = "it was only a kitchen chair and it was upside down on its back"; PC = "it was a kitchen chair and it went ever so fast"; FY = -790
    for i in range(13):
        for j_ in range(10): x, z = (i - 6) * 88, (j_ - 4.5) * 88; q = P(x, -440, z); fill(w, q, UP, X, (83, 24, 83), W.BLUE if (i + 2 * j_) % 9 == 0 else GOAT if i % 4 == 0 else CHAIR, PC, 446, 1130) if np.linalg.norm(q) > 495 else None
    for i in range(7): x = (i - 3) * 180; [fill(w, P(x, -400 + 86 * m, 440 + 14 * m), W.unit(P(0, 0.15, -1)), UP, (60 if i % 6 else 84, 26, 81), W.BLUE if (m + i) % 6 == 0 else CHAIR, PC, 446, 1130) for m in range(13) if np.linalg.norm(P(x, -400 + 86 * m, 440 + 14 * m)) < 1085]
    for (m, y) in enumerate((330, 700)): [fill(w, P((i - 6.5) * 86, y + 26 * math.cos((i - 6.5) * 0.3), 500 + 14 * m), W.unit(P(0, 0.15, -1)), X, (96, 36, 82), W.BLUE if i % 5 == 0 else GOAT, PC, 446, 1130) for i in range(14) if np.linalg.norm(P((i - 6.5) * 86, y, 520)) < 1085]
    for e in (-1, 1):
        for z in (-400, 400): [fill(w, P(e * 520, -500 - 68 * m, z), X * e, UP, (60, 48, 64), CHAIR if m != 1 else W.BLUE, PC, 446, 1130) for m in range(4)]
        [fill(w, P(e * 520, FY + 34 + 60 * max(0, abs(i - 6) - 4), -600 + 92 * i), W.unit(P(0, 1, 0)), Z, (58, 26, 87), W.BLUE if i % 4 == 0 else GOAT, PC, 446, 1130) for i in range(13) if np.linalg.norm(P(e * 520, FY + 34, -600 + 92 * i)) < 1085]
    # and those are the goats, that one is Nanny, and they are pulling it, and they have got it tied on
    PG = "that is Nanny and that is Nanko and they went very fast"
    for (x, z, C, s0) in ((-260, -740, GOAT, 1), (190, -760, GOAT, -1)): f = W.unit(P(-0.75, 0, -0.55)); beast(w, P(x, FY + 160, z), W.unit(UP + f * 0.15 * s0), f, C, 1.75, legs=84, neck=(48, 66), ears=28, nose=44, tail=((-18, 30), (-10, 44)), horns=CHAIR, trim=W.BLUE, part=PG); a_, b_ = P(x + 60, FY + 250, z + 50), P(x * 1.4, -480, -440); L = np.linalg.norm(b_ - a_); [fill(w, a_ + (b_ - a_) * (i + 0.5) / 5, W.unit(P(0, 0.3, -1)), W.unit(b_ - a_), (16, 13, L / 5 * 0.9), LADY, PG, 446, 1130) for i in range(5)]
    # that is him, he is standing up, and he has got his father's glasses on
    PB = "he had got his father's glasses on and he was the driver"; c = P(-560, -410, -330); f = W.unit(P(-0.3, 0, -1)); man(w, c, UP, f, LADY, 1.45, ((0.9, 1.6), (0.8, 1.2)), 0.3, part=PB); H = c + UP * 284; hd(H, 46, f, W.BLUE, GOAT, PB, False); s = P(-f[2], 0, f[0]); [fill(w, H + f * 58 + s * e * 24 + (s * math.cos(b) + UP * math.sin(b)) * 22, f, -s * math.sin(b) + UP * math.cos(b), (11, 12, 17), GOAT, PB, 446, 1130) for e in (-1, 1) for b in [math.tau * n / 7 for n in range(7)]]
    # those are the ladies, they had come from Boston, and they are holding their skirts up
    PL = "the ladies had come from Boston and they had to hold their skirts up"
    for i in range(10):
        a = math.radians(-34 + 27.5 * i); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 830)
        if np.linalg.norm(c) > 1165: continue
        f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (LADY, CHAIR, LADY)[i % 3]
        for m in range(5): Rm = 134 - 22 * m; k = max(6, round(math.tau * Rm / 60)); [fill(w, q, W.unit(P(math.cos(b), 0.35, math.sin(b))), W.unit(P(-0.35 * math.cos(b), 1, -0.35 * math.sin(b))), (math.tau * Rm / k * 0.9, 13, 46), W.BLUE if (n + m) % 6 == 0 else GOAT if m == 1 else C, PL, 446, 1130) for n in range(k) for b in [math.tau * (n + 0.5 * (m % 2)) / k] for q in [c * 0.96 + UP * (56 + 48 * m) + P(math.cos(b), 0, math.sin(b)) * Rm] if np.linalg.norm(q) < 1090]
        h = c * 0.96 + UP * 0; tube(w, [c * 0.96 + UP * 286, c * 0.96 + UP * 390], [38, 44], C, PL, 7, 48, th=12); hd(c * 0.96 + UP * 462, 46, f, W.BLUE, (CHAIR, LADY, GOAT)[i % 3], PL, True); s = P(-f[2], 0, f[0]); [tube(w, [c * 0.96 + UP * 370 + s * e * 46, c * 0.96 + UP * 420 + s * e * 116, c * 0.96 + UP * 520 + s * e * 90], [18, 16, 14], C, PL, 5, 40, th=11) for e in (-1, 1)]
    PH = "that is the chandelier and it went ting ting ting"
    for (R, y, k) in ((330, 700, 14), (210, 830, 10)): [(fill(w, P(math.cos(b) * R, y, math.sin(b) * R - 60), UP, P(-math.sin(b), 0, math.cos(b)), (24, 22, math.tau * R / k * 0.93), GOAT if n % 3 else W.BLUE, PH, 446, 1130), fill(w, P(math.cos(b) * R, y - 54, math.sin(b) * R - 60), P(math.cos(b), 0, math.sin(b)), W.unit(UP + P(0.2 * math.sin(n), 0, 0)), (24, 13, 60), W.BLUE if n % 2 else LADY, PH, 446, 1130)) for n in range(k) for b in [math.tau * n / k]]
    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 12, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 12, 85), W.BLUE if i in (4, 18) or j_ in (4, 18) else CHAIR if (i + j_) % 2 else LADY if 4 < i < 18 else GOAT, "that is the East Room and nobody had moved the rug", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Nanny and that is Nanko and they went very fast", "he had got his father's glasses on and he was the driver", "the ladies had come from Boston and they had to hold their skirts up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chair": eye([-150, 100, -1950], [0, 0, 0], 84),
    "goats": eye([-650, -200, -1850], [-140, -600, -680], 46),
    "ladies": eye([950, 250, -1500], [450, -500, 0], 56),
}
PARTS = {"nucleus": "Dice", "membrane": "Chandeliers", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Time", 3), ("Agapornis", "Mass", 4), ("Matamata", "Space", 4), ("Pipa", "Charge", 4), ("Dytiscus", "Charge", 4))]
HIVES = []
