"""It is a bed and there is something on the end of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadthesamefaceasthepicture"
SEED = 3507
NAME = "She Never Came Down Until the Afternoon"
DESCRIPTION = "She lived in a castle in the middle of a wood, and there was only her and her dad, and she wanted a friend. And there was a carriage, and it was going much too fast, and it fell over. And there was a girl in it. And her mum said that she could not stop, and could they have her for three months. And then she went. And the girl was very pretty, and she was a bit tired. And she never came down until the afternoon. And she only had a cup of chocolate. And she locked her door. And she did not like it when they sang the hymns. And there was an old picture, and a man had come to clean it, and it was from a hundred and fifty years ago. And it was her. It had even got the little spot on the neck. And in the night there was something in the bedroom. And it was a cat, and it was black, and it was as long as the rug. And it went up and down, and up and down, and it went faster. And the room got darker. And it jumped up on the bed, ever so softly. And there were two pins. And it was a lady, and she was standing at the end of the bed, and then she was standing nearer to the door, and then it opened. And in the morning she was ever so tired as well. And her friend gave her a hug, and she said, I have had such funny dreams. And her hand was cold."
SUBJECT = "Carmilla by Joseph Sheridan Le Fanu, 1872: Laura in the Styrian schloss, the vampire Countess Mircalla Karnstein, the great black cat pacing at the foot of the bed, the restored portrait, the anagram."
ORIGIN = {
    "maker": "somebody who had never had a friend before",
    "today": "it has just jumped up, ever so softly",
    "needs": "a better lock, and some garlic",
}
CURTAINS, ROOM, CAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for gx in (-1, 1):                                                        # there was a castle in the middle of a wood, and there was a bed
        for gz in (-1, 1): tube(w, [P(560 * gx, -760, 420 * gz), P(560 * gx, -400, 420 * gz), P(560 * gx, 60, 420 * gz), P(560 * gx, 540, 420 * gz)], [44, 34, 40, 34], ROOM, "she locked her door", 9, 58, lambda t, k: W.BLUE if int(t * 21) % 5 == 0 else ROOM); ball(P(560 * gx, 800, 420 * gz) if gz < 0 else P(560 * gx, 780, 420 * gz), 46, W.BLUE, "she locked her door", 26, 12)
    for x in range(-7, 8):                                                    # and the room got darker
        for z in range(-5, 6): fill(w, P(x * 84, 620 + 90 * math.cos(x * 84 / 640 * 1.4) * math.cos(z * 84 / 480 * 1.3), z * 86), P(0.35 * math.sin(x * 0.24), 1, 0.3 * math.sin(z * 0.3)), X, (80, 13, 82), W.BLUE if (x + z) % 5 == 0 else CURTAINS, "the room got darker", 446, 1130)
        for gz in (-1, 1):
            for h in range(3): fill(w, P(x * 84, 560 - 56 * h * (1 - 0.55 * (x % 2)) , 462 * gz), P(0, 0.1, gz), UP, (78, 16, 62), W.BLUE if h == 2 or x % 4 == 0 and h == 0 else CURTAINS, "the room got darker", 446, 1130)
    for gx in (-1, 1):
        for i in range(6):
            for h in range(12):
                y = 470 - 92 * h; pin = 1 - 0.55 * math.exp(-((y + 120) / 170) ** 2); z = -430 + 176 * i * pin * 0.9 if gx else 0; p = P(gx * (610 + 22 * (i % 2)), y, z); fill(w, p, P(gx, 0, 0.5 * (-1) ** i), UP, (max(60, 150 * pin), 13, 88), W.BLUE if (i * 5 + h) % 11 == 0 or abs(y + 120) < 40 else CURTAINS, "the room got darker", 446, 1130) if np.linalg.norm(p) < 1080 else None
    for x in range(-6, 7):                                                    # and she was in it
        for z in range(-5, 6): fill(w, P(x * 86, -560 + 46 * math.exp(-((x - 0.4 * math.sin(z)) / 1.5) ** 2) + 10 * math.sin(x * 2 + z), z * 84), P(0.15 * math.sin(x * 1.3), 1, 0.15 * math.cos(z)), X, (82, 40, 80), W.BLUE if (x + z) % 4 == 0 else ROOM if (x + z) % 2 else CURTAINS, "she had such funny dreams", 446, 1130)
    for gz in (-1, 1): [fill(w, P(x * 86, -650 - 70 * h, 440 * gz), P(0, 0, gz), X, (80, 22, 64), W.BLUE if h == 0 and x % 2 else ROOM, "she locked her door", 446, 1130) for x in range(-6, 7) for h in (0, 1)]
    hd(P(-60, -440, 330), 78, P(0, 0.5, -1), W.BLUE, CURTAINS, "she had such funny dreams", 1.4)
    B = lambda x, y, z=0: P(x, -520 + y, -640 + z)                            # and it was a cat, and it was black, and it was as long as the rug
    tube(w, [B(-330, 40, 60), B(-200, 96, 30), B(0, 60), B(180, 110), B(290, 150, -20)], [104, 118, 92, 112, 84], CAT, "it was as long as the rug", 19, 54, lambda t, k: W.BLUE if (k * 3 + int(t * 13) * 5) % 29 == 0 else CAT)
    for x, z, e in ((-310, -56, 1), (-250, 70, -1), (200, -60, 1), (250, 70, -1)): tube(w, [B(x, 20, z), B(x + 50 * e, -90, z * 1.2), B(x + 20 * e, -200, z * 1.2), B(x + 80, -236, z * 1.25)], [62, 42, 32, 34], CAT, "it was as long as the rug", 10, 46, lambda t, k: W.BLUE if t > 0.92 else CAT)
    hc = B(390, 210, -50); f = W.unit(P(0.35, -0.05, -1)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_); ball(hc, (112, 100, 104), CAT, "it jumped up on the bed", 38, 13); ball(hc + f * 92 - u_ * 30, (54, 42, 46), CAT, "it jumped up on the bed", 24, 12, lambda q: W.BLUE if q @ f > 0.6 else CAT)
    for e in (-1, 1): [fill(w, hc + s_ * (66 + 6 * m) * e + u_ * (90 + 40 * m), f, u_ + s_ * 0.35 * e, (62 - 24 * m, 24, 46), CURTAINS if m == 2 else CAT, "it jumped up on the bed", 446, 1130) for m in range(3)]; [fill(w, hc + f * 102 + s_ * (48 + 0 * m) * e + u_ * 26, f, s_ + u_ * 0.3 * e, (30, 16, 50), CURTAINS, "it jumped up on the bed", 446, 1130) for m in (0,)]; [rod(hc + f * 104 + s_ * 40 * e - u_ * (26 + 12 * m), hc + f * 104 + s_ * 170 * e - u_ * (10 + 34 * m), 9, W.BLUE, "it jumped up on the bed", 46) for m in range(3)]; fill(w, hc + f * 126 - u_ * 76 + s_ * 14 * e, f, u_, (10, 11, 34), W.BLUE, "there were two pins", 446, 1130)
    tube(w, [B(-420, 70, 60), B(-560, 120, 40), B(-650, 280, 20), B(-610, 440, 20), B(-520, 470, 20)], [40, 38, 34, 32, 14], CAT, "it was as long as the rug", 8, 50, lambda t, k: W.BLUE if t > 0.9 else CAT)
    ld = P(800, -640, -160); [fill(w, ld + UP * (60 + 86 * m) + P(math.cos(q) * (150 - 17 * m), 0, math.sin(q) * (120 - 13 * m)), P(math.cos(q), 0.25, math.sin(q)), UP, (94 - 10 * m, 13, 82), W.BLUE if (z * 2 + m) % 9 == 0 else CAT if m % 2 else ROOM, "she was standing at the end of the bed", 446, 1130) for m in range(6) for z in range(9) for q in [math.tau * z / 9]]; hd(ld + UP * 660, 82, P(-0.7, -0.1, -0.7), W.BLUE, CAT, "she was standing at the end of the bed", 1.9)
    for x in range(-12, 13): [fill(w, P(x * 90, -790, z * 90), UP, X, (85, 14, 85), W.BLUE if (x + z * 2) % 5 == 0 else ROOM if (x + z) % 2 else CAT, "it went up and down and up and down", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 90, -790, z * 90)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it jumped up on the bed", "there were two pins", "it was as long as the rug", "she was standing at the end of the bed", "she had such funny dreams")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bed": eye([0, 160, -1950], [0, 0, 0], 74),
    "cat": eye([260, -200, -1700], [0, -400, -300], 64),
    "lady": eye([-500, 300, -1500], [300, -60, 0], 74),
}
PARTS = {"nucleus": "Swings", "membrane": "Bats", "cytoplasm": ("Rose", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Wolf", "Time", 2), ("Lemur", "Mass", 3), ("Duskbat", "Charge", 4), ("Tarsier", "Charge", 4))]
HIVES = []
