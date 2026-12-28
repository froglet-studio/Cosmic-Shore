"""It is an orange tree and it is growing while you look.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theorangeswererealandheletthemhaveone"
SEED = 3652
NAME = "He Used to Mend Clocks and He Made It Out of Brass"
DESCRIPTION = "He was a clock mender's boy, and he wanted a book about clocks. And the man in the shop wrapped up the wrong one, and it was all about conjuring. And he did not take it back. And he grew up, and he had a theatre, and it was a very little one, and he had an evening suit on, and nobody had done that. And he borrowed a lady's handkerchief. And he made it into a ball, and it got smaller, and then it went into an egg, and the egg went into a lemon, and the lemon went into an orange, and then it was not there. And they brought on a little tree in a box, and it was only leaves. And he put something under it that burned. And there were flowers. And they came out while you looked. And he waved, and they went. And there were oranges. And he picked them, and he threw them to people, and they were real, and they ate them. And there was one left at the top. And it opened. And there were two butterflies, and they flew up, and they had got hold of the corners of something. And it was the handkerchief. And it was all wheels inside, and it was all brass, and nobody has got it quite right since. And a boy in America liked him so much that he took his name and he put an i on it."
SUBJECT = "Jean-Eugene Robert-Houdin's Marvellous Orange Tree automaton at his Paris theatre, 1845, with blossoms, real oranges and two mechanical butterflies lifting a borrowed handkerchief."
ORIGIN = {
    "maker": "a clock mender's boy who got the wrong book",
    "today": "the handkerchief is just coming up",
    "needs": "the lady to want it back",
}
LEAVES, ORANGE, BRASS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # they brought on a little tree in a box: its crown is round the core and it is open at the front
    tr = [P(0, -900, -60), P(14, -740, -30), P(-10, -600, -30), P(0, -500, 0)]; tube(w, tr, [76, 58, 54, 70], BRASS, "they brought on a little tree in a box", 9, 56, lambda t, k: W.BLUE if k % 4 == 0 else BRASS)
    for n in range(7): a = math.tau * n / 7 + 0.2; o = P(math.cos(a), 0, math.sin(a)); tube(w, [P(0, -520, 0) + o * 60, o * 430 - UP * 330, o * 600 - UP * 60, o * 560 + UP * 330], [34, 30, 26, 16], BRASS, "it was all wheels inside and it was all brass", 6, 62, lambda t, k: W.BLUE if k % 6 == 0 else BRASS) if o[2] > -0.78 else None
    for i, d in enumerate(np.array(W.fibonacci(430))):
        front = d[2] < -0.50 and -0.72 < d[1] < 0.66
        if front or d[1] < -0.80: continue
        R = 690 + 90 * math.sin(2.3 * i); p = d * R + UP * 40; t1, t2 = W.tangent_pair(d); a = i * 1.9; al = W.unit(t1 * math.cos(a) + t2 * math.sin(a) - 0.3 * d); (fill(w, p, W.unit(d + 0.5 * (t1 * math.sin(a))), al, (88, 10, 134), W.BLUE if i % 7 == 0 else LEAVES, "at first it was only leaves", 446, 1130) if 500 < np.linalg.norm(p) < 1090 else None)
    for i, d in enumerate(np.array(W.fibonacci(46))):                          # and there were oranges, and they were real
        if d[2] > 0.72 or (d[2] < -0.62 and -0.55 < d[1] < 0.55) or d[1] < -0.72: continue
        p = d * 850 + UP * 40; (ball(p, 66, ORANGE, "there were oranges and he picked them", 26, 15, lambda q: W.BLUE if q[1] > 0.86 else ORANGE) if i % 2 == 0 else [fill(w, p + (t1 * math.cos(q) + t2 * math.sin(q)) * 34, d, t1 * math.cos(q) + t2 * math.sin(q), (28, 11, 46), W.BLUE, "there were flowers and they came out while you looked", 446, 1130) for (t1, t2) in [W.tangent_pair(d)] for q in [math.tau * z_ / 5 for z_ in range(5)]]) if np.linalg.norm(p) < 1020 else None
    for side in range(4):                                                     # the box, with its works showing
        nn = (-Z, X, Z, -X)[side]; al = np.cross(UP, nn)
        for i in range(-2, 3):
            for r in range(2): p = P(0, -880 + 92 * r, -60) + nn * 230 + al * 92 * i; (fill(w, p, nn, UP, (86, 20, 86), W.BLUE if (i + r) % 2 else ORANGE, "they brought on a little tree in a box", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    for (c, R, k) in ((P(-330, -720, -520), 120, 14), (P(-560, -690, -390), 92, 11), (P(330, -730, -520), 100, 12)):   # and it was all wheels inside
        ax = W.unit(P(0.15, 0.2, -1)); u, v_ = W.tangent_pair(ax); [(fill(w, c + (u * math.cos(q) + v_ * math.sin(q)) * R, u * math.cos(q) + v_ * math.sin(q), -u * math.sin(q) + v_ * math.cos(q), (36, 28, math.tau * R / k * 0.9), BRASS, "it was all wheels inside and it was all brass", 446, 1130), fill(w, c + (u * math.cos(q) + v_ * math.sin(q)) * (R + 30), ax, u * math.cos(q) + v_ * math.sin(q), (22, 28, 26), W.BLUE, "it was all wheels inside and it was all brass", 446, 1130), fill(w, c + (u * math.cos(q) + v_ * math.sin(q)) * R * 0.5, ax, u * math.cos(q) + v_ * math.sin(q), (12, 14, R * 0.75), BRASS, "it was all wheels inside and it was all brass", 446, 1130) if z_ % 2 == 0 else None) for z_ in range(k) for q in [math.tau * z_ / k]]
    for i in range(-3, 4):                                                    # and there were two butterflies, and they had got hold of the corners of something, and it was the handkerchief
        for r in range(4): x = 88 * i; sag = 70 * (1 - (i / 3.2) ** 2) + 16 * math.sin(i * 1.7 + r); p = P(x, 640 - 74 * r - sag, -560 - 20 * math.sin(i + r)); fill(w, p, W.unit(P(0.25 * math.cos(i * 1.7), 0, -1)), UP, (82, 11, 68), ORANGE if r in (0, 3) and i % 2 else W.BLUE, "it was the handkerchief", 446, 1130)
    for e in (-1, 1):
        c = P(372 * e, 730, -600); rod(c - UP * 54, c + UP * 54, 22, BRASS, "there were two butterflies and they flew up", 36)
        for g in (-1, 1):
            for (dy, L, D_) in ((0.75, 3, ORANGE), (-0.6, 2, BRASS)): d = W.unit(P(g, dy, -0.35)); [fill(w, c + d * (40 + 52 * m), W.unit(P(-0.35 * g, 0, -1)), d, (52 + 30 * m, 12, 48), W.BLUE if m == 1 else D_, "there were two butterflies and they flew up", 446, 1130) for m in range(L)]
    him = P(620, -860, -340); man(w, him, UP, W.unit(P(-0.5, 0.3, -0.8)), LEAVES, 1.9, ((1.2, 2.3), (0.8, 0.8)), 0.3, part="he had an evening suit on and he waved") if np.linalg.norm(him) < 1130 else None; hd(him + UP * 366, 62, P(-0.5, 0.3, -0.8), W.BLUE, BRASS, "he had an evening suit on and he waved"); [disc(him + UP * (430 + 34 * m), UP, 92 if m == 0 else 58, LEAVES, "he had an evening suit on and he waved", 34, 28) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was the handkerchief", "there were two butterflies and they flew up", "he had an evening suit on and he waved", "there were oranges and he picked them", "it was all wheels inside and it was all brass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tree": eye([0, 60, -2050], [0, -20, 0], 86),
    "flies": eye([-460, 700, -1750], [0, 420, -300], 62),
    "works": eye([460, -460, -1700], [0, -420, -200], 68),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Mobiles", "cytoplasm": ("Leaf", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Time", 4), ("Weevil", "Charge", 5), ("Meleagris", "Mass", 4), ("OrchidMantis", "Space", 4), ("Ichneumon", "Space", 4))]
HIVES = []
