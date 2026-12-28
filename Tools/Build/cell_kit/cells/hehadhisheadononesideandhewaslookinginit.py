"""It is a dog, and he is listening, and he has got his head on one side.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhisheadononesideandhewaslookinginit"
SEED = 3938
NAME = "He Thought That There Was Somebody in the Trumpet"
DESCRIPTION = "It is a dog and he is looking in a big brass trumpet. And he was called Nipper, and it was because he nipped you. And he had belonged to a man, and then the man was not there any more, and the man's brother had him. And there was a machine that talked. And whenever it was on, the dog came, and he put his head on one side, and he looked in the end of it. And the brother was a painter. And so he did him. And he took it to a shop, and they said dogs do not listen to them. And he took it to another one, and they said, could you paint out that machine and put in one of ours. And so he did, and you can still see the old one underneath. And they put it on every record that there was."
SUBJECT = "Nipper the terrier, His Master's Voice, Francis Barraud 1898, gramophone horn, Mark Barraud"
ORIGIN = {
    "maker": "a man with a paint brush, it is his brother's dog",
    "today": "sit, good boy, no, there is nobody in there",
    "needs": "a biscuit, he takes it ever so gently",
}
DOG, HORN, BOX = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a great big trumpet and the core is right down in it, it is the voice
    ax = W.unit(P(-0.34, 0.10, -1)); u_ = W.unit(np.cross(UP, ax)); v_ = np.cross(ax, u_)
    prof = [(-640, 130), (-560, 190), (-470, 260), (-380, 340), (-290, 420), (-200, 480), (-110, 520), (-20, 545), (70, 565), (160, 595), (250, 645), (330, 715), (390, 800), (425, 890)]
    for r, (t, R) in enumerate(prof):
        k = 28 if r > 3 else max(9, round(math.tau * R / 90)); t2, R2 = prof[min(r + 1, len(prof) - 1)]; t1, R1 = prof[max(0, r - 1)]; al = lambda e: W.unit(ax * (t2 - t1) + e * (R2 - R1))
        for n in range(k):
            b = math.tau * n / k; e = u_ * math.cos(b) + v_ * math.sin(b); lob = 1 + 0.035 * (r / 13) ** 2 * math.cos(7 * b); q = ax * t + e * R * lob; L = math.hypot(t2 - t1, R2 - R1) / (2 if 0 < r < len(prof) - 1 else 1)
            if not 468 < np.linalg.norm(q) < 1105: continue
            fill(w, q, W.unit(np.cross(al(e), np.cross(e, ax))), al(e), (math.tau * R / k * 0.9, 8, L * 0.93), W.BLUE if n % 4 == 0 else BOX if r == len(prof) - 1 else HORN, "it is a great big trumpet and it talks", 446, 1130)
    # that is him, and he has got his head on one side
    FY = -700; c = P(-560, FY + 20, -620); f = W.unit(P(0.75, 0, 0.32)); s_ = P(-f[2], 0, f[0]); PD = "he has got his head on one side"
    tube(w, [c + UP * 70 - f * 90, c + UP * 170 - f * 40, c + UP * 300 + f * 30, c + UP * 390 + f * 60], [120, 124, 96, 72], DOG, PD, 14, 54, lambda t, k: W.BLUE if k % 5 == 2 else DOG); [tube(w, [c + UP * 240 + f * 90 + s_ * e * 50, c + UP * 120 + f * 118 + s_ * e * 52, c + UP * 14 + f * 126 + s_ * e * 54], [32, 27, 29], DOG, PD, 7, 46, lambda t, k: W.BLUE if k == 3 else DOG) for e in (-1, 1)]; [ball(c + UP * 70 - f * 40 + s_ * e * 118, P(54, 80, 62), DOG, PD, 32, 12) for e in (-1, 1)]; [fill(w, c - f * (200 + 44 * m) + UP * (36 + 26 * m * m), W.unit(UP - f * 0.4 * m), W.unit(-f + UP * 0.6 * m), (30 - 5 * m, 24, 46), W.BLUE if m == 1 else DOG, PD, 446, 1130) for m in range(3)]
    h = c + UP * 500 + f * 90; hu = W.unit(UP + s_ * 0.55); hs = W.unit(np.cross(hu, f)); ball(h, P(106, 98, 106), DOG, PD, 44, 13); [fill(w, h + f * (112 + 40 * m) - hu * (26 + 4 * m) + hu * g * (30 - 5 * m) , hu * (1 if g > 0 else -1), f, (74 - 12 * m, 15, 42), W.BLUE if m == 1 else DOG, PD, 446, 1130) for m in range(3) for g in (-1, 1)]; ball(h + f * 236 - hu * 14, P(24, 20, 22), BOX, PD, 17, 12); [fill(w, h + hs * e * (92 + 26 * m) + hu * (66 - 40 * m) - f * 10, W.unit(hs * e + hu * 0.3), W.unit(hu * -1 + hs * e * 0.6), (74 - 14 * m, 17, 56), BOX, PD, 446, 1130) for e in (-1, 1) for m in range(3)]; [ball(h + f * 90 + hs * e * 46 + hu * 34, P(17, 18, 14), BOX, PD, 16, 11) for e in (-1, 1)]; [fill(w, c + UP * 392 + f * 60 + (f * math.cos(b) + s_ * math.sin(b)) * 86, UP, f * math.cos(b) + s_ * math.sin(b), (50, 20, 24), BOX if n % 3 else HORN, PD, 446, 1130) for n in range(11) for b in [math.tau * n / 11]]
    # and that is the box that it comes out of, and there is a handle
    c = P(470, FY + 110, -430); f2 = W.unit(P(-0.2, 0, -1)); s2 = P(-f2[2], 0, f2[0])
    for (n_, h_, a1, l1, a2, l2) in ((f2, 170, s2, 200, UP, 92), (-f2, 170, s2, 200, UP, 92), (s2, 200, f2, 170, UP, 92), (-s2, 200, f2, 170, UP, 92), (UP, 92, s2, 200, f2, 170)):
        k1, k2 = max(2, round(2 * l1 / 88)), max(2, round(2 * l2 / 88)); [fill(w, c + n_ * h_ + a1 * (-l1 + (i + 0.5) * 2 * l1 / k1) + a2 * (-l2 + (j_ + 0.5) * 2 * l2 / k2), n_, a1, (2 * l2 / k2 * 0.92, 17, 2 * l1 / k1 * 0.92), W.BLUE if (i + 2 * j_) % 5 == 0 else BOX, "it goes round and there is a man in it", 446, 1130) for i in range(k1) for j_ in range(k2)]
    for r in range(4): R = 24 + 42 * r; k = max(5, round(math.tau * R / 48)); [fill(w, c + UP * 134 + (s2 * math.cos(b) + f2 * math.sin(b)) * R, UP, s2 * math.cos(b) + f2 * math.sin(b), (math.tau * R / k * 0.86, 15, 36), W.BLUE if r == 0 or (r == 2 and n % 4 == 0) else HORN if r == 1 else DOG, "it goes round and there is a man in it", 446, 1130) for n in range(k) for b in [math.tau * n / k]]; rod(c + s2 * 214, c + s2 * 300, 20, HORN, "it goes round and there is a man in it", 40); rod(c + s2 * 300, c + s2 * 300 - UP * 84, 20, HORN, "it goes round and there is a man in it", 40)
    tube(w, [ax * -640, P(330, 40, 660), P(620, -160, 420), P(690, -380, 60), P(600, -500, -260)], [120, 90, 66, 48, 34], HORN, "it is a great big trumpet and it talks", 9, 62, lambda t, k: W.BLUE if k % 5 == 0 else HORN)
    # it is shiny underneath, and you can see him in it
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (88, 13, math.tau * R / k * 0.92), W.BLUE if (3 * n + r) % 8 == 0 else (DOG if (n + r) % 2 else BOX) if r % 3 else HORN, "it was his master and he was not there any more", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he has got his head on one side", "it goes round and there is a man in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horn": eye([-250, 200, -1950], [-40, -20, 0], 68),
    "dog": eye([-300, 0, -1900], [-450, -380, -600], 46),
    "box": eye([250, 150, -1800], [440, -560, -430], 42),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Fiddles", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Space", 4), ("Corgi", "Charge", 4), ("Harvestman", "Time", 4), ("Cockroach", "Time", 3), ("Badger", "Mass", 4))]
HIVES = []
