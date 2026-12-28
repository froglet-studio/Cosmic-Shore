"""They are both going over it and only one of them wanted to.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadwrittenhimandhewassickofhim"
SEED = 3740
NAME = "He Pushed Him Off and They Wore Black Hats to the Office"
DESCRIPTION = "There was a doctor and nobody was ever ill, so he sat at his desk and he made up a man. And the man was very clever, and he could tell where you had been from your trousers. And everybody loved him. And the doctor did not. And he wanted to write a big book about knights, and every morning there was a sack of letters, and they were all for the man, and there was one that wanted to be his housekeeper. And his mum said, you leave him alone. And he went on his holidays, and there was a waterfall, and it was a very big one, and it was all smoke. And he looked at it. And he thought, that would do. So he made up another man, who was very bad, and he had not been in it before, and he put them on a little path. And they had hold of each other. And over they went. And he shut the book, and he wrote it in his diary, it only said, killed him. And there was an awful row. And twenty thousand people sent their magazine back, and there was a lady who hit him with her handbag, and men went to the office with black round their hats. And he held out for eight years. And then he said, oh, all right. And it turned out that he had never gone over at all, and he had been in Tibet, and he had only let go of the hat."
SUBJECT = "Arthur Conan Doyle killing off Sherlock Holmes with Moriarty at the Reichenbach Falls in 1893, and the readers in mourning."
ORIGIN = {
    "maker": "a doctor nobody ever came to, who was sick of him",
    "today": "he is on his holidays, and there is a waterfall",
    "needs": "eight years off, and then oh all right",
}
WATER, COATS, HATS = W.TEAMS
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
    # there was a waterfall, and it was a very big one, and it was all smoke
    import random; rr_ = random.Random(1893)
    for n in range(40):
        a = math.radians(2 + 176 * (n + 0.5) / 40); o = P(math.cos(a), 0, math.sin(a)); y = 900 - 300 * abs(math.cos(a)) ** 2 - rr_.uniform(0, 60); k = 0
        while y > -640:
            L = rr_.choice((70, 95, 130, 170)); R = 640 + 60 * math.sin(3.1 * a) + 90 * (max(0, y) / 900) ** 2 * -1 + 70 * (n % 2); q = o * R + UP * (y - L / 2)
            if rr_.random() > 0.16: fill(w, q, -o, UP, (30, 12, L * 0.92), W.BLUE if (n + k) % 3 == 0 else WATER, "it was a very big one", 446, 1130) if np.linalg.norm(q) < 1090 else None
            y -= L + 8; k += 1
    # it came off the top in a great curl
    for n in range(26): a = math.radians(2 + 176 * (n + 0.5) / 26); o = P(math.cos(a), 0, math.sin(a)); H = 900 - 300 * abs(math.cos(a)) ** 2; [fill(w, o * (650 + 74 * m) + UP * (H + 26 * m - 6 * m * m), W.unit(UP - o * (0.5 - 0.3 * m)), P(-math.sin(a), 0, math.cos(a)), (68, 12, 66), WATER if (n + m) % 3 else W.BLUE, "it came over the top", 446, 1130) for m in range(3)]
    # there was a little path, and they were on it, and over they went
    for e in (-1, 1):
        for n in range(20):
            a = math.radians(90 + e * (92 + 58 * n / 19)); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); y = 250 - 9 * n if e < 0 else 40 - 6 * n
            [fill(w, o * (650 + 62 * r) + UP * y, UP, t, (58, 18, math.radians(58 / 19) * (650 + 62 * r) * 0.92), W.BLUE if r == 0 and n % 3 == 0 else HATS, "he put them on a little path", 446, 1130) for r in range(3) if n < 15]
            for m in range(7):
                q = o * (700 + 34 * m + 34 * math.sin(2.1 * n + m)) + UP * (y - 60 - 88 * m); fill(w, q, W.unit(-o + 0.3 * t * math.sin(n * 1.7 + m) + UP * 0.2), UP, (66, 17, 80), HATS if (n * 2 + m) % 5 < 2 else COATS if (n + m) % 7 == 0 else W.BLUE if (n + m) % 9 == 0 else HATS, "it was a black wet cliff", 446, 1130) if n < 15 and n % 2 == 0 and np.linalg.norm(q) < 1090 else None
    # they had hold of each other, and only one of them wanted to
    c = P(-50, -330, -640); U_ = W.unit(P(0.42, 0.9, -0.1)); S_ = W.unit(np.cross(U_, Z))
    for e in (-1, 1):
        u = W.unit(U_ - S_ * 0.26 * e); f = -S_ * e - Z * 0.3; f = W.unit(f - u * (f @ u)); b = c + S_ * 200 * e - U_ * 190; C_ = COATS if e > 0 else WATER
        man(w, b, u, f, C_, 1.75, ((1.2, 1.5), (1.1, 2.1)), 0.8, part="they had hold of each other"); h = b + u * 343; hd(h, 60, f, W.BLUE, HATS if e < 0 else COATS, "they had hold of each other"); s_ = np.cross(u, f)
        for m in range(5): R = 72 + 20 * m; [fill(w, b + u * (190 - 36 * m) - f * 12 * m + (f * math.cos(v) + s_ * math.sin(v)) * R, W.unit(f * math.cos(v) + s_ * math.sin(v) + u * 0.5), u, (math.tau * R / 10 * 0.8, 11, 35), W.BLUE if m == 4 else C_, "they had hold of each other", 446, 1130) for v in np.linspace(0.9, math.tau - 0.9, 8)]
    # he had only let go of the hat
    c2 = P(230, 330, -640); ti = W.unit(P(0.35, 1, -0.3)); a_, b_ = W.tangent_pair(ti); ball(c2, P(78, 60, 78), HATS, "he had only let go of the hat", 24, 11, lambda q: W.BLUE if abs(q[0]) < 0.14 or abs(q[2]) < 0.14 else HATS); ball(c2 + ti * 68, 15, COATS, "he had only let go of the hat", 14, 9)
    for e in (-1, 1): [fill(w, c2 - ti * 26 + a_ * e * (92 + 26 * m) + b_ * 34 * i, W.unit(ti + a_ * e * 0.4), a_, (31, 10, 24), HATS if m else COATS, "he had only let go of the hat", 446, 1130) for m in range(3) for i in (-1, 0, 1)]
    # twenty thousand people sent their magazine back
    for i in range(54): a = math.radians(196 + 148 * ((i * 0.618) % 1)) if i % 3 == 0 else i * W.GOLDEN; t = (i * 0.7549) % 1; R = 500 + 70 * (i % 3); q = P(math.cos(a) * R, -640 + 90 * ((i * 0.5698) % 1) - 30, math.sin(a) * R) * 1.0; nn = W.unit(P(math.sin(i), 1.6, math.cos(2.3 * i))); d = W.tangent_pair(nn)[i % 2]; s_ = np.cross(nn, d); [fill(w, q + s_ * 31 * e, W.unit(nn + s_ * 0.35 * e), d, (58, 9, 82), W.BLUE if e > 0 else (COATS, WATER)[i % 2], "they sent their magazine back", 446, 1130) for e in (-1, 1)]
    # men went to the office with black round their hats
    for n in range(8): a = math.radians(-158 + 136 * n / 7); o = P(math.cos(a), 0, math.sin(a)); b = o * 760 - UP * 790; g = W.unit(-o + UP * 0.0); man(w, b, UP, g, HATS, 1.2, ((0.4, 0.6), (0.4, 0.6)), 0.0, part="they wore black hats to the office"); h = b + UP * 235; hd(h, 40, W.unit(g + UP * 0.4), W.BLUE, WATER, "they wore black hats to the office"); tube(w, [h + UP * 30, h + UP * 42, h + UP * 116], [64, 36, 40], COATS, "they wore black hats to the office", 8, 32, lambda t, k: WATER if 0.3 < t < 0.55 else COATS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had hold of each other", "he had only let go of the hat", "it was a very big one", "they wore black hats to the office")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "them": eye([-150, -50, -1750], [-20, -120, -640], 46),
    "hat": eye([100, 250, -1600], [180, 280, -600], 48),
    "up": eye([-300, -750, -800], [60, 420, 400], 86),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Rainclouds", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harvestman", "Space", 4), ("Ailurus", "Charge", 4), ("Caprella", "Mass", 4), ("Tadpole", "Time", 4), ("Macrochelys", "Charge", 4))]
HIVES = []
