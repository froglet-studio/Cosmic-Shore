"""It is an elephant and it is going for a very long walk.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadmovedallofthestonesoutofitsway"
SEED = 3704
NAME = "It Had to Be Made a Lord Before It Could Come In"
DESCRIPTION = "The shogun had seen a picture of one in a book, and he said, I should like to see that. So it came on a ship, and then it had to walk. And it was seven hundred miles. And they sent a letter on in front, and it said, there is an elephant coming, and nobody is to ring a bell, and dogs and cats are to be kept indoors, and all of the stones are to be picked up off the road. And it would like a lot of buns, with no beans in. And people came out with their children on their shoulders, and they did not say a word, and it went by, and it was as big as the temple gate. And it did not like the boat, so they put a great many boats in a row for it, and it walked over the river on them. And it got to the emperor. And you could not come in to see the emperor unless you were somebody. So they had a think. And they made it a lord. And it was fourth rank, and it had a paper. And it came in, and it knelt down on its front knees, and nobody had told it to. And the emperor wrote it a poem. And then it walked to the shogun, and the shogun looked at it for a long time. And he said, it is bigger than the one in the book."
SUBJECT = "The elephant of Kyoho, sent from Vietnam in 1728 for the shogun Tokugawa Yoshimune, walking from Nagasaki to Edo and given court rank to meet the emperor."
ORIGIN = {
    "maker": "a book, with a picture of one in it",
    "today": "please pick up all of the stones",
    "needs": "buns, with no beans in",
}
ELEPHANT, COURT, BOATS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is an elephant and it is all round the core: you can see in at the side
    ball(P(0, 0, 0), (640, 510, 520), ELEPHANT, "it is an elephant and it is going for a very long walk", 62, 13, lambda q: W.BLUE if abs(q[0]) < 0.07 else ELEPHANT, lambda q: q[2] > -0.42 or q[1] > 0.72)
    for x, z in ((-400, 230), (-400, -250), (330, 230), (330, -250)): st = 70 if (x > 0) == (z > 0) else -50; tube(w, [P(x, -390, z), P(x + st * 0.5, -590, z), P(x + st, -760, z)], [118, 96, 104], ELEPHANT, "it is an elephant and it is going for a very long walk", 11, 50, lambda t, k: W.BLUE if t > 0.86 else ELEPHANT, 12)
    h = P(700, 250, -260); f = W.unit(P(0.75, 0, -0.65)); sd = np.cross(UP, f); ball(h, (205, 225, 205), ELEPHANT, "it was as big as the temple gate", 40, 12)
    for e in (-1, 1):
        c = h - f * 70 + sd * 235 * e + UP * 20; disc(c, W.unit(f + sd * 0.25 * e), 185, ELEPHANT, "it was as big as the temple gate", 42, 11, lambda t: W.BLUE if t < 0.45 else ELEPHANT)
        g = h + f * 196 + sd * 84 * e + UP * 36; ball(g, 24, W.BLUE, "it was as big as the temple gate", 15, 8); tube(w, [h + f * 160 + sd * 92 * e - UP * 100, h + f * 280 + sd * 110 * e - UP * 190, h + f * 350 + sd * 90 * e - UP * 140], [26, 20, 10], W.BLUE, "it was as big as the temple gate", 7, 36)
    tube(w, [h + f * 190 - UP * 30, h + f * 265 - UP * 200, h + f * 220 - UP * 420, h + f * 130 - UP * 560, h + f * 40 - UP * 590], [72, 60, 46, 36, 30], ELEPHANT, "it was as big as the temple gate", 9, 42, lambda t, k: W.BLUE if k % 5 == 0 else ELEPHANT, 11)
    # they made it a lord, and this is the hat, and it had a paper
    c = h + UP * 235; tube(w, [c, c + UP * 90 - f * 10, c + UP * 190 - f * 60, c + UP * 250 - f * 130], [92, 78, 60, 26], COURT, "it was fourth rank and it had a paper", 10, 40, None, 12); disc(c, UP, 130, COURT, "it was fourth rank and it had a paper", 34, 11)
    # a very grand cloth on its back, with a fringe
    for i in range(-6, 7):
        for j_ in range(-7, 8):
            v = math.radians(11 * j_); x = 58 * i - 20; k = math.sqrt(max(0.05, 1 - (x / 640) ** 2)); n_ = W.unit(P(0.2 * x / 640, math.cos(v), math.sin(v))); q = P(x, 550 * k * math.cos(v), 560 * k * math.sin(v)); fill(w, q, n_, X, (96, 12, 54), W.BLUE if abs(j_) == 7 or abs(i) == 6 else BOATS if (i % 4 == 0 and j_ % 4 == 0) else COURT, "they made it a lord", 446, 1130)
    # they put a great many boats in a row for it
    for n in range(11):
        x = -850 + 170 * n; c = P(x, -905 + 0.00016 * x * x, -20)
        for m in range(9):
            t = (m - 4) / 4; z = 430 * t; wd = 74 * math.sqrt(1.04 - t * t); (fill(w, c + P(0, 60 * t * t, z), UP, Z, (wd * 2, 14, 92), W.BLUE if m in (0, 8) else BOATS, "they put a great many boats in a row for it", 446, 1130))
        for m in range(4): fill(w, c + P(0, 44, -130 + 88 * m), UP, X, (76, 12, 150), COURT if (m + n) % 3 == 0 else BOATS, "it walked over the river on them", 446, 1130)
    # and people came out, and they did not say a word
    for n in range(12):
        if 4 <= n <= 8: continue
        a = math.radians(190 + 160 * n / 11); c = P(math.cos(a) * 820, -640 - 26 * (n % 2), math.sin(a) * 680); f_ = W.unit(-c * P(1, 0, 1)); (sit(w, c, f_, (COURT, BOATS)[n % 2], 1.25, ((0.8, 0.5), (0.8, 0.5)), "people came out and they did not say a word"), hd(c + UP * 150, 40, W.unit(f_ + UP * 0.5), W.BLUE, COURT if n % 2 else BOATS, "people came out and they did not say a word")) if np.linalg.norm(c) < 1040 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was as big as the temple gate", "it was fourth rank and it had a paper", "they made it a lord", "people came out and they did not say a word")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lord": eye([350, 120, -2100], [120, -60, 0], 72),
    "face": eye([1500, 150, -1100], [350, 80, -100], 66),
    "boats": eye([-700, -900, -1500], [0, -500, 0], 74),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Carpstreamers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aurelia", "Charge", 4), ("Scallop", "Mass", 4), ("Osprey", "Charge", 3), ("Puffer", "Time", 4), ("Starfish", "Space", 3))]
HIVES = []
