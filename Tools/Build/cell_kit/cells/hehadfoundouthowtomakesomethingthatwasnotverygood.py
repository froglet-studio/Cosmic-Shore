"""It is some glue and it does not stick.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadfoundouthowtomakesomethingthatwasnotverygood"
SEED = 3688
NAME = "They All Fell Out While Everybody Was Standing Up"
DESCRIPTION = "There was a man and he made glue. And he was trying to make the strongest one there had ever been. And he got it wrong. And it was the weakest one there had ever been. And it would hold on, and then if you asked it to let go then it would let go. And he thought that it was wonderful, and he went round telling people, and he did it for five years. And they said, what is it for. And he said, I do not know. And there was another man, and he sang in a choir. And he had some bits of paper in his book, to show him which song it was, and it was quite a thick book. And they stood up. And he opened it. And they all came out, and they went down like a lot of little birds, and they went under the lady in front. And he was on the wrong song, and it was a loud one. And it was a very long sermon. And he was sitting there, and he thought, I know what that is for. And they had not got any white paper next door, they only had yellow. And that is the only reason. And now there is one on the fridge, and there is one on the telephone, and there is one on the back of a man's coat and he does not know. And it says milk."
SUBJECT = "The Post-it note: Spencer Silver's weak adhesive at 3M, and Art Fry whose bookmarks fell out of his hymn book in the choir."
ORIGIN = {
    "maker": "a man who had tried to make a strong one",
    "today": "they have all come out and they are all still up in the air",
    "needs": "the milk",
}
CHOIR, BOOK, PAPERS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it was quite a thick book: it is open behind the core, as big as a barn door, and he is on the wrong song
    for e in (-1, 1):
        for i in range(10):
            for j in range(-6, 7):
                x = e * (46 + 90 * i); z = 600 - 190 * math.sin(min(1, i / 5) * math.pi * 0.5) - 26 * i; p = P(x, 88 * j + 40, z); sl = W.unit(P(0.45 * e * (1 if i < 3 else -0.55), 0, -1)); line = i in (2, 3, 4, 5, 6, 7) and j in (-4, -2, 0, 2, 4) and (i * 3 + j) % 5
                (fill(w, p, sl, UP, (85, 13, 83), CHOIR if line else W.BLUE if i == 9 or abs(j) == 6 else BOOK, "it was quite a thick book", 446, 1130) if 500 < np.linalg.norm(p) < 1090 else None)
        for i in range(10): [(fill(w, P(e * (46 + 90 * i), s_ * 600 + 40, 640 - 190 * math.sin(min(1, i / 5) * math.pi * 0.5) - 26 * i), UP * s_, X, (110, 16, 84), CHOIR if i % 3 else W.BLUE, "it was quite a thick book", 446, 1130) if np.linalg.norm(P(e * (46 + 90 * i), s_ * 600 + 40, 640 - 190 * math.sin(min(1, i / 5) * math.pi * 0.5) - 26 * i)) < 1096 else None) for s_ in (-1, 1)]
    # and they all came out, and they went down like a lot of little birds: every one is a square with its bottom edge curling up
    for n in range(46):
        t = n / 45; a = math.radians(-200 + 520 * t); R = 640 + 190 * math.sin(n * 1.3); c = P(math.cos(a) * R, 690 - 1240 * t + 60 * math.sin(n * 2.1), math.sin(a) * R * 0.92)
        if c[2] < -300 and abs(c[0]) < 460 and c[1] < 300: continue
        nn = W.unit(P(0.7 * math.sin(n * 1.9), 0.5 * math.cos(n * 1.1), -1)); u = W.unit(np.cross(UP, nn)); u = W.unit(u + np.cross(nn, u) * 0.6 * math.sin(n * 2.7)); v = np.cross(nn, u); S = 74 + 26 * ((n * 0.5698) % 1)
        for j in range(3): g = (0, 0.35, 0.95)[j]; cc = c + v * S * (0.66 - 0.66 * j) + nn * S * (0, 0.05, 0.28)[j]; (fill(w, cc, W.unit(nn - v * -g), W.unit(v * math.cos(g) - nn * math.sin(g)), (S * 1.9, 11, S * 0.62), W.BLUE if j == 0 and n % 3 == 0 else PAPERS if n % 8 else CHOIR, "they went down like a lot of little birds", 446, 1130) if 480 < np.linalg.norm(cc) < 1090 else None)
    # the choir, in two rows on each side, and they are all standing up with their mouths open
    for e in (-1, 1):
        for r in range(2):
            for n in range(4):
                b = P(e * (560 + 120 * r - 26 * n), -600 + 150 * r, -470 + 170 * n); f = W.unit(P(-e, 0, -0.55)); D_ = CHOIR if (n + r) % 3 else BOOK
                if not 640 < np.linalg.norm(b + UP * 110) < 1000 or np.linalg.norm(b) > 1080: continue
                for m in range(5): Rr = 66 - 7 * m; [fill(w, b + UP * (22 + 42 * m) + P(math.cos(q), 0, math.sin(q)) * Rr, W.unit(P(math.cos(q), 0.2, math.sin(q))), UP, (math.tau * Rr / 7 * 0.92, 12, 40), W.BLUE if m == 4 else D_, "he sang in a choir and it was a loud one", 446, 1130) for q in [math.tau * z_ / 7 for z_ in range(7)]]
                h = b + UP * 266; ball(h, 40, W.BLUE, "he sang in a choir and it was a loud one", 21, 12, lambda q, f=f, D2=(PAPERS if n % 2 else BOOK): D2 if q @ f < 0.05 or q[1] > 0.6 else W.BLUE); fill(w, h + f * 46 - UP * 12, f, UP, (20, 14, 26), CHOIR, "he sang in a choir and it was a loud one", 446, 1130); fill(w, b + UP * 170 + f * 80, W.unit(f + UP * 0.8), UP, (70, 13, 50), PAPERS, "he sang in a choir and it was a loud one", 446, 1130)
    # this is him, and he is looking down at them, and there is a lady in front, and one has gone on her hat
    b = P(-130, -830, -560); f = P(0, 0, 1); man(w, b, UP, f, BOOK, 1.75, ((1.1, 1.0), (1.1, 1.0)), 0.0, part="he was on the wrong song"); hd(b + UP * 340, 56, P(0.2, -0.5, 1), W.BLUE, CHOIR, "he was on the wrong song"); [fill(w, b + UP * 210 - f * 74 + X * 0, W.unit(-f + UP * 0.1), UP, (78, 12, 74), PAPERS, "there is one on the back of a man's coat and he does not know", 446, 1130)]
    b = P(180, -840, -600); [fill(w, b + UP * (24 + 48 * m) + P(math.cos(q), 0, math.sin(q)) * (110 - 13 * m), W.unit(P(math.cos(q), 0.3, math.sin(q))), UP, (math.tau * (110 - 13 * m) / 10 * 0.92, 13, 46), W.BLUE if m == 0 else CHOIR, "they went under the lady in front", 446, 1130) for m in range(6) for q in [math.tau * z_ / 10 for z_ in range(10)]]; h = b + UP * 350; hd(h, 52, P(-0.3, -0.2, 1), W.BLUE, BOOK, "they went under the lady in front"); disc(h + UP * 50, W.unit(P(0.1, 1, -0.2)), 112, BOOK, "they went under the lady in front", 38, 13); fill(w, h + UP * 84 + P(20, 0, -20), W.unit(P(0.2, 1, -0.4)), X, (66, 12, 66), PAPERS, "they went under the lady in front", 446, 1130)
    [fill(w, P(x_, -868, z_), UP, P(math.sin(x_), 0, math.cos(x_)), (70, 11, 70), PAPERS, "they went under the lady in front", 446, 1130) for x_, z_ in ((-30, -560), (60, -470), (330, -430), (-330, -400), (90, -640), (-290, -600)) if np.linalg.norm(P(x_, -868, z_)) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is one on the back of a man's coat and he does not know", "he was on the wrong song", "they went under the lady in front", "he sang in a choir and it was a loud one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "book": eye([0, 60, -2050], [0, 20, 0], 86),
    "him": eye([-60, -280, -1750], [-20, -540, -300], 58),
    "side": eye([1150, 600, -1150], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Belfry", "membrane": "Tracery", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("ViolinBeetle", "Mass", 4), ("Zebra", "Space", 2), ("Paradisaea", "Charge", 4), ("Centrocercus", "Time", 4))]
HIVES = []
