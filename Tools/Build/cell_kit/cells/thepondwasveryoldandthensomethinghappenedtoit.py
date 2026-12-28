"""It is a frog and it has just gone in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thepondwasveryoldandthensomethinghappenedtoit"
SEED = 3624
NAME = "It Is Only Seventeen Bits Long and That Is All of It"
DESCRIPTION = "There was a man and he had got a hut, and there was a banana tree by it, and somebody had given it to him, and he liked it so much that he changed his name to it. And he went for very long walks, and he had a hat, and he had one friend who came with him. And he was sitting there one night with some people and it was raining. And there was a pond. And it was an old one, and it was all green, and nobody had done anything to it for a long time. And it was quiet. And then there was a noise. And it was a frog, and it had jumped in. And that was all that happened. And he said it. And he said the end first. And they all said, what goes at the beginning. And one of them said, yellow roses. And he said, no. The old pond. And that was the whole thing. And everybody in the world has had a go at saying it in their own one, and there are more than a hundred, and they all argue. And some of them say plop. And nobody knows if it was one frog or if it was a lot. And the rings are still going out."
SUBJECT = "Matsuo Basho's haiku of 1686, the old pond, a frog jumps in, the sound of water, made in the hut by the banana tree at Fukagawa."
ORIGIN = {
    "maker": "nobody, it was always there",
    "today": "it is nearly all the way in",
    "needs": "it to be quiet again",
}
FROG, TREE, POND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for r in range(11):                                                       # and the rings are still going out: the core is the splash
        R = 500 + 58 * r; k = round(math.tau * R / 104); y = -330 + 62 * math.cos(r * 1.55) * math.exp(-r * 0.10)
        for j in range(k): a = math.tau * (j + 0.5 * (r % 2)) / k; p = P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, p, P(0.6 * math.sin(r * 1.55) * math.cos(a), 1, 0.6 * math.sin(r * 1.55) * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (62, 10, math.tau * R / k * 0.94), W.BLUE if r % 4 == 0 else POND, "there was a noise and the rings are still going out", 446, 1130) if 490 < np.linalg.norm(p) < 1106 else None)
    for r in range(5): R = 110 + 100 * r; k = max(6, round(math.tau * R / 112)); [fill(w, P(math.cos(a) * R, -540 - 26 * math.cos(r * 1.2), math.sin(a) * R), P(0.2 * math.cos(a), 1, 0.2 * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (96, 10, math.tau * R / k * 0.93), W.BLUE if (j + r) % 4 == 0 else POND, "it was old and it was all green", 446, 1130) for j in range(k) for a in [math.tau * j / k]]
    for n in range(17):                                                       # the splash, standing up
        a = math.tau * n / 17; o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * (510 + 34 * m + 9 * m * m) + UP * (-250 + 92 * m), W.unit(o - UP * 0.2 * m), W.unit(UP + o * (0.25 + 0.13 * m)), (74 - 12 * m, 17, 90), W.BLUE if m > 2 or n % 3 == 0 else POND, "there was a noise and the rings are still going out", 446, 1130) for m in range(4 + n % 2) if 490 < np.linalg.norm(o * (510 + 34 * m + 9 * m * m) + UP * (-250 + 92 * m)) < 1100]; ball(o * (740 + 30 * (n % 3)) + UP * (190 + 70 * (n % 3)), 26, W.BLUE, "there was a noise and the rings are still going out", 12, 11)
    for e in (-1, 1):                                                         # and it was a frog, and it had jumped in: it is only the legs now
        hip = P(110 * e, 500, -20); kn = P(430 * e, 640, -40); an = P(250 * e, 870, -10); ft = P(330 * e, 960, 0)
        tube(w, [hip, (hip + kn) / 2 + UP * 24, kn], [104, 100, 62], FROG, "it was a frog and it had jumped in", 11, 52, lambda t, k: W.BLUE if k % 4 == 2 else FROG); tube(w, [kn, (kn + an) / 2, an], [60, 58, 38], FROG, "it was a frog and it had jumped in", 9, 50, lambda t, k: W.BLUE if k % 4 == 2 else FROG)
        for v in range(-2, 3): d = W.unit(P(e * 0.35 + 0.42 * v, 0.9 - 0.16 * abs(v), -0.12)); [fill(w, an + d * (50 + 60 * m), P(0, 0.1, -1), d, (30 + 24 * m, 15, 56), FROG if m < 2 else W.BLUE, "it had got toes with skin in between", 446, 1130) for m in range(3) if np.linalg.norm(an + d * (76 + 60 * m)) < 1104]
    for e, (x, z, h) in ((-1, (-790, -330, 700)), (1, (800, 60, 760))):       # and there was a banana tree by it
        b = P(x, -480, z); tp = b + P(-60 * e, h, 0); tube(w, [b, b + (tp - b) * 0.5 + X * 26 * e, tp], [62, 52, 40], TREE, "there was a banana tree by it", 9, 58, lambda t, k: W.BLUE if k % 4 == 0 else TREE) if np.linalg.norm(b) < 1090 else None
        for n in range(7):
            q = math.tau * n / 7 + 0.3; o = P(math.cos(q), 0, math.sin(q)); [fill(w, tp + o * (50 + 74 * m) + UP * (70 * math.sin(0.5 * m) - 22 * m * m * 0.5) + np.cross(o, UP) * 40 * v, W.unit(UP + o * 0.22 * m + np.cross(o, UP) * 0.35 * v), W.unit(o + UP * (0.5 - 0.28 * m)), (74 * math.sin(math.pi * (m + 1) / 6.4), 13, 72), W.BLUE if v < 0 and m % 2 else TREE, "there was a banana tree by it", 446, 1130) for m in range(5) for v in (-1, 1) if 495 < np.linalg.norm(tp + o * (50 + 74 * m) + UP * (70 * math.sin(0.5 * m) - 11 * m * m)) < 1100]
    me = P(-420, -500, -760); sit(w, me, W.unit(P(0.6, 0.1, -0.7)), TREE, 1.7, ((1.2, 1.3), (1.2, 1.2)), "he was sitting there and it was raining"); hm = me + UP * 240; hd(hm, 56, P(0.5, 0.1, -0.8), W.BLUE, TREE, "he was sitting there and it was raining"); [fill(w, hm + P(math.cos(q) * 62, 62 - 12 * 0, math.sin(q) * 62), W.unit(P(math.cos(q) * 0.7, 1, math.sin(q) * 0.7)), P(math.cos(q), -0.6, math.sin(q)), (54, 14, 104), FROG if z_ % 2 else W.BLUE, "he was sitting there and it was raining", 446, 1130) for z_ in range(8) for q in [math.tau * z_ / 8]]
    for n in range(9): a = 2.399 * n + 0.5; R = 800 + 60 * (n % 3); c = P(math.cos(a) * R, -290, math.sin(a) * R); disc(c, P(0, 1, 0), 78, TREE, "it was old and it was all green", 34, 14, lambda t: W.BLUE if t < 0.2 else TREE) if np.linalg.norm(c) < 1000 and c[2] > -700 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got toes with skin in between", "it was a frog and it had jumped in", "he was sitting there and it was raining", "there was a banana tree by it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pond": eye([0, 260, -2050], [0, 60, 0], 84),
    "legs": eye([-300, 940, -1500], [0, 520, 0], 66),
    "him": eye([-120, -240, -1750], [-160, -260, -200], 64),
}
PARTS = {"nucleus": "Splash", "membrane": "Bamboo", "cytoplasm": ("Drop", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pipa", "Mass", 4), ("Sunbittern", "Time", 4), ("Mayfly", "Charge", 5), ("Cygnus", "Space", 4), ("Apalone", "Time", 4))]
HIVES = []
