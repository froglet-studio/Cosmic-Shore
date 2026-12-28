"""It is a donkey and he is on it the wrong way round.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaiditisnotmeitisthedonkeythatiswrong"
SEED = 3629
NAME = "They Were All Behind Him and He Did Not Want to Be Rude"
DESCRIPTION = "He was a teacher, and he had a very big hat, and he had a little donkey. And they were all going somewhere, and his pupils were going to walk behind him. And he got on it. And he got on it backwards. And they all looked at each other. And one of them said, you are on the wrong way round. And he said, no I am not. And he said, if I sit the other way then I have got my back to you, and that is rude. And if you all go in front then you have got your backs to me, and that is ruder. And so this is the only way that you can do it. And they thought about it. And they could not find anything wrong with it. And he said, and anyway it is the donkey that is the wrong way round. And he had another one once, and he was trying to teach it not to eat. And it was going very well, and it was nearly there. And then it died. And there was one time that he lost it, and he was running about, and he was saying, thank goodness, thank goodness. And they said, why. And he said, well, I was not on it, or I would be lost as well."
SUBJECT = "Nasreddin Hodja of Aksehir riding his donkey backwards so as not to turn his back on his pupils, and other jokes about the Hodja and his donkey."
ORIGIN = {
    "maker": "everybody else, who got on it properly",
    "today": "he is explaining it",
    "needs": "the donkey to turn round",
}
HIM, DONKEY, PUPILS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    fw = X                                                                    # and he had a little donkey: the core is what he has got on its back, and it is his hat
    B = lambda s_, y, z=0.0: P(s_, y, z)
    tube(w, [B(-470, -505), B(-220, -560), B(60, -575), B(330, -545), B(480, -500)], [128, 158, 162, 156, 120], DONKEY, "he had got a little donkey", 16, 66, lambda t, k: W.BLUE if k % 8 in (4, 5) else DONKEY)
    tube(w, [B(450, -480), B(610, -260), B(720, 20)], [128, 104, 90], DONKEY, "he had got a little donkey", 12, 60, lambda t, k: W.BLUE if k % 6 == 0 else DONKEY); tube(w, [B(690, 70), B(840, 0), B(960, -90)], [112, 92, 74], DONKEY, "it was the donkey that was the wrong way round", 11, 54, lambda t, k: W.BLUE if t > 0.66 else DONKEY)
    for e in (-1, 1):
        [fill(w, B(650 - 30 * m, 170 + 70 * m, 56 * e + 18 * e * m), P(0.7, 0.1, 0.5 * e), P(-0.35, 1, 0.2 * e), (74 - 14 * abs(m - 1), 20, 68), W.BLUE if m == 1 else DONKEY, "it was the donkey that was the wrong way round", 446, 1130) for m in range(4)]
        ball(B(780, 90, 100 * e), 26, HIM, "it was the donkey that was the wrong way round", 10, 11)
        for s_, k_ in ((-400, 0.9), (380, -0.7)): sw = 60 * e * k_; tube(w, [B(s_, -640, 88 * e), B(s_ + sw, -770, 92 * e), B(s_ + sw * 0.6, -905, 92 * e)], [64, 46, 38], DONKEY, "he had got a little donkey", 8, 54, lambda t, k: W.BLUE if t > 0.75 else DONKEY)
    tube(w, [B(-560, -470), B(-690, -540), B(-730, -680)], [30, 24, 24], DONKEY, "he had got a little donkey", 6, 50); ball(B(-735, -730), 44, W.BLUE, "he had got a little donkey", 16, 14)
    # the man himself comes right round the core: he is the great big coat it sits in, and he is looking at the tail
    for r in range(9):
        y = -400 + 92 * r; R = 505 + 50 * math.cos(r * 0.42) - 6 * r; Rr = math.sqrt(max(0, (R + 40) ** 2 - y * y)) if abs(y) < R else 0; k = max(10, round(math.tau * Rr / 92))
        for j in range(k): a = math.tau * j / k; o = P(math.cos(a), 0, math.sin(a)); p = o * Rr + UP * y; (fill(w, p, W.unit(o + UP * y / 900), P(-math.sin(a), 0, math.cos(a)), (84, 15, math.tau * Rr / k * 0.92), W.BLUE if r % 3 == 1 and j % 2 else HIM, "he got on it and he got on it backwards", 446, 1130) if Rr > 120 and (a - math.pi * 1.5 + math.pi) % math.tau - math.pi > 0.62 or Rr > 120 and (a - math.pi * 1.5 + math.pi) % math.tau - math.pi < -0.62 else None)
    hh = P(-60, 610, -40); f = W.unit(P(-0.75, 0, -0.66)); hd(hh, 128, f, W.BLUE, HIM, "he said it is not me it is the donkey", 0.7); [fill(w, hh + f * (112 - 6 * m) - UP * (66 + 44 * m) + np.cross(f, UP) * 44 * v, f, UP, (40, 16, 44), PUPILS if m % 2 else W.BLUE, "he said it is not me it is the donkey", 446, 1130) for m in range(4) for v in (-1, 0, 1) if m < 3 or v == 0]
    for r in range(6): y = 700 + 44 * r; R = (128, 196, 214, 196, 146, 74)[r]; k = max(6, round(math.tau * R / 74)); [fill(w, P(hh[0] + math.cos(a) * R, y, hh[2] + math.sin(a) * R), P(math.cos(a), 0.15 * (r - 2), math.sin(a)), P(-math.sin(a), 0.2, math.cos(a)), (52, 20, math.tau * R / k * 0.92), (PUPILS, W.BLUE, HIM)[(j + r) % 3], "he had a very big hat", 446, 1130) for j in range(k) for a in [math.tau * j / k] if np.linalg.norm(P(hh[0] + math.cos(a) * R, y, hh[2] + math.sin(a) * R)) < 1106]
    for n in range(8):                                                        # and they were all behind him, and so he could see them
        c = P(-500 - 74 * (n % 4) - 40 * (n > 3), -905, -470 + 150 * (n % 4) * 0 - 130 * (n > 3) + 250 * (n % 4)); u = W.unit(P(0, 1, 0)); (man(w, c, u, X, PUPILS, 1.7 + 0.1 * (n % 3), ((0.5, 0.4), (0.4, 0.1)) if n % 3 else ((1.0, 2.0), (0.4, 0.1)), 0.7, part="they all looked at each other"), hd(c + UP * 336, 52, X, W.BLUE, PUPILS if n % 2 else HIM, "they all looked at each other")) if np.linalg.norm(c) < 1130 and np.linalg.norm(c + UP * 200) < 1080 else None
    for i in range(-7, 8):
        for j in range(-1, 5): p = P(126 * i, -960, 126 * j); (fill(w, p, UP, X, (120, 12, 120), W.BLUE if (i + j) % 3 else PUPILS, "they were all going somewhere", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said it is not me it is the donkey", "he had a very big hat", "it was the donkey that was the wrong way round", "they all looked at each other")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "donkey": eye([120, 40, -2050], [60, -60, 0], 76),
    "him": eye([-900, 700, -1350], [-40, 520, -40], 66),
    "pupils": eye([-1000, -420, -1400], [-420, -560, -120], 70),
}
PARTS = {"nucleus": "Hats", "membrane": "Pawprints", "cytoplasm": ("Grain", "even"), "sky": "Oasis"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kingfisher", "Time", 3), ("Salamander", "Mass", 4), ("Sturgeon", "Space", 4), ("Mayfly", "Charge", 5), ("Clawfish", "Mass", 4))]
HIVES = []
