"""He said that he was from an island and he had made it up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heateitrawsothattheywouldbelievehim"
SEED = 3731
NAME = "He Said That the Sun Shone Straight Down the Chimneys"
DESCRIPTION = "He had fair hair and he came from France, and he told everybody that he was from Formosa. And nobody in London had ever been there. And they said, you do not look like it. And he said, ah, I am a nobleman, and we live under the ground. And they wrote that down. And he slept sitting up in a chair, with a candle, and he ate his meat raw, with a lot of pepper. And he did them the alphabet, and he had made it up, and he did them the Lord's Prayer in it. And he drew the castles, and the boats, and the money, and what the viceroy wears to go out. And he said that they went about on camels, and that they had snakes round their necks to keep cool. And there was a very clever man, and it was the man with the comet, and he said, does the sun shine down your chimneys. And he said, no. And he said, aha. And he said, our chimneys are crooked. And he wrote a book, and it had folding out pictures, and it sold out, and they sent him to Oxford to teach it to people. And he did it for years. And then he was tired, and he said, I made it up. And he was a good man after that, and he was so good that Doctor Johnson was quite afraid of him. And he never said what his real name was. And there is a whole island, and it has got everything, and nobody has ever been."
SUBJECT = "George Psalmanazar, who pretended to be a native of Formosa in London in 1703 and invented its language, alphabet, dress and buildings."
ORIGIN = {
    "maker": "a man with fair hair, who came from France",
    "today": "he has made up the alphabet and he is starting on the fish",
    "needs": "somebody who has been there, and nobody has",
}
ISLAND, BOOK, PEPPER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # there was a whole island and it had got everything, and nobody has ever been
    for r in range(8):
        R = 250 + 62 * r; y = 470 - 9 * r
        for n in range(round(math.tau * R / 70)):
            a = math.tau * (n + 0.5 * (r % 2)) / round(math.tau * R / 70); q = P(math.cos(a) * R, y + 14 * math.sin(4 * a), math.sin(a) * R * 0.8 + 60); fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (57, 16, 66), W.BLUE if r == 7 else ISLAND, "he said that he was from an island", 446, 1130)
            if r > 2 and n % 2: fill(w, q - UP * (60 + 16 * (7 - r)), P(math.cos(a), 0, math.sin(a)), UP, (60, 12, 92), PEPPER if r % 2 else ISLAND, "he said that he was from an island", 446, 1130)
    # the chimneys were crooked, and the sun shone straight down them
    for n, (x, z, k_) in enumerate(((-390, -170, 1.0), (-130, -240, 0.8), (150, -230, 0.95), (400, -150, 1.0), (-260, 200, 1.1), (270, 220, 1.0))):
        b = P(x, 470, z)
        for s_ in range(4):
            v = math.tau * s_ / 4 + 0.3 * n; o = P(math.cos(v), 0, math.sin(v)); [fill(w, b + o * 66 * k_ + UP * (30 + 46 * m), o, UP, (124 * k_, 12, 43), W.BLUE if m == 1 and s_ % 2 else BOOK, "they lived under the ground, some of them", 446, 1130) for m in range(3)]
            fill(w, b + o * 42 * k_ + UP * 176, W.unit(o + UP * 0.8), W.unit(UP - o * 0.8), (104 * k_, 12, 92), PEPPER, "they lived under the ground, some of them", 446, 1130)
        q = b + UP * 200; tube(w, [q, q + UP * 60, q + P(54, 100, 0), q + P(54, 150, 0), q + P(-10, 200, 0), q + P(-10, 250, 0)], [21, 21, 21, 21, 21, 29], BOOK, "their chimneys were crooked", 6, 34, lambda t, k: W.BLUE if k % 3 == 0 else BOOK)
    # a camel, and they had snakes round their necks to keep cool
    for e, (x, z) in enumerate(((-560, -190), (560, -170))): c = P(x * 0.98, 440, z); f = P(1 if e else -1, 0, -0.5); f = W.unit(f); beast(w, c, UP, f, PEPPER, 0.95, neck=(66, 110), ears=24, nose=46, part="they went about on camels", trim=W.BLUE); ball(c + UP * 190 , P(44, 50, 44), PEPPER, "they went about on camels", 24, 11)
    # he drew it, and it folded out, and it was all in the alphabet that he had made up
    GL = ("101111100", "111010111", "010111101", "110011010", "101010111", "111100101", "011110011", "100111110"); N = 26
    for n in range(N):
        a = math.radians(-62 + 304 * (n + 0.5) / N); z_ = 1 if n % 2 else -1; o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); nn = W.unit(o + t * 0.42 * z_); u = np.cross(UP, nn); c = o * 740 - UP * 130; g_ = GL[(n * 3) % 8]
        for i in range(-2, 3):
            for j_ in range(-2, 3):
                ed_ = abs(i) == 2 or abs(j_) == 2; on = (not ed_) and g_[(j_ + 1) * 3 + i + 1] == "1"
                fill(w, c + u * 33 * i + UP * 46 * j_ + nn * (10 if on else 0), nn, UP, (30, 16 if on else 10, 43), W.BLUE if on else BOOK if n % 2 else ISLAND, "he had made up the alphabet", 446, 1130)
    # he slept sitting up in a chair with a candle, and he ate his meat raw with a lot of pepper
    c = P(-60, -640, -600); f = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, f)
    for i in range(-2, 3): [fill(w, c + s_ * 60 * i + f * 60 * j_, UP, f, (56, 16, 56), PEPPER, "he slept sitting up in a chair", 446, 1130) for j_ in range(-2, 3)]; [fill(w, c + s_ * 60 * i - f * 140 + UP * (44 + 62 * j_), f, UP, (56, 14, 58), W.BLUE if i in (-2, 2) else PEPPER, "he slept sitting up in a chair", 446, 1130) for j_ in range(7)]
    for e in (-1, 1): [rod(c + s_ * 130 * e + f * 120 * g, c + s_ * 130 * e + f * 120 * g - UP * 190, 24, PEPPER, "he slept sitting up in a chair", 44) for g in (-1, 1)]
    q = c + UP * 16; sit(w, q, f, ISLAND, 2.0, ((1.4, 1.5), (1.3, 2.0)), "he ate it raw so that they would believe him"); h = q + UP * 246; hd(h, 68, f, W.BLUE, BOOK, "he ate it raw so that they would believe him", long=1); m_ = q + f * 175 + UP * 215 - s_ * 50; ball(m_, P(62, 44, 40), BOOK, "he ate it raw so that they would believe him", 26, 12); rod(m_, m_ + UP * 110, 20, W.BLUE, "he ate it raw so that they would believe him", 34)
    T_ = P(340, -560, -640); disc(T_, UP, 120, PEPPER, "he ate it raw so that they would believe him", 40, 14); tube(w, [T_ - UP * 14, T_ - UP * 260], [26, 40], PEPPER, "he ate it raw so that they would believe him", 7, 46); tube(w, [T_ + UP * 8, T_ + UP * 130], [24, 22], W.BLUE, "a candle", 7, 32); ball(T_ + UP * 176, P(20, 42, 20), BOOK, "a candle", 15, 9)
    # the man with the comet said, does the sun shine down your chimneys
    b = P(-560, -760, -540); g = W.unit(P(0.85, 0, -0.35)); man(w, b, UP, g, BOOK, 1.9, ((1.4, 2.3), (0.4, 0.8)), 0.0, part="the man with the comet asked him"); hd(b + UP * 372, 62, W.unit(g + UP * 0.2), W.BLUE, ISLAND, "the man with the comet asked him", long=1)
    S_ = P(0, 930, -80); disc(S_, P(0, -0.7, -1), 110, W.BLUE, "the sun shone straight down", 40, 13); a_, b_ = W.tangent_pair(W.unit(P(0, -0.7, -1))); [fill(w, S_ + (a_ * math.cos(v) + b_ * math.sin(v)) * 165, W.unit(P(0, -0.7, -1)), a_ * math.cos(v) + b_ * math.sin(v), (26, 12, 62), PEPPER, "the sun shone straight down", 446, 1130) for v in np.linspace(0, math.tau, 16, endpoint=False)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had made up the alphabet", "their chimneys were crooked", "he ate it raw so that they would believe him", "the man with the comet asked him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "island": eye([150, 250, -1650], [0, 600, -40], 62),
    "him": eye([100, -300, -1600], [-80, -480, -560], 52),
    "letters": eye([900, 60, -1350], [560, -140, -300], 56),
}
PARTS = {"nucleus": "Candles", "membrane": "Mobiles", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cucumaria", "Mass", 4), ("Uca", "Charge", 4), ("WhaleShark", "Time", 2), ("Octopus", "Space", 4), ("Lybia", "Charge", 4))]
HIVES = []
