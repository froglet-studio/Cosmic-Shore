"""It is some trousers and they do not come undone.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotitfromthehorsesblanketandputitonthepocket"
SEED = 3634
NAME = "The Pockets Kept Coming Off and His Wife Was Fed Up"
DESCRIPTION = "There was a lady and she came to the tailor. And she said, my husband has gone through another pair. And he was a big man and he cut down trees, and he put things in his pockets, and they were rocks and nails and all sorts. And they tore off. And she said, can you make him some that do not. And it was three dollars and she paid first. And he had some thick stuff, and it was for tents. And he made them. And there was a horse blanket on the bench, and it had some little copper things on it that he used to stop the straps coming off. And he looked at them. And he looked at the trousers. And he put one in each corner of the pockets, and he hit it with a hammer. And he did not think any more about it. And then her husband's friend wanted some. And then everybody did. And he could not make them fast enough. And he had not got the money for the patent, and it was sixty eight dollars. And so he wrote a letter to the man he bought the cloth from, and he could not spell very well. And he said, the secret of them pants is the rivits. And two horses had a go at pulling a pair apart. And they could not."
SUBJECT = "Jacob Davis, the Reno tailor who riveted work trousers with copper in 1871, and his letter to Levi Strauss that led to the 1873 patent for blue jeans."
ORIGIN = {
    "maker": "his wife, who was fed up",
    "today": "the horses are having a go",
    "needs": "a stamp, and a better speller",
}
JEAN, RIVET, HORSE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for r in range(14):                                                       # it was some trousers and they do not come undone: you are up against the pocket, and the core is in it
        y = 640 - 98 * r; 
        for i in range(-8, 9):
            x = 100 * i; z = 470 + 0.00012 * x * x * 0; p = P(x, y, z + 60 * math.cos(x / 330)); (fill(w, p, P(-0.12 * math.sin(x / 330), 0, -1), UP, (93, 9, 92), W.BLUE if (i * 3 + r * 5) % 7 == 0 else JEAN, "he had some thick stuff and it was for tents", 446, 1130) if 500 < np.linalg.norm(p) < 1100 else None)
    PK = lambda x, y: P(x, y, -40 - 330 * math.cos(x / 620) * max(0.0, 1 - abs(y + 420) / 1500))
    for i in range(-6, 7):
        for j in range(8):
            x = 98 * i; y = -40 - 100 * j + 0; bot = -760 + 0.0006 * x * x
            if y < bot: continue
            p = PK(x, y - 60); hem = j == 0; (fill(w, p, W.unit(P(-0.25 * x / 600, 0, 0) * -1 + P(0, 0.05, -1)), UP, (92, 20 if hem else 10, 94), RIVET if hem and i % 2 else W.BLUE if (i + 2 * j) % 6 == 0 else JEAN, "he put things in his pockets and they tore off", 446, 1130) if 500 < np.linalg.norm(p) < 1090 and j * 1.0 > 2.5 - 0.0 else None)
    for t_ in (0, 1):                                                         # two rows of stitches, in orange
        pts = [P(-640 + 36 * t_, -230 , -120), P(-630 + 36 * t_, -560, -200), P(-380 + 20 * t_, -790 + 34 * t_, -330), P(0, -860 + 40 * t_, -420), P(380 - 20 * t_, -790 + 34 * t_, -330), P(630 - 36 * t_, -560, -200), P(640 - 36 * t_, -230, -120)]
        for s0, s1 in zip(pts, pts[1:]): L = s1 - s0; n_ = round(np.linalg.norm(L) / 74); [fill(w, s0 + L * (q + 0.5) / n_ - Z * 40, P(0, 0.1, -1), W.unit(L), (24, 24, 48), RIVET, "it was sewn two times and it still came off", 446, 1130) for q in range(n_) if 500 < np.linalg.norm(s0 + L * (q + 0.5) / n_ - Z * 40) < 1100]
    for e in (-1, 1):                                                         # and he put one in each corner
        for c in (P(610 * e, -170, -250),): [([fill(w, c + P(math.cos(a) * r, math.sin(a) * r, -26 * (3 - i)), P(math.cos(a) * 0.4 * i, math.sin(a) * 0.4 * i, -1), P(-math.sin(a), math.cos(a), 0), (46, 46, max(22, math.tau * r / k * 0.9)), W.BLUE if i == 1 else RIVET, "he put one in each corner and he hit it with a hammer", 446, 1130) for j in range(k) for a in [math.tau * j / k]]) for i, (r, k) in enumerate(((24, 5), (72, 10), (118, 16)))]
    for n, (x, y, z, up_) in enumerate(((-330, -40, -420, 1), (30, 20, -560, 1), (330, -60, -430, 1))):   # what was in the pocket: rocks and nails and all sorts
        if n == 0: [ball(P(x + 60 * q - 40, y - 100 + 40 * (q % 2), z - 20 * q), 62 - 8 * q, W.BLUE if q == 1 else HORSE, "he put rocks and nails and all sorts in", 24, 15) for q in range(3)]
        else: [(rod(P(x + 44 * q, y - 240, z), P(x + 70 * q, y + 120 - 30 * q, z - 30), 32, RIVET if n == 1 else HORSE, "he put rocks and nails and all sorts in", 60), disc(P(x + 71 * q, y + 134 - 30 * q, z - 30), UP, 38, W.BLUE, "he put rocks and nails and all sorts in", 26, 14)) for q in range(-1, 2)]
    for e in (-1, 1):                                                         # and two horses had a go at pulling a pair apart
        c = P(470 * e, 430, -400); beast(w, c, UP, X * e, HORSE, 2.0, part="two horses had a go at pulling a pair apart", trim=W.BLUE)
        [fill(w, P(e * (60 + 62 * m), 560 + 6 * math.sin(m), -400), P(0, 0, -1), X, (70 + 10 * (m < 2), 18, 58), W.BLUE if m % 3 == 1 else JEAN, "two horses had a go at pulling a pair apart", 446, 1130) for m in range(5)]
    fill(w, P(0, 620, -400), P(0, 0, -1), X, (54, 24, 150), RIVET, "two horses had a go at pulling a pair apart", 446, 1130)
    tl = P(-150, -905, -480); man(w, tl, UP, W.unit(P(0.5, 0.1, -0.8)), HORSE, 1.5, ((1.2, 2.4), (1.2, 1.4)), 0.4, part="he hit it with a hammer") if np.linalg.norm(tl) < 1090 else None; hd(tl + UP * 296, 50, P(0.4, 0.1, -0.9), W.BLUE, RIVET, "he hit it with a hammer", 1.0)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put one in each corner and he hit it with a hammer", "two horses had a go at pulling a pair apart", "he hit it with a hammer", "it was sewn two times and it still came off", "he put rocks and nails and all sorts in")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pocket": eye([0, 60, -2050], [0, -40, 0], 84),
    "rivet": eye([860, 60, -1450], [260, -140, -100], 68),
    "horses": eye([-560, 820, -1600], [0, 420, -200], 74),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Stitches", "cytoplasm": ("Button", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Echidna", "Mass", 3), ("Sloth", "Mass", 2), ("Ailurus", "Space", 4), ("Lampris", "Charge", 4), ("Cassida", "Mass", 3))]
HIVES = []
