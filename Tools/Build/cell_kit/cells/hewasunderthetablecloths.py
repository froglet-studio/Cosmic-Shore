"""It is the washing and there is a man in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasunderthetablecloths"
SEED = 3399
NAME = "It Said Hiss When He Went In"
DESCRIPTION = "He was a very large man and he had not got any money. So he wrote a letter to a lady, and it said how nice she was, and he wrote it to her friend as well. And it was the same letter. He had only changed the name. And they lived next door to each other. So they put the two of them side by side on the table. And they said, right. And one of them asked him round. And he had just started on the talking when the other one ran in, and she said, your husband is coming, and he has got half of the town with him. And he said, where can I go. And they looked at the chimney. And they looked at him. And there was a very big basket, for the wash, and he got in, and there was a lot of him, and they put the shirts on top, and the socks, and the greasy napkins, and he said that there was never such a smell. And two men came and they picked it up, and they had to have another go. And her husband met them in the hall. And he said, what is that. And she said, it is the washing, what does it look like. And they took it down to the river, where the mud is. And they tipped it in. And he was hot, and he was half cooked, and it was January. And he said that it went hiss, like a horseshoe. And he told somebody all about it in the pub. And it was the husband, in a false beard. And the lady asked him round again on the Wednesday. And he went."
SUBJECT = "Sir John Falstaff in the buck basket, The Merry Wives of Windsor by Shakespeare: Mistress Ford and Mistress Page, dirty laundry, tipped into the Thames at Datchet Mead."
ORIGIN = {
    "maker": "two ladies who had got the same letter",
    "today": "it is nearly at the river",
    "needs": "to get out of it",
}
KNIGHT, LINEN, BASKET = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for h in range(9):                                                        # there was a very big basket, for the wash
        y = -150 - 78 * h; R = 640 - 0.00036 * (y + 150) ** 2; k = 44
        for i in range(k):
            a = math.tau * i / k; wv = (i // 2 + h) % 2; e = P(math.sin(a), 0, -math.cos(a) * 0.86); fill(w, e * (R + (17 if wv else -9)) + UP * y, e, UP, (math.tau * R / k * 0.93, 22, 73), W.BLUE if (i + h * 3) % 13 == 0 else BASKET if wv or h % 3 else LINEN, "a very big basket, for the wash", 446, 1130) if np.linalg.norm(e * R + UP * y) < 1100 else None
    for i in range(52): a = math.tau * i / 52; e = P(math.sin(a), 0, -math.cos(a) * 0.86); fill(w, e * 668 + UP * (-86 + 14 * (i % 2)), W.unit(e + UP * (0.8 if i % 2 else -0.2)), P(math.cos(a), 0, 0.86 * math.sin(a)) + UP * 0.35, (52, 46, 90), W.BLUE if i % 4 == 0 else BASKET, "a very big basket, for the wash", 446, 1130)
    for x in range(-6, 7): [fill(w, P(x * 82, -800, z * 82), -UP, X, (78, 20, 78), BASKET if (x + z) % 2 else W.BLUE, "a very big basket, for the wash", 446, 1130) for z in range(-6, 7) if math.hypot(x, z) < 6.3]
    rows(P(0, 40, 60), (590, 560, 520), 76, 18, "there was a lot of him", lambda q, m, i: W.BLUE if (i % 5 == 0) else LINEN if m % 4 == 1 else KNIGHT, lambda q: q[1] > -0.12 and not (q[2] < 0.1 and (q[0] / 0.80) ** 2 + ((q[1] - 0.02) / 0.80) ** 2 < 1) and q[1] < 0.93)
    for i in range(22): a = math.radians(-14 + 208 * i / 21); e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, 40, -300) + e * P(482, 462, 0), -Z, e, (76, 26, 66), W.BLUE if i % 2 else KNIGHT, "there was a lot of him", 446, 1130)
    for i in range(26): a = math.tau * i / 26; e = P(math.cos(a), 0, math.sin(a)); [fill(w, P(0, 588 + 26 * q, -40) + e * (196 - 30 * q), W.unit(UP + e * 0.4 * (1 if i % 2 else -1)), e, (46, 13, 88), LINEN if i % 2 else W.BLUE, "he had still got his ruff on", 446, 1130) for q in (0, )]
    fc = P(0, 740, -90); rows(fc, (178, 170, 166), 46, 16, "he was a very large man", lambda q, m, i: LINEN if q[1] < -0.32 and q[2] < 0.2 else W.BLUE if q[1] > 0.6 else KNIGHT)
    for g in (-1, 1): ball(fc + P(g * 62, 34, -150), 24, W.BLUE, "he was a very large man", 16, 12); ball(fc + P(g * 62, 32, -170), 12, LINEN, "he was a very large man", 10, 10); [fill(w, fc + P(g * (26 + 26 * m), -46 + 12 * m * (m - 1), -172 + 5 * m), -Z, P(1, 0.5 * g * (m - 1), 0), (28, 20, 22), LINEN, "he was a very large man", 446, 1130) for m in range(4)]; fill(w, fc + P(g * 66, 78, -146), -Z, P(1, -0.3 * g, 0), (24, 16, 62), LINEN, "he was a very large man", 446, 1130)
    ball(fc + P(0, -8, -178), (36, 32, 32), KNIGHT, "he was a very large man", 20, 13); [fill(w, fc + P((m - 2) * 32, -110 - 40 * q + 12 * abs(m - 2), -140 + 10 * q), -Z, UP, (28 - 5 * q, 16, 38), LINEN if (m + q) % 3 else W.BLUE, "he was a very large man", 446, 1130) for m in range(5) for q in range(3)]
    disc(fc + P(0, 140, 0), P(0.2, 1, -0.2), 214, LINEN, "he was a very large man", 48, 16, lambda t: W.BLUE if t > 0.95 else LINEN); ball(fc + P(20, 180, 0), (128, 58, 120), LINEN, "he was a very large man", 42, 14); [fill(w, fc + P(130 + 38 * m, 190 + 30 * math.sin(m * 0.9), 40), P(0, 0.4, -1), P(1, 0.4 - 0.25 * m, 0), (52 - 6 * m, 15, 40), W.BLUE if m % 2 else KNIGHT, "he was a very large man", 446, 1130) for m in range(5)]
    for g in (-1, 1): ar = [P(g * 560, 280, -100), P(g * 720, 90, -230), P(g * 690, -90, -420), P(g * 560, -170, -640)]; tube(w, ar, [130, 108, 88, 66], KNIGHT, "he said that there was never such a smell", 14, 50, lambda t, k: LINEN if k % 3 == 1 else W.BLUE if t > 0.88 else KNIGHT, 17); hh = ar[-1]; [tube(w, [hh + X * (z - 1.5) * 28, hh + P((z - 1.5) * 34, -30, -60), hh + P((z - 1.5) * 34, -90, -70)], [16, 15, 12], KNIGHT, "he said that there was never such a smell", 6, 30) for z in range(4)]
    for n in range(9):                                                        # and they put the shirts on top, and the socks
        a = math.radians(-78 + 30 * n) if n < 4 else math.radians(100 + 34 * (n - 4)); a = [-1.9, -1.2, -0.42, 0.42, 1.1, 1.8, 2.5, 3.2, 3.9][n]; e = P(math.sin(a), 0, -math.cos(a) * 0.86); t = P(math.cos(a), 0, 0.86 * math.sin(a)); L = 6 + n % 3; wd = 3 if n % 2 else 2
        for h in range(L):
            for q in range(-wd, wd + 1): c = e * (712 + 14 * math.sin(q * 1.6 + h)) + UP * (-60 - 62 * h) + t * q * 58 * (1 - 0.02 * h); fill(w, c, e + t * 0.4 * math.cos(q * 1.6 + h), UP, (55, 15, 59), W.BLUE if (h == L - 1 or (q + h) % 5 == 0) else (LINEN, KNIGHT, LINEN)[n % 3], "and the socks and the greasy napkins", 446, 1130) if np.linalg.norm(c) < 1095 else None
    for g in (-1, 1):                                                         # two men came and they picked it up
        c = P(g * 330 - 40, -940, -560); man(w, c, UP, W.unit(P(-1, 0, -0.3)), (LINEN, KNIGHT)[g > 0], 1.25, ((0.5, 1.6), (0.5, 1.6)), 0.8, hat=BASKET, part="they had to have another go")
    rod(P(-560, -640, -590), P(500, -640, -590), 26, BASKET, "they had to have another go", 50, 4)
    for x in range(-12, 13): [fill(w, P(x * 82, -960 + 26 * math.sin(x * 0.7 + z * 0.5), z * 82), P(0.3 * math.cos(x * 0.7 + z * 0.5), 1, 0.2 * math.cos(x * 0.7 + z * 0.5)), X, (78, 15, 78), W.BLUE if (x + z * 2) % 4 == 0 else BASKET, "it went hiss like a horseshoe", 446, 1130) for z in range(-7, 9) if np.linalg.norm(P(x * 82, -960, z * 82)) < 1085]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was a very large man", "he had still got his ruff on", "they had to have another go", "he said that there was never such a smell", "and the socks and the greasy napkins", "there was a lot of him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 700, -1400], [0, 420, 0], 70),
    "men": eye([40, -700, -1640], [0, -760, 0], 58),
    "side": eye([1180, 120, -800], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Bakes", "membrane": "Washing", "cytoplasm": ("Sock", "streams"), "sky": "Dockside"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Charge", 4), ("Carassius", "Time", 4), ("Zebra", "Mass", 2), ("Heron", "Space", 4), ("Quetzal", "Mass", 4))]
HIVES = []
