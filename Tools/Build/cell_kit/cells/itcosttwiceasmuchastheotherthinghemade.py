"""It is a chair, and it took them seven years, and he is only sitting on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itcosttwiceasmuchastheotherthinghemade"
SEED = 3802
NAME = "It Had Two Peacocks on It and It Had a Tree With Rubies"
DESCRIPTION = "There was a man who had the most of everything. And he had a building put up for his wife when she died, and it was white, and everybody has seen that one. But he had a chair as well. And it cost twice as much. And he had got so many jewels, and they were all in boxes, and he said, what is the good of that. So he told them to put it all on a chair. And it was a ton of gold. And it took seven years. And it was like a bed with a roof on. And it had twelve posts, and they were emeralds. And there were three steps to get up. And on the roof there were two peacocks, and their tails were up, and they were sapphires, and they each had a ruby on the front and it was as big as an egg, and there was a pearl hanging down like a pear. And there was a tree in between, and it had diamonds on for leaves. And there was one diamond, and it was the size of half a hen's egg, and it was so that he could look at it when he was sitting there. And he sat on it. And he sat with his legs crossed. And people came in at the other end, and they had to put something over their eyes. And he was thinking about his knees. And there was another man, a hundred years after, and he came with an army, and he took it away on some camels, and it got broken up, and nobody knows where it is. Somebody has got a bit. And his sons shut him up in a room in the end. And it had a window. And he could see the white one."
SUBJECT = "Shah Jahan's Peacock Throne in the Red Fort at Delhi, finished in 1635, carried away by Nader Shah in 1739."
ORIGIN = {
    "maker": "a man who had the most of everything",
    "today": "he is thinking about his knees",
    "needs": "somebody to hold the diamond",
}
GOLD, PEACOCK, RUBY = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it was like a bed with a roof on, and it had twelve posts, and the core is sitting on it
    HX, HZ = 620, 470
    posts = [P(-HX + 2 * HX * i / 3, 0, z) for i in range(4) for z in (-HZ, HZ)] + [P(x, 0, z) for x in (-HX, HX) for z in (-HZ / 3, HZ / 3)]
    for i, p_ in enumerate(posts):
        if abs(p_[0]) < 300 and p_[2] < 0: continue
        for m in range(12): q = p_ + UP * (-470 + 84 * m); [fill(w, q + P(math.cos(v), 0, math.sin(v)) * (30 + 8 * (m in (0, 11))), P(math.cos(v), 0, math.sin(v)), UP, (34, 11, 79), W.BLUE if m % 4 == 0 else PEACOCK if (m + k) % 3 else RUBY, "it had twelve posts and they were emeralds", 446, 1130) for k, v in enumerate(np.linspace(0, math.tau, 5, endpoint=False)) if np.linalg.norm(q) > 470]
    for r in range(5):
        a_, b_ = HX + 70 - 118 * r, HZ + 70 - 92 * r; y = 500 + 34 * r + 10 * r * r
        for e in (-1, 1):
            for i in range(round(2 * a_ / 92)): x = -a_ + 2 * a_ * (i + 0.5) / round(2 * a_ / 92); q = P(x, y, b_ * e); (fill(w, q, W.unit(P(0, 1, 0.5 * e)), X, (108, 9, 86), W.BLUE if (i + r) % 6 == 0 else RUBY if r == 0 and i % 2 else GOLD, "it was like a bed with a roof on", 446, 1130) if np.linalg.norm(q) < 1085 else None)
            for i in range(max(1, round(2 * b_ / 92))): z = -b_ + 2 * b_ * (i + 0.5) / max(1, round(2 * b_ / 92)); q = P(a_ * e, y, z); (fill(w, q, W.unit(P(0.5 * e, 1, 0)), Z, (112, 9, 2 * b_ / max(1, round(2 * b_ / 92)) * 0.92), W.BLUE if (i + r) % 5 == 0 else RUBY if r == 0 and i % 2 else GOLD, "it was like a bed with a roof on", 446, 1130) if np.linalg.norm(q) < 1085 else None)
    for i in range(26): x = -680 + 54.4 * i; [fill(w, P(x, 446 - (20 if i % 2 else 0), z), -Z if z < 0 else Z, UP, (17, 13, 60), W.BLUE if i % 2 else GOLD, "there was a pearl hanging down like a pear", 446, 1130) for z in (-545, 545)]; (ball(P(x, 392, -545), 13, RUBY, "there was a pearl hanging down like a pear", 10, 8) if i % 2 else None)
    # there were two peacocks, and their tails were up
    for e in (-1, 1):
        c = P(330 * e, 640, -400); f = W.unit(P(-0.6 * e, 0, -1)); ball(c + UP * 16, P(54, 62, 58), PEACOCK, "there were two peacocks and their tails were up", 25, 10); tube(w, [c + UP * 60 + f * 20, c + UP * 130 + f * 36, c + UP * 180 + f * 30], [30, 21, 19], PEACOCK, "there were two peacocks and their tails were up", 8, 30); h = c + UP * 204 + f * 34; ball(h, 28, PEACOCK, "there were two peacocks and their tails were up", 15, 9); fill(w, h + f * 38, UP, f, (13, 13, 30), GOLD, "there were two peacocks and their tails were up", 446, 1130); [fill(w, h + UP * (44 + 0 * i) + X * 13 * (i - 1), -Z, W.unit(UP + X * 0.3 * (i - 1)), (9, 9, 40), W.BLUE, "there were two peacocks and their tails were up", 446, 1130) for i in range(3)]; ball(c + f * 58 + UP * 20, 19, RUBY, "they each had a ruby on the front", 12, 10)
        for i in range(13):
            v = math.radians(-8 + 196 * i / 12); o = P(math.cos(v), math.sin(v), 0)
            for j_ in range(4): q = c + UP * 20 + Z * (40 + 6 * (i % 2)) + o * (90 + 60 * j_) * (1 if 2 < i < 10 else 0.86); (fill(w, q, W.unit(-Z + UP * 0.1), o, (28 + 14 * j_, 9, 56), (PEACOCK, PEACOCK, GOLD if i % 2 else PEACOCK, W.BLUE)[j_], "there were two peacocks and their tails were up", 446, 1130) if np.linalg.norm(q) < 1090 else None)
            q = c + UP * 20 + Z * (24 + 6 * (i % 2)) + o * 272 * (1 if 2 < i < 10 else 0.86); (disc(q, -Z, 19, RUBY, "there were two peacocks and their tails were up", 15, 10) if np.linalg.norm(q) < 1080 else None)
    tr = P(0, 680, -320); tube(w, [tr, tr + UP * 110, tr + UP * 190], [22, 16, 11], GOLD, "there was a tree and it had diamonds on for leaves", 6, 42); [(rod(tr + UP * 100, tr + UP * (170 + 40 * math.sin(3 * i)) + P(math.cos(v), 0, math.sin(v)) * 90, 10, GOLD, "there was a tree and it had diamonds on for leaves", 40), ball(tr + UP * (190 + 40 * math.sin(3 * i)) + P(math.cos(v), 0, math.sin(v)) * 104, 23, W.BLUE if i % 2 else RUBY, "there was a tree and it had diamonds on for leaves", 13, 9)) for i, v in enumerate(np.linspace(0, math.tau, 7, endpoint=False))]
    # there were three steps to get up
    for s_ in range(3):
        y = -520 - 86 * s_; a_, zf = 640 + 60 * s_, -520 - 96 * s_
        for i in range(round(2 * a_ / 98)): x = -a_ + 2 * a_ * (i + 0.5) / round(2 * a_ / 98); (fill(w, P(x, y, zf), UP, X, (96, 14, 91), W.BLUE if i % 4 == s_ else GOLD if s_ != 1 else RUBY, "there were three steps to get up", 446, 1130), fill(w, P(x, y - 44, zf - 46), -Z, X, (68, 12, 91), RUBY if i % 2 else PEACOCK, "there were three steps to get up", 446, 1130)) if np.linalg.norm(P(x, y, zf)) < 1100 else None
    for r in range(4): R = 500 + 96 * r; k = round(math.pi * 1.2 * R / 108); [fill(w, P(math.cos(a) * R, -520, math.sin(a) * R * 0.95), UP, P(-math.sin(a), 0, math.cos(a)), (90, 11, math.pi * 1.2 * R / k * 0.92), W.BLUE if (n + r) % 5 == 0 else PEACOCK if r % 2 else RUBY, "he sat with his legs crossed", 446, 1130) for n in range(k) for a in [math.radians(-18 + 216 * (n + 0.5) / k)]]
    # he sat on it with his legs crossed
    b = P(0, -505, -560); b = P(0, -500, -540); g = -Z; [ball(b + P(82 * e, 26, -30), P(76, 30, 50), GOLD, "he sat with his legs crossed", 28, 10) for e in (-1, 1)]; b = P(0, -512, -560); tube(w, [b + UP * 20, b + UP * 90, b + UP * 170], [72, 62, 66], GOLD, "he sat with his legs crossed", 11, 40, lambda t, k: W.BLUE if k in (5, 6) else GOLD); h = b + UP * 224; hd(h, 40, g, W.BLUE, PEACOCK, "he sat with his legs crossed"); [fill(w, h + UP * (30 + 22 * m) + P(math.cos(v), 0, math.sin(v)) * (50 - 8 * m), W.unit(P(math.cos(v), 0.4 * m, math.sin(v))), P(-math.sin(v), 0.3, math.cos(v)), (22, 14, 34), RUBY if m % 2 else W.BLUE, "he sat with his legs crossed", 446, 1130) for m in range(3) for v in np.linspace(0, math.tau, 9, endpoint=False)]; fill(w, h + UP * 116 - Z * 10, -Z, UP, (16, 10, 60), PEACOCK, "he sat with his legs crossed", 446, 1130)
    # people came in, and they had to put something over their eyes
    for n in range(8):
        x = (-560 + 118 * n) if n < 4 else (206 + 118 * (n - 4)); b = P(x, -905 + 0.00016 * x * x, -570 + 40 * (n % 2)); g = W.unit(P(-0.2 * x / 500, 0, 1)); C_ = (PEACOCK, RUBY, GOLD, PEACOCK)[n % 4]
        if np.linalg.norm(b) > 1130: continue
        man(w, b, UP, g, C_, 1.15, ((1.2, 2.7), (0.3, 0.3)), 0.2, part="people came in and they had to put something over their eyes"); h = b + UP * 226; hd(h, 38, W.unit(g + UP * 0.2), W.BLUE, C_, "people came in and they had to put something over their eyes"); ball(h + UP * 28, P(50, 30, 50), C_, "people came in and they had to put something over their eyes", 20, 10, lambda q: W.BLUE if q[1] > 0.7 else C_)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he sat with his legs crossed", "people came in and they had to put something over their eyes", "there were two peacocks and their tails were up", "there was a tree and it had diamonds on for leaves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sitting": eye([0, -250, -1650], [0, -480, -560], 42),
    "peacocks": eye([0, 750, -1650], [0, 740, -380], 48),
    "side": eye([-1400, 100, -1450], [0, 50, 0], 66),
}
PARTS = {"nucleus": "Candles", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Gallus", "Charge", 4), ("Raccoon", "Time", 2), ("Micromys", "Space", 4), ("Squirrel", "Mass", 3))]
HIVES = []
