"""A dot got up and it went for a walk.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasadotandithadnotgotanywheretobe"
SEED = 3711
NAME = "It Went Out for a Walk and It Did Not Want Anything"
DESCRIPTION = "There was a man who drew, and he said that a line is a dot that has gone for a walk. And it does not want anything. It is only out. And it went along by itself for a bit, and it went up and it went over. And then it met another line, and that one had got a dog with it, and it could not keep still, and it went round and round the first one all the way down the road. And they came to a river, and it was all little waves, and there was a boat. And there was a field, and somebody had ploughed it. And there was a bit of fog. And they met a man with a basket, and there was a child with very curly hair, and then it got dark, and there was lightning, and there were some stars. And they were nearly home. And it was the same line the whole time, and he had not once taken the pencil off. And his cat walked across it when it was wet, and there was a foot in the corner, and he said, leave it, some very clever people will wonder one day how I did that. And it went home, and it went in, and it shut the door. And it was a dot again."
SUBJECT = "Paul Klee's line that goes for a walk, from the Pedagogical Sketchbook, an active line meeting other lines."
ORIGIN = {
    "maker": "a dot, which had not got anywhere to be",
    "today": "the same line the whole time",
    "needs": "a cat, to walk across it while it is wet",
}
FRIEND, LINE, FIELD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is one line, and it goes three times round and it goes up and it goes over, and he did not once take the pencil off
    def way(t):
        a = math.radians(-118) + math.tau * 2.9 * t; R = 800 + 90 * math.sin(math.tau * 4.3 * t); y = -560 + 1080 * t + 95 * math.sin(math.tau * 7.2 * t); k = min(1.0, 1040 / math.sqrt(R * R + y * y)); return P(math.cos(a) * R * k, y * k, math.sin(a) * R * k)
    M_ = 270; pts = [way(m / M_) for m in range(M_ + 1)]
    for m in range(M_):
        A, B = pts[m], pts[m + 1]; d = W.unit(B - A); L = np.linalg.norm(B - A); n1 = W.unit(np.cross(d, UP)); n2 = np.cross(n1, d)
        for v in range(5): o = n1 * math.cos(math.tau * v / 5) + n2 * math.sin(math.tau * v / 5); fill(w, (A + B) / 2 + o * 27, o, d, (32, 11, L * 0.94), W.BLUE if m % 12 == 0 else LINE, "it was the same line the whole time", 446, 1130)
    # it met another one that had got a dog with it, and that one could not keep still
    last = None
    for m in range(330):
        t = 0.16 + 0.44 * m / 330; A = way(t); d = W.unit(way(t + 0.002) - A); n1 = W.unit(np.cross(d, UP)); n2 = np.cross(n1, d); v = m * 0.42; q = A + (n1 * math.cos(v) + n2 * math.sin(v)) * (92 + 14 * math.sin(m * 0.11))
        if last is not None: rod(last, q, 15, FRIEND, "it went round and round the first one all the way down the road", 60, 0)
        last = q
    # there was a dot, and this is where it got up; and this is the house, and it went in
    ball(way(0) - UP * 6, 82, LINE, "a dot got up", 26, 12); ball(way(0) - UP * 6 + P(0, 150, 0), 22, W.BLUE, "a dot got up", 14, 9)
    c = way(1.0) + UP * 10; c = c * min(1, 960 / np.linalg.norm(c)); o = W.unit(P(-c[0], 0, -c[2]))
    t_ = np.cross(UP, o)
    for i in range(-2, 3): [fill(w, c + t_ * 46 * i + UP * (46 * j_ - 60), o, UP, (43, 13, 43), W.BLUE if i == 0 and j_ < 2 else FRIEND, "it went in and it shut the door", 446, 1130) for j_ in range(4)]
    for e in (-1, 1): [fill(w, c + t_ * (112 - 40 * m) * e + UP * (128 + 34 * m), o, W.unit(UP - t_ * e), (50, 13, 46), LINE, "it went in and it shut the door", 446, 1130) for m in range(3)]
    # they came to a river and it was all little waves, and there was a boat
    for r in range(4):
        R = 520 + 74 * r
        for n in range(40): a = math.radians(20 + 150 * n / 39); y = -330 + 26 * math.sin(n * 1.1 + r); fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(UP + P(-math.sin(a), 0, math.cos(a)) * -0.42 * math.cos(n * 1.1 + r)), P(-math.sin(a), 0, math.cos(a)), (58, 10, math.radians(150 / 39) * R * 0.92), W.BLUE if (n + r) % 4 == 0 else FIELD, "a river and it was all little waves", 446, 1130)
    c = P(150, -250, 640); tube(w, [c - X * 150 + UP * 40, c - X * 70, c + X * 70, c + X * 150 + UP * 40], [16, 50, 50, 16], FRIEND, "there was a boat", 9, 42); rod(c + UP * 40, c + UP * 270, 14, W.BLUE, "there was a boat", 50, 0); [fill(w, c + X * (22 + 26 * i) + UP * (240 - 48 * j_), Z, UP, (25, 9, 45), LINE if (i + j_) % 2 else W.BLUE, "there was a boat", 446, 1130) for j_ in range(4) for i in range(j_ + 1)]
    # somebody had ploughed it
    for r in range(6):
        for n in range(24): a = math.radians(-168 + 96 * n / 23); R = 540 + 78 * r; fill(w, P(math.cos(a) * R, -640 + 22 * r + 24 * math.sin(3 * a), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (44, 24, math.radians(96 / 23) * R * 0.90), FIELD if r % 2 else W.BLUE if n % 5 == 0 else FIELD, "somebody had ploughed it", 446, 1130)
    # there was lightning and there were some stars
    z_ = [P(-560, 820, 330), P(-480, 640, 330), P(-590, 610, 330), P(-470, 380, 330)]; [rod(z_[m], z_[m + 1], 34, FRIEND, "there was lightning and there were some stars", 46, 0) for m in range(3)]
    for n in range(11):
        a = math.radians(10 + 34 * n); c = P(math.cos(a) * 420, 850 - 40 * (n % 3), math.sin(a) * 420)
        for m in range(4): v = math.pi * m / 4; d = X * math.cos(v) + UP * math.sin(v); rod(c - d * 40, c + d * 40, 11, FIELD if n % 2 else W.BLUE, "there was lightning and there were some stars", 80, 0)
    # and there is a foot in the corner
    c = P(560, -700, -420); n_ = W.unit(-c); a1, a2 = W.tangent_pair(n_); disc(c, n_, 74, FRIEND, "his cat walked across it when it was wet", 26, 13); [disc(c + (a1 * math.cos(v) + a2 * math.sin(v)) * 132, n_, 34, FRIEND, "his cat walked across it when it was wet", 17, 13) for v in (0.5, 1.2, 1.9, 2.6)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a dot got up", "it went in and it shut the door", "his cat walked across it when it was wet", "there was a boat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "walk": eye([100, 200, -2150], [0, 0, 0], 72),
    "dot": eye([-900, -500, -1500], [-200, -300, -300], 66),
    "home": eye([700, 900, -1300], [0, 150, 0], 78),
}
PARTS = {"nucleus": "Molecule", "membrane": "Knotwork", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Space", 4), ("Pagurus", "Mass", 4), ("EagleRay", "Charge", 2), ("Flounder", "Time", 4), ("Albatross", "Space", 2))]
HIVES = []
