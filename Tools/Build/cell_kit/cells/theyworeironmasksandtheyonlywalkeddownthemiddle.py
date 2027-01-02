"""It is a bottle and it has gone off again.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyworeironmasksandtheyonlywalkeddownthemiddle"
SEED = 3684
NAME = "He Said Come Quickly and I Am Drinking the Stars"
DESCRIPTION = "He was a monk, and he was in charge of the cellar. And he was very careful. And there was a thing the matter with the wine, and every spring it woke up. And it went fizzy, and it blew up. And one would go, and it set off the one next to it, and it went all along the row. And there were whole years when there were only half of them left. And if you went down there you had to have an iron mask on, like a knight, and you walked down the middle. And they called it the devil's wine. And his job was to stop it. And he tried everything. And he used thick glass, and he tied the corks down with string. And he could not see very well, and he used to taste one grape, and he could tell you which side of the hill it was. And he never did get the bubbles out. And one evening he had some. And it was all going up his nose. And he shouted up the stairs, brothers, come quickly, I am drinking the stars. And they all came down, and they had their masks on. And people say that he never said it, it was a poster. And he said, it is a fault really. And there was a lady called the widow, and she turned them all upside down. And that is why there is a sort of a bang at weddings."
SUBJECT = "Dom Perignon, cellar master of the abbey of Hautvillers, exploding champagne bottles, iron masks in the cellars, and the legend of drinking the stars."
ORIGIN = {
    "maker": "a grape, and what side of the hill it had been on",
    "today": "it has gone off again",
    "needs": "his brothers, up the stairs",
}
CORK, STARS, GLASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # and it went off: the bottle is lying at the bottom with its neck up at you, and the stars go up out of it all round the core
    ax_ = W.unit(P(0.0, 0.92, 0.38)); u_, v_ = X, W.unit(np.cross(ax_, X)); prof = [(-960, 205), (-880, 228), (-800, 228), (-730, 212), (-675, 160), (-630, 104), (-560, 78), (-500, 74)]
    for i in range(len(prof) - 1):
        (h0, r0), (h1, r1) = prof[i], prof[i + 1]; R = (r0 + r1) / 2; k = max(8, round(math.tau * R / 74)); L = math.hypot(h1 - h0, r1 - r0)
        for z_ in range(k): q = math.tau * z_ / k; o = u_ * math.cos(q) + v_ * math.sin(q); d = W.unit(ax_ * (h1 - h0) + o * (r1 - r0)); p = ax_ * (h0 + h1) / 2 + o * R - Z * 180; fill(w, p, W.unit(np.cross(np.cross(d, o), d)), d, (math.tau * R / k * 0.92, 15, L * 0.92), W.BLUE if i in (2, 6) and z_ % 2 else CORK if i == 1 and math.cos(q - 4.7) > 0.3 else GLASS, "he used thick glass and he tied the corks down with string", 446, 1130) if 440 < np.linalg.norm(p) < 1110 else None
    # come quickly, i am drinking the stars: fourteen streams of it, and every one ends in a star
    for n in range(14):
        a = math.tau * n / 14 + 0.2; o = P(math.cos(a), 0, math.sin(a)); R2 = 640 + 180 * (n % 3) / 2; top = 330 + 250 * (n % 4) / 3; pts = [P(0, -560, -330) + o * 60, o * 470 + UP * -330 + Z * -60, o * R2 + UP * (0.35 * top), o * (R2 * 0.94) + UP * top]
        L_ = 26
        for m in range(L_):
            t = m / (L_ - 1); c = (1 - t) ** 3 * pts[0] + 3 * t * (1 - t) ** 2 * pts[1] + 3 * t * t * (1 - t) * pts[2] + t ** 3 * pts[3]; r_ = 13 + 24 * ((m * 0.7549 + n * 0.31) % 1)
            if 470 < np.linalg.norm(c) < 1080: ball(c, r_, W.BLUE if m % 5 == 0 else STARS if n % 2 else GLASS, "it was all bubbles and he never did get them out", max(13, r_ * 0.8), 9)
        c = pts[3] + UP * 60; nn = W.unit(-c * 0.6 - Z * 700)
        if np.linalg.norm(c) < 1010:
            s1, s2 = W.tangent_pair(nn)
            for z_ in range(5): q = math.tau * z_ / 5 + 0.3 * n; d = s1 * math.cos(q) + s2 * math.sin(q); [fill(w, c + d * (32 + 40 * m), nn, d, ((44, 25, 10)[m], 16, 38), W.BLUE if m == 2 else STARS, "come quickly i am drinking the stars", 446, 1130) for m in range(3)]
    # the cork, and it is still going
    ck = P(330, 700, -420); cd_ = W.unit(P(0.45, 0.85, -0.2)); c1, c2 = W.tangent_pair(cd_); [fill(w, ck + cd_ * hh + (c1 * math.cos(q) + c2 * math.sin(q)) * rr, c1 * math.cos(q) + c2 * math.sin(q), cd_, (math.tau * rr / 10 * 0.92, 15, 44), W.BLUE if hh == 24 else CORK, "one would go and it set off the one next to it", 446, 1130) for hh, rr in ((-68, 58), (-22, 60), (24, 66), (70, 92), (114, 84)) for q in [math.tau * z_ / 10 for z_ in range(10)]]; disc(ck + cd_ * 142, cd_, 70, CORK, "one would go and it set off the one next to it", 34, 13)
    # there were rows of them, all down the walls of the cellar, and some of them had gone
    for e in (-1, 1):
        for n in range(8):
            for v in range(3):
                c = P(e * (800 - 26 * v), -520 + 190 * v, -420 + 122 * n); d = W.unit(P(-e, 0.12, 0)); gone = (n * 3 + v + (e > 0)) % 5 == 0
                if not 560 < np.linalg.norm(c) < 1000: continue
                a1, a2 = W.tangent_pair(d); [fill(w, c + d * hh + (a1 * math.cos(q) + a2 * math.sin(q)) * rr, a1 * math.cos(q) + a2 * math.sin(q), d, (math.tau * rr / 7 * 0.90, 12, ln), W.BLUE if hh == 100 else CORK if gone else GLASS, "there were years when there were only half of them left", 446, 1130) for hh, rr, ln in (((-60, 46, 68), (10, 46, 66)) if gone else ((-60, 46, 68), (10, 46, 66), (66, 30, 38), (100, 17, 30))) for q in [math.tau * z_ / 7 for z_ in range(7)]]
        [fill(w, P(e * 815, -604 + 190 * v, -420 + 106 * n), UP, Z, (150, 16, 100), W.BLUE if n % 4 == 0 else CORK, "there were years when there were only half of them left", 446, 1130) for v in range(3) for n in range(9) if 520 < np.linalg.norm(P(e * 815, -604 + 190 * v, -420 + 106 * n)) < 1080]
    # he had an iron mask on, like a knight, and so did all of them
    for (x, z, k, D_) in ((-300, -650, 1.8, STARS), (300, -640, 1.5, CORK), (450, -520, 1.5, CORK)):
        b = P(x, -800, z); f = W.unit(P(-0.7 * np.sign(x), 0, -0.6)); [fill(w, b + UP * (20 + 46 * m * k / 1.5) + P(math.cos(q), 0, math.sin(q)) * (76 - 7 * m) * k / 1.5, W.unit(P(math.cos(q), 0.2, math.sin(q))), UP, (math.tau * (76 - 7 * m) * k / 1.5 / 8 * 0.92, 13, 44 * k / 1.5), W.BLUE if m == 3 else D_, "they had iron masks on and they walked down the middle", 446, 1130) for m in range(5) for q in [math.tau * z_ / 8 for z_ in range(8)]]; h = b + UP * 282 * k / 1.5; ball(h, 50 * k / 1.5, GLASS, "they had iron masks on and they walked down the middle", 25, 14, lambda q, f=f: W.BLUE if q @ f > 0.35 and int((q[1] + 1) * 7) % 2 else GLASS); rod(b + UP * 196 * k / 1.5 + f * 40, b + UP * 262 * k / 1.5 + f * 128, 20, D_, "they had iron masks on and they walked down the middle", 40, 0)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "come quickly i am drinking the stars", "one would go and it set off the one next to it", "they had iron masks on and they walked down the middle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "stars": eye([0, 60, -2050], [0, 20, 0], 86),
    "masks": eye([-120, -260, -1750], [-40, -500, -300], 60),
    "cork": eye([900, 900, -1350], [60, 100, 0], 74),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Charge", 3), ("Flittermouse", "Space", 3), ("Orthocone", "Time", 4), ("Phoenicopterus", "Mass", 4), ("StarMole", "Mass", 4))]
HIVES = []
