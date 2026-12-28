"""It is a boat and it is full of arrows and they are not his.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyshoutedoutthankyouverymuchwhentheywentpast"
SEED = 3625
NAME = "He Had Three Days to Make Them and He Did Not Make Any"
DESCRIPTION = "Somebody did not like him, and it was because he was too clever. And he said to him, we need a hundred thousand arrows, how long will it take you. And he said, three days. And the other one was pleased, because you cannot do that, and then he would be in trouble. And the first day he did not do anything. And the second day he did not do anything. And he had borrowed twenty boats, and he had asked for a lot of straw. And he had men made of straw, and they stood all down both sides. And the third night there was fog, and he had known that there would be. And you could not see your own hand. And they rowed over to where the others were, and they banged on some drums, and they shouted. And the others could not see how many there were, and so they did not come out. And they shot at the noise. And he was inside, and he was having a drink. And they went thud, and they went thud. And when that side was full he said, turn round. And they did the other side. And the sun came up, and they looked like hedgehogs. And they went home, and it was fast, and they shouted out, thank you for the arrows."
SUBJECT = "Zhuge Liang borrowing a hundred thousand arrows from Cao Cao with boats of straw men in the fog before Red Cliffs, from the Romance of the Three Kingdoms."
ORIGIN = {
    "maker": "a lot of straw, and some fog",
    "today": "they are doing the other side now",
    "needs": "ninety one thousand more",
}
BOAT, ARROW, STRAW = W.TEAMS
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
    hw = lambda u: 540 * (1 - abs(u) ** 2.6) ** 0.5 + 30                     # and he had borrowed twenty boats: the core is the lamp in this one
    for i in range(-10, 11):
        u = i / 10.6; x = 92 * i; h = hw(u) * 0.98
        for e in (-1, 1):
            for v in range(4): p = P(x, -330 - 92 * v + 190 * abs(u) ** 3, e * h * (1 - 0.11 * v)); (fill(w, p, P(0.8 * u * abs(u), -0.25, e), P(1, 0.45 * u * abs(u), -e * 0.6 * u), (88, 14, 90), W.BLUE if v == 0 and i % 2 else BOAT, "he had borrowed twenty boats", 446, 1130) if 492 < np.linalg.norm(p) < 1106 else None)
        for v in range(-4, 5): z = h * v / 4.6; p = P(x, -640 + 150 * abs(u) ** 3, z * 0.85); (fill(w, p, UP, X, (max(30, h * 0.2 * 0.93), 17, 88), W.BLUE if (i + v) % 4 == 0 else BOAT, "he had borrowed twenty boats", 446, 1130) if np.linalg.norm(p) < 1106 and abs(z) < h else None)
    rng = np.random.default_rng(3625)
    for e in (-1, 1):                                                         # and he had men made of straw, and they stood all down both sides
        for n in range(7):
            u = (n - 3) / 3.7; b = P(u * 780, -330 + 60 * abs(u), e * (hw(u * 0.86) + 34)); q0 = np.linalg.norm(b)
            if e < 0 and abs(n - 3) < 2: continue
            for r in range(6): rr = (70, 84, 88, 70, 46, 60)[r]; c = b + UP * 72 * r; [fill(w, c + P(math.cos(q), 0, math.sin(q)) * rr, P(math.cos(q), 0, math.sin(q)), UP + P(0.12 * (z_ % 3 - 1), 0, 0), (math.tau * rr / 8 * 0.92, 20, 70), W.BLUE if r == 3 or (z_ + r) % 7 == 0 else STRAW, "he had men made of straw", 446, 1130) for z_ in range(8) for q in [math.tau * z_ / 8] if 495 < np.linalg.norm(c + P(math.cos(q), 0, math.sin(q)) * rr) < 1104]
            for m in range(11):                                               # and they looked like hedgehogs
                d = W.unit(P(rng.uniform(-0.55, 0.55), rng.uniform(0.15, 0.7), e * 1.0)); s0 = b + UP * rng.uniform(30, 390) + d * 86; L = 170; rod(s0, s0 + d * L, 19, ARROW, "they went thud and they went thud", 58) if np.linalg.norm(s0 + d * L) < 1100 and np.linalg.norm(s0) > 505 else None; fill(w, s0 + d * (L + 4), W.unit(np.cross(d, X)), d, (40, 12, 44), W.BLUE if m % 2 else ARROW, "they went thud and they went thud", 446, 1130) if np.linalg.norm(s0 + d * L) < 1080 and np.linalg.norm(s0) > 505 else None
    for n in range(46):                                                       # and here come some more
        g = np.array([((n * 0.618) % 1) * 1500 - 750, ((n * 0.7549) % 1) * 520 + 420, ((n * 0.5698) % 1) * 900 - 560], float); p = P(*g); d = W.unit(P(0.62, -0.62, 0.35)); (rod(p - d * 110, p + d * 90, 19, ARROW, "they shot at the noise", 56), fill(w, p - d * 112, W.unit(np.cross(d, UP)), d, (44, 12, 56), W.BLUE, "they shot at the noise", 446, 1130), fill(w, p + d * 104, W.unit(np.cross(d, UP)), d, (30, 16, 40), STRAW, "they shot at the noise", 446, 1130)) if 660 < np.linalg.norm(p) < 960 else None
    for i in range(-8, 9):
        for j in range(-8, 8): x = 122 * i; z = 122 * j; p = P(x, -800 + 30 * math.sin(i * 0.9 + j * 0.7), z); (fill(w, p, P(-0.2 * math.cos(i * 0.9 + j * 0.7), 1, 0), X, (118, 12, 106), W.BLUE if (i + j * 2) % 3 else BOAT, "there was fog and he had known that there would be", 446, 1130) if np.linalg.norm(p) < 1104 else None)
    he = P(140, -590, -330); sit(w, he, W.unit(P(-0.2, 0.1, -0.9)), ARROW, 1.5, ((1.3, 2.0), (1.2, 1.1)), "he was inside and he was having a drink") if np.linalg.norm(he) > 500 else None; hd(he + UP * 214, 50, P(-0.2, 0.1, -0.9), W.BLUE, BOAT, "he was inside and he was having a drink") if np.linalg.norm(he + UP * 214) > 545 else None
    he = P(0, -700, -700); sit(w, he + UP * 40, P(0, 0.1, -1), ARROW, 1.9, ((1.3, 2.2), (1.2, 1.1)), "he was inside and he was having a drink"); hh = he + UP * 308; hd(hh, 64, P(0, 0.1, -1), W.BLUE, ARROW, "he was inside and he was having a drink"); [fill(w, hh + P(60 * v, 88, 0), P(0, 0, -1), UP, (54, 24, 50), BOAT, "he was inside and he was having a drink", 446, 1130) for v in (-0.5, 0.5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was inside and he was having a drink", "they went thud and they went thud", "he had men made of straw", "they shot at the noise")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([0, 260, -2050], [0, -40, 0], 82),
    "arrows": eye([-900, 520, -1450], [-120, 160, -60], 74),
    "straw": eye([860, -60, -1500], [320, -120, -100], 70),
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Oars", "cytoplasm": ("Arrow", "streams"), "sky": "Fjord"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 3), ("Cotylorhiza", "Time", 4), ("SlipperLobster", "Mass", 4), ("Seahorse", "Space", 3), ("Heron", "Mass", 4))]
HIVES = []
