"""You were not allowed to do that, and he did it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hepickeditupandherantotheotherendwithit"
SEED = 3710
NAME = "They Said That It Was Not in the Rules and They Were Right"
DESCRIPTION = "It was a wet afternoon at a school, and there were about a hundred of them on each side, and it was football, and you kicked it. And you could catch it if you liked, but then you had to stop still, and go backwards a bit, and kick it. And he caught it. And he did not stop still. And he put it under his arm, and he ran. And for a moment nobody did anything, because there was nothing in the rules for what you do about it. And then all of them ran after him. And they got hold of his shirt, and they got hold of his leg, and then they got hold of each other, and there was a heap, and it had steam coming off it. And he was at the bottom, and he had still got it. And they said, you can't do that. And he said, no. And the next week somebody else did. And it was an egg by then, because of the pig that they made it from, and it never bounced where you thought. And he grew up and he was a vicar, and he never said anything about it to anybody. And there is a very big gold cup, and it has got his name on it, and twenty big men cry when they lose it. And very likely it did not happen at all, and there is a stone on the wall that says that it did."
SUBJECT = "William Webb Ellis picking up the ball and running with it at Rugby School in 1823, the legend of the origin of rugby football."
ORIGIN = {
    "maker": "a pig, and a boy who did not stop still",
    "today": "very likely it did not happen at all",
    "needs": "somebody to say that you cannot do that",
}
BALL, BOYS, POSTS = W.TEAMS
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
    # it was an egg by then, because of the pig: it is all round the core, and it is laced up the front
    ax = W.unit(P(0.93, 0.30, -0.10)); a1 = W.unit(np.cross(ax, UP)); a1 = a1 if a1[2] < 0 else -a1; a2 = np.cross(ax, a1); a2 = a2 if a2[1] > 0 else -a2
    N = 15; M_ = 32
    for i in range(N):
        u = (i + 0.5) / N * 2 - 1; x = 680 * u; r_ = 540 * (1 - abs(u) ** 2.1) ** 0.62
        for n in range(M_):
            v = math.tau * n / M_; o = a1 * math.cos(v) + a2 * math.sin(v); win = math.cos(v) > 0.74 and abs(u) < 0.5; q = ax * x + o * r_
            if win or r_ < 150: continue
            sl = 540 * 0.62 * 2.1 * abs(u) ** 1.1 / (max(0.05, 1 - abs(u) ** 2.1) ** 0.38) / 680; n_ = W.unit(o + ax * sl * (1 if u > 0 else -1)); fill(w, q, n_, ax - n_ * (ax @ n_), (math.tau * r_ / M_ * 0.93, 11, 88), W.BLUE if n % 8 == 4 else BALL, "it was an egg by then because of the pig", 446, 1130)
    for e in (-1, 1): ball(ax * 690 * e, (56, 56, 56), W.BLUE, "it was an egg by then because of the pig", 30, 12)
    for m in range(-3, 4): c = ax * 105 * m + a1 * 545; [rod(c + a2 * 356 * e + ax * 0 - a1 * 60, c + a2 * 270 * e, 22, POSTS, "it was laced up the front", 50, 0) for e in (-1, 1)]
    # they got hold of his shirt, and then they got hold of each other
    for n in range(15):
        a = math.radians(180 + 24 + 312 * ((n * 0.6180) % 1)); el = math.radians(-22 - 40 * ((n * 0.7549) % 1)); o = P(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)); c = o * 930
        if o[2] < -0.72 and abs(o[0]) < 0.45: continue
        up_ = W.unit(-o + UP * 0.55 + P(0.4 * math.sin(n * 2.3), 0, 0.4 * math.cos(n * 2.3))); f = W.unit(-o - up_ * (-o @ up_)); D_ = BOYS if n % 3 else POSTS; man(w, c, up_, f, D_, 1.5, ((1.2, 2.5), (1.0, 2.6)), 0.7, part="they got hold of each other and there was a heap"); q = c + up_ * 294; (hd(q, 50, f, W.BLUE, POSTS if n % 2 else BOYS, "they got hold of each other and there was a heap") if np.linalg.norm(q) > 540 else None)
    # he put it under his arm and he ran, and all of them ran after him
    b = P(-190, -900, -600); f = W.unit(P(-1, 0, -0.2)); man(w, b, UP, f, BALL, 1.9, ((0.9, 0.2), (-0.8, -0.8)), 1.0, part="he put it under his arm and he ran"); hd(b + UP * 371, 64, f, W.BLUE, POSTS, "he put it under his arm and he ran"); c = b + UP * 235 + P(0, 0, -1) * 110; [fill(w, c + P(d_[0] * 100, d_[1] * 62, d_[2] * 62), W.unit(P(d_[0] * 0.6, d_[1], d_[2])), W.tangent_pair(W.unit(P(d_[0] * 0.6, d_[1], d_[2])))[0], (34, 9, 34), POSTS, "he put it under his arm and he ran", 446, 1130) for d_ in W.fibonacci(38)]
    for n in range(3): b = P(130 + 190 * n, -900 + 45 * n, -560 + 50 * n); man(w, b, UP, W.unit(P(-1, 0, -0.1)), BOYS, 1.45, ((1.6, 1.6), (1.4, 1.9)), 0.9, part="all of them ran after him"); hd(b + UP * 284, 49, W.unit(P(-1, 0, -0.1)), W.BLUE, POSTS if n % 2 else BALL, "all of them ran after him")
    # the posts, with nobody at them
    for e in (-1, 1): rod(P(840 * e, -620, 330), P(840 * e, 600, 330), 46, POSTS, "the posts and there was nobody at them", 62, 5)
    rod(P(-810, -500, 360), P(810, -500, 360), 46, POSTS, "the posts and there was nobody at them", 58, 5)
    # it had steam coming off it
    for n in range(11): v = n * 2.399; c = P(math.cos(v) * (150 + 26 * n), 590 + 28 * (n % 5), math.sin(v) * (130 + 24 * n)); (ball(c, 46 + 7 * (n % 3), W.BLUE, "it had steam coming off it", 26, 10) if 640 < np.linalg.norm(c) < 1030 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put it under his arm and he ran", "it was laced up the front", "they got hold of each other and there was a heap", "all of them ran after him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "heap": eye([-100, 60, -2150], [0, -80, 0], 70),
    "runs": eye([-700, -700, -1750], [-80, -700, -400], 60),
    "under": eye([900, -900, -1100], [0, -100, 0], 80),
}
PARTS = {"nucleus": "Bones", "membrane": "Rainclouds", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tyrannosaurus", "Charge", 2), ("Musca", "Mass", 4), ("Ankylosaur", "Space", 2), ("Cockroach", "Time", 3), ("Babirusa", "Charge", 4))]
HIVES = []
