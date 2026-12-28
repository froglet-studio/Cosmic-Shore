"""They are doing a dance, and the people who are watching are having a fight.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "amanhadhishatpusheddownoverhiseyes"
SEED = 3761
NAME = "They Were Only Stamping and Somebody Shouted for a Doctor"
DESCRIPTION = "It was a new theatre, and it was a hot night, and they had all got their best things on. And there was one of the ones with a very high voice, and it was a bassoon, and it was all on its own. And somebody laughed. And then the curtain went up. And there were some girls, and they had got long plaits, and their feet were pointing in. And they put their faces on their hands, like that. And somebody shouted, a doctor. And somebody shouted, a dentist. And somebody shouted, two dentists. And a lady stood up in her box, and her crown was crooked, and she said that nobody had ever made a fool of her before. And a man hit another man with his stick, and he did it in time to the music, and he did not know that he was. And the other man did not notice for quite a long time. And they threw things at the band. And the band kept playing. And the man who was in charge of the lights turned them on, and off, and on. And the man who had made up the dance was at the side, and he was standing on a chair, and he was shouting out the numbers in Russian, because they could not hear the music. And the man who had made up the music was holding on to his coat so that he would not fall off. And afterwards they went and had their supper. And the man who had paid for it all said, that is exactly what I wanted. And now they do it for children, and there are dinosaurs in it."
SUBJECT = "The first night of Stravinsky's Rite of Spring with Nijinsky's dances at the Theatre des Champs-Elysees in Paris, 1913."
ORIGIN = {
    "maker": "a man who had dreamed about a girl who danced until she dropped",
    "today": "the curtain has gone up, and somebody has shouted",
    "needs": "two dentists",
}
GIRLS, FIGHT, HALL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # there were some girls with long plaits, and their feet were pointing in, and they stamp in a ring round the middle one
    disc(P(0, -560, 0), UP, 700, HALL, "the curtain went up", 104, 9, lambda t: W.BLUE if int(t * 7) % 3 == 1 else HALL)
    for n in range(12):
        if n in (8, 9): continue
        a = math.tau * (n + 0.5) / 12; o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); b = o * 610 + UP * (-535 + (46 if n % 2 else 0)); g = o; C_ = GIRLS
        for m in range(6): q = b + UP * (66 + 30 * m); rr = (78, 68, 57, 46, 42, 46)[m]; [fill(w, q + P(math.cos(v), 0, math.sin(v)) * rr, W.unit(P(math.cos(v), 0.3, math.sin(v))), UP, (math.tau * rr / 9 * 0.86, 10, 27), FIGHT if m == 0 and i % 2 else W.BLUE if m in (1, 4) and i % 3 == 0 else C_, "some girls and they had got long plaits", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 9, endpoint=False) + a)]
        for e in (-1, 1): tube(w, [b + t * 34 * e + UP * 44, b + t * 30 * e], [17, 15], W.BLUE, "their feet were pointing in", 6, 28); fill(w, b + t * 22 * e + o * 26 - UP * 8, UP, W.unit(o - t * e * 0.8), (30, 16, 62), FIGHT, "their feet were pointing in", 446, 1130)
        h = b + UP * 292 + t * 16; hd(h, 42, g, W.BLUE, C_, "some girls and they had got long plaits")
        for e in (-1, 1): s0 = b + UP * 236 + t * 46 * e; el = s0 + o * 56 + t * 36 * e - UP * 10; ha = h + t * 34 * 1 + o * 40 - UP * (26 + 10 * e); tube(w, [s0, el, ha], [14, 12, 11], C_, "they put their faces on their hands like that", 6, 36); tube(w, [h + t * 40 * e - UP * 10, h + t * 58 * e - UP * 84 + o * 20, h + t * 60 * e - UP * 176 + o * 34], [12, 11, 8], FIGHT, "some girls and they had got long plaits", 6, 28, lambda t_, k: W.BLUE if k % 3 == 2 else FIGHT)
        fill(w, h + UP * 40, W.unit(UP + o * 0.4), t, (78, 12, 40), FIGHT, "some girls and they had got long plaits", 446, 1130)
    # a man hit another man with his stick, and he did it in time to the music
    def gent(c, f, k_, arms, C_, hat=True): man(w, c, UP, f, C_, k_, arms, 0.5, part="a man hit another man with his stick"); h = c + UP * 196 * k_; hd(h, 34 * k_, f, W.BLUE, C_, "a man hit another man with his stick"); (disc(h + UP * 27 * k_, UP, 50 * k_, HALL, "a man hit another man with his stick", 26, 9), tube(w, [h + UP * 32 * k_, h + UP * 84 * k_], [31 * k_, 34 * k_], HALL, "a man hit another man with his stick", 8, 30, lambda t, k: W.BLUE if k == 0 else HALL)) if hat else None; return h
    a_ = P(-170, -740, -710); b_ = P(150, -740, -720); h = gent(a_, X, 1.35, ((1.0, 2.7), (0.9, 1.3)), FIGHT, False); gent(b_, -X, 1.35, ((0.8, 0.9), (0.6, 0.6)), FIGHT); hh = a_ + UP * 300 + X * 60; rod(hh, hh + W.unit(P(1, 0.12, 0)) * 220, 14, W.BLUE, "a man hit another man with his stick", 46)
    # it was a new theatre, and there were boxes, and a lady stood up in hers
    for r in range(3):
        y = -330 + 330 * r; R = 960 - 26 * r * r
        for e in (-1, 1):
            for n in range(9):
                a = math.radians(-90 + e * (38 + 11 * n)); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); L = math.radians(11) * R
                q = o * R + UP * y
                if np.linalg.norm(q + UP * 40) > 1090: continue
                [fill(w, q + UP * (34 * m) - o * (12 * m % 24), -o, t, (31, 8, L * 0.92), W.BLUE if m == 1 and n % 2 else HALL, "it was a new theatre", 446, 1130) for m in range(3)]
                if n % 2 == 0: hq = q + UP * 176 + o * 14; tube(w, [q + UP * 100 + o * 20, q + UP * 146 + o * 16], [32, 26], (GIRLS, FIGHT)[(n // 2 + r) % 2], "a doctor and somebody shouted a dentist", 7, 34); ball(hq, 27, W.BLUE, "a doctor and somebody shouted a dentist", 14, 8); [fill(w, q + UP * 150 + t * 40 * z, -o, W.unit(UP + t * z * 0.5), (14, 11, 70), (GIRLS, FIGHT)[(n // 2 + r) % 2], "a doctor and somebody shouted a dentist", 446, 1130) for z in (-1, 1)]
    # they threw things at the band
    for n in range(26): v = math.tau * ((n * 0.618) % 1); q = P(560 * math.cos(v), -420 + 760 * ((n * 0.7549) % 1), -640 + 300 * ((n * 0.5698) % 1)); (ball(q, 19, (FIGHT, W.BLUE, GIRLS)[n % 3], "they threw things at the band", 11, 8) if 480 < np.linalg.norm(q) < 1080 and abs(q[0]) > 260 else None)
    # he was standing on a chair and shouting out the numbers in Russian
    c = P(520, -780, -470); fill(w, c + UP * 74, UP, X, (92, 14, 92), HALL, "he was standing on a chair", 446, 1130); [rod(c + P(38 * i, 66, 38 * j_), c + P(42 * i, 0, 42 * j_), 10, HALL, "he was standing on a chair", 40) for i in (-1, 1) for j_ in (-1, 1)]; g = W.unit(P(-0.6, 0, -0.8)); h = gent(c + UP * 84, g, 1.2, ((0.7, 2.8), (0.7, 2.8)), GIRLS, False)
    # one of the ones with a very high voice, and it was a bassoon
    q = P(-600, -760, -480); tube(w, [q, q + UP * 160 + X * 20, q + UP * 420 + X * 80], [28, 24, 18], FIGHT, "it was a bassoon all on its own", 8, 40, lambda t, k: W.BLUE if k % 3 == 1 else FIGHT); tube(w, [q + UP * 250 + X * 46, q + UP * 300 + X * 100 - Z * 20, q + UP * 270 + X * 150 - Z * 40], [6, 6, 6], W.BLUE, "it was a bassoon all on its own", 4, 26)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "some girls and they had got long plaits", "a man hit another man with his stick", "he was standing on a chair", "it was a bassoon all on its own")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "girls": eye([0, 0, -1650], [0, -330, -560], 50),
    "sticks": eye([-50, -400, -1600], [0, -580, -700], 44),
    "boxes": eye([500, 200, -1700], [-600, -60, -100], 56),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Gaslights", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Flytrap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Time", 4), ("ViolinBeetle", "Charge", 4), ("Corythosaurus", "Mass", 2), ("Opisthocomus", "Space", 4), ("Carnotaurus", "Time", 2))]
HIVES = []
