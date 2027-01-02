"""It is the moon and it has fallen down a well.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywereallholdingontoeachotherandthebranchsaidcrack"
SEED = 3632
NAME = "They Were Going to Put It Back Up Afterwards"
DESCRIPTION = "There were some monkeys, and it was night, and they were playing. And one of them looked in the well. And he said, oh no. And they all came and they looked. And it was the moon, and it was right at the bottom, and it was in the water. And the oldest one said, this is very bad, everybody will be in the dark. And he said, we have got to get it out. And there was a tree and it hung over. And he held on to the branch with his hands. And the next one held on to his tail. And the next one held on to that one's tail. And they went down and down, and there were a great many of them, and the last one was the little one. And he could nearly get it. And he put out his hand. And it went all to bits. And he said, I have broken it. And they all said, what have you done. And then it came back. And he had another go. And the branch was not a very big branch. And the one at the top was getting tired, and so he looked up. And he said, oh. And he said, it is up there. And nobody said anything for a bit. And then it went crack."
SUBJECT = "The monkeys who try to lift the moon's reflection out of the well by hanging in a chain from a branch, a Buddhist fable popular in Chinese and Japanese painting."
ORIGIN = {
    "maker": "some monkeys who were worried about everybody",
    "today": "the little one can nearly reach",
    "needs": "somebody to look up",
}
MONKEY, WELL, TREE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for r in range(8):                                                        # and it was the moon and it was right at the bottom: the core is down the well
        y = -760 + 82 * r; R = 660 + 10 * (r == 7) * 5; k = 40; [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (74, 26 if r == 7 else 12, math.tau * R / k * 0.93), W.BLUE if (j * 3 + r * 5) % 8 == 0 else WELL, "one of them looked in the well", 446, 1130) for j in range(k) for a in [math.tau * (j + 0.5 * (r % 2)) / k] if (r < 2 or abs((a - 1.5 * math.pi + math.pi) % math.tau - math.pi) > 0.80 - 0.0 * r)]
    for r in range(6): R = 90 + 104 * r; k = max(7, round(math.tau * R / 104)); [fill(w, P(math.cos(a) * R, -770 + 16 * math.cos(r * 2.0), math.sin(a) * R), P(0.18 * math.sin(r * 2.0) * math.cos(a), 1, 0.18 * math.sin(r * 2.0) * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (92, 13, math.tau * R / k * 0.93), W.BLUE if r < 2 or (j + r) % 4 == 0 else WELL, "it went all to bits and then it came back", 446, 1130) for j in range(k) for a in [math.tau * j / k]]
    tr = [P(860, -560, 260), P(840, -120, 300), P(700, 330, 240), P(520, 640, 130)]; tube(w, tr, [128, 104, 92, 80], TREE, "there was a tree and it hung over", 13, 64, lambda t, k: W.BLUE if k % 6 == 0 else TREE)
    br = [P(520, 640, 130), P(260, 830, 20), P(-60, 880, -120), P(-420, 790, -230), P(-700, 640, -250)]; tube(w, br, [80, 64, 54, 42, 26], TREE, "there was a tree and it hung over", 10, 58, lambda t, k: W.BLUE if k % 5 == 0 else TREE)
    for n in range(17):
        b = br[1 + n % 4] + P(70 * math.sin(n * 2.1), 60 + 40 * math.cos(n * 1.3), 120 * math.cos(n * 2.7)); [fill(w, b + o * 46, W.unit(UP + o * 0.4), o, (40, 13, 84), W.BLUE if q == 0 else TREE, "there was a tree and it hung over", 446, 1130) for q in range(5) for a in [math.tau * q / 5 + n] for o in [P(math.cos(a), 0.2, math.sin(a))] if 500 < np.linalg.norm(b + o * 46) < 1100]
    def mon(c, up, fc, k, D, hang=True):
        part = "they went down and down holding on to each other's tails" if hang else "they all came and they looked"; rt = W.unit(np.cross(up, fc))
        ball(c, (62 * k, 84 * k, 58 * k), D, part, 34 * k ** 0.5, 14, lambda q: W.BLUE if q @ fc > 0.72 else D); h = c + up * 122 * k + fc * 14 * k; ball(h, 50 * k, D, part, 24 * k ** 0.5, 13, lambda q: W.BLUE if q @ fc > 0.55 else D)
        for e in (-1, 1):
            ball(h + rt * 56 * k * e, 18 * k, D, part, 10, 11); sh = c + up * 58 * k + rt * 52 * k * e
            ar = [sh, sh + up * 80 * k + rt * 34 * k * e, sh + up * 178 * k + rt * -18 * k * e] if hang else [sh, sh + fc * 60 * k - up * 30 * k, sh + fc * 120 * k + up * 10 * k]
            tube(w, ar, [21 * k, 19 * k, 16 * k], D, part, 6, 44); hp = c - up * 56 * k + rt * 40 * k * e; tube(w, [hp, hp - up * 60 * k + rt * 40 * k * e + fc * 30 * k, hp - up * 108 * k + rt * 14 * k * e], [24 * k, 21 * k, 16 * k], D, part, 6, 42)
    ch = [(P(-150, 700, -420), 1.05), (P(-250, 420, -600), 1.02), (P(-190, 130, -700), 0.98), (P(-90, -150, -720), 0.92), (P(-20, -400, -650), 0.8)]
    for n, (c, k) in enumerate(ch):                                           # the next one held on to his tail: head up, so the arms reach the one before
        u = W.unit((ch[n - 1][0] - c) if n else P(0.25, 1, 0.5)); mon(c, u, W.unit(P(-0.1, 0, -1) - u * (P(-0.1, 0, -1) @ u)), k, MONKEY if n != 4 else MONKEY)
        if n < 4: d = ch[n + 1][0] - c; tube(w, [c - u * 70 + Z * 40, c + d * 0.45 + Z * 60, c + d * 0.62 + X * 40], [13, 12, 11], MONKEY, "they went down and down holding on to each other's tails", 5, 44)
    lt = ch[4][0]; [rod(lt + P(30 * e, -60, 0), lt + P(60 * e, -260, 60), 26, MONKEY, "he put out his hand and he could nearly get it", 50) for e in (-1, 1)]
    for n, a in enumerate((205, 236, -26, 100, 60, 140)): t = math.radians(a); c = P(math.cos(t) * 800, -50 + 26 * (n % 2), math.sin(t) * 800); mon(c, UP, W.unit(P(-math.cos(t), -0.3, -math.sin(t)) + UP * 0.3), 1.05, MONKEY, False)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put out his hand and he could nearly get it", "they went down and down holding on to each other's tails", "they all came and they looked", "there was a tree and it hung over")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "well": eye([0, 160, -2050], [0, 40, 0], 84),
    "chain": eye([-760, 300, -1500], [-120, 120, -260], 68),
    "down": eye([500, 1050, -1200], [0, -140, 0], 74),
}
PARTS = {"nucleus": "Moon", "membrane": "Blossom", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Nightjar", "Space", 3), ("Lemur", "Mass", 3), ("MoonMoth", "Charge", 4), ("Chauliodus", "Time", 4), ("Duskbat", "Space", 4))]
HIVES = []
