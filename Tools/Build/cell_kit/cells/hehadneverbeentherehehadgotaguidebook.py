"""He is a spy. He has got twenty seven friends, he made them up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadneverbeentherehehadgotaguidebook"
SEED = 3949
NAME = "He Made Up Twenty Seven of Them and They Paid Them All"
DESCRIPTION = "It is a man and he is writing a letter, and it is all fibs. And he wanted to be a spy and nobody would let him. And so he went to the other side, and he said that he was in England. And he was in Portugal. And he had got a book from the library with pictures in it. And he said that men in Glasgow will do anything for a bottle of wine. And they believed him. And then our side let him in. And he had a lot of helpers, and there was a sailor, and a lady, and a man with a poetry club, and they were all made up. And one got poorly, so that he could not say about the ships, and he died, and they sent some money to his wife. And there was not a wife. And both sides gave him a medal."
SUBJECT = "Juan Pujol Garcia, agent Garbo, double agent with twenty seven imaginary sub-agents, Lisbon guide book, Iron Cross and MBE"
ORIGIN = {
    "maker": "a man with a lot of friends, he is the only one here",
    "today": "one of them has got a cold, he cannot come",
    "needs": "a sardine, he is in Portugal",
}
MASKS, LETTER, LAMP = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is his desk lamp, and it is a big one, and the core is the bulb, and he is writing under it
    for r in range(8):
        y = 620 - 92 * r; R = 230 + 62 * r - 0.6 * r * r; k = max(10, round(math.tau * R / 88)); [fill(w, q, W.unit(P(math.cos(a), 0.62, math.sin(a))), W.unit(P(-0.55 * math.cos(a), 1, -0.55 * math.sin(a))), (math.tau * R / k * 0.93, 11, 104), W.BLUE if (2 * n + 3 * r) % 11 == 0 else LETTER if r == 7 else LAMP, "it was his lamp and he was up all night", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, y, math.sin(a) * R)] if np.linalg.norm(q) > 474 and not (y < 330 and math.sin(a) < -0.72)]
    tube(w, [P(0, 640, 0), P(0, 760, 60), P(0, 840, 260), P(0, 800, 520), P(0, 560, 740), P(0, 100, 830), P(0, -420, 800), P(0, -640, 740)], [60, 44, 42, 42, 42, 42, 46, 70], LAMP, "it was his lamp and he was up all night", 8, 70, lambda t, k: W.BLUE if k % 5 == 0 else LAMP)
    # that is him, he is writing, and that is his book, it has got pictures in it
    TY = -540; c = P(0, TY - 60, -470 + 0); f = W.unit(P(0, 0, -1)); PH = "he had never been there, he had got a guide book"
    q0 = P(-190, TY - 40, -690); man(w, q0, UP, W.unit(P(0.6, 0, 0.35)), LETTER, 1.8, ((1.0, 1.3), (1.0, 1.5)), 0.1, part=PH); hd(q0 + UP * 353, 52, W.unit(P(0.6, -0.2, 0.35)), W.BLUE, MASKS, PH, False); [fill(w, q0 + UP * 353 + W.unit(P(0.6, -0.2, 0.35)) * 56 + P(-0.35, 0, 0.6) * e * 36, W.unit(P(0.6, -0.2, 0.35)), UP, (34, 13, 28), LAMP, PH, 446, 1130) for e in (-1, 1)]
    for e in (-1, 1): [fill(w, P(130 + e * (30 + 56 * i), TY + 16 + 10 * i, -690 + 62 * (j_ - 1)), W.unit(P(-e * 0.24, 1, 0)), X, (56, 15, 52), W.BLUE if (i + j_) % 2 else LAMP, PH, 446, 1130) for i in range(2) for j_ in range(3)]
    # and that is the letter and it is all fibs, and it goes right off the desk
    for m in range(24):
        a = -2.2 + 0.19 * m; R = 660 + 6 * m; y = TY + 60 + 26 * m + 34 * math.sin(m * 0.8); d = P(math.cos(a), 0, math.sin(a)); T = P(-d[2], 0, d[0]); [fill(w, d * R + UP * (y + 58 * (i - 1)), W.unit(-d + UP * 0.2 * math.cos(m * 0.8)), W.unit(T + UP * (26 + 27 * math.cos(m * 0.8)) / 126), (52, 12, 116), W.BLUE if i == 1 else LETTER, "he wrote it all down and none of it was true", 446, 1130) for i in range(3) if 480 < np.linalg.norm(d * R + UP * (y + 58 * (i - 1))) < 1090]
    # there they are, that is all of his friends, and they are only faces, there is nobody behind them
    for i in range(27):
        t = (i + 0.5) / 27; a = i * W.GOLDEN; yy = -0.38 + 1.15 * t; d = P(math.cos(a) * math.sqrt(max(0, 1 - yy * yy)), yy, math.sin(a) * math.sqrt(max(0, 1 - yy * yy)))
        c = d * 985
        if abs(d[0]) < 0.2 and d[2] < 0 and yy < 0.5: c = c + X * 200 * (1 if i % 2 else -1); c = c * (985 / np.linalg.norm(c)); d = c / 985
        n_ = -d if i % 2 else -d; s_ = W.unit(np.cross(UP, n_)); u = np.cross(n_, s_); C = MASKS; part = "he had got twenty seven friends and he had made them all up"
        for (x, y, sx, sy) in [(-44, 40, 40, 34), (44, 40, 40, 34), (0, 40, 30, 34), (-62, 4, 30, 34), (0, 4, 30, 34), (62, 4, 30, 34), (-42, -34, 40, 34), (0, -34, 36, 34), (42, -34, 40, 34), (-26, -68, 44, 28), (26, -68, 44, 28)]:
            fill(w, c + s_ * x + u * y - n_ * 0.0016 * (x * x + y * y), W.unit(n_ + s_ * x * 0.006), u, (sx, 13, sy), W.BLUE if (x == 0 and y == -34) else C, part, 446, 1130)
        if i % 3 == 0: [fill(w, c + u * (78 + 24 * g), n_, s_, (24, 21, 110 - 50 * g), LAMP if g else W.BLUE, part, 446, 1130) for g in range(2)]
        elif i % 3 == 1: [fill(w, c + s_ * e * 24 - u * 48 + n_ * 14, n_, W.unit(s_ * e + u * 0.2), (17, 15, 40), LETTER, part, 446, 1130) for e in (-1, 1)]
        else: [fill(w, c + s_ * e * 88 + u * (20 - 40 * g), n_, u, (24, 17, 36), LETTER, part, 446, 1130) for e in (-1, 1) for g in range(2)]
    # that is his desk, and there are his two medals, he had got one from each of them
    for r in range(9): R = 60 + 88 * r; k = max(6, round(math.tau * R / 94)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (82, 13, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 7 == 0 else MASKS if r == 8 else LAMP if r % 2 else LETTER, "and that is his desk in Lisbon", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, TY - 74, math.sin(a) * R)] if np.linalg.norm(q) < 1105]
    for e in (-1, 1): c = P(430 + 74 * e, TY + 130, -520); [fill(w, c + P(0, 92 - 52 * j_, 0), -Z, UP, (42, 13, 48), W.BLUE if j_ == 1 else (MASKS if e < 0 else LETTER), "he got a medal off both of them", 446, 1130) for j_ in range(2)]; [fill(w, c + (X * math.cos(b) + UP * math.sin(b)) * 42 - UP * 52, -Z, X * math.cos(b) + UP * math.sin(b), (34 if e > 0 else 24, 17, 52), LAMP if n % 2 else W.BLUE, "he got a medal off both of them", 446, 1130) for n in range(8 if e > 0 else 4) for b in [math.tau * n / (8 if e > 0 else 4)]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had never been there, he had got a guide book", "he had got twenty seven friends and he had made them all up", "he got a medal off both of them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lamp": eye([0, 150, -1950], [0, -20, 0], 70),
    "him": eye([250, -100, -1850], [-60, -420, -680], 40),
    "friends": eye([-1250, 600, -1450], [0, 40, 0], 60),
}
PARTS = {"nucleus": "Candles", "membrane": "Festmasks", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mola", "Time", 2), ("Aurelia", "Space", 4), ("SpiderCrab", "Charge", 4), ("Cyanea", "Mass", 4), ("AngelShark", "Time", 4))]
HIVES = []
