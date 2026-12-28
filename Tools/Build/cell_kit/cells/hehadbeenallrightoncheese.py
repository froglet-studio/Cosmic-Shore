"""It is a very old man and he has come to have his dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadbeenallrightoncheese"
SEED = 3542
NAME = "He Had Never Been Poorly Until They Made Him a Nice Dinner"
DESCRIPTION = "He was a hundred and fifty two. That is what he said. And he lived in a little house up a hill, and he had porridge, and he had green cheese, and he had an onion. And he had got married when he was eighty, and he got married again when he was a hundred and twenty two. And he had been in trouble at church when he was a hundred, and it was over a lady. And he still did the threshing. And he had got hair all over him. And an earl came past, and he said, the king has got to see this. So they made a special bed, and it went between two horses. And they put a man on to make jokes for him, and it took them weeks, because everybody wanted to touch him. And he got to London. And the king said, you have lived longer than other men, what have you done more than other men. And he told him about the lady. And they painted him, and the man who did it was a very good one. And they put him in a warm house, and they gave him goose, and they gave him wine, and they gave him pudding. And he had never had any of it. And he liked it. And it was six weeks. And a doctor had a look, and he said that there was not a thing wrong with him, it was only the dinners. And they put him in with the kings."
SUBJECT = "Old Tom Parr of Shropshire, said to be 152 years old, brought to London by the Earl of Arundel in 1635 to meet Charles I, painted by Rubens and Van Dyck, killed by rich food; William Harvey's autopsy, Westminster Abbey."
ORIGIN = {
    "maker": "an earl who thought that the king had got to see it",
    "today": "they are half way and he has had two dinners",
    "needs": "an onion",
}
BED, HORSES, PARR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for x in range(-7, 8):                                                    # they made a special bed
        for z in range(-5, 6): p = P(x * 88, -500, z * 88); fill(w, p, UP, X, (84, 30, 84), W.BLUE if (x + z * 2) % 6 == 0 else PARR if (x + z) % 2 else BED, "they made a special bed", 446, 1130); q = P(x * 88, 640 - 0.00026 * (x * 88) ** 2 - 0.0002 * (z * 88) ** 2, z * 88); fill(w, q, P(0.0006 * x * 88, 1, 0.0004 * z * 88), X, (84, 20, 84), W.BLUE if (x * 3 + z) % 7 == 0 else HORSES if x % 2 else BED, "they made a special bed", 446, 1130)
        for z in (-1, 1): [fill(w, P(x * 88, 540 - 70 * v - 0.00026 * (x * 88) ** 2, z * 480), P(0, 0, z), UP, (76, 16, 66), W.BLUE if v and x % 2 else BED if v == 0 else HORSES, "they made a special bed", 446, 1130) for v in range(2 if x % 2 else 1)]; fill(w, P(x * 88, -560, z * 470), P(0, 0, z), X, (110, 30, 84), W.BLUE if x % 4 == 0 else BED, "they made a special bed", 446, 1130)
    for x, z in ((-600, -440), (600, -440), (-600, 440), (600, 440)): tube(w, [P(x, -480, z), P(x, 0, z), P(x, 520, z)], [34, 26, 34], BED, "they made a special bed", 7, 54, lambda t, k: W.BLUE if (int(t * 18) + k) % 5 == 0 else BED); [fill(w, P(x + (24 if x < 0 else -24) * math.sin(m * 1.4), 470 - 84 * m, z + 40 * (1 if z > 0 else -1) * 0), P(0.6 * math.cos(m * 1.4), 0, -1), UP, (70 - 5 * m, 15, 78), W.BLUE if m % 4 == 3 else HORSES, "they made a special bed", 446, 1130) for m in range(6)] if False else None
    for z in (-300, 300): rod(P(-1030, -520, z), P(1030, -520, z), 34, W.BLUE, "it went between two horses", 66, 4)
    for e in (-1, 1): beast(w, P(e * 800, -640, -60), UP, P(1, 0, -0.05), HORSES, 2.1, part="it went between two horses", trim=W.BLUE)
    m0 = P(-190, -470, -520); sit(w, m0 + UP * 20, W.unit(P(0.1, 0, -1)), PARR, 2.5, ((1.1, 1.0), (1.2, 1.7)), "he was a hundred and fifty two"); fc = m0 + P(10, 330, -50); hd(fc, 104, P(0.1, -0.05, -1), PARR, W.BLUE, "he was a hundred and fifty two")
    for x in range(-4, 5): L_ = 7 - abs(x) // 2; [fill(w, fc + P(x * 24 * (1 + 0.10 * m) + 12 * math.sin(m * 1.2 + x), -84 - 54 * m + 8 * abs(x), -84 - 26 * min(m, 3)), P(0.12 * x, 0.1, -1), P(0.08 * x, -1, 0), (22, 14, 50), W.BLUE if (m + x) % 2 else PARR, "he had got hair all over him", 446, 1130) for m in range(L_)]
    tb = P(190, -390, -600); disc(tb, UP, 170, BED, "they gave him goose", 46, 20, lambda t: W.BLUE if 0.6 < t < 0.85 else BED); ball(tb + P(-30, 70, 0), (88, 56, 60), BED, "they gave him goose", 32, 13, lambda q: W.BLUE if q[1] > 0.86 else BED); [tube(w, [tb + P(30, 90, 30 * e), tb + P(100, 130, 50 * e)], [26, 11], BED, "they gave him goose", 7, 32, lambda t, k: W.BLUE if t > 0.7 else BED) for e in (-1, 1)]
    tube(w, [tb + P(110, 20, -60), tb + P(110, 70, -60), tb + P(110, 130, -60)], [34, 9, 38], HORSES, "they gave him wine", 9, 30, lambda t, k: W.BLUE if t < 0.4 else HORSES); [ball(tb + P(-120, 40, -70), (52, 44, 52), PARR, "they gave him pudding", 26, 12, lambda q: W.BLUE if q[1] > 0.5 else PARR)]
    jo = P(420, -870, -600); man(w, jo, UP, W.unit(P(-0.7, 0.4, -0.4)), PARR, 2.2, ((1.1, 2.5), (1.1, 2.2)), 0.7, part="they put a man on to make jokes for him"); [tube(w, [jo + UP * 470, jo + P(70 * e, 560, 0), jo + P(130 * e, 500, -10)], [40, 28, 10], BED if e else W.BLUE, "they put a man on to make jokes for him", 8, 34, lambda t, k: W.BLUE if t > 0.86 else BED) for e in (-1, 1)]; ball(jo + P(134, 484, -10), 19, W.BLUE, "they put a man on to make jokes for him", 14, 12)
    for n, x in enumerate((-600, -400, -200, 640)): man(w, P(x, -790, -540 - 20 * (n % 2)), UP, W.unit(P(-0.0008 * x, 0.9, 0.8)), (HORSES, BED, PARR, BED)[n], 1.6, ((1.0, 2.5), (0.9, 1.6)), 0.2, hat=W.BLUE if n % 2 else PARR, part="everybody wanted to touch him")
    for x in range(-12, 13): [fill(w, P(x * 92, -900, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else HORSES if (x + z) % 2 else PARR, "he lived in a little house up a hill", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -900, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they gave him goose", "they gave him wine", "they gave him pudding", "he had got hair all over him", "he was a hundred and fifty two", "they put a man on to make jokes for him", "everybody wanted to touch him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bed": eye([0, 60, -2050], [0, -20, 0], 78),
    "him": eye([-280, 60, -1550], [-40, -80, -100], 62),
    "horse": eye([900, -60, -1550], [260, -160, 0], 76),
}
PARTS = {"nucleus": "Bakes", "membrane": "Cartwheels", "cytoplasm": ("Cheese", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
