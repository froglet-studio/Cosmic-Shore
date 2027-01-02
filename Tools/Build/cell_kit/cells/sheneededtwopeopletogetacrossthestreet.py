"""She cannot come down until somebody comes.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheneededtwopeopletogetacrossthestreet"
SEED = 3813
NAME = "She Needed Two People to Get Across the Street"
DESCRIPTION = "It is a shoe and there is a lady on top of it. Chopines, in Venice. It was in about 1600, and they were shoes with a sort of a tower underneath, made of wood or cork, and they covered it with white leather or red velvet. It was so that you did not get your dress in the wet, that was how it began. And then somebody had one that was a bit higher. And then her sister did. And they went up and up until they were as high as your knee, and you had to have a longer dress, and that cost more, and that was really the idea. And she could not walk by herself. She had to have a servant on each side, and she put a hand on their heads. An Englishman called Coryat went and had a look, and he saw one fall down the steps of a bridge, and he wrote that he did not feel sorry for her at all. They made a law that they could not be more than three inches. Nobody took any notice, because it was the husbands who said that they liked them. You did not get very far in them."
SUBJECT = "chopines, the very high platform shoes of renaissance venice"
ORIGIN = {
    "maker": "a shoemaker in Venice, and somebody's sister",
    "today": "it is up to her knees and they are doing another inch",
    "needs": "a wall to hold, and it is wet all along here",
}
DRESS, SHOES, TOWN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # she cannot walk by herself, and the core is under her skirt, where nobody may look
    for m in range(9):
        t = m / 8; y = 560 - 960 * t; R = 330 + 430 * t ** 0.8; k = round(math.tau * R / 112)
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); q = o * R + UP * y
            if (o[2] < -0.55 and m > 0) or np.linalg.norm(q) < 470: continue
            fill(w, q, W.unit(o + UP * 0.42), P(-math.sin(a), 0, math.cos(a)), (118, 10, math.tau * R / k * 0.92), W.BLUE if n % 5 == 0 else TOWN if m in (3, 7) else DRESS, "you had to have a longer dress", 446, 1130)
    for e in (-1, 1):
        for m in range(8): t = (m + 1) / 9; y = 560 - 960 * t; R = 330 + 430 * t ** 0.8; q = P(e * R * 0.835, y, -R * 0.55 - 30); (fill(w, q, W.unit(P(0.4 * e, 0.3, -1)), UP, (104, 20, 46), W.BLUE if m % 2 else TOWN, "you had to have a longer dress", 446, 1130) if np.linalg.norm(q) > 480 else None)
    b = P(0, 560, 0); tube(w, [b, b + UP * 90, b + UP * 190, b + UP * 262], [110, 88, 124, 92], DRESS, "she needed somebody on each side", 16, 46, lambda t, k: W.BLUE if k in (11, 12, 13) and t > 0.3 else DRESS); h = b + UP * 360; hd(h, 72, -Z, W.BLUE, TOWN, "she needed somebody on each side", True); [ball(h + P(52 * e, 78, 10), P(40, 46, 34), TOWN, "she needed somebody on each side", 22, 10) for e in (-1, 1)]; disc(b + UP * 276 + Z * 44, W.unit(P(0, 0.35, -1)), 150, W.BLUE, "she needed somebody on each side", 34, 9, lambda t: DRESS if 0.5 < t < 0.75 else W.BLUE)
    SV = ((-1, SHOES), (1, SHOES))
    for e, C_ in SV: s0 = b + P(116 * e, 230, 0); p1 = P(400 * e, 640, -190); p2 = P(640 * e, 360, -330); tube(w, [s0, p1, p2], [54, 60, 34], DRESS, "she put a hand on their heads", 10, 48, lambda t, k: W.BLUE if t > 0.86 or k == 2 else DRESS); ball(p2 + P(10 * e, -26, -6), P(36, 22, 40), W.BLUE, "she put a hand on their heads", 17, 9)
    for e, C_ in SV: q = P(670 * e, -200, -350); g = W.unit(P(-0.25 * e, 0, -1)); man(w, q, UP, g, C_, 2.2, ((0.4, 0.6), (0.6, 1.0)), 0.5, part="she had to have a servant on each side"); hd(q + UP * 432, 66, g, W.BLUE, TOWN, "she had to have a servant on each side"); [fill(w, q + P(math.cos(v) * 74, -18, math.sin(v) * 74), UP, P(-math.sin(v), 0, math.cos(v)), (70, 18, 70), W.BLUE if i % 2 else TOWN, "she had to have a servant on each side", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 6, endpoint=False))]
    # and this is what she has got on, they are as high as your knee
    for e in (-1, 1):
        c = P(190 * e, -940, -360); c = P(200 * e, -890, -400)
        for m in range(9):
            y = 0 + 46 * m; t = m / 8; r_ = 118 - 62 * math.sin(math.pi * min(1, t * 1.05)) ; k = max(7, round(math.tau * r_ / 44)); [fill(w, c + P(math.cos(v) * r_ * 0.86, y, math.sin(v) * r_ * 1.2), W.unit(P(math.cos(v), 0, math.sin(v))), UP, (42, 13, math.tau * r_ / k * 0.92), W.BLUE if m in (0, 4) or n % 6 == 0 else SHOES, "they were as high as your knee", 446, 1130) for n in range(k) for v in [math.tau * (n + 0.5 * (m % 2)) / k] if np.linalg.norm(c + P(math.cos(v) * r_ * 0.86, y, math.sin(v) * r_ * 1.2)) < 1120]
        q = c + UP * 400; [fill(w, q + P(38 * i, 0, 54 * j_), UP, X, (35, 15, 50), SHOES, "they were as high as your knee", 446, 1130) for i in (-1, 0, 1) for j_ in (-3, -2, -1, 0, 1, 2)]; [fill(w, q + P(66 * math.sin(v) , 24 + 44 * math.cos(v), -86 + 36 * j_), W.unit(P(math.sin(v), math.cos(v), 0)), Z, (32, 13, 38), W.BLUE if j_ == 1 else TOWN, "they were as high as your knee", 446, 1130) for v in np.linspace(-1.35, 1.35, 5) for j_ in (0, 1)]
    # Venice, and it is wet, and an Englishman saw one fall down the steps
    for n in range(26):
        a = math.radians(4 + 172 * n / 25); o = P(math.cos(a), 0, math.sin(a)); s2 = P(-math.sin(a), 0, math.cos(a)); L = math.radians(172 / 25) * 930
        for m in range(8):
            q = o * 930 + UP * (-560 + 104 * m)
            if m > 4 + (n * 5) % 4 or np.linalg.norm(q) > 1100: continue
            fill(w, q, -o, UP, (96, 10, L * 0.9), W.BLUE if m % 3 == 1 and n % 2 else TOWN if (n // 3) % 2 else SHOES, "they wore them in Venice so as not to get wet", 446, 1130)
    for i in range(9): u = i / 8; q = P(-330 + 660 * u, -640 + 120 * math.sin(math.pi * u), 560); [fill(w, q + Z * 84 * j_, W.unit(P(-0.5 * math.cos(math.pi * u), 1, 0)), X, (78, 18, 80), W.BLUE if (i + j_) % 3 == 0 else TOWN, "one fell down the steps of a bridge", 446, 1130) for j_ in range(3)]
    for r in range(5): R = 420 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -720 + 9 * math.sin(6 * a + r), math.sin(a) * R), W.unit(UP + 0.07 * P(math.cos(6 * a), 0, math.sin(5 * a))), P(-math.sin(a), 0, math.cos(a)), (112, 10, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 5 == 0 else SHOES, "they wore them in Venice so as not to get wet", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if (math.sin(a) > 0.0) and math.hypot(R, 720) < 1105]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were as high as your knee", "she put a hand on their heads", "she needed somebody on each side", "she had to have a servant on each side")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shoes": eye([0, -500, -1700], [0, -720, -400], 46),
    "servant": eye([-500, 100, -1700], [-600, 60, -340], 46),
    "lady": eye([150, 800, -1700], [0, 740, 0], 52),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Tracery", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Peacock", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Frond", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sloth", "Mass", 2), ("Peafowl", "Time", 4), ("Cassida", "Mass", 3), ("Casuarius", "Space", 2), ("Caprella", "Charge", 4))]
HIVES = []
