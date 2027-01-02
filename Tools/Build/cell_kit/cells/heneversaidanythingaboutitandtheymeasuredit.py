"""Wait for it, it is coming, it is his birthday.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heneversaidanythingaboutitandtheymeasuredit"
SEED = 3922
NAME = "The Sun Comes All the Way Through and It Is His Birthday"
DESCRIPTION = "It is a tunnel and it is nearly two miles and it is dead straight. And they said that it was monstrous, and that it would be so noisy that nobody would go in it twice. And there was a hundred men who were killed. And they dug it from both ends and from the middle, and they met, and they were only an inch out. And he was a little man with a very tall hat. And they say that once a year the sun comes up at one end and it shines all the way through and out at the other. And it is on his birthday. And he had never told anybody. And they stopped all the trains to have a look. And it is nearly true. And some people say that it was his sister's birthday, and he had two of them."
SUBJECT = "Isambard Kingdom Brunel's Box Tunnel, Great Western Railway, 1841, sunrise shining through on his birthday 9 April"
ORIGIN = {
    "maker": "a man on a ladder with a watch, it is ten past seven",
    "today": "I am not saying anything about it, you will see",
    "needs": "a piece of cake, it is his birthday",
}
SUN, HILL, BRICK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a tunnel and it is dead straight, and the core is the sun and it has come right in the end of it
    for i in range(19):
        z = -930 + 103 * i; R = 505; k = 30
        for n in range(k):
            b = math.radians(-32 + 244 * (n + 0.5 * (i % 2)) / k); q = P(R * math.cos(b), -60 + R * math.sin(b) * 1.05, z)
            if not 474 < np.linalg.norm(q) < 1095 or (i > 1 and i < 7 and 0.28 < (n / k) < 0.72 and i % 2 == 9): continue
            fill(w, q, W.unit(P(-math.cos(b), -math.sin(b), 0)), Z, (R * math.radians(244 / k) * 0.94, 10, 96), W.BLUE if (2 * n + 5 * i) % 11 == 0 else SUN if (n - i) % 10 == 0 else BRICK, "they went in from both ends and they met", 446, 1130)
    # that is the front of it, and it is ever so grand
    for n in range(27): b = math.radians(-30 + 240 * n / 26); [fill(w, P(math.cos(b) * (555 + 74 * v), -60 + math.sin(b) * (570 + 74 * v), -870), -Z, W.unit(P(math.cos(b), math.sin(b), 0)), (68, 46 if (n + v) % 2 else 34, math.radians(240 / 26) * (555 + 74 * v) * 0.9), W.BLUE if (n + v) % 5 == 0 else HILL, "it had got a very grand front", 446, 1130) for v in range(2) if np.linalg.norm(P(math.cos(b) * (555 + 74 * v), -60 + math.sin(b) * (570 + 74 * v), -870)) < 1115]
    # there is the sun and it goes all the way along
    for n in range(20):
        b = math.tau * n / 20; d = P(math.cos(b), math.sin(b), 0)
        for m in range(6): R = 418 - 26 * m; q = d * R + P(0, 0, -340 - 92 * m); (fill(w, q, W.unit(P(-math.sin(b), math.cos(b), 0)), W.unit(P(-0.27 * math.cos(b), -0.27 * math.sin(b), -1)), (26, 14, 84), W.BLUE if m == 5 else SUN, "it shines all the way through", 446, 1130) if n % 2 == 0 or m < 3 else None) if np.linalg.norm(q) > 466 and q[1] > -300 else None
    # it is a hill, and there are sheep on it
    for r in range(8):
        for n in range(30): a = math.tau * n / 30; ph = 0.52 + 0.14 * r; k = max(6, round(30 * math.cos(ph))); a = math.tau * n / k; q = P(math.cos(a) * math.cos(ph) * 860, 180 + math.sin(ph) * 640, math.sin(a) * math.cos(ph) * 900); (fill(w, q, W.unit(P(math.cos(a) * math.cos(ph), math.sin(ph) * 1.3, math.sin(a) * math.cos(ph))), P(-math.sin(a), 0, math.cos(a)), (112, 16, math.tau * 880 * math.cos(ph) / k * 0.9), W.BLUE if (n + 2 * r) % 7 == 0 else BRICK if (n * 3 + r) % 11 == 0 else HILL, "there is a whole hill on top of it", 446, 1130) if n < k and np.linalg.norm(q) < 1090 and q[2] > -760 else None)
    for i in range(7): a = i * W.GOLDEN; q = P(330 * math.cos(a) * (0.3 + 0.1 * i), 900, 330 * math.sin(a) * (0.3 + 0.1 * i)); q = q * (930 / np.linalg.norm(q)); ball(q, P(50, 34, 36), W.BLUE if i % 2 else SUN, "there is a whole hill on top of it", 24, 12); ball(q + P(54, 14, 0), P(20, 20, 18), BRICK, "there is a whole hill on top of it", 18, 11)
    # that is him, and he is little and he has got a very tall hat
    FY = -520
    for i in range(20): z = -960 + 98 * i; [fill(w, P((j_ - 3.5) * 92, FY, z), UP, Z, (86, 12, 90), W.BLUE if (i + j_) % 5 == 0 else BRICK if j_ in (0, 7) else SUN if j_ in (3, 4) else HILL, "it is nearly two miles and it is dead straight", 446, 1130) for j_ in range(8) if 470 < np.linalg.norm(P((j_ - 3.5) * 92, FY, z)) < 1100]; [fill(w, P(e * 150, FY + 28, z), UP, Z, (22, 24, 90), BRICK if i % 3 else W.BLUE, "it is nearly two miles and it is dead straight", 446, 1130) for e in (-1, 1) if np.linalg.norm(P(150, FY + 28, z)) < 1090]
    c = P(-270, FY + 20, -790); f = W.unit(P(0.55, 0, 0.4)); man(w, c, UP, f, BRICK, 1.3, ((0.5, 0.5), (0.9, 1.0)), 0.2, part="he was a little man with a very tall hat"); hd(c + UP * 255, 40, f, W.BLUE, BRICK, "he was a little man with a very tall hat", False); [fill(w, c + UP * (298 + 36 * m) + P(math.cos(b), 0, math.sin(b)) * (62 if m == 0 else 42), UP if m == 0 else P(math.cos(b), 0, math.sin(b)), P(-math.sin(b), 0, math.cos(b)) if m == 0 else UP, (32, 14, 34), W.BLUE if m == 1 else BRICK, "he was a little man with a very tall hat", 446, 1130) for m in range(5) for b in [math.tau * n / 8 for n in range(8)]]
    for i in range(3): c = P((250, 330, 180)[i], FY + 20, (-800, -680, -650)[i]); f = W.unit(P(-0.3, 0, 1)); man(w, c, UP, f, (HILL, SUN, HILL)[i], 1.35, ((0.9, 2.6), (0.4, 0.5)), 0.1, part="they stopped all the trains to have a look"); hd(c + UP * 265, 40, f, W.BLUE, BRICK, "they stopped all the trains to have a look", i == 1)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it shines all the way through", "he was a little man with a very tall hat", "they stopped all the trains to have a look", "it had got a very grand front")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tunnel": eye([0, 60, -1950], [0, 20, 0], 66),
    "him": eye([250, -150, -1750], [-120, -330, -700], 42),
    "hill": eye([-1300, 1000, -1500], [0, 200, 0], 58),
}
PARTS = {"nucleus": "Lightship", "membrane": "Climbers", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Welwitschia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phrynosoma", "Mass", 4), ("Oryx", "Time", 2), ("Monitor", "Charge", 4), ("Gazelle", "Space", 4), ("Solifuge", "Time", 4))]
HIVES = []
