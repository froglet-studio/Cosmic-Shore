"""It is a saxophone and he is still here.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hismothersaidthatitwasnotmeanttobe"
SEED = 3691
NAME = "He Had Swallowed a Pin and He Had Been Under a Cow"
DESCRIPTION = "He was only little and he fell down the stairs, three floors, and he landed on his head. And they thought he was dead, and he was not. And then he drank something that was not milk. And then he swallowed a pin. And then he got blown up a bit, with some gunpowder. And he fell on a hot pan. And he fell in the river, and he went down by the mill, and somebody pulled him out by his jumper. And a slate came off the roof and it found him. And the people in the street called him the little ghost. And his mother said, he will not live. And he grew up. And he had a beard. And he thought that there ought to be something that was half a trumpet and half a clarinet, and it could be as loud as one and as soft as the other one. And he got some brass, and he bent it. And he had it behind a curtain, because he had not told anybody, and a man kicked it. And they did not like him in Paris. And they took him to court, and they stole his tools, and they set his workshop on fire. And he had a big battle of the bands in a field, and he had fewer men, and he won. And he never heard any of the good bits. And at about two in the morning there is somebody on a fire escape, and it is him that it is coming out of, really."
SUBJECT = "Adolphe Sax, inventor of the saxophone, the boy from Dinant nicknamed the little ghost from Saint-Jean-Gobert, who survived a fall of three floors, a pin, gunpowder, burns and drowning."
ORIGIN = {
    "maker": "the little ghost, and his mother, who had said",
    "today": "he is on the last stair but three",
    "needs": "the good bits, at about two in the morning",
}
BOY, HORN, STAIRS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he fell down the stairs, three floors: they go all the way round the core, twice, and he is on them five times
    N = 66
    def st(t): a = math.radians(118 + 690 * t); R = 690 + 50 * math.sin(math.pi * t); return P(math.cos(a) * R, 690 - 1330 * t, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a))
    for n in range(N):
        c, o, f = st(n / (N - 1)); L = math.radians(690) * 700 / N
        for v in (-1, 0, 1): p = c + o * 78 * v; (fill(w, p, UP, f, (73, 11, L * 0.90), W.BLUE if (n + v) % 5 == 0 else BOY if n % 4 == 1 else STAIRS, "he fell down the stairs three floors", 446, 1130) if 520 < np.linalg.norm(p) < 1090 else None); (fill(w, p - UP * 15 + f * L * 0.47, f, UP, (73, 9, 25), STAIRS, "he fell down the stairs three floors", 446, 1130) if v == 0 and 520 < np.linalg.norm(p) < 1080 else None)
        if n % 2 == 0: p = c + o * 128 + UP * 56; (rod(p - UP * 52, p + UP * 30, 11, HORN, "he fell down the stairs three floors", 40, 0) if np.linalg.norm(p) < 1060 else None); q_ = st((n + 2) / (N - 1))[0] + st((n + 2) / (N - 1))[1] * 128 + UP * 92; p2 = c + o * 128 + UP * 92; (fill(w, (p2 + q_) / 2, UP, W.unit(q_ - p2), (20, 18, np.linalg.norm(q_ - p2) * 0.92), W.BLUE if n % 8 == 0 else HORN, "he fell down the stairs three floors", 446, 1130) if np.linalg.norm(p2) < 1070 and np.linalg.norm(q_) < 1070 else None)
    for n, t in enumerate((0.09, 0.215, 0.47, 0.725, 0.985)):
        c, o, f = st(t); an = (0.5, 2.1, 3.5, 5.0, 0.0)[n]; up = W.unit(UP * math.cos(an) + f * math.sin(an)); fw = W.unit(f * math.cos(an) - UP * math.sin(an)) if n < 4 else W.unit(P(0, 0, -1)); b = c + UP * (190 if n < 4 else 14) - up * (130 if n < 4 else 0); man(w, b, up, fw, BOY, 1.45, ((2.6, 1.7), (2.0, 2.4)) if n < 4 else ((0.7, 0.5), (0.5, 0.7)), 0.8 if n < 4 else 0.0, part="the people in the street called him the little ghost"); hd(b + up * 283, 50, fw, W.BLUE, HORN, "the people in the street called him the little ghost")
    # something that was half a trumpet and half a clarinet, and he bent it: it goes up through the middle of the stairs behind the core and comes over the top
    pts = [P(300, 930, 60), P(150, 1010, 160), P(-40, 940, 300), P(-60, 640, 520), P(-40, 200, 640), P(-20, -260, 640), P(60, -560, 560), P(300, -640, 480), P(470, -470, 460), P(560, -250, 440)]; tube(w, pts, [16, 20, 27, 38, 54, 72, 88, 108, 140, 196], HORN, "he got some brass and he bent it", 12, 62, lambda t, k: W.BLUE if k % 6 == 0 else HORN)
    for n in range(9): c = P(-50 + 8 * n, 540 - 100 * n, 480 + 8 * n - 0.0 * n); disc(c - Z * (44 + 4 * n), P(0, 0, -1), 40, W.BLUE if n % 2 else BOY, "he got some brass and he bent it", 26, 13) if 500 < np.linalg.norm(c - Z * (44 + 4 * n)) < 1080 else None
    # and then he swallowed a pin, and he fell in the river and went down by the mill, and a slate came off the roof and it found him
    rod(P(-820, 380, -430), P(-700, -100, -640), 22, W.BLUE, "and then he swallowed a pin", 60, 0); ball(P(-832, 430, -406), 62, BOY, "and then he swallowed a pin", 28, 15)
    ml = P(-640, -640, -330); mn = W.unit(P(0.5, 0.1, -0.86)); a1, a2 = W.tangent_pair(mn)
    for z_ in range(14): q = math.tau * z_ / 14; o = a1 * math.cos(q) + a2 * math.sin(q); t = a2 * math.cos(q) - a1 * math.sin(q); [(fill(w, ml + o * 170 + mn * 44 * e, mn, t, (30, 16, 72), W.BLUE if z_ % 4 == 0 else STAIRS, "he fell in the river and he went down by the mill", 446, 1130) if np.linalg.norm(ml + o * 170) < 1110 else None) for e in (-1, 1)]; (fill(w, ml + o * 205, t, mn, (62, 13, 100), HORN, "he fell in the river and he went down by the mill", 446, 1130) if np.linalg.norm(ml + o * 205) < 1110 else None); (fill(w, ml + o * 100, mn, o, (18, 14, 116), STAIRS, "he fell in the river and he went down by the mill", 446, 1130) if z_ % 2 else None)
    for i in range(-5, 7): [(fill(w, P(96 * i, -840 + 16 * math.sin(i * 1.1 + v), -480 + 96 * v), W.unit(P(-0.17 * math.cos(i * 1.1 + v), 1, 0)), X, (92, 13, 92), W.BLUE if (i + 2 * v) % 3 == 0 else STAIRS if (i + v) % 2 else HORN, "he fell in the river and he went down by the mill", 446, 1130) if np.linalg.norm(P(96 * i, -840, -480 + 96 * v)) < 1095 else None) for v in range(-1, 3)]
    # his mother said, he will not live; and that was him all along on the fire escape
    b = P(400, -800, -560); f = W.unit(P(-0.8, 0.0, -0.4)); [fill(w, b + UP * (24 + 48 * m) + P(math.cos(q), 0, math.sin(q)) * (108 - 13 * m), W.unit(P(math.cos(q), 0.3, math.sin(q))), UP, (math.tau * (108 - 13 * m) / 10 * 0.92, 13, 46), W.BLUE if m == 0 or math.cos(q - 3.6) > 0.8 else HORN, "his mother said that he will not live", 446, 1130) for m in range(6) for q in [math.tau * z_ / 10 for z_ in range(10)]]; hd(b + UP * 350, 54, f, W.BLUE, STAIRS, "his mother said that he will not live"); [tube(w, [b + UP * 280 + np.cross(UP, f) * 60 * e, b + UP * 330 + np.cross(UP, f) * 130 * e + f * 30, b + UP * 400 + np.cross(UP, f) * 66 * e + f * 30], [24, 22, 18], HORN, "his mother said that he will not live", 6, 36) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the people in the street called him the little ghost", "and then he swallowed a pin", "his mother said that he will not live", "he got some brass and he bent it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "stairs": eye([0, 60, -2050], [0, 0, 0], 88),
    "mother": eye([260, -280, -1700], [100, -520, -300], 60),
    "over": eye([-900, 900, -1200], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Gaslights", "cytoplasm": ("Note", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Time", 4), ("Goose", "Mass", 3), ("Badger", "Charge", 4), ("Dynastes", "Space", 4), ("Ostrich", "Time", 2))]
HIVES = []
