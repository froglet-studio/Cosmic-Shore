"""There are a great many dots and one of them has moved.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heblinkedoneandthenheblinkedtheotherone"
SEED = 3730
NAME = "He Went to the Pictures Afterwards Because It Was Cloudy"
DESCRIPTION = "He was off a farm, and he had made a telescope out of a bit of his dad's car and a cream machine, and the hail had got the wheat. So he wrote to them, and he sent his drawings, and they gave him a job. And there was a planet missing. And everybody was sure that it was out there, and nobody had time to look. So he had to look. And you took a photograph of a bit of the sky. And six days later you took another one of the same bit. And you put them in a machine, and you looked down it, and it showed you one and then the other one, tick, tick. And there were four hundred thousand stars on some of them. And they all kept still. Because a star does not move, and a planet does. And he did it all day, and he had a coat on because it was not heated. And he did it for ten months. And it was a Tuesday, and it was after his dinner. And there was a little dot. And it jumped. And it jumped back. And he said, that's it. And he went down the corridor, and he put his tie straight, and he knocked. And they all came and they looked, and nobody spoke. And that night he could not look for it because it was cloudy, so he went to the pictures. And a girl of eleven thought of what to call it, at breakfast. And they have said since that it is not one. And he is on his way there, some of him, in a tin."
SUBJECT = "Clyde Tombaugh discovering Pluto at Lowell Observatory in February 1930 with the blink comparator."
ORIGIN = {
    "maker": "a farm boy who drew what he saw",
    "today": "ten months of it, and it is a Tuesday",
    "needs": "somebody to say what you call it",
}
SKY, PLATES, HIM = W.TEAMS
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
    # there were two of them and they were the same, except for one dot
    import random; rr_ = random.Random(1930); dots = [(rr_.uniform(-280, 280), rr_.uniform(-215, 215), rr_.choice((15, 19, 24, 34))) for _ in range(150)]; keep = []
    for x, y, r_ in dots:
        if all(math.hypot(x - a, y - b) > r_ + c_ + 16 for a, b, c_ in keep) and math.hypot(x - 60, y - 40) > 100 and math.hypot(x + 90, y + 20) > 100: keep.append((x, y, r_))
    for e in (-1, 1):
        c = P(560 * e, 190, -180); n_ = W.unit(P(-0.42 * e, -0.1, -1)); s_ = W.unit(np.cross(UP, n_)); s_ = s_ if s_[0] > 0 else -s_; u = np.cross(n_, s_); u = u if u[1] > 0 else -u
        for i in range(-4, 5): [fill(w, c + s_ * 72 * i + u * 72 * j_ - n_ * 40, n_, u, (68, 11, 68), W.BLUE if (i * 5 + j_ * 3) % 11 == 0 else PLATES, "a photograph of a bit of the sky", 446, 1130) for j_ in range(-3, 4)]
        for x, y, r_ in keep: fill(w, c + s_ * x + u * y + n_ * 14, n_, u, (r_ * 1.7, 15, r_ * 1.7), W.BLUE if r_ > 20 else SKY, "all the stars kept still", 446, 1130)
        for x, y in ((-335, 0), (335, 0)): [fill(w, c + s_ * x + u * 74 * j_, n_, u, (40, 34, 70), HIM, "a photograph of a bit of the sky", 446, 1130) for j_ in range(-3, 4)]
        for y in (-262, 262): [fill(w, c + u * y + s_ * 74 * i, n_, s_, (40, 34, 70), HIM, "a photograph of a bit of the sky", 446, 1130) for i in range(-4, 5)]
        x, y = (-90, -20) if e < 0 else (60, 40); q = c + s_ * x + u * y + n_ * 40; ball(q, 44, HIM, "one of them has moved", 21, 11); [fill(w, q + (s_ * math.cos(v) + u * math.sin(v)) * 82, n_, -s_ * math.sin(v) + u * math.cos(v), (18, 13, 36), W.BLUE, "one of them has moved", 446, 1130) for v in np.linspace(0, math.tau, 12, endpoint=False)]
    # you looked down it and it showed you one and then the other one, tick, tick
    c = P(0, -430, -560); [fill(w, c + P(74 * i, -90, 74 * j_), UP, X, (70, 18, 70), W.BLUE if (i + j_) % 4 == 0 else SKY, "tick and then tick", 446, 1130) for i in range(-3, 4) for j_ in range(-1, 2)]
    for e in (-1, 1): tube(w, [c + P(250 * e, -70, 0), c + P(250 * e, 60, 0), c + P(130 * e, 110, 0), c + P(40 * e, 110, -40)], [44, 40, 34, 28], SKY, "tick and then tick", 9, 44, lambda t, k: W.BLUE if 0.4 < t < 0.5 else SKY); disc(c + P(250 * e, -72, -4), UP, 74, W.BLUE, "tick and then tick", 30, 12); tube(w, [c + P(560 * e * 0.85, 340, 130), c + P(330 * e, 150, 40)], [16, 12], W.BLUE, "tick and then tick", 6, 50)
    # he had his coat on because it was not heated
    b = P(20, -850, -430); 
    f = P(0, 0, -1); q = P(330, -770, -640); g = W.unit(P(-0.75, 0, 0.2)); man(w, q, UP, g, HIM, 2.0, ((1.3, 2.4), (0.8, 1.2)), 0.0, part="he had his coat on"); hd(q + UP * 392, 68, W.unit(g - Z * 0.4), W.BLUE, HIM, "he had his coat on"); s_ = np.cross(UP, g)
    for m in range(5): R = 78 + 13 * m; [fill(w, q + UP * (260 - 44 * m) + (g * math.cos(v) + s_ * math.sin(v)) * R, g * math.cos(v) + s_ * math.sin(v), UP, (math.tau * R / 9 * 0.9, 12, 41), W.BLUE if abs(v) < 0.1 else HIM, "he had his coat on", 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False)]
    # there was a planet missing, and it goes round a long way out, and on a slant
    tl = W.unit(P(0.32, 1, -0.25)); a_, b_ = W.tangent_pair(tl)
    for n in range(80):
        v = math.tau * n / 80; o = a_ * math.cos(v) + b_ * math.sin(v); t = -a_ * math.sin(v) + b_ * math.cos(v); R = 960
        if n % 5 != 4: [fill(w, o * (R + 40 * (j_ - 0.5)), tl, t, (34, 11, 70), W.BLUE if j_ else SKY, "it goes round a long way out", 446, 1130) for j_ in (0, 1)]
    v = math.radians(150); pl = max(((a_ * math.cos(z) + b_ * math.sin(z)) * 940 for z in np.linspace(0, math.tau, 60)), key=lambda p: p[1] - 0.6 * p[2]); ball(pl, 104, HIM, "there was a planet missing", 38, 13, lambda q: W.BLUE if (q[0] + 0.25) ** 2 + (q[1] + 0.1) ** 2 < 0.22 and q[2] < 0 else HIM); ball(pl + P(190, 40, -30), 48, W.BLUE, "there was a planet missing", 26, 11)
    # he was off a farm and he had made a telescope out of a cream machine, and the hail had got the wheat
    for r in range(5):
        R = 560 + 96 * r; k = round(math.tau * R / 96)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, -800 + 60 * (r == 0) * 0, math.sin(a) * R)
            if np.linalg.norm(q) > 1110 or (abs(q[0]) < 440 and q[2] < -380): continue
            d = W.unit(UP + 0.35 * P(math.sin(7 * a), 0, math.cos(5 * a + r))); fill(w, q + d * 60, P(math.cos(a), 0, math.sin(a)), d, (15, 12, 110), W.BLUE if n % 5 == 0 else PLATES, "the hail had got the wheat", 446, 1130); fill(w, q + d * 140, P(math.cos(a), 0, math.sin(a)), d, (30, 18, 44), PLATES if n % 3 else HIM, "the hail had got the wheat", 446, 1130)
    A = P(-560, -640, 330); d = W.unit(P(-0.35, 1, 0.35)); tube(w, [A, A + d * 250, A + d * 560], [66, 66, 78], SKY, "he had made a telescope", 11, 58, lambda t, k: W.BLUE if k % 4 == 0 else SKY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one of them has moved", "he had his coat on", "tick and then tick", "there was a planet missing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "plates": eye([300, 150, -1700], [-520, 180, -200], 48),
    "him": eye([-350, -150, -1650], [160, -480, -550], 54),
    "planet": eye([200, 350, -1600], [-780, 60, -400], 56),
}
PARTS = {"nucleus": "Clocks", "membrane": "Planets", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Nightjar", "Space", 3), ("Chauliodus", "Mass", 4), ("Bathypterois", "Time", 4), ("Tomopteris", "Charge", 4), ("Tipula", "Space", 4))]
HIVES = []
