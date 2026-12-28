"""It is two storks and they are trying to think of a word.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydidtryitwithanm"
SEED = 3438
NAME = "They Had Been Told Not to Laugh and They Had Laughed"
DESCRIPTION = "The caliph had had his dinner and he was in a good mood, and a man came round with a box. And there was a drawer in it, and there was some black powder in the drawer, and a piece of paper that nobody could read. And they got somebody who could. And it said, have a sniff of this, and say the word, and you can be any animal you like, and you can hear what they are talking about. And when you want to come back, bow three times to the east and say the word. But do not laugh, or you will forget it. And he thought that was wonderful. And he went for a walk with his friend, and there were some storks. And they had a sniff. And their legs went thin. And they went and listened. And one of the storks said, I have got to do my dance for tonight, and she did it, on one leg. And they laughed. They laughed until they had to sit down. And then they bowed, and they bowed. And it begins with an M. And they were at it all afternoon. And there was somebody else being the caliph now, and he was going past, with a band."
SUBJECT = "The Story of the Caliph Stork by Wilhelm Hauff: Caliph Chasid of Baghdad and his vizier Mansor take magic snuff, forget the word mutabor, the sorcerer Kashnur, the owl princess in the ruins."
ORIGIN = {
    "maker": "a caliph and his friend, until about two o'clock",
    "today": "they have been bowing since lunch",
    "needs": "the word, it begins with an M",
}
STORK, TOWN, LEGS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for g in (-1, 1):                                                         # there were some storks
        D = STORK if g < 0 else W.BLUE; bd = P(g * 760, -60, 60); rows(bd, (230, 200, 260), 62, 18, "their legs went thin", lambda q, m, i: STORK if q[1] < 0.1 else W.BLUE if (m + i) % 4 == 0 else STORK, lambda q: np.linalg.norm(bd + q * P(230, 200, 260)) > 470)
        [fill(w, bd + P(g * (60 + 64 * m), 60 - 50 * m, 160 * z), P(g * 0.5, 0.8, 0.4 * z), P(g, -0.7, 0), (92 - 14 * m, 13, 62), TOWN if m > 1 else W.BLUE, "you can be any animal you like", 446, 1130) for m in range(5) for z in (-1, 0, 1) if np.linalg.norm(bd + P(g * (60 + 64 * m), 60 - 50 * m, 160 * z)) < 1095]
        nk = [bd + P(-g * 60, 160, -60), P(g * 700, 330, -60), P(g * 640, 560, -90), P(g * 460, 690, -130), P(g * 260, 660, -190), P(g * 190, 540, -250)]; tube(w, nk, [104, 76, 58, 52, 52, 62], STORK, "they bowed, and they bowed", 11, 48, lambda t, k: W.BLUE if k % 5 == 3 else STORK, 17); hd = P(g * 180, 500, -280); ball(hd, 82, STORK, "it begins with an M", 30, 14); ball(hd + P(g * 30, 24, -72), 20, W.BLUE, "it begins with an M", 13, 11)
        bk = [hd + P(-g * 20, -50, -40), P(g * 160, 330, -420), P(g * 160, 130, -520), P(g * 170, -90, -560)]; tube(w, bk, [46, 40, 28, 10], LEGS, "it begins with an M", 9, 44, lambda t, k: W.BLUE if k % 6 == 5 else LEGS)
        for z in (0, 1):
            if g > 0 and z: tube(w, [bd + P(20, -190, 80), bd + P(70, -330, 60), bd + P(-60, -420, -40), bd + P(-90, -380, -120)], [44, 24, 22, 14], LEGS, "she did it, on one leg", 7, 42, lambda t, k: W.BLUE if k == 2 else LEGS); continue
            b = bd + P(-g * 20, -170, 90 * (1 - 2 * z)); ft = P(g * 700, -935, 40 + 90 * (1 - 2 * z)); tube(w, [b, (b + ft) / 2 + P(g * 30, 0, 0), ft], [46, 30, 20], LEGS, "their legs went thin", 8, 50, lambda t, k: W.BLUE if k == 5 else LEGS); [tube(w, [ft, ft + P(math.sin(q), 0, -math.cos(q)) * 110], [18, 9], LEGS, "their legs went thin", 5, 40) for q in (-0.6, 0, 0.6, math.pi)]
    for g in (-1, 1): tb = P(g * 200, 610, -230); [ball(tb + UP * 24, (96, 52, 92), TOWN if g < 0 else LEGS, "he was in a good mood", 32, 14, lambda q, g=g: W.BLUE if abs(q[1] - q[0] * 0.5) < 0.18 else (TOWN if g < 0 else LEGS))]; ball(tb + P(0, 90, 0), 32, W.BLUE, "he was in a good mood", 17, 12)
    dw = P(0, -560, -440); [fill(w, dw + v * r_ + P(0, 0, 0) + a_ * 62 * p_ + b_ * 62 * q_, v, a_, (59, 20, 59), W.BLUE if (p_ + q_) % 3 == 0 else TOWN, "a man came round with a box", 446, 1130) for v, a_, b_, r_, pr, qr in ((-Z, X, UP, 100, range(-2, 3), range(-1, 1)), (Z, X, UP, 100, range(-2, 3), range(-1, 1)), (X, Z, UP, 156, range(-1, 2), range(-1, 1)), (-X, Z, UP, 156, range(-1, 2), range(-1, 1)), (-UP, X, Z, 94, range(-2, 3), range(-1, 2))) for p_ in pr for q_ in qr]
    [fill(w, dw + P(62 * x, -36 + 56 * (abs(x) == 2), -170 - 56 * z), UP if abs(x) < 2 else X, Z, (59, 16, 53), LEGS if abs(x) < 2 else TOWN, "there was a drawer in it", 446, 1130) for x in range(-2, 3) for z in range(2)]; [ball(dw + P(40 * math.cos(n * 2.4) * (n / 6), -10 + 5 * n, -200 + 24 * math.sin(n * 2.4)), 15, TOWN if n % 2 else W.BLUE, "there was some black powder in the drawer", 12, 10) for n in range(10)]
    [fill(w, dw + P(-170 - 50 * x, -140 + 46 * y, -170), P(0.3, 0.2, -1), UP, (48, 9, 44), W.BLUE if (x + y) % 2 else LEGS, "a piece of paper that nobody could read", 446, 1130) for x in range(3) for y in range(4)]
    for n in range(13):                                                       # and he went for a walk with his friend
        a = math.radians(12 + 13 * n); R = 900; c = P(math.cos(a) * R, 0, math.sin(a) * R); hh = 5 + (n * 5) % 4; [fill(w, c + UP * (-890 + 82 * h) + P(-math.sin(a), 0, math.cos(a)) * 62 * z, -W.unit(c), UP, (59, 30, 79), W.BLUE if h == 2 and z == 0 else TOWN if (n + h) % 4 else LEGS, "somebody else being the caliph now", 446, 1130) for h in range(hh) for z in (-1, 0, 1)]
        if n % 3 == 1: tp = c + UP * (-890 + 82 * hh); rows(tp + UP * 30, (130, 150, 130), 54, 15, "somebody else being the caliph now", lambda q, m, i: W.BLUE if m % 3 == 2 else STORK if n % 2 else LEGS, lambda q: q[1] > -0.1 and np.linalg.norm(tp + UP * 30 + q * 150) < 1090); rod(tp + UP * 180, tp + UP * 260, 15, LEGS, "somebody else being the caliph now", 38)
    for n in range(5): p = P(-300 + 150 * n, -935, -640 + 24 * abs(n - 2)); man(w, p, UP, W.unit(P(1, 0, -0.1)), (TOWN, LEGS, STORK)[n % 3], 1.2 + 0.35 * (n == 2), ((1.2, 1.5), (1.0, 1.3)), 0.8, hat=(LEGS if n == 2 else W.BLUE), part="he was going past, with a band"); (disc(p + P(70, 130, -40), P(0.3, 0, -1), 50, LEGS, "he was going past, with a band", 26, 40, lambda t: W.BLUE if t < 0.7 else LEGS) if n % 2 else tube(w, [p + P(40, 200, -10), p + P(110, 220, -14), p + P(170, 260, -18)], [9, 13, 40], TOWN, "he was going past, with a band", 7, 32, lambda t, k: W.BLUE if t > 0.8 else TOWN)) if n != 2 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -975, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else TOWN if (x + z) % 2 else STORK, "bow three times to the east", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -975, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it begins with an M", "he was in a good mood", "there was some black powder in the drawer", "there was a drawer in it", "a piece of paper that nobody could read", "she did it, on one leg", "he was going past, with a band", "they bowed, and they bowed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "beaks": eye([-300, 380, -1420], [0, 180, 0], 72),
    "drawer": eye([60, -420, -1660], [0, -560, 0], 62),
    "side": eye([1120, 340, -860], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Meetinthemiddle", "membrane": "Lampions", "cytoplasm": ("Scroll", "even"), "sky": "Domes"}
FLORA = [
    {"species": "Flytrap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "TorchLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Theraphosa", "Space", 4), ("Velociraptor", "Time", 2), ("Centrocercus", "Mass", 4), ("Cacatua", "Charge", 4), ("Agapornis", "Time", 4))]
HIVES = []
