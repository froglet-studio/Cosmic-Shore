"""It is a pudding and it is standing on one toe.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therearetwocountriesandtheyarebothquitesureaboutit"
SEED = 3686
NAME = "She Could Not Eat Any of It and It Was Named After Her"
DESCRIPTION = "She was a dancer, and she was so light that people said she did not come down, she only decided to. And she went everywhere, on ships, and she had her own swans, and there was one called Jack. And she went right round to the bottom of the world. And she had a skirt that went out flat all the way round, and it was white. And there was a cook at the hotel. And he saw her. And he went back to his kitchen and he thought about it. And he got some eggs, and he only used the white bit, and he whisked it until it stood up on its own. And he made it go up at the sides like her skirt. And he put it in the oven and then he turned the oven off, and he left it in there all night. And in the morning it was all crisp and it was soft inside. And he put cream on, and he put some fruit, and it was green. And he said, it is as light as she is. And that was in one country. And there is another country, over the water, and they said, excuse me, that was us. And they have been arguing about it for a hundred years, and there have been books, and somebody made one as big as a football pitch. And they wrote and asked her. And she had had a cup of tea, and she had gone to do her exercises."
SUBJECT = "Pavlova, the meringue dessert named after the ballerina Anna Pavlova's tour of the 1920s, claimed by both Australia and New Zealand; her tutu and her swan Jack."
ORIGIN = {
    "maker": "two countries",
    "today": "she is on one toe",
    "needs": "somebody to give in",
}
FRUIT, SWAN, CREAM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he thought about her, and he whisked it until it stood up on its own: she goes up through the middle, and the core is where her heart is, and the skirt is the pudding
    for r in range(6):
        R = 500 + 80 * r; k = round(math.tau * R / 96)
        for z_ in range(k):
            q = math.tau * z_ / k; wv = math.sin(q * 11) * (6 + 8.5 * r); p = P(math.cos(q) * R, -100 - 0.00012 * (R - 480) ** 2 + wv, math.sin(q) * R)
            sl = math.cos(q * 11) * 11 * (6 + 8.5 * r) / R; tq = P(-math.sin(q), 0, math.cos(q)); nrm = W.unit(UP - tq * sl + P(math.cos(q), 0, math.sin(q)) * 0.00024 * (R - 480)); (fill(w, p, nrm, P(math.cos(q), 0, math.sin(q)), (math.tau * R / k * 0.92, 11, 79), W.BLUE if r == 5 or (z_ + r) % 9 == 0 else (CREAM, CREAM, SWAN)[r % 3], "it went up at the sides like her skirt", 446, 1130) if np.linalg.norm(p) < 1095 else None)
    for r in range(4):
        R = 470 + 80 * r; k = round(math.tau * R / 92); [fill(w, P(math.cos(q) * (R - 40 * r), -300 - 64 * r + 14 * math.sin(q * 9), math.sin(q) * R), W.unit(P(math.cos(q) * 0.7, 1, math.sin(q) * 0.7)), W.unit(P(math.cos(q), -0.7, math.sin(q))), (math.tau * R / k * 0.92, 13, 92), W.BLUE if z_ % 5 == 0 else CREAM if r % 2 else SWAN, "it went up at the sides like her skirt", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k + 0.05 * r] if 510 < np.linalg.norm(P(R, -330 - 60 * r, 0)) < 1090]
    # he put some fruit, and it was green
    for n in range(34):
        q = n * W.GOLDEN; R = 560 + 330 * ((n * 0.7549) % 1); c = P(math.cos(q) * R, -22 - 0.00012 * (R - 480) ** 2 + math.sin(q * 11) * (6 + 8.5 * (R - 500) / 84), math.sin(q) * R); nn = W.unit(P(math.sin(n * 1.7) * 0.5, 1, math.cos(n * 2.3) * 0.5 - 0.4)); u, v = W.tangent_pair(nn)
        if np.linalg.norm(c) > 1040: continue
        fill(w, c, nn, u, (30, 15, 30), W.BLUE, "he put some fruit and it was green", 446, 1130); [fill(w, c + (u * math.cos(z) + v * math.sin(z)) * 48, nn, u * math.cos(z) + v * math.sin(z), (32, 18, 52), FRUIT, "he put some fruit and it was green", 446, 1130) for z in [math.tau * z_ / 8 for z_ in range(8)]]
    # one leg goes all the way down to one toe, and the other one is out behind
    tube(w, [P(0, -520, 0), P(0, -640, 0), P(-6, -780, 0), P(0, -930, 0), P(0, -1050, 0)], [84, 72, 50, 44, 20], CREAM, "people said she did not come down she only decided to", 11, 52, lambda t, k: FRUIT if t > 0.72 else W.BLUE if (k % 5 == 0) else CREAM)
    tube(w, [P(470, -330, -180), P(660, -250, -200), P(840, -110, -210), P(960, 60, -210)], [78, 58, 44, 18], CREAM, "people said she did not come down she only decided to", 10, 52, lambda t, k: FRUIT if t > 0.76 else W.BLUE if k % 5 == 0 else CREAM)
    # her arms go up round the top of the core, and her head is up there looking at one hand
    for e in (-1, 1): tube(w, [P(330 * e, 370, -60), P(560 * e, 480, -140), P(600 * e, 700, -160), P(330 * e, 900, -150), P(120 * e, 985, -140)], [54, 46, 38, 30, 15], CREAM, "she was so light", 9, 52, lambda t, k: W.BLUE if k % 4 == 0 else SWAN if t < 0.16 else CREAM)
    tube(w, [P(0, 505, 0), P(10, 590, -10)], [70, 46], CREAM, "she was so light", 9, 40); h = P(16, 690, -20); hd(h, 104, W.unit(P(0.45, 0.25, -0.9)), W.BLUE, SWAN, "she was so light"); ball(h + UP * 104 + Z * 50, 48, SWAN, "she was so light", 24, 14); [fill(w, h + P(math.cos(q) * 100, 74, math.sin(q) * 100), P(math.cos(q), 0.6, math.sin(q)), UP, (34, 14, 48), FRUIT if z_ % 2 else W.BLUE, "she was so light", 446, 1130) for z_ in range(11) for q in [math.tau * z_ / 11]]
    # she had her own swans, and there was one called jack
    for n, (c, f, k, D_) in enumerate(((P(-560, -640, -560), W.unit(P(0.9, 0, -0.3)), 1.25, SWAN), (P(520, -690, -520), W.unit(P(-0.8, 0, -0.5)), 0.95, SWAN), (P(-760, -560, 120), W.unit(P(0.6, 0, -0.8)), 0.8, FRUIT))):
        sd = np.cross(UP, f); tube(w, [c - f * 150 * k + UP * 46 * k, c - f * 60 * k, c + f * 50 * k, c + f * 118 * k + UP * 26 * k], [20 * k, 78 * k, 82 * k, 40 * k], D_, "she had her own swans and there was one called jack", 10, 42, lambda t, k_, D_=D_: W.BLUE if k_ % 5 == 0 else D_); tube(w, [c + f * 116 * k + UP * 36 * k, c + f * 176 * k + UP * 120 * k, c + f * 120 * k + UP * 210 * k, c + f * 150 * k + UP * 292 * k, c + f * 216 * k + UP * 270 * k], [30 * k, 25 * k, 22 * k, 26 * k, 20 * k], D_, "she had her own swans and there was one called jack", 7, 34); rod(c + f * 226 * k + UP * 262 * k, c + f * 282 * k + UP * 240 * k, 17 * k, FRUIT if D_ is SWAN else SWAN, "she had her own swans and there was one called jack", 28, 0)
        for e in (-1, 1): [fill(w, c + sd * (74 + 20 * m) * e * k + UP * (40 + 34 * m) * k - f * (20 + 26 * m) * k, W.unit(sd * e + UP * 0.35), W.unit(-f + UP * 0.45), (44 * k, 12, 118 * k), W.BLUE if m == 1 else D_, "she had her own swans and there was one called jack", 446, 1130) for m in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had her own swans and there was one called jack", "she was so light", "people said she did not come down she only decided to", "he put some fruit and it was green")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dancer": eye([0, 60, -2050], [0, -20, 0], 88),
    "swans": eye([-160, -300, -1700], [-160, -520, -300], 62),
    "over": eye([700, 1000, -1200], [0, 0, 0], 80),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Mobiles", "cytoplasm": ("Feather", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 3), ("Koala", "Space", 2), ("Gallus", "Mass", 4), ("Myrmecobius", "Time", 4), ("SandDollar", "Mass", 4))]
HIVES = []
