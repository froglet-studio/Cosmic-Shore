"""You would look a great deal better, your face is so thin.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasonlyelevenandhegrewoneforher"
SEED = 3942
NAME = "She Wrote to Him and She Said You Ought to Have a Beard"
DESCRIPTION = "It is a very tall man, and he has not got one yet. And there was a girl and she was called Grace, and she was eleven. And she saw a picture of him, and she thought that he had got a sad face. And she had four brothers, and some of them would vote for him anyway. And she said, if you let your whiskers grow I will get the rest of them to. And all the ladies like whiskers. And he wrote back. And he said, do you not think that people would call it silly. And then he did it. And he was on the train and it stopped at her town, and he said is she here, I had a letter. And he got down, and he said, look, Grace, I have grown them for you. And he gave her a kiss and it was prickly."
SUBJECT = "Grace Bedell, Westfield New York, letter to Abraham Lincoln 1860, whiskers, beard, inaugural train"
ORIGIN = {
    "maker": "a very tall man, he is on the train",
    "today": "it tickles, I think that it suits you",
    "needs": "a boiled sweet, it was in his hat",
}
FACE, HAIR, FLAGS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is him, and he has got a very tall hat, and he has got a beard, and it is new
    PF = "he had got a sad face, she said"
    for r in range(12):
        ph = 0.86 - 0.19 * r; k = max(6, round(math.tau * 510 * max(0.1, math.cos(ph)) / 88))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); q = P(d[0] * 500, d[1] * 610, d[2] * 525)
            if ph < -1.25 or np.linalg.norm(q) < 468 or (d[2] < -0.42 and math.hypot(d[0], d[1]) < 0.74): continue
            C = HAIR if d[2] > 0.0 or d[1] > 0.55 or (d[1] < -0.25) else FACE; fill(w, q, W.unit(d), W.unit(P(-d[2], 0, d[0])), (103, 11, math.tau * 512 * math.cos(ph) / k * 0.94), W.BLUE if (2 * n + r) % 10 == 0 else C, PF, 446, 1130)
    for e in (-1, 1):
        ball(P(e * 185, 178, -522), P(70, 52, 28), FACE, PF, 24, 12); ball(P(e * 176, 172, -564), P(28, 30, 15), HAIR, PF, 16, 12); [fill(w, P(e * (80 + 62 * m), 290 - 30 * m * (m > 0) + 10, -500 + 16 * m), W.unit(P(0, 0.4, -1)), W.unit(P(e, -0.35, 0)), (38, 26, 56), HAIR, PF, 446, 1130) for m in range(4)]
        [fill(w, P(e * (516 + 30 * (m % 2)), 60 - 76 * m + 100, -60), W.unit(P(e, 0, -0.4)), UP, (76, 26, 70), W.BLUE if m == 1 else FACE, "his ears stuck out as well", 446, 1130) for m in range(3)]
    # and that is what she said he should have
    for n in range(25):
        b = math.radians(188 + 164 * n / 24)
        for m in range(6): R0 = 425 + 60 * m; L = 1 + 0.42 * abs(math.sin(b)) ** 3; q = P(math.cos(b) * R0 * 0.97, math.sin(b) * R0 * L * 1.02 + 20, -420 + 44 * m - 30 * math.sin(m)); (fill(w, q, W.unit(P(0.3 * math.cos(b), 0.3 * math.sin(b), -1)), W.unit(P(math.cos(b) * 0.7 + 0.2 * math.sin(n * 2 + m), math.sin(b) * 1.5, 0.15)), (math.radians(164 / 24) * R0 * 0.82, 16, 68 * L), W.BLUE if (n + 2 * m) % 7 == 0 else HAIR, "and he grew it because she told him to", 446, 1130) if 470 < np.linalg.norm(q) < 1100 else None)
    for r in range(7): y = 470 + 84 * r; R = 372 - 5 * r; k = 25; [fill(w, P(math.cos(a) * R, y, math.sin(a) * R * 1.02), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.92, 12, 79), W.BLUE if (n + 3 * r) % 9 == 0 else FLAGS if r == 1 else HAIR, "he kept his letters in his hat", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if 470 < np.linalg.norm(P(math.cos(a) * R, y, math.sin(a) * R)) < 1100]
    [fill(w, P(math.cos(a) * R, 428, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (80, 19, math.tau * R / k * 0.9), W.BLUE if n % 6 == 0 else HAIR, "he kept his letters in his hat", 446, 1130) for (R, k) in ((430, 30), (515, 36)) for n in range(k) for a in [math.tau * n / k]]
    for i in range(3): fill(w, P(-150 + 90 * i, 640 + 40 * (i % 2), -405), W.unit(P(0.1, 0.1, -1)), W.unit(P(0.3 * (i - 1), 1, 0)), (62, 13, 92), W.BLUE if i != 1 else FACE, "he kept his letters in his hat", 446, 1130)
    # and there she is, and he has come down off the train, and he is giving her a kiss
    FY = -780; c = P(-120, FY + 14, -760); f = W.unit(P(1, 0, -0.1)); man(w, c, UP, f, FLAGS, 1.05, ((0.8, 1.7), (0.7, 1.5)), 0.05, part="that is her and she was eleven"); hd(c + UP * 206, 38, f, W.BLUE, FACE, "that is her and she was eleven", True); [fill(w, c + UP * (24 + 36 * m) + P(math.cos(b), 0, math.sin(b)) * (84 - 14 * m), W.unit(P(math.cos(b), 0.4, math.sin(b))), UP, (math.tau * (84 - 14 * m) / 9 * 0.86, 13, 34), W.BLUE if m == 0 else FLAGS, "that is her and she was eleven", 446, 1130) for m in range(3) for b in [math.tau * n / 9 for n in range(9)]]
    c = P(130, FY + 14, -740); u = W.unit(P(-0.42, 1, 0)); man(w, c, u, -X, HAIR, 1.95, ((0.8, 1.0), (0.7, 0.9)), 0.3, part="he said look I have grown them for you"); h = c + u * 382; hd(h, 50, W.unit(P(-1, -0.5, 0)), W.BLUE, HAIR, "he said look I have grown them for you", False)
    for i in range(20):
        a = math.radians(-14 + 208 * i / 19); c = P(math.cos(a) * 850, FY + 14, math.sin(a) * 760); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (FACE, FLAGS)[i % 2]; man(w, c, UP, f, C, 1.1, ((0.4, 2.8), (0.4, 0.5)), 0.05, part="the train stopped and he said is she here"); hd(c + UP * 216, 33, f, W.BLUE, HAIR, "the train stopped and he said is she here", i % 3 == 0); q = c + UP * 330; [fill(w, q + UP * (70 - 30 * g) + P(-math.sin(a), 0, math.cos(a)) * (40 + 34 * h_), W.unit(f + UP * 0.1), P(-math.sin(a), 0, math.cos(a)), (26, 12, 32), W.BLUE if (g + h_) % 2 else FLAGS, "the train stopped and he said is she here", 446, 1130) for g in range(3) for h_ in range(2)] if i % 2 else None
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 13, math.tau * R / k * 0.9), W.BLUE if (n + r) % 5 == 0 else FLAGS if r % 2 else FACE, "it was on the platform", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she was eleven", "he said look I have grown them for you", "he kept his letters in his hat", "his ears stuck out as well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([0, 200, -1950], [0, 40, 0], 70),
    "her": eye([0, -100, -1850], [0, -580, -740], 40),
    "hat": eye([-900, 900, -1500], [0, 300, 0], 56),
}
PARTS = {"nucleus": "Druse", "membrane": "Bunting", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Space", 4), ("Greyhound", "Time", 4), ("Earwig", "Charge", 4), ("Harvestman", "Mass", 4), ("Dachshund", "Space", 4))]
HIVES = []
