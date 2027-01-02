"""It is a mill and it does salt.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyknewthewordforstop"
SEED = 3534
NAME = "He Knew How to Start It but He Had Not Asked the Rest"
DESCRIPTION = "There was a smith, and he was so good that he had done the sky. And they asked him for a mill, and he put a feather in, and some milk, and one bit of barley, and some wool. And he blew on it for three days. And a bow came out, and he broke it. And a boat came out, and he broke that. And then the mill came out. And it had got a lid, and it was all colours, and it had the stars on. And it did flour on one side, and it did salt on the other side, and it did money on the last side. And it put its roots down, and they went nine fathoms. And the lady who had got it locked it in a hill. And they wanted it back. So some of them went, and one of them played a tune, and everybody fell asleep, and they got a bull and they ploughed it up. And they put it in the boat, and somebody would sing. And it woke her up. And she turned into a bird, and she had a hundred men on her wings, and she came down on the mast. And they were all pulling. And it went over the side. And it broke. And it is still down there. And it is on the salt side. And that is why."
SUBJECT = "The Sampo, the magic mill of the Kalevala forged by Ilmarinen for Louhi, mistress of Pohjola, stolen by Vainamoinen, lost in the sea as Louhi attacks in the form of an eagle; it grinds flour, salt and gold with a many-coloured lid."
ORIGIN = {
    "maker": "a smith who had already done the sky",
    "today": "she has just landed on the mast",
    "needs": "the word for stop",
}
MILL, LOUHI, SEA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for r in range(7):                                                        # and it had got a lid, and it was all colours, and it had the stars on
        ph = math.radians(12 + 11 * r); R = 640 * math.sin(ph); y = 90 + 640 * math.cos(ph) * 0.92; k = max(5, round(math.tau * R / 88))
        for i in range(k): a = math.tau * (i + 0.5 * (r % 2)) / k; fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)), P(-math.sin(a), 0, math.cos(a)), (84, 24, 84), W.BLUE if (i * 7 + r * 5) % 9 == 0 else (MILL, LOUHI, MILL, SEA)[(i + r) % 4], "it was all colours", 446, 1130)
    for i in range(34): a = math.tau * i / 34; [fill(w, P(math.cos(a) * (640 + 40 * v), 150 - 66 * v, math.sin(a) * (640 + 40 * v)), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (58, 40, 116), W.BLUE if (i + v) % 4 == 0 else MILL, "it had got a lid", 446, 1130) for v in (0, 1) if not (v == 1 and math.sin(a) < -0.5)]
    for r in range(5):                                                        # and then the mill came out
        R = 620 - 34 * r; k = round(math.tau * R / 90); [fill(w, P(math.cos(a) * R, -400 - 80 * r, math.sin(a) * R), P(math.cos(a), -0.3, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (76, 34, 84), W.BLUE if (i * 3 + r) % 11 == 0 else MILL, "then the mill came out", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for n in range(8): a = math.tau * (n + 0.5) / 8; (rod(P(math.cos(a) * 610, -350, math.sin(a) * 610), P(math.cos(a) * 640, 60, math.sin(a) * 640), 54, MILL, "then the mill came out", 60, 3) if math.sin(a) > -0.9 else None)
    for n, (dg, dm) in enumerate(((-128, W.BLUE), (-90, SEA), (-52, MILL))):   # it did flour on one side, and it did salt, and it did money
        a = math.radians(dg); d = P(math.cos(a), 0, math.sin(a)); [fill(w, d * (640 + 34 * m) + UP * (-520 - 30 * m) + P(-d[2], 0, d[0]) * 40 * e, UP * 0.6 + P(-d[2], 0, d[0]) * e, d, (54, 16, 50), LOUHI, "it did salt on the other side", 446, 1130) for m in range(4) for e in (-1, 1)]
        for i in range(44): t = ((i * 0.618) % 1); q = i * W.GOLDEN; rr = 26 + 96 * t; p = d * (780 + 20 * t) + P(math.cos(q) * rr, -640 - 190 * t, math.sin(q) * rr * 0.8); (fill(w, p, P(math.sin(i), 1, math.cos(i * 2)), P(math.cos(i * 3), 0.3, math.sin(i)), (30, 26 if dm != MILL else 13, 30), W.BLUE if i % 5 == 0 else dm, "it did salt on the other side", 446, 1130) if np.linalg.norm(p) < 1120 else None)
    b = P(0, 830, -190)                                                       # and she turned into a bird, and she had a hundred men on her wings
    tube(w, [b + P(0, 20, 240), b + P(0, 0, 60), b + P(0, 10, -90)], [90, 128, 90], LOUHI, "she turned into a bird", 17, 48, lambda t, k: W.BLUE if k % 5 == 0 else LOUHI); hd(b + P(0, 50, -190), 92, P(0, -0.5, -1), LOUHI, SEA, "she turned into a bird", 1.4); [fill(w, b + P(0, 28 - 12 * m, -290 - 24 * m), P(0, 0.7, -1), P(0, -0.7, -1), (34 - 8 * m, 24, 34), MILL, "she turned into a bird", 446, 1130) for m in range(3)]
    for e in (-1, 1):
        for i in range(10):
            for v in range(5): t = i / 9; p = b + P(e * (150 + 82 * i) - 0 * v, 60 + 60 * math.sin(t * 2.2) - 520 * t ** 1.9 - 0 * v, -110 + 80 * v + 60 * t); p2 = p + P(e * 20 * v, -34 * v, 0); (fill(w, p2, P(0.5 * e * t, 1, -0.4), P(0.3 * e, -0.3, 1), (78, 14, 90), W.BLUE if v == 4 or (i + v) % 7 == 0 else SEA if v == 3 else LOUHI, "she turned into a bird", 446, 1130) if np.linalg.norm(p2) < 1125 else None)
        for i in range(4): t = (2 * i + 1.5) / 9; p = b + P(e * (150 + 82 * (2 * i + 1.5)), 90 + 60 * math.sin(t * 2.2) - 520 * t ** 1.9, -80); (man(w, p, UP, P(0, 0, -1), MILL if i % 2 else SEA, 0.95, ((0.8, 2.3), (0.6, 0.5)), 0.2, part="she had a hundred men on her wings") if np.linalg.norm(p + UP * 150) < 1120 else None)
        tube(w, [b + P(60 * e, -80, -80), b + P(110 * e, -130, -130)], [26, 20], MILL, "she turned into a bird", 7, 36)
    for e in (-1, 1):                                                         # and they were all pulling
        for n in range(2): c = P(e * (760 + 90 * n), -720 + 20 * n, -430 + 300 * n); man(w, c, W.unit(P(e * 0.4, 1, 0)), P(-e, 0, -0.1), SEA if n else LOUHI, 1.9, ((1.4, 1.3), (1.4, 1.6)), 0.6, hat=MILL if n else W.BLUE, part="they were all pulling"); rod(c + P(-e * 110, 230, 0), P(e * 660, -330, -200 + 200 * n), 14, W.BLUE, "they were all pulling", 50)
    for r in range(4, 12):                                                    # and it went over the side
        R = 94 * r; k = round(math.tau * R / 94)
        for i, a in enumerate([math.tau * z / k for z in range(k)]):
            wv = math.sin(R * 0.011 + 2.5 * math.sin(a * 2)); p = P(math.cos(a) * R, -830 + 60 * wv * (R / 1100), math.sin(a) * R); (fill(w, p, P(-0.5 * wv * math.cos(a), 1, -0.5 * wv * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (88, 17, 88), W.BLUE if wv > 0.88 else SEA, "it went over the side", 446, 1130) if np.linalg.norm(p) < 1120 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had a hundred men on her wings", "they were all pulling", "she turned into a bird", "it did salt on the other side")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mill": eye([0, 60, -2050], [0, 0, 0], 78),
    "bird": eye([480, 780, -1450], [0, 380, 0], 72),
    "salt": eye([-520, -340, -1600], [-60, -280, -80], 70),
}
PARTS = {"nucleus": "Gears", "membrane": "Seaserpent", "cytoplasm": ("Salt", "even"), "sky": "Heavysea"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 3), ("Swift", "Space", 3))]
HIVES = []
