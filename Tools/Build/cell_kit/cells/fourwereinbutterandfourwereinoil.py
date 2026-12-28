"""It is a dinner, and it is in the air, and he had only asked him a question.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fourwereinbutterandfourwereinoil"
SEED = 3796
NAME = "He Told Him to Smell Them and Then He Would Know"
DESCRIPTION = "There was a painter, and he was very good, and he was always in trouble. And he had a big black hat, and he had a sword, and he was not allowed to have it. And he used to do saints, and they had dirty feet, and people got cross. And he went out for his dinner with two friends. And it was called the Moor. And he had artichokes. And there were eight of them, and there were four that were done in butter and there were four that were done in oil. And they all looked the same. So he said to the waiter, which ones are which. And the waiter picked one up, and he put it to his nose, and he said, smell it, and you will know. And he may have meant it nicely. And the painter got up, and he did not say a word, and he threw the plate. And it hit him just here, under the moustache. And there were eight artichokes, and they went everywhere. And there was one in the lamp. And there was one that went down a lady's back, and it was one of the ones in butter. So now they knew. And he got hold of his friend's sword. And the waiter went out of the door and he went to the police, just as he was, with a leaf on. And they wrote it down. And that is how we know. It is all in the book. And it does not say that he was a genius. It says about the butter. And there was a boy in the corner, and he was watching the light. It was coming in from one side and all the rest of it was black."
SUBJECT = "Caravaggio throwing a plate of artichokes at the waiter Pietro da Fusaccia at the Osteria del Moro in Rome, April 1604."
ORIGIN = {
    "maker": "a painter, and he was in a lot of trouble already",
    "today": "there is one in the lamp",
    "needs": "a clean plate",
}
PEOPLE, PLATE, LEAF = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he threw the plate, and it is in the air, and the core is in the middle of it
    ax = W.unit(P(-0.32, 0.86, -0.52)); u_ = W.unit(np.cross(ax, Z)); v_ = np.cross(ax, u_)
    for r in range(5):
        R = 496 + 74 * r; k = round(math.tau * R / 104); [fill(w, o * R + ax * (12 * r + (34 if r == 4 else 0)), W.unit(ax - o * (0.14 if r < 3 else 0.5)), t, (70, 13, math.tau * R / k * 0.92), W.BLUE if r == 3 or (r == 4 and n % 4 == 0) else PEOPLE if r == 1 and n % 3 == 0 else PLATE, "and he threw the plate", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for o, t in [(u_ * math.cos(a) + v_ * math.sin(a), v_ * math.cos(a) - u_ * math.sin(a))]]
    # there were eight artichokes, and four were in butter and four were in oil
    def arti(c, n_, k_, C_):
        n_ = W.unit(n_); a1, a2 = W.tangent_pair(n_)
        for m in range(6):
            ph = 0.25 + 0.42 * m; k = max(4, round(9 * math.sin(ph) + 1)); [fill(w, c + (o * math.sin(ph) * 74 - n_ * math.cos(ph) * 74) * k_ + o * 5 * m, W.unit(o * math.sin(ph) - n_ * math.cos(ph) * 0.8 + n_ * 0.25), W.unit(n_ + o * 0.35 * math.cos(ph)), (44 * k_, 11, 66 * k_), W.BLUE if m == 5 or (m + i) % 5 == 0 else C_, "there were eight artichokes and they all looked the same", 446, 1130) for i in range(k) for o in [a1 * math.cos(math.tau * (i + 0.5 * (m % 2)) / k) + a2 * math.sin(math.tau * (i + 0.5 * (m % 2)) / k)]]
        tube(w, [c - n_ * 78 * k_, c - n_ * 150 * k_], [15 * k_, 12 * k_], C_, "there were eight artichokes and they all looked the same", 6, 34); [ball(c - n_ * (120 + 44 * i) * k_ + a1 * 22 * math.sin(2 * i), 11 - i, PLATE, "four were in butter and four were in oil", 9, 8) for i in range(4)]
    for i, (x, y, z, k_) in enumerate(((-300, 640, -340, 1.35), (120, 690, -420, 1.2), (520, 520, -380, 1.4), (780, 220, -260, 1.25), (-640, 380, -300, 1.2), (640, -120, -560, 1.15), (-520, 690, 160, 1.3), (380, 760, 180, 1.35))): arti(P(x, y, z), P(math.sin(2.2 * i + 1), 0.7 * math.cos(1.7 * i), -0.5 + 0.8 * math.sin(i)), k_, LEAF)
    # he had a big black hat and he had a sword and he was not allowed to have it
    b = P(-500, -800, -540); g = W.unit(P(0.85, 0, -0.45)); s_ = np.cross(UP, g); man(w, b, UP, g, PEOPLE, 1.95, ((1.2, 2.5), (0.8, 1.6)), 0.9, part="he had a big black hat"); h = b + UP * 382; hd(h, 62, W.unit(g - Z * 0.4), W.BLUE, PEOPLE, "he had a big black hat"); disc(h + UP * 54, W.unit(UP - s_ * 0.3), 126, PEOPLE, "he had a big black hat", 34, 12); ball(h + UP * 84, P(66, 58, 66), PEOPLE, "he had a big black hat", 27, 10, lambda q: W.BLUE if -0.3 < q[1] < 0.1 else PEOPLE); [fill(w, h + g * (54 - 3 * m) - UP * (34 + 24 * m), W.unit(g - Z * 0.4), UP, (52 - 12 * m, 15, 22), PEOPLE, "he had a big black hat", 446, 1130) for m in range(3)]; [fill(w, b + UP * 322 + P(math.cos(v), 0, math.sin(v)) * 62, W.unit(P(math.cos(v), 1.4, math.sin(v))), P(-math.sin(v), 0, math.cos(v)), (41, 11, 38), W.BLUE, "he had a big black hat", 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False)]; rod(b + UP * 220 - g * 40 - Z * 80, b + UP * 90 - g * 260 - Z * 80, 15, PLATE, "he had a sword and he was not allowed to have it", 50); fill(w, b + UP * 226 - g * 26 - Z * 80, g, Z, (15, 24, 80), PLATE, "he had a sword and he was not allowed to have it", 446, 1130)
    # and the waiter picked one up and he put it to his nose
    b = P(480, -820, -580); g = W.unit(P(-0.75, 0, -0.55)); man(w, b, W.unit(UP - g * 0.16), g, LEAF, 1.75, ((0.9, 2.7), (0.8, 2.6)), 0.5, part="it hit him just here under the moustache"); h = b + UP * 338 - g * 50; hd(h, 57, W.unit(g + UP * 0.3), W.BLUE, PEOPLE, "it hit him just here under the moustache"); [fill(w, h + g * 60 + np.cross(UP, g) * 24 * e - UP * 14, g, W.unit(np.cross(UP, g) * e + UP * 0.4), (14, 14, 46), PEOPLE, "it hit him just here under the moustache", 446, 1130) for e in (-1, 1)]; [fill(w, b + g * (64 + 3 * m) + UP * (190 - 44 * m), g, UP, (96 + 6 * m, 12, 41), W.BLUE, "it hit him just here under the moustache", 446, 1130) for m in range(4)]; [fill(w, h + g * 84 - UP * 50 + (np.cross(UP, g) * math.cos(v) + UP * math.sin(v)) * 58, g, np.cross(UP, g) * math.cos(v) + UP * math.sin(v), (18, 9, 38 + 20 * (i % 2)), PLATE if i % 2 else W.BLUE, "it hit him just here under the moustache", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 9, endpoint=False))]
    # it was called the Moor, and there were tables, and the light was coming in from one side
    for r in range(6): R = 350 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -840, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (116, 10, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 9 == 0 else PEOPLE if (n // 2 + r) % 3 else LEAF, "he went out for his dinner", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 840) < 1112]
    for x, z in ((-20, -600), (560, 340), (-560, 360), (0, 640)):
        c = P(x, -620, z); disc(c, UP, 130, PLATE, "he had two friends with him", 40, 14, lambda t: W.BLUE if t < 0.35 else PLATE); tube(w, [c - UP * 20, c - UP * 200], [22, 34], PEOPLE, "he had two friends with him", 7, 44); tube(w, [c + P(40, 12, 10), c + P(40, 56, 10), c + P(40, 100, 10)], [22, 22, 9], LEAF, "he had two friends with him", 7, 28); tube(w, [c + P(-50, 12, 0), c + P(-50, 60, 0)], [13, 24], W.BLUE, "he had two friends with him", 7, 26)
        for e in (-1, 1): b2 = c + P(190 * e, -110, 40); sit(w, b2, P(-e, 0, -0.35), (LEAF, PEOPLE)[(e + 1) // 2], 1.25, ((0.9, 2.4), (0.9, 1.0)), "he had two friends with him"); hd(b2 + UP * 158, 41, W.unit(P(-e, 0.3, -0.5)), W.BLUE, (PEOPLE, LEAF)[(e + 1) // 2], "he had two friends with him")
    for i in range(9): d = W.unit(P(0.78, -0.62, -0.05)); s0 = P(-1000, 330 + 0, -260) + P(0.62, 0.78, 0) * (26 * (i - 4)) + Z * 0; [fill(w, s0 + d * (86 * j_) + P(0.62, 0.78, 0) * (i - 4) * 6 * j_, -Z, d, (15, 9, 66), PLATE if i % 2 else W.BLUE, "he was watching the light", 446, 1130) for j_ in range(6) if 470 < np.linalg.norm(s0 + d * 86 * j_ + P(0.62, 0.78, 0) * (i - 4) * 6 * j_) < 1085 and (i + j_) % 3]
    for n in range(20): a = math.radians(-20 + 220 * n / 19); o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * 960 + UP * (-560 + 118 * m), -o, UP, (math.radians(220 / 19) * 960 * 0.92, 7, 112), W.BLUE if (n + 3 * m) % 9 == 0 else PEOPLE if m > 2 else LEAF, "and all the rest of it was black", 446, 1130) for m in range(6) if np.linalg.norm(o * 960 + UP * (-560 + 118 * m)) < 1090]
    lp = P(60, 560, -560); rod(P(60, 700, -560), P(60, 880, -540), 11, W.BLUE, "there was one in the lamp", 50) if False else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a big black hat", "it hit him just here under the moustache", "there were eight artichokes and they all looked the same", "and he threw the plate")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hat": eye([-350, -200, -1650], [-420, -520, -520], 44),
    "waiter": eye([400, -250, -1650], [450, -580, -570], 42),
    "plate": eye([300, 800, -1600], [100, 150, -100], 64),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Kites", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.58},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Space", 4), ("Lepas", "Time", 4), ("Panda", "Charge", 2), ("Uroplatus", "Mass", 4), ("Apteryx", "Mass", 4))]
HIVES = []
