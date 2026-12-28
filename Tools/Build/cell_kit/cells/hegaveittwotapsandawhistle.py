"""It is a rope for the bell and there is no bell.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hegaveittwotapsandawhistle"
SEED = 3406
NAME = "The Bed Had Been Screwed to the Floor"
DESCRIPTION = "She had heard a whistle in the night. And her sister had heard one, just before, and then her sister was dead, and the last thing that she said was that it was the band, and it had got spots on it. And nobody knew what she meant. There were some gipsies in the garden and they had spotted scarves. So she went to see a man about it, on the first train, and he looked at her glove, and he said, you came in a cart. And he went and had a look at the room. And there was a bed, and it would not move, because it was screwed down. And there was a rope for the bell. And he pulled it, and it did not ring anything. It was only on a hook. And over the hook there was a little hole, and it did not go outside, it went into the next room. And that was her stepdad's. And he had a safe in there, and a saucer of milk on the top. And he had not got a cat. He had a cheetah, but it was not that sort of a saucer. So they sat up all night in the dark, him and his friend, and they did not talk. And there was a bit of light in the hole. And something went like a kettle. And he jumped up and he hit the rope with his stick, and he hit it, and he said, do you see it. And it went back up. And it went back up in a very bad temper. And then there was a scream next door. And they went in, and he was sitting in his chair, looking at the ceiling. And he had got a new hat on, a yellow one, with spots. And then it moved."
SUBJECT = "The Adventure of the Speckled Band, Sherlock Holmes by Arthur Conan Doyle: Helen Stoner, Dr Grimesby Roylott of Stoke Moran, the swamp adder down the dummy bell rope through the ventilator."
ORIGIN = {
    "maker": "her stepdad, and he has got the saucer",
    "today": "it is on its way down the rope",
    "needs": "somebody to strike a match",
}
BED, SPOT, SNAKE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    N = 150; pts = []                                                         # it was the band, and it had got spots on it
    for i in range(N + 1):
        t = i / N; a = -2.2 + (7.854 + 2.2) * t / 0.5 if t < 0.5 else 7.854 + 3.1416 * (t - 0.5) / 0.18 if t < 0.68 else 10.996 + 7.7 * (t - 0.68) / 0.32; y = 720 - 270 * t / 0.5 if t < 0.5 else 450 - 850 * (t - 0.5) / 0.18 if t < 0.68 else -400 - 90 * (t - 0.68) / 0.32; R = 540 + 24 * math.sin(t * 9) + (110 * (t - 0.68) / 0.32 if t > 0.68 else 0); pts.append(P(math.sin(a) * R, y, -math.cos(a) * R * 0.96))
    for i in range(N):
        p, q = pts[i], pts[i + 1]; d = W.unit(q - p); r = 104 * min(1, 0.22 + i / 34); o = W.unit(P(p[0], 0, p[2])); o = W.unit(o - d * (o @ d)); b = np.cross(d, o); k = 13 if r > 60 else 8; L = np.linalg.norm(q - p)
        if i % 1 == 0:
            for z in range(k):
                a = math.tau * z / k; n = o * math.cos(a) + b * math.sin(a); top = math.cos(a); sp = math.hypot(((i % 9) - 4) / 2.6, math.sin(a) * 1.9 if top > 0 else 9) < 1; fill(w, (p + q) / 2 + n * r, n, d, (math.tau * r / k * 0.93, 16, L * 0.94), SPOT if sp else W.BLUE if top < -0.5 or (i % 9 == 0 and top > 0) else SNAKE, "it had got spots on it", 446, 1130)
    hd = pts[-1]; f = W.unit(P(0.35, -0.42, -1)); hd = hd + f * 60 if hd[2] < 0 else P(-120, -420, -560); s = W.unit(np.cross(UP, f)); up = np.cross(f, s)
    tube(w, [pts[-2], (pts[-1] + hd) / 2, hd], [102, 108, 120], SNAKE, "it went up in a very bad temper", 13, 44, lambda t, k: W.BLUE if k == 1 else SNAKE); rows(hd + f * 80, (150, 92, 176), 42, 16, "it went up in a very bad temper", lambda q, m, i: SPOT if q[1] > 0.55 and abs(q[0]) < 0.45 else W.BLUE if q[1] < -0.45 else SNAKE)
    for g in (-1, 1): e = hd + f * 170 + s * g * 96 + up * 54; ball(e, 34, SPOT, "it went up in a very bad temper", 19, 13); fill(w, e + f * 30 + s * g * 14, f + s * g * 0.5, up, (11, 14, 50), BED, "it went up in a very bad temper", 446, 1130); tube(w, [hd + f * 250 - up * 24 + s * g * 6, hd + f * 330 - up * 40 + s * g * 14, hd + f * 390 - up * 30 + s * g * 54], [10, 9, 6], BED, "something went like a kettle", 5, 34)
    for h in range(18):                                                       # there was a rope for the bell
        y = 930 - 60 * h; p = P(-640 + 14 * math.sin(h * 0.9), y, -330); [fill(w, p + (X * math.cos(q + h * 0.7) + Z * math.sin(q + h * 0.7)) * 26, X * math.cos(q + h * 0.7) + Z * math.sin(q + h * 0.7), UP + (Z * math.cos(q + h * 0.7) - X * math.sin(q + h * 0.7)) * 0.7, (30, 20, 66), W.BLUE if z == 0 else BED, "it was only on a hook", 446, 1130) for z, q in enumerate((0, 2.1, 4.2)) if np.linalg.norm(p) < 1085 and h < 17]
    [fill(w, P(-640 + 30 * (z - 2), -165, -330 + 16 * (z % 2)), Z, UP, (24, 16, 90), SPOT if z % 2 else BED, "it was only on a hook", 446, 1130) for z in range(5)]
    for x in range(-4, 5): [fill(w, P(x * 92, 890 - 0.00022 * (x * 92) ** 2 - 40 * abs(z), z * 92 - 60), UP, X, (88, 24, 88), W.BLUE if (x + z) % 4 == 0 else BED if (abs(x + 0) > 1 or abs(z) > 1) else SPOT, "it went into the next room", 446, 1130) for z in range(-3, 4) if np.linalg.norm(P(x * 92, 890 - 0.00022 * (x * 92) ** 2 - 40 * abs(z), z * 92 - 60)) < 1085 and not (x == 0 and z == 0)]
    for x in range(9):                                                        # the bed was screwed down
        for z in range(9): p = P(-360 + 90 * x, -610 - 0, -500 + 100 * z); fill(w, p + UP * 10 * math.sin(x + z), UP, X, (96, 40, 86), (W.BLUE if (x + z) % 2 else BED) if z > 1 else SPOT if x in (3, 4, 5) else W.BLUE, "the bed had been screwed to the floor", 446, 1130) if np.linalg.norm(p) < 1090 else None
    for z0, H in ((-560, 4), (400, 3)): [fill(w, P(-400 + 74 * x, -700 + 88 * h, z0), Z, UP, (20 if h > 1 else 70, 26, 84), W.BLUE if x % 3 == 0 else BED, "the bed had been screwed to the floor", 446, 1130) for x in range(12) for h in range(H if x % 11 else H + 1) if np.linalg.norm(P(-400 + 74 * x, -700 + 88 * h, z0)) < 1095 and np.linalg.norm(P(-400 + 74 * x, -700 + 88 * h, z0)) > 440 and not (z0 < 0 and h > 1)]
    for x in (-400, 410):
        for z in (-540, 400): [fill(w, P(x, -740 - 62 * h, z), W.unit(P(x, 0, z)), UP, (56, 56, 60), W.BLUE if h == 1 else BED, "the bed had been screwed to the floor", 446, 1130) for h in range(3) if np.linalg.norm(P(x, -740 - 62 * h, z)) < 1100]; [ball(P(x, -900, z) + P(70 * g, 0, 0), (30, 16, 30), SPOT, "the bed had been screwed to the floor", 20, 12) for g in (-1, 1) if np.linalg.norm(P(x, -900, z)) < 1080]
    hm = P(500, -860, -480); f2 = W.unit(P(-1, 0, -0.1)); man(w, hm, UP, f2, SPOT, 1.5, ((1.3, 1.5), (1.1, 0.9)), 0.4, hat=BED, part="he hit the rope with his stick"); st = hm + UP * 330 + f2 * 100; rod(st, st + P(-160, 190, -20), 18, W.BLUE, "he hit the rope with his stick", 44); wt = P(690, -800, -250); man(w, wt, UP, f2, BED, 1.35, ((0.9, 0.6), (0.2, 0.2)), 0.0, hat=SPOT, part="him and his friend"); ln = wt + UP * 190 + f2 * 110; [fill(w, ln + (X * math.cos(q) + Z * math.sin(q)) * 34 + UP * 34 * h, X * math.cos(q) + Z * math.sin(q), UP, (32, 12, 32), W.BLUE if h == 0 else SPOT, "him and his friend", 446, 1130) for h in range(2) for q in [math.tau * z / 6 for z in range(6)] if np.linalg.norm(ln) < 1080]
    sc = P(-540, -830, -470); disc(sc, UP, 104, SPOT, "a saucer of milk", 34, 12, lambda t: SPOT if t > 0.7 else W.BLUE); [fill(w, sc + (X * math.cos(q) + Z * math.sin(q)) * 116 + UP * 16, UP - (X * math.cos(q) + Z * math.sin(q)), -X * math.sin(q) + Z * math.cos(q), (30, 12, 44), SPOT, "a saucer of milk", 446, 1130) for q in [math.tau * z / 16 for z in range(16)]]
    beast(w, P(-600, -830, 90), UP, W.unit(P(0.5, 0, -0.8)), SPOT, 1.35, trim=BED, part="he had a cheetah")
    for x in range(-12, 13): [fill(w, P(x * 82, -960, z * 160 + 80 * (x % 2)), UP, Z, (78, 16, 155), W.BLUE if (x + 2 * z) % 5 == 0 else BED if (x + z) % 3 else SPOT, "they sat up all night in the dark", 446, 1130) for z in range(-6, 7) if np.linalg.norm(P(x * 82, -960, z * 160 + 80 * (x % 2))) < 1070]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "something went like a kettle", "it went up in a very bad temper", "he hit the rope with his stick", "him and his friend", "a saucer of milk", "he had a cheetah", "it had got spots on it", "it was only on a hook", "the bed had been screwed to the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-560, -260, -1500], [-60, -340, 0], 66),
    "men": eye([620, -560, -1560], [240, -640, 0], 62),
    "side": eye([-1180, 200, -640], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Owlery", "membrane": "Script", "cytoplasm": ("Match", "streams"), "sky": "Bedroom"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoonMoth", "Space", 4), ("Toucan", "Mass", 4), ("Gallus", "Time", 4), ("Actias", "Charge", 4), ("Deinopis", "Mass", 4))]
HIVES = []
