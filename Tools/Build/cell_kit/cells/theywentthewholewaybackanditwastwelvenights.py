"""There are twelve of them and that is where she stopped.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywentthewholewaybackanditwastwelvenights"
SEED = 3904
NAME = "He Put One Up Everywhere That She Stopped for the Night"
DESCRIPTION = "It is a stone cross and it is very tall, it has got her on it, she is looking down. And she was the queen, and he took her everywhere, even to the war. And she died a long way from home. And he walked behind her all the way back, and it was twelve nights. And every place that they had stopped, he had them put one of these up. And each of them was different. And there was one that was very plain and there was one with a well under it. And there are only three of them left. And there was one in London, at the end, in a little village called Charing. And they pulled it down. And there is a new one next to the trains. And all the road signs start from there, and they do not know that it is her."
SUBJECT = "The Eleanor crosses, Edward I and Eleanor of Castile, 1290, twelve overnight stops from Lincoln to Westminster, Geddington, Hardingstone, Waltham, Charing Cross"
ORIGIN = {
    "maker": "a queen, and there are three of her and they are all her",
    "today": "you can stop here for the night",
    "needs": "a candle, there is one in every place",
}
STONE, QUEEN, NIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is a cross and it is ever so tall, and the core is in the middle bit behind some arches
    def ring(y, R, k, sz, C, part, th=15, tw=0.0, sk=lambda a: False): [fill(w, q, d, UP, (math.tau * R / k * 0.9, th, sz), W.BLUE if n % 5 == 0 else C, part, 446, 1130) for n in range(k) for a in [math.tau * (n + tw) / k] if not sk(a) for d in [P(math.cos(a), 0, math.sin(a))] for q in [d * R + UP * y] if 455 < np.linalg.norm(q) < 1095]
    # that is the bottom of it, there are shields and steps
    for m in range(4): R0 = 760 - 70 * m; [fill(w, P(math.cos(a) * (R0 - 40 * j_), -860 + 62 * m, math.sin(a) * (R0 - 40 * j_)), UP, P(-math.sin(a), 0, math.cos(a)), (74, 44, math.tau * R0 / 42 * 0.9), W.BLUE if (n + m) % 6 == 0 else (STONE, NIGHT, QUEEN, QUEEN)[m], "there are some steps up to it", 446, 1130) for j_ in range(1) for n in range(42) for a in [math.tau * n / 42]]
    for m in range(2): ring(-600 + 84 * m, 530, 36, 78, NIGHT if m else STONE, "there are some steps up to it")
    # there are six big arches and you can see through them
    for i in range(6):
        a = math.radians(60 * i); d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0]); c = d * 545
        for m in range(11): q = c + UP * (-430 + 82 * m); fill(w, q, d, UP, (74 if m % 5 else 96, 74, 78), W.BLUE if m % 5 == 0 else STONE, "you can see all the way through it", 446, 1130); [fill(w, q + s_ * e * 58 + d * 10, d, UP, (24, 30, 76), NIGHT, "you can see all the way through it", 446, 1130) for e in (-1, 1)]
        for m in range(4): fill(w, d * (560 - 0 * m) + UP * (520 + 74 * m), d, UP, (62 - 14 * m, 62 - 14 * m, 70), W.BLUE if m == 1 else STONE, "it has got a point on", 446, 1130)
        a2 = a + math.radians(30); 
        for k_ in range(9): t = (k_ - 4) / 4; aa = a2 + t * math.radians(22); dd = P(math.cos(aa), 0, math.sin(aa)); q = dd * 535 + UP * (475 - 150 * abs(t) ** 1.7); fill(w, q, dd, W.unit(P(-dd[2], 0, dd[0]) - UP * (0.9 * t)), (46, 34, 68), W.BLUE if k_ == 4 else STONE, "you can see all the way through it", 446, 1130); 
        for (y_, r_) in ((0, 30), (0, 74)): [fill(w, P(math.cos(a2), 0, math.sin(a2)) * 520 + UP * (590 + 60 * math.sin(b) * (r_ > 0) * r_ / 74) + P(-math.sin(a2), 0, math.cos(a2)) * math.cos(b) * r_, P(math.cos(a2), 0, math.sin(a2)), UP, (22, 14, 24), NIGHT, "it has got a point on", 446, 1130) for b in [math.tau * n / (5 if r_ < 40 else 11) for n in range(5 if r_ < 40 else 11)]]
    # and there she is, in the next bit up, and she is looking three ways
    ring(690, 400, 30, 40, STONE, "it has got a point on"); [fill(w, P(math.cos(a) * R, 700, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (72, 14, math.tau * R / k * 0.9), W.BLUE if n % 4 == 0 else NIGHT, "it has got a point on", 446, 1130) for (R, k) in ((130, 9), (210, 15), (290, 20), (365, 26)) for n in range(k) for a in [math.tau * n / k]]
    for i in range(3): a = math.radians(-90 + 120 * i); d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0]); c = d * 285 + UP * 712; [fill(w, c + UP * (24 + 40 * m) + (d * math.cos(b) + s_ * math.sin(b)) * (74 - 7 * m if m < 5 else 48), W.unit(d * math.cos(b) + s_ * math.sin(b)), UP, (math.tau * (74 - 7 * m if m < 5 else 48) / 9 * 0.9, 17, 38), W.BLUE if m == 4 else QUEEN, "it is her and she is looking down", 446, 1130) for m in range(6) for b in [math.tau * n / 9 for n in range(9)] if np.linalg.norm(c + UP * 40 * m) < 1080]; hd(c + UP * 290, 34, d, W.BLUE, QUEEN, "it is her and she is looking down", True) if np.linalg.norm(c + UP * 290) < 1100 else None
    for m in range(5): R = 150 - 26 * m; [fill(w, P(math.cos(a) * R, 745 + 66 * m, math.sin(a) * R), W.unit(P(math.cos(a), 0.3, math.sin(a))), UP, (math.tau * R / 6 * 0.86, 15, 60), W.BLUE if m == 2 else STONE, "it has got a point on", 446, 1130) for a in [math.tau * n / 6 for n in range(6)]]
    # there were twelve of them and that is the king and he walked all the way
    for i in range(12): a = math.radians(-90 + 30 * i + 15); d = P(math.cos(a), 0, math.sin(a)); c = d * 800 + UP * (-690 + 90 * i * 0.0); [fill(w, c + UP * (34 + 52 * m), d, UP, (62 - 9 * m, 62 - 9 * m, 48), W.BLUE if m == 2 else NIGHT if i % 2 else QUEEN, "there were twelve of them, there is one for every night", 446, 1130) for m in range(6)]; fill(w, c + UP * 330, d, UP, (17, 17, 46), STONE, "there were twelve of them, there is one for every night", 446, 1130); fill(w, c + UP * 342 + d * 16, d, P(-d[2], 0, d[0]), (17, 13, 46), STONE, "there were twelve of them, there is one for every night", 446, 1130)
    [fill(w, P(math.cos(a) * R, -725, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (80, 11, math.tau * R / 54 * 0.9), W.BLUE if n % 6 == 0 else QUEEN if n % 2 else NIGHT, "he walked all the way back behind her", 446, 1130) for R in (740 + 0, 825) for n in range(54) for a in [math.tau * n / 54]]
    c = P(-60, -640, -640); f = X; man(w, c, UP, f, QUEEN, 1.4, ((0.5, 0.4), (0.4, 0.5)), 0.3, part="he walked all the way back behind her"); hd(c + UP * 274, 41, f, W.BLUE, NIGHT, "he walked all the way back behind her", True); [fill(w, c + UP * 312 + P(math.cos(b), 0, math.sin(b)) * 38, P(math.cos(b), 0, math.sin(b)), UP, (19, 12, 28 + 14 * (n % 2)), STONE, "he walked all the way back behind her", 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is her and she is looking down", "he walked all the way back behind her", "there were twelve of them, there is one for every night")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cross": eye([0, 200, -1950], [0, 40, 0], 66),
    "queen": eye([-450, 1250, -1500], [0, 840, -120], 40),
    "steps": eye([700, -250, -1650], [0, -560, -300], 52),
}
PARTS = {"nucleus": "Candles", "membrane": "Tracery", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Time", 4), ("Vipera", "Space", 4), ("Tomopteris", "Mass", 4), ("Zeus", "Charge", 4), ("Acherontia", "Space", 4))]
HIVES = []
