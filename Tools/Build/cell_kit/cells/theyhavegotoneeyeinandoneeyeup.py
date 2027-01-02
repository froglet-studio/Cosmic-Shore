"""It is an island and it is not on anything.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhavegotoneeyeinandoneeyeup"
SEED = 3269
NAME = "They Were So Clever That They Bumped Into Things"
DESCRIPTION = "He thought that it was a cloud. And then it stopped, right over the top of him, and there was a chain let down with a chair on it. And it was an island, and it was flat underneath and shiny, and it could fly. It had got a magnet in the middle, the biggest one in the world, on an axle, in a cave, and if you tipped the magnet the entire island went up, or down, or sideways. And the people on it only thought about sums and music. And they had got one eye that looked in and one eye that looked up. And they thought so hard that they forgot that you were there. So they all had a man with a bag of peas on a stick, and he bopped them on the ear when it was their turn to listen, and on the mouth when it was their turn to talk. And the dinner was cut into triangles. And his suit did not fit, because they had measured him with a telescope. And if a town did not pay, they went and stopped on top of it, so that it did not get any sun. And they were always worried about a comet."
SUBJECT = "Laputa from Gulliver's Travels by Jonathan Swift: the circular flying island with its adamantine flat base steered by a giant pivoting lodestone, terraces and galleries, astronomers with one eye turned inward, flappers with bladders of peas, the hanging chain and chair, hovering over Balnibarbi"
ORIGIN = {
    "maker": "people who were good at sums",
    "today": "they are trying to work out where it is",
    "needs": "one thing that is not a triangle",
}
GOLD, STONE, SKY = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for m in range(8):                                                       # it was flat underneath and shiny
        r = 476 + 72 * m; n = round(math.tau * r / 82)
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * r + UP * (-330 + 0 * m), UP, v, (math.tau * r / n * 0.95, 30, 68), W.BLUE if (i * 2 + m) % 7 == 0 else SKY, "it was flat underneath and shiny", 446, 1130)
    for m in range(5): r = 460 - 80 * m; n = max(5, round(math.tau * r / 82)); [fill(w, P(math.cos(b) * r, -470 - 22 * m, math.sin(b) * r), UP, P(math.cos(b), 0, math.sin(b)), (math.tau * r / n * 0.95, 26, 74), W.BLUE if (j + m) % 5 == 0 else SKY, "it was flat underneath and shiny", 446, 1130) for j, b in enumerate([math.tau * j / n for j in range(n)])]
    for i in range(78): a = math.tau * i / 78; v = P(math.cos(a), 0, math.sin(a)); [fill(w, v * 1010 + UP * (-300 + 50 * g), v, UP, (math.tau * 1010 / 78 * 0.95, 26, 47), W.BLUE if i % 6 == 0 else GOLD if g else SKY, "it was flat underneath and shiny", 446, 1130) for g in (0, 1)]
    for s in range(5):                                                       # it was an island and it could fly
        R = 930 - 104 * s; y0 = -230 + 108 * s
        for i in range(round(math.tau * R / 76)):
            a = math.tau * i / round(math.tau * R / 76); v = P(math.cos(a), 0, math.sin(a)); fr = abs(math.atan2(v[0], -v[2]))
            if fr < 0.74 - 0.05 * s: continue
            for m in range(2): fill(w, v * R + UP * (y0 - 60 + 54 * m), v, UP, (74, 26, 51), W.BLUE if (i + m + s) % 6 == 0 else STONE if s % 2 else GOLD, "it was an island and it could fly", 446, 1130)
            for m in range(2): p = v * (R - 40 - 50 * m) + UP * y0; fill(w, p, UP, v, (70 * (1 - 0.05 * m), 20, 47), W.BLUE if (i * 2 + m) % 9 == 0 else GOLD if s % 2 else STONE, "it was an island and it could fly", 446, 1130)
            if i % 3 == 0: [fill(w, v * (R - 6) + UP * (y0 + 30 + 30 * m), v, UP, (18, 16, 28), W.BLUE if m else SKY, "it was an island and it could fly", 446, 1130) for m in range(2)]
    for m in range(9):                                                       # the king lived at the top
        r = 330 * math.cos(m / 9.4 * math.pi / 2) ** 0.7 + 13; n = max(6, round(math.tau * r / 64)); y = 480 + 52 * m
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); q = v * r + UP * y; fill(w, q, v + UP * (0.1 + 0.16 * m), UP - v * (0.1 + 0.16 * m), (math.tau * r / n * 0.95, 22, 56), W.BLUE if (i % 4 == 0 and m % 2 == 0) else GOLD if m > 2 else STONE, "they only thought about sums and music", 446, 1130)
    for (a, k) in ((0.3, 5), (1.25, 7), (2.1, 6), (2.9, 5), (-0.35, 4), (3.6, 4)):
        c = P(math.cos(a) * 700, 60, math.sin(a) * 640)
        for m in range(k): [fill(w, c + P(math.cos(b), 0, math.sin(b)) * 48 + UP * 56 * m, P(math.cos(b), 0, math.sin(b)), UP, (46, 18, 54), W.BLUE if m == k - 1 or (m + j) % 7 == 0 else STONE, "they only thought about sums and music", 446, 1130) for j, b in enumerate([math.tau * j / 6 for j in range(6)])]
        ball(c + UP * (56 * k + 26), 50, GOLD, "they only thought about sums and music", 28, 14, keep=lambda q: q[1] > -0.3)
    d = W.unit(P(0.92, 0.38, 0.0))                                           # it had got a magnet in the middle, on an axle
    for e in (-1, 1):
        for m in range(8):
            r = 104 - 9 * m; c = d * e * (480 + 50 * m) + Z * -190; [fill(w, c + (np.cross(d, Z) * math.sin(b) - Z * math.cos(b)) * r, np.cross(d, Z) * math.sin(b) - Z * math.cos(b), d, (math.tau * r / 9 * 0.95, 24, 47), W.BLUE if m == 2 else GOLD if e > 0 else SKY, "it had got a magnet in the middle and it was the biggest one in the world", 446, 1130) for b in [math.tau * j / 9 for j in range(9)]]
        fill(w, d * e * 890 - Z * 190, d * e, UP, (52, 26, 52), W.BLUE, "it had got a magnet in the middle and it was the biggest one in the world", 446, 1130)
    for i in range(36): a = math.tau * i / 36; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 476 - Z * 200, v, P(-v[1], v[0], 0), (90, 26, 80), W.BLUE if i % 4 == 0 else STONE, "it had got a magnet in the middle and it was the biggest one in the world", 446, 1130)
    for i in range(17):                                                      # and there was a chain let down with a chair on it
        p = P(330, -380 - 30 * i, -560); fill(w, p, X if i % 2 else Z, UP, (28, 14, 34), W.BLUE if i % 3 == 0 else GOLD, "there was a chain let down with a chair on it", 446, 1130) if i < 12 else None
    ch = P(330, -790, -560); [fill(w, ch + P(40 * i, 0, 40 * k), UP, X, (38, 20, 38), GOLD, "there was a chain let down with a chair on it", 446, 1130) for i in (-1, 0, 1) for k in (-1, 0, 1)]; [fill(w, ch + P(40 * i, 46 + 44 * m, 62), Z, UP, (38, 16, 42), W.BLUE if m else GOLD, "there was a chain let down with a chair on it", 446, 1130) for i in (-1, 0, 1) for m in range(3)]; sit(w, ch + UP * 14, -Z, STONE, 1.2, ((1.4, 0.5), (0.6, 0.8)), "he thought that it was a cloud")
    for n in range(5):                                                       # one eye that looked in and one eye that looked up
        a = -math.pi / 2 + (-0.62, -0.38, 0.30, 0.52, 0.72)[n]; c = P(math.cos(a) * 840, -290, math.sin(a) * 840); f = W.unit(P(math.sin(a) * (1 if n % 2 else -1), 0, -math.cos(a) * (1 if n % 2 else -1)) + P(0, 0, -0.7)); man(w, c, UP, f, SKY if n % 2 else GOLD, 1.15, ((0.5, 1.5), (0.5, 1.5)) if n % 2 else ((1.2, 1.1), (0.4, 0.6)), 0.1, hat=W.BLUE, part="they had got one eye that looked in and one eye that looked up")
        if n % 2 == 0: g = c + f * 60 + UP * 260; rod(g, g + f * 100 + UP * 60, 13, W.BLUE, "a man with a bag of peas on a stick", 38); ball(g + f * 128 + UP * 74, 28, GOLD, "a man with a bag of peas on a stick", 17, 13)
    for i in range(-13, 14):                                                 # so that it did not get any sun
        for k in range(-13, 14):
            p = P(68 * i, -985 + 9 * math.sin(i + k), 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (64, 16, 64), W.BLUE if (i + 2 * k) % 9 == 0 else STONE, "they stopped on top of a town so that it did not get any sun", 446, 1130)
    for n in range(11):
        a = 0.4 + 2.4 * n; r = 130 + 32 * n; c = P(math.cos(a) * r, -960, math.sin(a) * r)
        if abs(c[0] - 330) < 130 and c[2] < -300: continue
        for m in range(2): [fill(w, c + P(math.cos(b), 0, math.sin(b)) * 38 + UP * 40 * m, P(math.cos(b), 0, math.sin(b)), UP, (52, 16, 38), W.BLUE if m and b < 1 else GOLD, "they stopped on top of a town so that it did not get any sun", 446, 1130) for b in [math.tau * j / 4 for j in range(4)]]
        for g in (-1, 1): fill(w, c + UP * 92 + X * g * 28, UP + X * g, X * g - UP, (92, 15, 62), STONE, "they stopped on top of a town so that it did not get any sun", 446, 1130)
    cm = P(-640, 720, -330); d = W.unit(P(-0.8, 0.45, 0.2))                  # and they were always worried about a comet
    ball(cm, 48, W.BLUE, "they were always worried about a comet", 24, 14); [fill(w, cm + d * (70 + 46 * m) + np.cross(d, Z) * 34 * j * (0.5 + 0.16 * m), -Z, d, (32, 14, 43), GOLD if (m + j) % 2 else W.BLUE, "they were always worried about a comet", 446, 1130) for m in range(6) for j in (-1, 0, 1) if np.linalg.norm(cm + d * (70 + 46 * m)) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had got one eye that looked in and one eye that looked up", "a man with a bag of peas on a stick", "he thought that it was a cloud", "there was a chain let down with a chair on it", "it had got a magnet in the middle and it was the biggest one in the world", "they were always worried about a comet", "limb", "it was flat underneath and shiny", "it was an island and it could fly", "they only thought about sums and music", "they stopped on top of a town so that it did not get any sun")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chair": eye([380, -760, -1120], [280, -560, -200], 84),
    "under": eye([-560, -860, -700], [0, -330, 0], 92),
    "above": eye([700, 780, -720], [0, 80, 0], 92),
}
PARTS = {"nucleus": "Linked", "membrane": "Skyislands", "cytoplasm": ("Key", "even"), "sky": "Cloudtops"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Albatross", "Mass", 1), ("Flyingfish", "Charge", 5), ("Balistoides", "Space", 4), ("Pelican", "Mass", 2), ("Stingray", "Mass", 2))]
HIVES = []
