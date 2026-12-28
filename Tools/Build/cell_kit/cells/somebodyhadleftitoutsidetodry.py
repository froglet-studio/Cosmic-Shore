"""He is a lion and he has got the wrong ears.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somebodyhadleftitoutsidetodry"
SEED = 3403
NAME = "It Was All Right Until He Said Something"
DESCRIPTION = "He was a donkey and he carried things. And he had never been frightening in his life. And one day he was going along by a wood, and there was a lion's skin, and somebody had put it out to dry on a bush, and gone in for his lunch. And he had a look round. And he put his head up the neck, and he wriggled, and it went on. And it was a bit long in the arms. And he went down to the river and he had a look at himself. And he said, oh. And he walked into the village. And everybody went in, all at once, and all the doors shut. And there was a dinner on a table and there was nobody at it. So he had that. And the cows went over the fence. And two dogs who used to bite him got up on a roof. And he went round and round the square with his chin up. And he thought, I should have done this years ago. And he was so happy, and it was such a nice day, that he had to say something. And he put his head back, and he shut his eyes, and he did it. And it was not a roar. It was ee, and then it was aw. And a window opened. And then another one. And somebody said, hang on. And there was a fox sitting on the wall, and he had been there the whole time. And he said, I might have been scared as well, if you had kept your mouth shut. And an old man came out with a stick. And he looked at the two long ears sticking up out of the top. And he said, there you are."
SUBJECT = "The Ass in the Lion's Skin, Aesop's fable: a donkey disguised as a lion frightens the village until he brays, the fox knows him by his voice."
ORIGIN = {
    "maker": "a lion, who had finished with it",
    "today": "he is just about to say something",
    "needs": "to have kept his mouth shut",
}
DONKEY, VILLAGE, LION = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r in range(5):                                                        # he put his head up the neck and he wriggled
        for i in range(34 + 3 * r):
            a = math.tau * (i + 0.5 * (r % 2)) / (34 + 3 * r); e = P(math.cos(a), math.sin(a), 0); b = e * (560 + 62 * r) + Z * (60 + 74 * r) + UP * 20; d = W.unit(e + Z * (-0.30 + 0.26 * r) + P(-math.sin(a), math.cos(a), 0) * 0.35 * math.sin(i * 1.7 + r)); L = 4 - (r > 3)
            [fill(w, b + d * (24 + 52 * m), W.unit(-Z + e * 0.5 + P(-math.sin(a), math.cos(a), 0) * 0.3 * math.sin(i)), d, (86 - 17 * m, 20, 50), W.BLUE if m == L - 1 and i % 3 == 0 else LION, "a lion's skin", 446, 1130) for m in range(L) if np.linalg.norm(b + d * (24 + 52 * m)) < 1095 and not (abs((b + d * 50)[0]) > 90 and abs((b + d * 50)[0]) < 330 and b[1] > 480 and r < 2)]
    for i in range(34): a = math.tau * i / 34; e = P(math.cos(a), math.sin(a), 0); [fill(w, e * (482 + 26 * q) + Z * (-60 + 74 * q), W.unit(-Z * (1 - q) - e * q), Z if q else e, (86, 26, 70), W.BLUE if (i + q) % 6 == 0 else DONKEY, "it went on", 446, 1130) for q in (0, 1)]
    tp = [P(0, 490, -40), P(0, 580, -190), P(0, 660, -330), P(0, 720, -450)]; tube(w, tp, [200, 172, 134, 124], DONKEY, "he had to say something", 20, 54, lambda t, k: W.BLUE if t > 0.90 else VILLAGE if t > 0.72 else DONKEY, 17); disc(P(0, 728, -464), P(0, 0.45, -1), 118, W.BLUE, "he had to say something", 46, 15, lambda t: W.BLUE if t > 0.6 else VILLAGE)
    for g in (-1, 1): ball(P(g * 52, 742, -492), (28, 36, 20), DONKEY, "he had to say something", 20, 13); e = P(g * 186, 640, -150); rows(e, (74, 82, 66), 27, 14, "he shut his eyes", lambda q, m, i: DONKEY if q[1] > -0.1 else W.BLUE); [fill(w, e + P(g * 52, -14 - 6 * abs(z - 2), (z - 2) * 26 - 34), P(g, -0.4, -0.4), P(0, -0.5, -0.8), (13, 12, 50), VILLAGE, "he shut his eyes", 446, 1130) for z in range(5)]
    jw = [P(0, -470, -60), P(0, -540, -240), P(0, -560, -420), P(0, -520, -560)]; tube(w, jw, [210, 180, 150, 118], DONKEY, "it was ee and then it was aw", 18, 54, lambda t, k: VILLAGE if t > 0.74 else DONKEY, 17)
    for g in (-1, 1): [fill(w, P((m - 3) * 40, 566 if g > 0 else -392, (-500 if g > 0 else -550) + 5 * abs(m - 3) ** 2), P(0, 0, -1), UP, (37, 40, 74), W.BLUE, "it was ee and then it was aw", 446, 1130) for m in range(7)]
    for g in (-1, 1):                                                         # the two long ears sticking up out of the top
        for m in range(8):
            t = m / 7; c = P(g * (270 + 60 * math.sin(t * 2.6) + 270 * t), 600 + 50 * m, -40 - 10 * m); wd = 96 * math.sin(math.pi * (0.22 + 0.74 * t)) + 16
            if np.linalg.norm(c) > 1090: continue
            [fill(w, c + X * q * wd * 0.68 + Z * 26 * abs(q), W.unit(P(q * 0.5, 0, -1)), UP, (wd * 0.68, 22, 56), W.BLUE if m % 4 == 3 and q else VILLAGE if q == 0 else DONKEY, "two long ears", 446, 1130) for q in (-1, 0, 1)]
    for g in (-1, 1):                                                         # it was a bit long in the arms
        lg = [P(g * 420, -540, 60), P(g * 480, -690, -160), P(g * 440, -830, -330)]; tube(w, lg, [120, 96, 78], LION, "it was a bit long in the arms", 13, 50, lambda t, k: W.BLUE if k == 3 else LION); pw = P(g * 430, -880, -430); ball(pw, (112, 54, 110), LION, "it was a bit long in the arms", 40, 15); [ball(pw + P((z - 1.5) * 50, -8, -104), 26, W.BLUE, "it was a bit long in the arms", 17, 12) for z in range(4)]; hf = P(g * 300, -880, -560) * 1.0; tube(w, [P(g * 330, -760, -330), P(g * 310, -830, -470), hf], [50, 44, 52], DONKEY, "it was a bit long in the arms", 9, 40, lambda t, k: W.BLUE if t > 0.75 else DONKEY)
    for m in range(9): t = m / 8; [fill(w, P(math.sin(t * 5) * 90 + q * 34, 60 - 560 * t, 690 + 220 * math.sin(t * 2.2)), Z, UP, (32, 26, 64), LION if m < 8 else W.BLUE, "a lion's skin", 446, 1130) for q in (-1, 0, 1) if np.linalg.norm(P(math.sin(t * 5) * 90 + q * 34, 60 - 560 * t, 690 + 220 * math.sin(t * 2.2))) < 1100]
    for n in range(7):                                                        # all the doors shut
        a = math.radians((-24, 8, 40, 90, 140, 172, 204)[n]); c = P(math.cos(a) * 850, -860, math.sin(a) * 800); f = W.unit(P(-c[0], 0, -c[2])); s = np.cross(UP, f); H = 3 + n % 2
        for h in range(H): [fill(w, c + f * 90 * z0 + s * q * 62 + UP * (34 + 64 * h), f * z0, UP, (58, 22, 60), DONKEY if (q == 0 and h < 2 and z0 > 0) else W.BLUE if h == 2 and q else VILLAGE, "all the doors shut", 446, 1130) for q in (-1, 0, 1) for z0 in (-1, 1) if np.linalg.norm(c + f * 90 * z0 + s * q * 62) < 1095]; [fill(w, c + s * 98 * g + f * z * 60 + UP * (34 + 64 * h), s * g, UP, (56, 20, 60), VILLAGE, "all the doors shut", 446, 1130) for g in (-1, 1) for z in (-1, 0, 1) if np.linalg.norm(c + s * 98 * g + f * z * 60) < 1095]
        for g in (-1, 1): [fill(w, c + UP * (64 * H + 128 - 50 * m) + s * g * (22 + 48 * m) + f * z * 66, W.unit(s * g + UP), W.unit(s * g - UP), (62, 20, 64), W.BLUE if (m + z) % 3 == 0 else LION if n % 2 else VILLAGE, "all the doors shut", 446, 1130) for m in range(3) for z in (-1, 0, 1) if np.linalg.norm(c + UP * (64 * H + 128 - 50 * m) + s * g * (22 + 48 * m) + f * z * 66) < 1100]
    fx = P(650, -560, -560); [fill(w, P(560 + 64 * x, -700 - 62 * h, -560), -Z, UP, (60, 44, 58), W.BLUE if (x + h) % 4 == 0 else VILLAGE, "and there was a fox sitting on the wall", 446, 1130) for x in range(4) for h in range(4) if np.linalg.norm(P(560 + 64 * x, -700 - 62 * h, -560)) < 1095]
    ball(fx + P(0, -50, 0), (44, 62, 44), LION, "and there was a fox sitting on the wall", 26, 13); ball(fx + P(-18, 40, -16), (42, 36, 38), LION, "and there was a fox sitting on the wall", 22, 12, lambda q: W.BLUE if q[1] < -0.3 else LION); [fill(w, fx + P(-18 + g * 26, 88, -10), -Z, UP, (24, 12, 40), LION, "and there was a fox sitting on the wall", 446, 1130) for g in (-1, 1)]; [fill(w, fx + P(60 + 32 * m, -90 + 20 * m, 0), UP - X, P(1, 0.6, 0), (34 + 4 * m, 30, 34), W.BLUE if m == 3 else LION, "and there was a fox sitting on the wall", 446, 1130) for m in range(4)]
    for x in range(-12, 13): [fill(w, P((x + 0.5 * (z % 2)) * 82, -940, z * 74), UP, X, (70, 16, 78), W.BLUE if (x + 2 * z) % 6 == 0 else VILLAGE if (x * 3 + z) % 4 else DONKEY, "round and round the square", 446, 1130) for z in range(-12, 13) if np.linalg.norm(P(x * 82, -940, z * 74)) < 1080]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he shut his eyes", "two long ears", "it was ee and then it was aw", "he had to say something", "and there was a fox sitting on the wall", "it was a bit long in the arms", "all the doors shut", "it went on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-560, 300, -1500], [0, 60, -100], 80),
    "fox": eye([760, -420, -1500], [300, -560, 0], 62),
    "side": eye([1180, 260, -520], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Pawprints", "cytoplasm": ("Clover", "streams"), "sky": "Hamlet"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 4), ("Swift", "Space", 4))]
HIVES = []
