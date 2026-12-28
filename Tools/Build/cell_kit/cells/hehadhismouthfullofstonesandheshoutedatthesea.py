"""Pardon? No, take them out. Take the stones OUT.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhismouthfullofstonesandheshoutedatthesea"
SEED = 4033
NAME = "He Shaved Half of His Head So That He Would Not Go Out"
DESCRIPTION = "It is a man and he is on the beach and he is shouting at the waves, and he has got stones in his mouth. And he wanted to be good at talking, in front of everybody. And he had a go, and he had a stammer and a tiny voice, and he ran out of breath, and they all laughed at him. And he went home with his cloak over his head. And so he made a room under the ground, and he had a big mirror in it. And he shaved off half of his hair, just the one side, so that he would look too silly to go out. And he stayed in there for months. And he put pebbles in his mouth and he said poems. And he ran up a hill and he talked all the way up. And he had one shoulder that went up and down, and so he hung a sword over it. And he went to the sea because the sea was as loud as people are. And then he went back. And nobody laughed."
SUBJECT = "Demosthenes practises with pebbles in his mouth, shouting at the waves, half shaved head, underground study"
ORIGIN = {
    "maker": "some waves, they are not listening",
    "today": "fremds, romads, coumtrymem, no, wait, spit",
    "needs": "a hat, half a hat, and a towel",
}
MAN, SEA, STONE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is his face, it is ever so big, and the core is his mouth, and it is full of stones, and he is shouting at the sea
    PF = "he had his mouth full of stones and he was saying a poem"; FY = -790
    for r in range(4):
        for n in range(44):
            a = math.tau * (n + 0.5 * (r % 2)) / 44; rx, ry = 500 + 84 * r, 480 + 72 * r; q = P(math.cos(a) * rx, math.sin(a) * ry, -200 + 52 * r + (0 if r else -20))
            if 495 < np.linalg.norm(q) < 1085 and q[1] > -640: fill(w, q, W.unit(P(math.cos(a) * 0.5, math.sin(a) * 0.5, -1)), P(-math.sin(a), math.cos(a), 0), (80, 26 if r == 0 else 14, math.tau * (rx + ry) / 2 / 44 * 0.9), W.BLUE if r == 0 and n % 5 == 0 else STONE if r == 0 else MAN, PF, 446, 1130)
    for e in (-1, 1): ball(P(e * 300, 700, -150), P(110, 84, 40), W.BLUE, PF, 50, 15); ball(P(e * 286, 690, -196), P(42, 46, 22), SEA, PF, 22, 12); [fill(w, P(e * (170 + 72 * g), 812 + 20 * math.sin(math.pi * g / 4), -150), W.unit(P(0, 0.3, -1)), W.unit(P(e, 0.25 - 0.14 * g, 0)), (30, 26, 68), STONE, PF, 446, 1130) for g in range(5)]; ball(P(e * 58, 572, -270), P(50, 40, 40), MAN, PF, 24, 13)
    [fill(w, P((g - 0.5) * 60, 640 + 72 * m, -200 + 18 * m), W.unit(P(0.7 * (2 * g - 1), 0, -1)), UP, (62, 16, 67), MAN, PF, 446, 1130) for g in range(2) for m in range(3)]
    PH = "he shaved off half of his hair and then he had to stay in"
    for i in range(12):
        for m in range(4): x = 40 + 54 * i; q = P(x, 860 + 56 * m - 0.0009 * x * x, -90 + 80 * m); fill(w, q, W.unit(P(0.0012 * x, 1, -0.5)), W.unit(P(0.2 * math.sin(i + m), 0.5, 0.9)), (50, 20, 84), W.BLUE if (i + m) % 5 == 0 else STONE, PH, 446, 1130) if 500 < np.linalg.norm(q) < 1085 else None
    # and those are the stones, they are coming out, and some of them are still in
    for i in range(16): a = math.radians(200 + 140 * ((i * 0.7549) % 1)); R = 500 + 60 * ((i * 0.5698) % 1); q = P(math.cos(a) * R * 0.75, math.sin(a) * R, -330 - 26 * (i % 5)); q = q * max(1, 545 / np.linalg.norm(q)); s_ = 34 + 16 * ((i * 0.318) % 1); ball(q, P(s_ * 1.2, s_ * 0.8, s_), (STONE, W.BLUE, MAN)[i % 3], "those are the stones and he is not allowed to swallow them", 18, 13)
    # that is the sea, it is coming in, it is as loud as people are, and that is him as well, he is on the beach
    PS = "the sea was as loud as people are and so he talked to that"
    for i in range(25):
        for j_ in range(25):
            x, z = (i - 12) * 84, (j_ - 12) * 84; s_ = max(0, min(1, (-z - 90) / 200)); y = FY + 130 * s_ * max(0, math.sin((z + 0.12 * x) / 118)) ** 2 + 24 * s_ * math.sin(x / 90); q = P(x, y, z); sl = 130 * s_ * 2 * max(0, math.sin((z + 0.12 * x) / 118)) * math.cos((z + 0.12 * x) / 118) / 118
            if np.linalg.norm(q) < 1096: n_ = W.unit(P(0, 1, -sl)); fill(w, q, n_, W.unit(P(0, sl, 1)), (79, 13, 79), W.BLUE if y > FY + 95 or (3 * i + 5 * j_) % 19 == 0 else SEA if s_ > 0 else STONE if (i + j_) % 3 else MAN, PS if s_ > 0 else "that is the beach and that is where he got them from", 446, 1130)
    c = P(430, FY + 150, -560); f = W.unit(P(-0.5, 0, -0.9)); ball(P(430, FY + 90, -560), P(150, 70, 130), STONE, PS, 54, 14); man(w, c, UP, f, MAN, 1.7, ((0.7, 1.9), (0.3, 1.9)), 0.2, part=PS); hd(c + UP * 333, 46, W.unit(f + UP * 0.5), W.BLUE, STONE, PS, False); [fill(w, c + UP * (150 - 40 * g) - f * (50 + 12 * g) + X * (j_ - 1) * 44, W.unit(-f + UP * 0.2), UP, (41, 12, 44), W.BLUE if g == 3 else MAN, PS, 446, 1130) for g in range(4) for j_ in range(3)]
    PP = "and then he went back and nobody laughed"
    for i in range(9): a = math.radians(12 + 19.5 * i); c = P(math.cos(a) * 820, FY + 12, math.sin(a) * 820); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (SEA, MAN)[i % 2]; man(w, c, UP, f, C, 1.5, ((0.1, 0.2), (0.4, 0.8)), 0.0, part=PP); hd(c + UP * 294, 41, f, W.BLUE, STONE, PP, i % 3 == 0)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had his mouth full of stones and he was saying a poem", "those are the stones and he is not allowed to swallow them", "the sea was as loud as people are and so he talked to that")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([0, 120, -1950], [0, 60, 0], 88),
    "beach": eye([900, -150, -1700], [260, -560, -450], 50),
    "stones": eye([-350, -350, -1800], [0, -330, -350], 46),
}
PARTS = {"nucleus": "Molecule", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WhaleShark", "Space", 2), ("Physalia", "Time", 4), ("Hymenocera", "Charge", 4), ("Tursiops", "Mass", 2), ("Remora", "Space", 4))]
HIVES = []
