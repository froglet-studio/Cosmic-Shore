"""Under arm. Up, up, and... oh, that hit a man.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theyranoutofcannonballsandtheylookedinthebasket"
SEED = 4050
NAME = "It Was the Wars of the Roses and It Was Lunch"
DESCRIPTION = "It is a wall and there are twelve Yorkshire puddings on the top, and it is twenty feet up. And there is a black pudding in the air. And there were two armies, and one was Lancashire and one was Yorkshire, and they shot at each other until they had not got anything left to shoot. And so the Lancashire ones threw their black puddings. And the Yorkshire ones threw their Yorkshire puddings back. And that is what they say, anyway. And now they do it every September in the road outside the pub. And you stand on a golden grid. And you get three. And you have to throw it under your arm, and it has got a pair of tights on so that it does not burst. And whoever knocks down the most is the champion of the world. And people come from Australia. And there is a cannon with the puddings in it and it comes on a cart with pipers. And there are some dogs, and they come every year, and they stand on the other side of the wall."
SUBJECT = "World Black Pudding Throwing Championships, Ramsbottom Lancashire, Wars of the Roses battle of Stubbins Bridge"
ORIGIN = {
    "maker": "a man on a ladder, he puts them back up again",
    "today": "under the arm, UNDER, and stand on the gold bit",
    "needs": "a rematch, and some gravy",
}
WALLS, PUDDING, ARMY = W.TEAMS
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
    # that is the wall, it goes round behind, and those are the Yorkshire puddings on the shelf, they are as big as beds
    PW = "it is a wall and it is twenty feet up"; FY = -800
    for r in range(14):
        y = -700 + 84 * r
        for i in range(17):
            a = math.radians(6 + 10.5 * (i + 0.5 * (r % 2))); q = P(math.cos(a) * 760, y, math.sin(a) * 640)
            if y > 330 and abs(i - 8) > 7 - (r - 12) * 2: continue
            if 505 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(P(-math.cos(a), 0, -math.sin(a))), UP, (126, 10, 77), W.BLUE if (3 * i + r) % 13 == 0 else WALLS, PW, 446, 1130)
    PY = "those are the Yorkshire puddings and there are twelve"
    def yp(c, n_, R, C2): t1, t2 = W.tangent_pair(n_); [fill(w, c + (t1 * math.cos(b) + t2 * math.sin(b)) * R + n_ * (18 + 14 * math.sin(3 * b)), W.unit((t1 * math.cos(b) + t2 * math.sin(b)) - n_ * 0.5), W.unit(-t1 * math.sin(b) + t2 * math.cos(b)), (R * 0.52, 20, R * 0.72), ARMY, PY, 446, 1130) for b in [math.tau * k / 8 for k in range(8)]]; disc(c, n_, R * 0.72, W.BLUE, PY, 32, 13, lambda t: C2 if t > 0.6 else W.BLUE)
    for i in range(12):
        a = math.radians(-24 + 228 * i / 11); q = P(math.cos(a) * 720, 560 + 30 * math.sin(2 * i), math.sin(a) * 560 - 40); yp(q, W.unit(P(-math.cos(a) * 0.35, 0.35, -1)), 92, ARMY)
        [fill(w, q + P(0, -112, 20) + X * 74 * h, UP, X, (70, 16, 70), WALLS if h else W.BLUE, "and that is the shelf and it is ever so high", 446, 1130) for h in (-1, 0, 1)]
    # that is a black pudding, it is flying, it has got tights on so that it does not burst, and that one has hit
    PB = "it is a black pudding and it has got some tights on"
    def bp(c, d, s): t1, t2 = W.tangent_pair(d); tube(w, [c + d * s * -1.6 + t1 * s * 0.5, c, c + d * s * 1.6 + t1 * s * 0.5], [s * 0.62, s, s * 0.62], PUDDING, PB, 8, s * 0.72, lambda t, k: W.BLUE if k % 8 == 0 else PUDDING, th=13); [fill(w, c + d * s * e * 1.95 + t1 * s * 0.72, d, t1, (s * 0.5, 16, s * 0.5), W.BLUE, PB, 446, 1130) for e in (-1, 1)]
    bp(P(-60, 640, -420), W.unit(P(0.35, 0.8, 0.45)), 92); bp(P(420, 300, -640), W.unit(P(0.7, 0.5, 0.2)), 60); bp(P(-520, 120, -600), W.unit(P(-0.4, 0.8, 0.3)), 60)
    PH = "that is the champion and she threw it under her arm"; c = P(-130, FY + 40, -760); f = W.unit(P(0.25, 0, -0.6)); disc(P(-130, FY + 22, -760), UP, 150, ARMY, "that is the golden grid and you stand on it", 36, 13, lambda t: W.BLUE if 0.4 < t < 0.7 else ARMY); man(w, c, UP, f, PUDDING, 1.8, ((0.5, 2.05), (0.6, 0.5)), 0.4, part=PH); hd(c + UP * 353, 50, W.unit(P(0.2, 0.5, -0.7)), W.BLUE, WALLS, PH, True)
    # and that is the cannon, it has run out, and those are the two armies, one is Lancashire and one is Yorkshire
    PC = "they ran out of cannon balls and so they looked in the basket"; c = P(560, FY + 150, -520); d = W.unit(P(-0.5, 0.55, -0.5)); tube(w, [c - d * 130, c + d * 40, c + d * 230], [74, 66, 60], WALLS, PC, 8, 72, lambda t, k: W.BLUE if k % 8 == 0 else WALLS, th=14); [disc(c + P(-0.7 * e, 0, 0.7 * e) * 112 - UP * 40, W.unit(P(-0.7, 0, 0.7)) * e, 104, ARMY, PC, 32, 14, lambda t: W.BLUE if t < 0.3 else ARMY) for e in (-1, 1)]

    for i in range(10):
        a = math.radians(8 + (172 - (8)) * i / max(1, 10 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (PUDDING, ARMY)[i % len((PUDDING, ARMY))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="those are the two armies and they are having their lunch now"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, (PUDDING, ARMY)[(i + 1) % len((PUDDING, ARMY))], "those are the two armies and they are having their lunch now", i % 3 == 0)

    floors.lay(w, "street", FY - 6, "that is the road and it is outside the pub", ARMY, PUDDING)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the Yorkshire puddings and there are twelve", "it is a black pudding and it has got some tights on", "they ran out of cannon balls and so they looked in the basket")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wall": eye([-60, 160, -1950], [0, 60, 0], 86),
    "champion": eye([-450, -250, -1950], [-100, -540, -760], 42),
    "shelf": eye([900, 900, -1400], [0, 500, 0], 56),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Telegraph", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Harvestman", "Mass", 4), ("Gallus", "Charge", 4), ("Macrotermes", "Space", 4), ("Squirrel", "Space", 2))]
HIVES = []
