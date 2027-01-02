"""It is a statue and somebody has just seen it breathe.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadgotwrinklesandheaskedwhy"
SEED = 3408
NAME = "It Says Exit and Then It Says What Is After Him"
DESCRIPTION = "He had got it into his head that his wife liked his friend better. And she did not. And everybody told him, and he sent somebody off to ask a god, and the god wrote back, and it said, she did not. And he said, well, that is wrong. And then there was a boy who was ill. And then she fell down, and a lady came out and she said, she is dead, are you happy now. And there was a baby, and he had sent her away on a ship. And the man who took her put her down on a beach, with some gold, in a storm. And then a bear came. And it is the only thing that it says about it. It says that he goes out, and that a bear goes out after him. And a shepherd had the baby. And it was sixteen years. And somebody comes on with an hourglass and tells you, so that you do not have to sit there. And the king had been sorry every single day. And his girl came home and he did not know her, and then he did. And the lady said, I have got a statue of your wife, it is only just finished, do not touch it, it is wet. And she pulled the curtain. And it was very good. And he said, but she had not got all of those lines by her eyes. And she said, he has done her how she would be now. And nobody said anything for a bit. And she said, music. And there was some. And it put its foot down off the box. And it took hold of his hand. And he said, oh, she is warm."
SUBJECT = "The Winter's Tale by Shakespeare: Hermione's statue comes to life, Paulina draws the curtain, Leontes, Perdita, Antigonus exits pursued by a bear, Time with an hourglass."
ORIGIN = {
    "maker": "her friend, who can keep a secret for sixteen years",
    "today": "somebody has asked for some music",
    "needs": "not to be told that it is wet paint",
}
CURTAIN, MARBLE, BEAR = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for g in (-1, 1):                                                         # and she pulled the curtain
        for m in range(9):
            for h in range(17):
                t = h / 16; tie = math.exp(-((t - 0.62) / 0.16) ** 2); x = g * (500 + 58 * m * (1 - 0.55 * tie) + 150 * tie); z = 40 + 60 * math.sin(m * 1.8 + 0.12 * h) - 26 * m; p = P(x, 860 - 108 * h, z)
                if np.linalg.norm(p) > 1095 or p[1] < -850: continue
                fill(w, p, W.unit(P(0.8 * math.cos(m * 1.8 + 0.12 * h), 0, -1)), P(-g * 0.4 * tie, -1, 0), (60, 18, 104), BEAR if h in (10, ) else W.BLUE if h == 11 or (m == 8 and h % 2) else CURTAIN, "she pulled the curtain", 446, 1130)
    for x in range(-10, 11): [fill(w, P(x * 78, 760 + 60 * math.cos(x * 1.05) - 74 * q, -90 - 20 * q), P(0.4 * math.sin(x * 1.05), 0, -1), UP, (75, 22, 71), BEAR if q == 2 else W.BLUE if x % 4 == 0 else CURTAIN, "she pulled the curtain", 446, 1130) for q in range(3) if np.linalg.norm(P(x * 78, 760, -90)) < 1090]
    for L in range(13):                                                       # it was very good
        y = 330 - 86 * L; R0 = 470 + (0 if L < 6 else 26 * (L - 5)); k = 40
        for i in range(k):
            a = math.tau * i / k - math.pi; R = R0 + 26 * math.cos(i * math.pi); 
            if abs(a) < (0.98 if L < 9 else 0.98 - 0.32 * (L - 8)): continue
            p = P(math.sin(a) * R, y, -math.cos(a) * R * 0.86 + 30)
            if np.linalg.norm(p) < 1095 and np.linalg.norm(p) > 440: fill(w, p, P(math.sin(a), 0.1, -math.cos(a)), UP, (math.tau * R0 / k * 0.95, 17, 83), W.BLUE if (i % 8 == 0) else MARBLE, "a statue of your wife", 446, 1130)
    for i in range(27): a = math.radians(-20 + 220 * i / 26); e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, 20, -330) + e * P(478, 470, 0), W.unit(-Z + e * 0.4), e, (90, 34, 74), W.BLUE if i % 4 == 0 else MARBLE, "a statue of your wife", 446, 1130)
    ball(P(0, 500, 20), (330, 150, 200), MARBLE, "a statue of your wife", 58, 18, lambda q: W.BLUE if abs(q[0] * 4 % 1) < 0.18 else MARBLE); tube(w, [P(0, 590, -10), P(0, 660, -30)], [92, 84], MARBLE, "a statue of your wife", 11, 40)
    fc = P(0, 800, -60); rows(fc, (126, 150, 130), 38, 15, "it breathed", lambda q, m, i: W.BLUE if q[2] > 0.1 and m % 2 else MARBLE); [fill(w, fc + P(g * (24 + 22 * m), 22 - 5 * abs(m - 1), -128 + 5 * m), -Z, X, (24, 16, 11), CURTAIN, "it breathed", 446, 1130) for g in (-1, 1) for m in range(3)]; fill(w, fc + P(0, -14, -138), -Z, UP, (18, 18, 60), MARBLE, "it breathed", 446, 1130); [fill(w, fc + P((m - 1) * 26, -70 + 5 * abs(m - 1), -118), -Z, X, (17, 15, 25), BEAR, "it breathed", 446, 1130) for m in range(3)]; [fill(w, fc + P(g * (92 + 8 * m), 26 + 14 * (m - 1), -90 + 14 * m), P(g * 0.7, 0, -1), P(g, 0.4 * (m - 1), 0.6), (7, 13, 40), W.BLUE, "she had not got all of those lines", 446, 1130) for g in (-1, 1) for m in range(3)]
    [fill(w, fc + P(math.cos(a) * 134, 70 + 10 * (z % 2), math.sin(a) * 134), P(math.cos(a), 0.5, math.sin(a)), UP, (40, 22, 62), BEAR if z % 2 else W.BLUE, "it breathed", 446, 1130) for z, a in enumerate([math.tau * v / 18 for v in range(18)])]
    ar = [P(-420, 460, -60), P(-560, 270, -260), P(-450, 60, -500), P(-300, -120, -700)]; tube(w, ar, [84, 72, 58, 46], MARBLE, "it took hold of his hand", 12, 46, lambda t, k: W.BLUE if k % 5 == 3 else MARBLE); [tube(w, [ar[-1], ar[-1] + P(30 + 24 * z, -40, -20), ar[-1] + P(40 + 26 * z, -92, -14)], [14, 13, 9], MARBLE, "it took hold of his hand", 6, 28) for z in range(4)]; tube(w, [P(420, 460, -60), P(570, 240, -170), P(600, 0, -210), P(560, -210, -260)], [84, 72, 56, 46], MARBLE, "a statue of your wife", 12, 46, lambda t, k: W.BLUE if k % 5 == 3 else MARBLE)
    for h in range(3): [fill(w, P(math.cos(a) * (560 + 66 * h), -790 - 58 * h, math.sin(a) * (560 + 66 * h) * 0.86), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * (560 + 66 * h) / 44 * 0.94, 34, 55), W.BLUE if h == 1 and i % 2 else CURTAIN if h == 1 else MARBLE, "it put its foot down off the box", 446, 1130) for i, a in enumerate([math.tau * z / 44 for z in range(44)]) if np.linalg.norm(P(math.cos(a) * (560 + 66 * h), -790 - 58 * h, math.sin(a) * (560 + 66 * h) * 0.86)) < 1098]
    [fill(w, P(x * 84, -770, z * 84), UP, X, (80, 20, 80), W.BLUE if (x + z) % 2 else MARBLE, "it put its foot down off the box", 446, 1130) for x in range(-6, 7) for z in range(-6, 7) if math.hypot(x, z) < 6.3 and math.hypot(x * 84, z * 84) > 0]; tube(w, [P(90, -700, -470), P(100, -770, -580), P(110, -850, -680)], [50, 44, 50], MARBLE, "it put its foot down off the box", 9, 40)
    kg = P(-230, -930, -560); man(w, kg, UP, W.unit(P(0.2, 0, 1)), BEAR, 1.7, ((0.9, 2.0), (0.6, 1.6)), 0.0, hat=None, part="he said oh she is warm"); [fill(w, kg + UP * 350 + P(math.cos(a) * 42, 0, math.sin(a) * 42), P(math.cos(a), 0, math.sin(a)), UP, (22, 11, 40), W.BLUE if z % 2 else CURTAIN, "he said oh she is warm", 446, 1130) for z, a in enumerate([math.tau * v / 9 for v in range(9)])]
    mn = P(640, -900, -330); man(w, mn, UP, W.unit(P(0.75, 0, 0.6)), CURTAIN, 1.0, ((1.5, 1.8), (1.4, 1.6)), 1.3, hat=None, part="he goes out")
    bc = P(420, -740, -600); f = W.unit(P(0.9, 0, 0.25)); s_ = np.cross(UP, f); tube(w, [bc - f * 170, bc - f * 60 + UP * 26, bc + f * 60 + UP * 20, bc + f * 150], [92, 122, 118, 88], BEAR, "a bear goes out after him", 14, 46, lambda t, k: W.BLUE if k == 3 else BEAR); hb = bc + f * 230 + UP * 50; ball(hb, 78, BEAR, "a bear goes out after him", 30, 14); tube(w, [hb + f * 50, hb + f * 120 - UP * 12], [44, 32], CURTAIN, "a bear goes out after him", 9, 32); [ball(hb + s_ * g * 58 + UP * 64, 27, BEAR, "a bear goes out after him", 18, 12) for g in (-1, 1)]; [tube(w, [bc + f * x + s_ * g * 62 - UP * 50, bc + f * (x + 50 * g) + s_ * g * 66 - UP * 140], [44, 36], BEAR, "a bear goes out after him", 9, 40, lambda t, k: W.BLUE if t > 0.8 else BEAR) for x in (-130, 100) for g in (-1, 1)]
    hg = P(-670, -770, -300)                                                  # somebody comes on with an hourglass
    for h in range(9): R = 26 + 92 * abs((h - 4) / 4) ** 1.3; [fill(w, hg + UP * (h - 4) * 40 + (X * math.cos(q) + Z * math.sin(q)) * R, X * math.cos(q) + Z * math.sin(q), UP, (math.tau * R / 9 * 0.92, 12, 38), W.BLUE if h == 4 else BEAR if h in (0, 1, 6) else MARBLE, "and it was sixteen years", 446, 1130) for q in [math.tau * z / 9 for z in range(9)] if np.linalg.norm(hg + UP * (h - 4) * 40) < 1095]
    [disc(hg + UP * g * 186, UP, 126, CURTAIN, "and it was sixteen years", 42, 20) for g in (-1, 1)]; [rod(hg + UP * -180 + (X * math.cos(q) + Z * math.sin(q)) * 118, hg + UP * 180 + (X * math.cos(q) + Z * math.sin(q)) * 118, 17, BEAR, "and it was sixteen years", 46) for q in (0.5, 2.6, 4.7)]
    for x in range(-12, 13): [fill(w, P(x * 86, -955, z * 86), UP, X, (81, 15, 81), W.BLUE if (x + z * 2) % 5 == 0 else CURTAIN if (x + z) % 2 else BEAR, "and nobody said anything for a bit", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 86, -955, z * 86)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it breathed", "she had not got all of those lines", "he said oh she is warm", "it took hold of his hand", "he goes out", "a bear goes out after him", "and it was sixteen years", "it put its foot down off the box", "a statue of your wife")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 780, -1400], [0, 420, 0], 72),
    "bear": eye([360, -560, -1620], [220, -680, 0], 60),
    "side": eye([-1160, 60, -820], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Hands", "membrane": "Festmasks", "cytoplasm": ("Sandglass", "streams"), "sky": "Curtainup"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WhaleShark", "Time", 2), ("Tursiops", "Charge", 2), ("Delphinapterus", "Space", 2), ("Eunice", "Mass", 4), ("HorseshoeCrab", "Time", 4))]
HIVES = []
