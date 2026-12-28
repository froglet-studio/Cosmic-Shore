"""They have all got a green bag and they are breathing in it, and they are laughing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidthathewasasoundofaharp"
SEED = 3773
NAME = "They Were All Quite Famous and They Had Lost Their Chairs"
DESCRIPTION = "There was a boy, and he was twenty, and it was his job to breathe things and see. And he had breathed one that nearly did for him, and he had breathed one that was only a smell. And then there was this one. And he had a bag made of green silk, and he filled it up, and he put it in his mouth. And he got up, and he danced round the laboratory like a mad thing. And he said, nothing exists but thoughts. And he wrote it down, and in the morning he did not know what he had meant. So he asked his friends. And they were poets, and there was one who made plates. And one of them said that it was like coming in to a warm room out of the snow. And one stamped his feet and he could not stop. And one of them ran up and down the stairs. And one of them said that he felt like the sound of a harp. And there was a lady, and she jumped over a big dog, and she ran out into the street. And they brought her back, and she was quite all right. And he had a box made that you could sit in. And he wrote a book, and right at the end he said, it seems to stop it hurting, so you could use it when you were having something cut off. And everybody read that. And they thought that it was a very good party. And they went on having parties with it. And it was forty five years. And there was a man at one of them who had cut his leg, and he was a dentist's friend. And he had not noticed."
SUBJECT = "Humphry Davy's nitrous oxide experiments at the Pneumatic Institution in Bristol in 1799, with Coleridge, Southey and Wedgwood."
ORIGIN = {
    "maker": "a boy of twenty, whose job was to breathe things and see",
    "today": "one of them has got up, and he can not stop",
    "needs": "the bag back, please, it is his turn",
}
BAGS, FRIENDS, BUBBLES = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # they were all quite famous, and they float round the room with their chairs coming after them
    def fallen(c, f, u, C_, k_, arms, st): man(w, c, u, f, C_, k_, arms, st, part="he danced round the laboratory like a mad thing"); h = c + u * 196 * k_; hd(h, 36 * k_, f, W.BLUE, (BAGS, BUBBLES, FRIENDS)[int(abs(c[0])) % 3], "he danced round the laboratory like a mad thing"); return h
    for n in range(8):
        a = math.radians(-90 + 45 * n + 22); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); y = -190 + 210 * math.sin(2.3 * n + 0.6); u = W.unit(UP + t * 0.55 * math.sin(1.9 * n + 1) + o * 0.35 * math.cos(2.7 * n)); f = W.unit(o - u * (o @ u)); C_ = FRIENDS if n % 4 != 3 else BUBBLES; s_ = np.cross(u, f)
        c = o * 700 + UP * (y - 110); h = fallen(c, f, u, C_, 1.3, ((0.7, 2.7), (1.3, 2.0)) if n % 2 else ((0.4, 2.9), (0.5, 2.6)), 1.0 if n % 3 else 0.3)
        bg = h + f * 128 - u * 30 + s_ * 20; tube(w, [h + f * 46 - u * 12, h + f * 76 - u * 16], [10, 12], W.BLUE, "he had a bag made of green silk", 6, 24); ball(bg, P(58, 70, 58), BAGS, "he had a bag made of green silk", 34, 11, lambda q: W.BLUE if abs(q[1]) < 0.12 else BAGS)
        cc = o * 830 + UP * (y - 300 + 40 * math.sin(3 * n)) + t * 130; u2 = W.unit(UP * math.cos(1.3 * n) + t * math.sin(1.3 * n) + o * 0.4); f2 = W.unit(np.cross(u2, o) + 0.01 * X); s2 = np.cross(u2, f2)
        if np.linalg.norm(cc) < 1010: fill(w, cc, u2, f2, (84, 14, 84), BUBBLES, "they had lost their chairs", 446, 1130); [fill(w, cc - f2 * 46 + u2 * (32 + 42 * m), f2, s2, (12 if m < 2 else 34, 11, 84), BUBBLES if m < 2 else W.BLUE, "they had lost their chairs", 446, 1130) for m in range(3)]; [rod(cc + f2 * 34 * i + s2 * 34 * j_ - u2 * 12, cc + f2 * 38 * i + s2 * 38 * j_ - u2 * 88, 9, BUBBLES, "they had lost their chairs", 40) for i in (-1, 1) for j_ in (-1, 1)]
    # ha ha ha, and it goes round and round, and it goes up
    A = ["101", "101", "111", "101", "101"]; B = ["010", "101", "111", "101", "101"]
    for n in range(7):
        a = math.radians(196 - 32 * n) ; o = P(math.cos(a), 0, -0.35); c = P(math.cos(a) * 800, 470 + 230 * math.sin(a) + (30 if n % 2 else 0), -300 + 40 * (n % 2)); r_ = W.unit(P(1, 0.22 * math.cos(n * 2.1), 0)); up_ = W.unit(np.cross(-Z, r_)); up_ = up_ if up_[1] > 0 else -up_; sz = 24
        [fill(w, c + r_ * sz * ((j_ - 3.4) + (0 if j_ < 3 else 1)) * 1.0 + up_ * sz * (2 - i) * 1.25, -Z, up_, (sz * 0.88, 14, sz * 1.25 * 0.9), (BAGS, FRIENDS)[n % 2] if j_ < 3 else (FRIENDS, BUBBLES)[n % 2], "laughing and he could not stop", 446, 1130) for i in range(5) for j_ in range(6) if (A[i] + B[i])[j_] == "1" and np.linalg.norm(c) < 1040]
    # there was a machine, and he filled it up: a table with bottles, and bubbles come out
    for i in range(-4, 5):
        for j_ in range(3): fill(w, P(112 * i, -640, -560 - 84 * j_), UP, X, (79, 13, 106), W.BLUE if (i + j_) % 4 == 0 else BUBBLES, "it was his job to breathe things and see", 446, 1130)
    for e in (-1, 1): [rod(P(440 * e, -650, z), P(440 * e, -870, z), 20, BUBBLES, "it was his job to breathe things and see", 50) for z in (-560, -720)]
    for n, (x, R, H, C_) in enumerate(((-380, 44, 70, BAGS), (-240, 58, 50, FRIENDS), (-90, 36, 96, BUBBLES), (70, 62, 54, BAGS), (230, 40, 80, FRIENDS), (370, 50, 60, BAGS))): q = P(x, -630, -640); tube(w, [q, q + UP * R, q + UP * (R * 1.8), q + UP * (R * 1.8 + H)], [R * 0.7, R, R * 0.4, R * 0.34], C_, "he had breathed one that was only a smell", 11, 26, lambda t, k: W.BLUE if k == 1 else C_)
    for n in range(5): x0 = (-380, -240, -90, 70, 230)[n]; tube(w, [P(x0, -500, -640), P(x0 + 50, -430 - 10 * (n % 2), -650), P(x0 + 130, -480, -640)], [8, 8, 8], W.BLUE, "he had breathed one that was only a smell", 5, 28)
    for i in range(44): a = i * 2.399963; q = P(math.cos(a) * (500 + 380 * ((i * 0.7549) % 1)), -420 + 1050 * ((i * 0.5698) % 1), math.sin(a) * (500 + 380 * ((i * 0.7549) % 1))); R = 16 + 20 * ((i * 0.618) % 1); (ball(q, R, W.BLUE if i % 3 else BUBBLES, "he filled it up and he put it in his mouth", 10, 8) if 520 < np.linalg.norm(q) < 1080 else None)
    # there was a lady, and she jumped over a big dog
    c = P(-560, -760, -420); f = X; tube(w, [c - f * 100, c, c + f * 90], [42, 46, 50], BUBBLES, "she jumped over a big dog", 9, 36, lambda t, k: W.BLUE if k == 1 else BUBBLES); hh = c + f * 148 + UP * 60; ball(hh, P(46, 40, 42), BUBBLES, "she jumped over a big dog", 22, 10); ball(hh + f * 48 - UP * 8, P(28, 20, 22), W.BLUE, "she jumped over a big dog", 12, 8); [tube(w, [c + f * 80 * z + Z * 28 * e - UP * 30, c + f * 86 * z + Z * 28 * e - UP * 110], [16, 13], BUBBLES, "she jumped over a big dog", 6, 30) for e in (-1, 1) for z in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a bag made of green silk", "he danced round the laboratory like a mad thing", "they had lost their chairs", "laughing and he could not stop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bags": eye([200, 100, -1700], [270, -100, -650], 46),
    "table": eye([0, -350, -1700], [0, -570, -640], 48),
    "ha": eye([0, 500, -1700], [0, 600, -300], 60),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Cartwheels", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Flytrap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Toucan", "Mass", 4), ("Lyrebird", "Time", 4), ("Agapornis", "Charge", 4), ("Carnotaurus", "Space", 2), ("Theraphosa", "Space", 4))]
HIVES = []
