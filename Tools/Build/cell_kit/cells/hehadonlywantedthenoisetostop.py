"""It is a window and there is a hand coming in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadonlywantedthenoisetostop"
SEED = 3476
NAME = "She Said That She Had Lost Her Way on the Moor"
DESCRIPTION = "It was snowing, and he could not get home, so they had to let him stop there. And nobody was nice about it, and the dogs were not either. And they put him in a room that he was not supposed to be in, and there was a bed like a cupboard, and it had a window in it. And somebody had been scratching a name in the paint, all over. And he read a bit of a book. And he went to sleep. And there was a branch, and it was a fir tree, and it was tapping on the glass. And it went on and on. And he thought, I will have to go and stop that. And the catch was stuck, so he put his fist through, and he reached out to get the branch. And he got hold of some fingers. And they were little, and they were as cold as ice. And they held on. And there was a voice, and it said, let me in. And he said, who are you. And she said, I have come home, I had lost my way on the moor. And she had been doing it for twenty years. And he piled all of the books up against it, and he yelled. And the man whose house it was came running in. And he looked at the window. And he got it open, and it was only snow. And he said, come in, oh do come in. And he was crying."
SUBJECT = "Wuthering Heights by Emily Bronte, 1847: Mr Lockwood dreams of the ghost of Catherine Linton at the lattice, a small ice-cold hand through the broken pane, the box bed, Heathcliff at the window, the fir bough."
ORIGIN = {
    "maker": "Heathcliff, and before that a little girl",
    "today": "she has got hold of his hand",
    "needs": "somebody to say come in",
}
HOUSE, HIM, HER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for g in (-1, 1):                                                         # a bed like a cupboard, and it had a window in it
        for h in range(-8, 9): [fill(w, P(g * (590 + 40 * v), 78 * h, -60 + 96 * v), P(-0.5 * g, 0, -1), UP, (76, 24, 74), W.BLUE if h % 4 == 0 else HER if v == 1 and h % 3 == 0 else HOUSE, "it had a window in it", 446, 1130) for v in (0, 1, 2) if np.linalg.norm(P(g * (590 + 40 * v), 78 * h, -60 + 96 * v)) < 1080]
    for x in range(-7, 8):
        for g in (-1, 1): [fill(w, P(78 * x, g * (590 + 46 * v), -60 + 80 * v), P(0, -0.5 * g, -1), X, (74, 24, 74), W.BLUE if x % 4 == 0 else HER if v == 1 and x % 3 == 0 else HOUSE, "it had a window in it", 446, 1130) for v in (0, 1, 2)]
    for s_ in (-1, 1):                                                        # and the glass
        for n in range(-9, 10):
            d = P(1, 1.0 * s_, 0) / math.sqrt(2); e = P(-1.0 * s_, 1, 0) / math.sqrt(2); [fill(w, d * 80 * m + e * 128 * n + P(0, 0, 30), -Z, d, (18, 22, 74), W.BLUE if (m + n) % 3 else HIM, "he put his fist through", 446, 1130) for m in range(-10, 11) if 530 < math.hypot(*(d * 80 * m + e * 128 * n)[:2]) + 34 * math.sin(3 * n + m) and abs((d * 80 * m + e * 128 * n)[0]) < 570 and abs((d * 80 * m + e * 128 * n)[1]) < 570]
    for i in range(24): a = math.tau * i / 24; r = 500 + 40 * (i % 3); fill(w, P(math.cos(a) * r, math.sin(a) * r, -40 - 40 * (i % 2)), W.unit(P(0.5 * math.cos(a), 0.5 * math.sin(a), -1)), P(math.cos(a + 0.3), math.sin(a + 0.3), 0), (54 - 14 * (i % 3), 10, 92), W.BLUE if i % 3 else HER, "he put his fist through", 446, 1130)
    tube(w, [P(-430, 240, 420), P(-560, 60, 160), P(-520, -160, -200), P(-300, -330, -420)], [110, 96, 80, 56], HER, "they were as cold as ice", 15, 54, lambda t, k: W.BLUE if (k * 5 + int(t * 14) * 3) % 13 == 0 else HER); ball(P(-240, -370, -460), (90, 50, 60), HER, "they were as cold as ice", 32, 13)
    for v in range(4): tube(w, [P(-190, -330 - 34 * v, -480 + 6 * v), P(-90, -330 - 38 * v, -520), P(10, -340 - 38 * v, -510), P(60, -370 - 32 * v, -470)], [24, 21, 19, 13], HER, "they were as cold as ice", 7, 36, lambda t, k: W.BLUE if t > 0.88 else HER)
    tube(w, [P(-240, -330, -470), P(-190, -250, -510), P(-120, -230, -510)], [24, 21, 14], HER, "they were as cold as ice", 7, 36)
    tube(w, [P(500, -800, -300), P(420, -640, -420), P(260, -500, -460), P(110, -440, -450)], [104, 88, 72, 58], HIM, "he got hold of some fingers", 13, 54, lambda t, k: W.BLUE if 0.55 < t < 0.66 else HIM); [tube(w, [P(90, -400 - 34 * v, -450), P(10, -400 - 38 * v, -430), P(-50, -420 - 34 * v, -420)], [22, 20, 14], HIM, "he got hold of some fingers", 6, 36) for v in (0, 1, 2)]
    fc = P(-620, 420, 330); rows(fc, (120, 150, 120), 42, 13, "it was a little face", lambda q, m, i: W.BLUE if q[1] > 0.3 or abs(q[0]) > 0.8 else HER); [ball(fc + P(46 * g + 10, 10, -116), 24, HOUSE, "it was a little face", 14, 12) for g in (-1, 1)]; [fill(w, fc + P(0 + 130 * g + 10 * m * g, 40 - 70 * m, 10 + 8 * m), P(g, 0, -0.4), P(0.2 * math.sin(m), -1, 0), (52, 12, 72), HER if m % 2 else W.BLUE, "it was a little face", 446, 1130) for g in (-1, 1) for m in range(6)]
    mn = P(620, -800, -300); man(w, mn, UP, W.unit(P(-0.8, 0.0, -0.35)), HIM, 2.6, ((0.8, 0.9), (0.9, 2.2)), 0.3, part="there was a man and he could not get home"); hh = mn + UP * 473; [fill(w, hh + UP * (48 + 34 * m) + P(math.cos(q) * (52 - 11 * m) + 12 * m * m, 0, math.sin(q) * (52 - 11 * m)), P(math.cos(q), 0.4, math.sin(q)), UP, (34 - 4 * m, 12, 36), W.BLUE if m == 0 else HIM, "there was a man and he could not get home", 446, 1130) for m in range(4) for q in [math.tau * z / 8 for z in range(8)]]; ball(hh + P(70, 190, 0), 24, W.BLUE, "there was a man and he could not get home", 14, 11)
    [fill(w, P(-560 + 14 * (m % 3) + 130 * c, -880 + 33 * m, -440), UP, P(1, 0, 0.16 * math.sin(m * 2 + c)), (88, 28, 118), W.BLUE if (m + c) % 3 == 0 else (HIM, HOUSE)[(m + c) % 2], "he piled all of the books up against it", 446, 1130) for c in range(3) for m in range(7 - 2 * c)]
    tr = [P(330, 460, 520), P(500, 420, 260), P(560, 330, 60), P(480, 220, -230)]; tube(w, tr, [40, 32, 24, 13], HOUSE, "it was tapping on the glass", 7, 54); [[fill(w, np.array([np.interp(t, [0, 0.33, 0.66, 1], [q[k_] for q in tr]) for k_ in range(3)]) + P(0, g * 52, 20 * g), P(1, 0.3 * g, 0.2), P(-0.3, g, -0.5), (16, 12, 104), W.BLUE if m % 4 == 0 else HER, "it was tapping on the glass", 446, 1130) for g in (-1, 1)] for m, t in enumerate([z / 15 for z in range(16)])]
    for n in range(54): a = n * W.GOLDEN; y = 1 - 2 * (n + 0.5) / 54; r = 680 + 340 * ((n * 0.7549) % 1); c = P(math.cos(a) * math.sqrt(1 - y * y) * r, y * r, abs(math.sin(a)) * math.sqrt(1 - y * y) * r + 120); [fill(w, c, P(0.3, 0.2, -1), P(math.cos(q), math.sin(q), 0.0) + P(0, 0, 0.3 * math.cos(q)), (13, 11, 78), W.BLUE if n % 2 else HER, "it was only snow", 446, 1130) for q in (0, math.pi / 3, 2 * math.pi / 3)] if np.linalg.norm(c) < 1080 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -985, z * 88), UP, X, (83, 11, 83), W.BLUE if (x + z * 2) % 5 == 0 else HIM if (x + z) % 2 else HOUSE, "they put him in a room that he was not supposed to be in", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -985, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were as cold as ice", "he got hold of some fingers", "it was a little face", "it was tapping on the glass", "he piled all of the books up against it", "it was only snow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "window": eye([0, 60, -1880], [0, -20, 0], 68),
    "hand": eye([260, -260, -1480], [-60, -220, 0], 64),
    "outside": eye([-760, 420, 1500], [-160, 60, 0], 72),
}
PARTS = {"nucleus": "Candles", "membrane": "Netting", "cytoplasm": ("Snowflake", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Wolf", "Charge", 2), ("Bear", "Mass", 2), ("Saiga", "Time", 4), ("Megaloceros", "Charge", 2))]
HIVES = []
