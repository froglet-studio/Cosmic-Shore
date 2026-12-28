"""There are two boats and neither of them is on the top.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theybothwentdownandtheyhadtodoitagainonmonday"
SEED = 3735
NAME = "They Were Both Winning and Then They Were Both Underneath"
DESCRIPTION = "There was a race, and it was two boats, and there were eight in each of them and a little one to shout. And they did it every year, and one lot were in light blue and the other lot were in dark blue, and half of London was for one of them, and it did not know why. And it was a horrible day. And the wind was coming up the river and the river was going down it, and it stood up in lumps. And one boat had been clever, and it had put boards along the sides, and the other one had said, we shall not need that. And they went. And the water came over the front. And the ones at the back were sitting in it. And they kept on rowing, because nobody had said not to. And there was more of it in the boat than there was out of it. And you could see eight heads going along, and sixteen elbows. And then you could see eight hats. And the people on the bridge cheered. And the other ones looked round and they laughed, and then they went down as well. And there were eighteen men standing on the bottom of the river, and it came up to here. And somebody asked who had won. And they went home, and they had a bath, and they came back on the Monday."
SUBJECT = "The Boat Race of 1912, when both the Oxford and the Cambridge crews sank in the Thames and it was rowed again."
ORIGIN = {
    "maker": "eight of them and a little one to shout, twice",
    "today": "they have got as far as the bend",
    "needs": "Monday",
}
LIGHT, DARK, HATS = W.TEAMS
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
    # the wind was coming up the river and the river was going down it, and it stood up in lumps
    for r in range(7):
        R = 470 + 78 * r; k = round(math.tau * R / 98)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; y = 380 + 46 * math.sin(6 * a + r) * math.sin(0.9 * r + 0.6); q = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(q) < 1110 and (n * 3 + r) % 7 > 1: fill(w, q, W.unit(UP + 0.4 * P(math.sin(5 * a), 0, math.cos(4 * a))), P(-math.sin(a), 0, math.cos(a)), (66, 9, 88), W.BLUE if (n + r) % 3 == 0 else LIGHT if (n // 2 + r) % 2 else DARK, "the river stood up in lumps", 446, 1130)
    # there were eight in each of them, and they kept on rowing because nobody had said not to
    def boat(a0, a1, R, y0, y1, C_, part, m_part):
        N = 34
        for n in range(N):
            t = (n + 0.5) / N; a = math.radians(a0 + (a1 - a0) * t); o = P(math.cos(a), 0, math.sin(a)); u = P(-math.sin(a), 0, math.cos(a)); y = y0 + (y1 - y0) * t; wd = 62 * math.sin(math.pi * min(1, max(0, 0.06 + 0.88 * t))) ** 0.5; L = math.radians(abs(a1 - a0) / N) * R * 0.95; sl = W.unit(u * math.radians(a1 - a0) * R + UP * (y1 - y0))
            fill(w, o * R + UP * y, W.unit(UP - sl * (UP @ sl)), sl, (wd * 1.3, 12, L), W.BLUE if n % 6 == 0 else C_, part, 446, 1130)
            for e in (-1, 1): fill(w, o * (R + wd * e) + UP * (y + 30), o * e, sl, (52, 12, L), C_ if n % 9 else W.BLUE, part, 446, 1130)
        for i in range(9):
            t = 0.11 + 0.78 * i / 8; a = math.radians(a0 + (a1 - a0) * t); o = P(math.cos(a), 0, math.sin(a)); u = P(-math.sin(a), 0, math.cos(a)) * (1 if a1 > a0 else -1); b = o * R + UP * (y0 + (y1 - y0) * t + 24)
            tube(w, [b, b + UP * 62 - u * 6, b + UP * 118 - u * 16], [27, 38, 24], W.BLUE if i == 8 else C_, m_part, 8, 34); ball(b + UP * 158 - u * 16, 33, W.BLUE, m_part, 21, 10); fill(w, b + UP * 198 - u * 16, UP, u, (64, 11, 74), HATS, m_part, 446, 1130); ball(b + UP * 212 - u * 16, P(27, 20, 27), HATS, m_part, 19, 9)
            if i < 8:
                e = 1 if i % 2 else -1; rod(b + UP * 86 - u * 20 + o * 30 * e, b + UP * 66 + u * 30 + o * 74 * e, 15, W.BLUE, m_part, 40); A = b + UP * 60 + u * 34 + o * 72 * e; B = A + W.unit(o * e - UP * 0.5 - u * 0.2) * 190; rod(A, B, 10, HATS, "you could see sixteen elbows", 48); fill(w, B + W.unit(B - A) * 34, W.unit(u + UP * 0.3), W.unit(B - A), (32, 10, 64), C_, "you could see sixteen elbows", 446, 1130)
    boat(-168, -14, 660, -230, -430, LIGHT, "the light blue ones went first", "you could see eight hats")
    boat(24, 170, 700, 240, -90, DARK, "the dark blue ones looked round and laughed", "they laughed and then they went down as well")
    # they were standing on the bottom, and it is all mud and things that people have dropped
    for r in range(6): R = 380 + 118 * r; k = round(math.tau * R / 128); [fill(w, P(math.cos(a) * R, -700 + 22 * math.sin(3 * a + r), math.sin(a) * R), W.unit(UP + 0.2 * P(math.cos(5 * a), 0, math.sin(4 * a))), P(-math.sin(a), 0, math.cos(a)), (108, 9, 116), W.BLUE if (n + r) % 4 == 0 else HATS, "the bottom of the river", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 720) < 1110]
    for e in (-1, 1): q = P(330 + 105 * e, -590, -560); [fill(w, q + (X * math.cos(v) + UP * math.sin(v)) * 74, -Z, X * -math.sin(v) + UP * math.cos(v), (15, 14, 32), DARK, "somebody had dropped a bicycle", 446, 1130) for v in np.linspace(0, math.tau, 14, endpoint=False)]; rod(q, P(330, -510, -560), 13, DARK, "somebody had dropped a bicycle", 40); rod(q, q + P(-20 * e, 110, 0), 13, DARK, "somebody had dropped a bicycle", 40)
    # and the bubbles, and nobody knew who had won
    for i in range(46): a = i * W.GOLDEN; t = (i * 0.7549) % 1; R = 540 + 330 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, -520 + 820 * t, math.sin(a) * R); (ball(q, 13 + 15 * t, W.BLUE if i % 2 else LIGHT, "it came up in bubbles", 15, 8) if not (abs(q[0]) < 260 and q[2] < 0) else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you could see eight hats", "you could see sixteen elbows", "they laughed and then they went down as well", "the light blue ones went first")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([-200, 0, -1650], [40, -260, -600], 60),
    "other": eye([500, 150, 1550], [0, 120, 500], 62),
    "under": eye([500, -480, -1300], [-60, 60, 0], 78),
}
PARTS = {"nucleus": "Lightship", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Time", 4), ("Calopteryx", "Mass", 4), ("TreeFrog", "Space", 4), ("Tadpole", "Charge", 4), ("Kingfisher", "Time", 3))]
HIVES = []
