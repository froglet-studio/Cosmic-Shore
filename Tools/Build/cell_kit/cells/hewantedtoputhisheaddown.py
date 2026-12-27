"""He has got his head down at last.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewantedtoputhisheaddown"
SEED = 3235
NAME = "It Was Only So They Would Look Smart"
DESCRIPTION = "It is a horse telling it, he is telling you all about it himself. And he was in a field with his mum to begin with and it was nice. And after that he belonged to lots of people. One of them was a lady and she wanted her horses to have their heads up, right up high, because it looked smart. And there is a strap that does it. And every day she said, one more hole. And you cannot pull with your head like that, not going up a hill, and it hurts all down your neck. And his friend Ginger could not stand it and she kicked everything to bits. And after that he pulled a taxi in the snow. And after that he pulled a cart, and he fell down. And in the end somebody bought him who was nice, and there was a man there brushing him, and he looked at the white star on his front, and he said, I know you. And he has got a field again. And so many people read it that they stopped using the strap."
SUBJECT = "Black Beauty by Anna Sewell: the horse in his collar and blinkers with the cruel bearing rein holding his head up, his white star, Ginger, the carriage, the London cab in the snow and the field at the end"
ORIGIN = {
    "maker": "a lady who thought it looked smart",
    "today": "he has got a field again",
    "needs": "nothing on his head at all",
}
FIELD, HORSE, STRAP = W.TEAMS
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
    for m in range(3):                                                       # the collar
        rx, ry = 452 + 62 * m, 500 + 62 * m; n = 44
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), math.sin(a), 0); p = P(v[0] * rx, v[1] * ry - 10, -190 + 44 * abs(m - 1)); fill(w, p, v * (m - 1) - Z * 0.9, P(-v[1] * rx, v[0] * ry, 0), (66, 30, math.tau * (rx + ry) / 2 / n * 0.94), W.BLUE if i % 11 == 0 else STRAP, "it goes round your neck and you pull with it", 446, 1130)
    for e in (-1, 1):                                                        # with brass on it
        rod(P(e * 300, 560, -260), P(e * 380, 800, -300), 30, W.BLUE, "it goes round your neck and you pull with it", 46); ball(P(e * 384, 830, -304), 30, STRAP, "it goes round your neck and you pull with it", 16, 13)
    for i in range(330):                                                     # and he was a horse
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 330; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < 0.02: continue
        p = q * P(470, 500, 860) + Z * -80
        if 470 < np.linalg.norm(p): fill(w, p, q, W.unit(Z - q * q[2]) if abs(q[2]) < 0.95 else UP, (100, 20, 104), W.BLUE if i % 9 == 0 else HORSE, "it is a horse telling it", 446, 1130)
    tube(w, [P(0, 560, 60), P(0, 760, -20), P(0, 900, -60)], [250, 190, 150], HORSE, "it is a horse telling it", 18, 52, lambda t, g: W.BLUE if g % 6 == 0 else HORSE)
    fh = P(0, 940, -110); mz = P(0, 640, -420); d = W.unit(mz - fh); up = W.unit(-Z * 1 - d * (-Z @ d)); LL = np.linalg.norm(mz - fh)      # his head, held up
    for m in range(9):
        t = m / 8; c = fh + d * LL * t; rx = 205 - 80 * math.sin(math.pi * min(1, t * 0.72)) + 16 * (t > 0.85); ry = 150 - 46 * t; n = 19
        for i in range(n):
            a = math.tau * i / n; v = X * math.cos(a) * rx + up * math.sin(a) * ry; p = c + v
            fill(w, p, X * math.cos(a) / rx + up * math.sin(a) / ry, d, (math.tau * (rx + ry) / 2 / n * 0.95, 17, LL / 8 * 0.95), W.BLUE if i in (4, 5) and m in (2, 3) or m == 8 else STRAP if m == 6 or (m == 1) else HORSE, "she said one more hole", 446, 1130)
    for g in range(4): b = math.tau * g / 4; fill(w, fh + d * 92 + up * 180 + (X * math.cos(b) + d * math.sin(b)) * 22, up, X * math.cos(b) + d * math.sin(b), (30, 14, 40), W.BLUE, "he looked at the white star on his front", 446, 1130)
    for e in (-1, 1):
        ball(fh + d * 130 + X * e * 172 + up * 60, 44, W.BLUE, "he looked at the white star on his front", 18, 13, lambda q: FIELD if q[2] < -0.5 else W.BLUE)
        for i in range(3):                                                   # blinkers
            for k in range(3): fill(w, fh + d * (70 + 46 * k) + X * e * (228 + 10 * i) + up * (-6 + 46 * i), X * e, d, (44, 15, 44), STRAP if (i + k) % 2 else W.BLUE, "she said one more hole", 446, 1130)
        for i in range(4): fill(w, fh + UP * (70 + 34 * i) + X * e * (76 + 12 * i) + Z * 20, -Z, UP + X * e * 0.25, (56 - 12 * i, 22, 36), HORSE if i < 3 else W.BLUE, "it is a horse telling it", 446, 1130) if np.linalg.norm(fh + UP * (70 + 34 * i) + X * e * (76 + 12 * i)) < 1108 else None
        q0 = mz + X * e * 142; q1 = P(e * 240, 640, 260); rod(q0, q1, 17, STRAP, "there is a strap that does it", 52, 4)      # there is a strap that does it
        rod(P(e * 560, -70, -170), P(e * 640, -120, 700), 40, W.BLUE, "he pulled a taxi in the snow", 62, 3)      # and shafts
        for (z, sw) in ((-130, 0.25 * e), (560, -0.2 * e)):                  # four legs
            tube(w, [P(e * 300, -470, z), P(e * 316, -680, z - 130 * sw * 2), P(e * 316, -860, z + 60 * sw), P(e * 316, -930, z - 30)], [96, 62, 44, 62], HORSE, "it is a horse telling it", 10, 48, lambda t, g: W.BLUE if t > 2.2 or g % 5 == 0 else HORSE)
    for i in range(11):                                                      # his mane
        for g in range(3): fill(w, P(-60 + 60 * g, 990 - 34 * i, 60 + 26 * i + 10 * g), UP + Z, X * (g - 1) + UP * -0.7 + Z * 0.3, (30, 14, 90), HORSE if (i + g) % 3 else W.BLUE, "it is a horse telling it", 446, 1130) if np.linalg.norm(P(-60 + 60 * g, 990 - 34 * i, 60 + 26 * i)) < 1080 else None
    rod(P(0, 380, 640), P(0, 380, 860), 40, HORSE, "it is a horse telling it", 44)
    for i in range(12): fill(w, P(-44 + 8 * i, 200 - 11 * (i % 4) * 5, 868 + 8 * (i % 3)), Z, UP, (13, 13, 230), HORSE if i % 3 else W.BLUE, "it is a horse telling it", 446, 1130)
    for i in range(-14, 15):                                                 # and he was in a field
        for k in range(-14, 15):
            p = P(66 * i, -970 + 0 * k, 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (62, 14, 62), W.BLUE if (i * 3 + k) % 9 == 0 else FIELD, "he has got a field again", 446, 1130)
    for n in range(150):
        a = n * W.GOLDEN; r = 520 * math.sqrt((n + 0.5) / 150); p = P(math.cos(a) * r, -920, math.sin(a) * r); fill(w, p, P(math.sin(n), 0, math.cos(n)), UP + X * 0.3 * math.sin(2.1 * n), (15, 13, 78), W.BLUE if n % 6 == 0 else FIELD, "he has got a field again", 446, 1130)
    for n in range(26):                                                      # with a fence
        a = -math.pi / 2 + 0.55 + (math.tau - 1.1) * n / 25; v = P(math.cos(a), 0, math.sin(a)); t0 = P(-v[2], 0, v[0])
        for m in range(3): fill(w, v * 800 + UP * (-760 + 60 * m), v, UP, (28, 28, 57), W.BLUE if m == 2 else STRAP, "he has got a field again", 446, 1130)
        for m in range(2): fill(w, v * 800 + t0 * 88 + UP * (-740 + 76 * m), v, t0, (22, 17, 150), FIELD if m else STRAP, "he has got a field again", 446, 1130)
    for n in range(7):                                                       # and trees
        a = 0.25 + (math.pi - 0.5) * n / 6; b = P(math.cos(a) * 880, -640, math.sin(a) * 880); b = b * min(1, 1000 / np.linalg.norm(b)); rod(b, b + UP * 330, 40, STRAP, "he has got a field again", 54, 4)
        ball(b + UP * 420, (150, 130, 140), FIELD, "he has got a field again", 50, 15, lambda q: W.BLUE if q[1] > 0.7 else FIELD, keep=lambda q: True)
    c = P(570, -850, -360); man(w, c, UP, W.unit(P(-0.9, 0, 0.1)), STRAP, 1.7, ((0.9, 1.1), (0.5, 0.4)), 0.15, hat=W.BLUE, part="there was a man there brushing him"); fill(w, c + P(-230, 330, 10), X, UP, (70, 34, 44), W.BLUE, "there was a man there brushing him", 446, 1130)
    c = P(-570, -840, -380); man(w, c, UP, W.unit(P(0.8, 0, -0.5)), FIELD, 1.55, ((0.5, 1.2), (0.4, 0.2)), 0.0, hat=STRAP, part="she thought it looked smart")
    for m in range(4):
        for i in range(12): a = math.tau * i / 12; r = 60 + 26 * m; fill(w, c + P(math.cos(a) * r, 150 - 44 * m, math.sin(a) * r), P(math.cos(a), 0.4, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.5, (math.tau * r / 12 * 0.92, 14, 46), W.BLUE if m == 3 else FIELD, "she thought it looked smart", 446, 1130)
    gg = P(-590, -700, 330); beast(w, gg, UP, W.unit(P(0.5, 0, -0.8)), STRAP, 1.35, legs=70, neck=(44, 60), ears=14, nose=38, tail=((-18, -10), (-26, -70)), horns=None, trim=W.BLUE, part="his friend Ginger", head_turn=0.0)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he looked at the white star on his front", "there is a strap that does it", "she said one more hole", "there was a man there brushing him", "she thought it looked smart", "his friend Ginger", "limb", "it goes round your neck and you pull with it", "he pulled a taxi in the snow", "it is a horse telling it", "he has got a field again")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([420, 760, -1130], [0, 560, -100], 82),
    "man": eye([960, -520, -820], [200, -420, -100], 88),
    "ginger": eye([-980, -120, -640], [-100, -200, 100], 94),
}
PARTS = {"nucleus": "Boots", "membrane": "Horseshoes", "cytoplasm": ("Clover", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Bee", "Mass", 4), ("Swift", "Space", 3))]
HIVES = []
