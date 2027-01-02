"""It is a lion and it is full of flowers.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ittookthreestepsandthenthekingtappedit"
SEED = 3611
NAME = "It Walked In by Itself and Then It Opened Down the Front"
DESCRIPTION = "There was a king and he was coming to visit, and they wanted to do something nice. And there was a man who could do anything, but he did not finish things. And he finished this one. And they were all having their dinner. And the doors opened, and it was a lion. And it was a big one, and it was walking. And nobody was holding it. And it did one foot, and then it did another foot, and the ladies got up on the chairs. And it had got a tail and it was going. And it came all the way down the middle, and it stopped, and it was right in front of him. And it sat down. And somebody gave him a little stick, and they said, go on, you have to tap it. And he tapped it, three times. And it opened, all down the front, and it was blue inside. And it was full of lilies. And they came out all over the floor, and they were his flower, they were the ones on his flag. And he laughed. And inside there were wheels, and there was a spring, and there was a cord on a drum. And nobody knows where it went. And there is one drawing and it is only of a bit of it."
SUBJECT = "Leonardo da Vinci's mechanical lion, built for the French king Francis I at Lyon in 1515, which walked by clockwork and opened its chest to show lilies."
ORIGIN = {
    "maker": "a king who was coming to visit",
    "today": "it has just sat down",
    "needs": "three taps with a little stick",
}
KING, LION, LILY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def lily(b, d, s_, dm, part):                                             # a lily: a stalk and six petals bent back
        d = W.unit(d); t1, t2 = W.tangent_pair(d); rod(b, b + d * 120 * s_, 16 * s_, dm, part, 44); c = b + d * 130 * s_
        for z_ in range(6): q = math.tau * z_ / 6; o = t1 * math.cos(q) + t2 * math.sin(q); fill(w, c + o * 34 * s_ + d * 30 * s_, W.unit(o - d * 0.2), W.unit(d + o * 0.7), (34 * s_, 19, 60 * s_), W.BLUE, part, 446, 1130); fill(w, c + o * 84 * s_ + d * 64 * s_, W.unit(d * 0.9 - o * 0.2), W.unit(o + d * 0.1), (32 * s_, 24, 54 * s_), W.BLUE if z_ % 2 else dm, part, 446, 1130)
    for r in range(10):                                                       # and it opened, all down the front, and it was blue inside: the core is where its heart goes
        y = -560 + 112 * r; R = (700, 720, 715, 700, 680, 665, 650, 640, 620, 590)[r]; k = round(math.tau * R / 108)
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; p = P(math.cos(a) * R, y, math.sin(a) * R * 0.92 + 40); front = math.sin(a) < -0.30 and abs(math.cos(a)) < 0.90
            if front: continue
            (fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.94, 8, 104), W.BLUE if (j + r) % 7 == 0 else LION, "it walked in by itself and it was a lion", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
            pi = P(math.cos(a) * (R - 90), y, math.sin(a) * (R - 90) * 0.92 + 40); (fill(w, pi, P(-math.cos(a), 0, -math.sin(a)), UP, (90, 16, 98), (LILY if (j + r) % 2 else KING) if j % 3 else W.BLUE, "it was blue inside", 446, 1130) if np.linalg.norm(pi) > 490 and r % 2 == 0 else None)
    for e in (-1, 1):                                                         # the two doors
        for r in range(9): [fill(w, P(e * (690 + 74 * v), -500 + 112 * r, -330 - 76 * v), W.unit(P(-e * 0.7, 0, -0.72)), UP, (100, 10, 104), W.BLUE if v == 1 and r % 3 == 1 else LION, "it opened all down the front", 446, 1130) for v in range(3) if np.linalg.norm(P(690 + 74 * v, -500 + 112 * r, -330 - 76 * v)) < 1100]
        tube(w, [P(e * 560, -480, -420), P(e * 540, -700, -500), P(e * 500, -860, -560)], [120, 100, 92], LION, "it did one foot and then it did another foot", 11, 58, lambda t, k: W.BLUE if k % 5 == 0 else LION, 9); ball(P(e * 480, -870, -620), (110, 56, 90), LION, "it did one foot and then it did another foot", 34, 15, lambda q: W.BLUE if q[2] < -0.7 else LION)
    hf = P(0, 800, -400)                                                      # and it had a big hairy face on the top
    ball(hf, (190, 170, 150), LION, "it had got a mane and it was all springs", 48, 12, lambda q: W.BLUE if q[1] < -0.5 and q[2] < -0.4 else LION)
    for v in range(2):
        for j in range(22 + 4 * v): a = math.tau * (j + 0.5 * v) / (22 + 4 * v); o = P(math.cos(a), math.sin(a) * 0.92, 0); p = hf + o * (232 + 92 * v) + Z * (30 + 60 * v); (fill(w, p, W.unit(o * 0.35 - Z), o, (58, 20, 104), KING if (j + v) % 2 else LION, "it had got a mane and it was all springs", 446, 1130) if 485 < np.linalg.norm(p) < 1112 else None)
    for e in (-1, 1): ball(hf + P(72 * e, 50, -146), 30, LILY, "it had got a mane and it was all springs", 14, 12); fill(w, hf + P(60 * e, -56, -164), P(0.2 * e, 0, -1), X, (70, 18, 90), W.BLUE, "it had got a mane and it was all springs", 446, 1130)
    fill(w, hf + P(0, -8, -176), P(0, 0, -1), X, (54, 26, 78), KING, "it had got a mane and it was all springs", 446, 1130)
    for n in range(26):                                                       # and they came out all over the floor
        u = (n + 0.5) / 26; a = n * W.GOLDEN; x = 430 * math.sin(a) * (0.5 + 0.7 * u); z = -330 - 520 * u; y = -540 - 260 * u ** 0.6 + 40 * math.sin(n * 1.7); b = P(x, y, z); (lily(b, P(math.sin(a) * 0.7, 0.9, -0.55), 0.9, LILY, "it was full of lilies") if 500 < np.linalg.norm(b) and np.linalg.norm(b + UP * 100 + P(x * 0.2, 0, -110)) < 1090 else None)
    kg = P(-30, -930, -560) * 0.98; man(w, kg, UP, W.unit(P(0.1, 0.4, -0.2)), KING, 1.9, ((1.0, 2.6), (1.2, 1.2)), 0.0, part="he laughed"); hk = kg + UP * 366; hd(hk, 64, P(0.2, 0.3, -0.9), W.BLUE, KING, "he laughed"); [fill(w, hk + P(math.cos(a) * 60, 74, math.sin(a) * 60), P(math.cos(a), 0, math.sin(a)), UP, (42, 15, 52 if z_ % 2 else 32), LION if z_ % 2 else W.BLUE, "he laughed", 446, 1130) for z_ in range(8) for a in [math.tau * z_ / 8]]
    for e in (-1, 1): c = P(e * 890, -500, -330); hd(c, 56, P(-0.7 * e, 0, -0.7), W.BLUE, KING, "the ladies got up on the chairs", 1.3); [fill(w, c - UP * (90 + 64 * v), P(0, 0.2, -1), X, (100 + 34 * v, 60, 60), KING if v % 2 == 0 else W.BLUE, "the ladies got up on the chairs", 446, 1130) for v in range(5) if np.linalg.norm(c - UP * (90 + 64 * v)) < 1104]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got a mane and it was all springs", "he laughed", "the ladies got up on the chairs", "it was full of lilies", "it opened all down the front")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lion": eye([0, 160, -2050], [0, 60, 0], 84),
    "face": eye([-420, 860, -1500], [0, 520, -160], 68),
    "lilies": eye([360, -420, -1560], [0, -330, -100], 70),
}
PARTS = {"nucleus": "Gears", "membrane": "Clockwork", "cytoplasm": ("Petal", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Time", 4), ("Ichneumon", "Space", 4), ("OrchidMantis", "Charge", 4), ("Cicada", "Time", 4), ("Micromys", "Mass", 4))]
HIVES = []
