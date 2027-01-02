"""They are all in the tree and they are having their dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thewaiterhadarope"
SEED = 3755
NAME = "You Pulled Up Your Dinner in a Basket and It Was a Chicken"
DESCRIPTION = "There was a man with a cafe near Paris, and he had read a book about a family who were shipwrecked and had a house up a tree. And there were some big chestnuts. So he put a floor in one, and it had a rail, and there was a table. And there was another one above it, and there was another one above that. And you went up the ladder with your hat on. And there was a waiter at the bottom, and he put your dinner in a basket, and there was a pulley. And up it came. And it was a roast chicken, and there was a bottle, and there was bread sticking out. And there were lamps in all the leaves. And there was somebody playing an accordion, and he was on a bough by himself. And then the man over the road did one, and he called his The Real One. And there was one that said that it was The Great One. And there were ten of them, and there were two hundred trees with people in, and there were donkeys to go home on. And it was a Sunday, and they had come on the train. And everybody was in love with somebody. And bits of bread came down, and a glove came down. And there was a waiter who got a pear on the head. And a long time after there was only one of them left, and it had got a bit of a stair on it. And it was raining. And there was a table up there, laid."
SUBJECT = "The guinguettes of Le Plessis-Robinson near Paris, restaurants in the chestnut trees from 1848 where dinner was hauled up in baskets."
ORIGIN = {
    "maker": "a man with a cafe, who had read a book about a family up a tree",
    "today": "it is Sunday, and your dinner is on its way up",
    "needs": "some more bread, that one has gone down",
}
LEAVES, TREE, LAMPS = W.TEAMS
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
    # there were some big chestnuts, and he put a floor in one
    trunk = [P(-330, -900, 330), P(-430, -560, 300), P(-520, -100, 220), P(-470, 330, 160), P(-300, 640, 100)]; tube(w, trunk, [150, 112, 92, 76, 52], TREE, "some big chestnuts and he put a floor in one", 12, 62, lambda t, k: W.BLUE if k % 5 == 3 else TREE, th=9)
    trunk2 = [P(420, -860, 420), P(520, -450, 380), P(600, 60, 250), P(520, 460, 150)]; tube(w, trunk2, [120, 92, 74, 44], TREE, "some big chestnuts and he put a floor in one", 11, 62, lambda t, k: W.BLUE if k % 5 == 2 else TREE, th=9)
    B = [(trunk[2], P(-820, 160, -160)), (trunk[3], P(-690, 640, -170)), (trunk[3], P(-150, 690, 420)), (trunk[4], P(60, 850, -260)), (trunk2[2], P(860, 330, -110)), (trunk2[3], P(690, 710, -60)), (trunk2[3], P(260, 760, 470)), (trunk[4], P(-360, 830, -300))]
    for A, E_ in B: tube(w, [A, (A + E_) / 2 + UP * 40, E_], [44, 32, 18], TREE, "he was on a bough by himself", 7, 52, lambda t, k: W.BLUE if k % 6 == 5 else TREE, th=8)
    for n, (A, E_) in enumerate(B):
        for i, q in enumerate(W.fibonacci(120)):
            z = E_ + q * P(210, 120, 200) * (1 + 0.22 * math.sin(3 * i)); 
            if 470 < np.linalg.norm(z) < 1090 and q[1] > -0.75: t1, t2 = W.tangent_pair(W.unit(q + UP * 0.4)); fill(w, z, W.unit(q + UP * 0.4), W.unit(t1 * math.cos(i) + t2 * math.sin(i)), (34, 9, 78), W.BLUE if i % 11 == 0 else LEAVES, "there were lamps in all the leaves", 446, 1130)
        for m in range(4): v = n + 1.6 * m; q = E_ + P(math.cos(v) * 150, -130 - 24 * (m % 2), math.sin(v) * 150); (ball(q, P(22, 28, 22), W.BLUE if m % 2 else LAMPS, "there were lamps in all the leaves", 15, 8) if np.linalg.norm(q) < 1100 else None)
    # there was a table, and there was another one above it, and another one above that
    FL_ = [(P(-560, -330, -380), 190), (P(-640, 120, -330), 170), (P(560, -250, -400), 190), (P(640, 210, -330), 165), (P(60, -470, -650), 200), (P(-90, 560, -420), 175)]
    def diner(c, a, C_, k_, arms): f = P(math.cos(a), 0, math.sin(a)); b = c - f * 104 + UP * 58; sit(w, b, f, C_, 0.95 * k_, arms, "you went up the ladder with your hat on"); h = b + UP * 116 * k_; hd(h, 36, f, W.BLUE, TREE if C_ is not TREE else LAMPS, "you went up the ladder with your hat on"); disc(h + UP * 34, UP, 58, C_ if n_ % 2 else LAMPS, "you went up the ladder with your hat on", 24, 9); ball(h + UP * 44, P(30, 26, 30), C_ if n_ % 2 else LAMPS, "you went up the ladder with your hat on", 18, 8)
    for n_, (c, R) in enumerate(FL_):
        disc(c, UP, R, TREE, "you pulled up your dinner in a basket", 50, 14, lambda t: W.BLUE if t > 0.9 else TREE); disc(c + UP * 96, UP, 74, W.BLUE, "you pulled up your dinner in a basket", 30, 10); rod(c + UP * 12, c + UP * 88, 16, LAMPS, "you pulled up your dinner in a basket", 34)
        [rod(c + P(math.cos(v), 0, math.sin(v)) * (R - 6) + UP * 8, c + P(math.cos(v), 0, math.sin(v)) * (R - 6) + UP * 84, 9, LAMPS, "you pulled up your dinner in a basket", 38) for v in np.linspace(0, math.tau, 9, endpoint=False)]; [fill(w, c + P(math.cos(v), 0, math.sin(v)) * (R - 6) + UP * 90, P(math.cos(v), 0, math.sin(v)), P(-math.sin(v), 0, math.cos(v)), (12, 12, math.tau * R / 18 * 0.9), LAMPS, "you pulled up your dinner in a basket", 446, 1130) for v in np.linspace(0, math.tau, 18, endpoint=False)]
        ball(c + UP * 116, P(30, 20, 24), LAMPS, "it was a roast chicken", 16, 9); tube(w, [c + UP * 106 + X * 44, c + UP * 160 + X * 44], [12, 8], LEAVES, "it was a roast chicken", 6, 28)
        [diner(c, a, (LEAVES, LAMPS)[j_], 1.0, ((1.2, 1.5), (1.1, 2.0 if n_ % 2 else 1.2))) for j_, a in enumerate((0.5 + n_, 3.64 + n_))]
    # and there was a waiter at the bottom with a rope
    b = P(-250, -820, -640); g = W.unit(P(0.5, 0, -0.8)); man(w, b, UP, g, LAMPS, 1.5, ((1.0, 2.6), (1.2, 2.0)), 0.0, part="a waiter at the bottom with a rope"); hd(b + UP * 294, 48, W.unit(g + UP * 0.6), W.BLUE, TREE, "a waiter at the bottom with a rope"); [fill(w, b + g * 46 + UP * (40 + 38 * m), g, UP, (74 - 4 * m, 11, 35), W.BLUE, "a waiter at the bottom with a rope", 446, 1130) for m in range(3)]
    for x, y0, y1, z in ((-330, -480, 60, -620), (370, -560, 40, -640), (-760, -300, 300, -190)):
        c = P(x, y0, z); [fill(w, c + P(math.cos(v), 0, math.sin(v)) * (56 + 9 * m) + UP * 30 * m, W.unit(P(math.cos(v), -0.3, math.sin(v))), P(-math.sin(v), 0, math.cos(v)), (28, 11, 36 + 5 * m), W.BLUE if (m + n) % 3 == 0 else LAMPS, "you pulled up your dinner in a basket", 446, 1130) for m in range(3) for n, v in enumerate(np.linspace(0, math.tau, 9, endpoint=False))]; disc(c - UP * 8, UP, 48, LAMPS, "you pulled up your dinner in a basket", 24, 9); tube(w, [c + UP * 60 - X * 20, c + UP * 150 + X * 54], [16, 14], LEAVES, "there was bread sticking out", 6, 32); rod(c + UP * 100, c + UP * (y1 - y0), 7, W.BLUE, "you pulled up your dinner in a basket", 48)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you pulled up your dinner in a basket", "you went up the ladder with your hat on", "a waiter at the bottom with a rope", "it was a roast chicken")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tree": eye([300, 100, -1950], [0, 40, 0], 62),
    "table": eye([-250, -50, -1500], [-600, -190, -360], 50),
    "waiter": eye([150, -450, -1650], [-250, -560, -630], 50),
}
PARTS = {"nucleus": "Lightship", "membrane": "Birdcages", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Ant", "Mass", 5), ("Musca", "Time", 4), ("Meleagris", "Charge", 4), ("Raccoon", "Mass", 1))]
HIVES = []
