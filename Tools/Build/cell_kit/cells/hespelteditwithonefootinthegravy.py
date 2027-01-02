"""He has got a T, he is looking for an O.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hespelteditwithonefootinthegravy"
SEED = 3880
NAME = "He Could Spell His Name and He Could Tell You the Time"
DESCRIPTION = "It is a pig and he is called Toby and he can read. And there were cards on the floor in a ring, and they had got all the letters on. And you asked him something. And he went round and he had a good look at them, and he put his nose on one, and then he put his nose on the next one, and it was the answer. And he could do sums. And he could tell you what time it was if you held your watch out. And he could tell you what a lady was thinking, but he went red. And people queued all the way down the street, they said that he was cleverer than the prime minister. And he had a book out, about his life. It said that his mum had got into a library when she was having him, and she had eaten most of it."
SUBJECT = "Toby the Sapient Pig, learned pig of London 1817, trained by Nicholas Hoare, spelling with alphabet cards, telling time, autobiography of a pig"
ORIGIN = {
    "maker": "the prime minister, who had come to have a look",
    "today": "it is O, and then it is B",
    "needs": "a potato, for every one that he gets right",
}
CARDS, PIG, PEOPLE = W.TEAMS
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
    FT = {"T": ("111", ".1.", ".1.", ".1.", ".1."), "O": ("111", "1.1", "1.1", "1.1", "111"), "B": ("11.", "1.1", "11.", "1.1", "11."), "Y": ("1.1", "1.1", ".1.", ".1.", ".1."), "I": ("111", ".1.", ".1.", ".1.", "111"), "A": (".1.", "1.1", "111", "1.1", "1.1"), "P": ("11.", "1.1", "11.", "1..", "1.."), "G": (".11", "1..", "1.1", "1.1", ".11"), "R": ("11.", "1.1", "11.", "1.1", "1.1"), "E": ("111", "1..", "11.", "1..", "111"), "2": ("11.", "..1", ".1.", "1..", "111"), "7": ("111", "..1", ".1.", ".1.", ".1."), "4": ("1.1", "1.1", "111", "..1", "..1"), "+": ("...", ".1.", "111", ".1.", "..."), "X": ("1.1", "1.1", ".1.", "1.1", "1.1"), "3": ("11.", "..1", ".1.", "..1", "11."), "9": ("111", "1.1", "111", "..1", "11."), "U": ("1.1", "1.1", "1.1", "1.1", "111")}
    def let(ch, c, rt, up_, s, dom, part, th=13):
        nn = W.unit(np.cross(rt, up_)); nn = nn if nn @ c < 0 or abs(nn[1]) > 0.8 else nn
        for r, row in enumerate(FT[ch]):
            for i, x_ in enumerate(row):
                if x_ == "1": q = c + rt * (i - 1) * s + up_ * (2 - r) * s; (fill(w, q, nn, up_, (s * 0.9, th, s * 0.9), dom, part, 446, 1130) if 440 < np.linalg.norm(q) < 1105 else None)
    # it is Toby, and that is his face
    for e in (-1, 1):
        for r in range(6): t = r / 5; wd = 150 * (1 - t) + 26; b0 = W.unit(P(e * 0.66, 0.74, -0.12)) * 480; q = b0 + P(e * 34 * r, 62 * r - 15 * r * r, -30 * r); [fill(w, q + W.unit(P(0.75, -0.62 * e, 0)) * (j_ - 1) * wd * 0.66, W.unit(P(0.1 * e, 0.3, -1)), W.unit(P(e * 0.5, 1 - 0.45 * r, -0.4)), (wd * 0.6, 14, 62), W.BLUE if j_ == 1 and r < 4 else PIG, "his ears went up when he knew it", 446, 1130) for j_ in range(3)]
    for r in range(13):
        ph = 1.2 - 0.195 * r; k = max(8, round(math.tau * 474 * math.cos(ph) / 72))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); x, y = d[0], d[1]
            if d[2] < 0 and (math.hypot(abs(x) - 0.40, y - 0.25) < 0.17 or math.hypot(x / 0.34, (y + 0.12) / 0.27) < 1 or (abs(x) < 0.52 and 0.36 > y > 0.05 and abs(x) < 0.24) or (abs(x) < 0.42 and -0.62 < y < -0.42)): continue
            fill(w, d * 474, d, W.unit(UP - d * d[1]), (math.tau * 474 * math.cos(ph) / k * 0.9, 9, 86), W.BLUE if (n * 3 + r * 5) % 13 == 0 else PIG, "he is called Toby and he can read", 446, 1130)
    for m in range(5): R = 172 - 6 * m; c = P(0, -62, -470 - 34 * m); k = 18; [fill(w, c + P(math.cos(b) * R, math.sin(b) * R * 0.78, 0), P(math.cos(b), math.sin(b), 0), -Z, (math.tau * R / k * 0.82, 11, 31), W.BLUE if m == 4 else PIG, "he put his nose on it", 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    for (R, k) in ((130, 16), (88, 11), (46, 6)): [fill(w, q, -Z, P(-math.sin(b), math.cos(b), 0), (38, 13, math.tau * R / k * 0.88), PIG if R != 88 else W.BLUE, "he put his nose on it", 446, 1130) for n in range(k) for b in [math.tau * n / k] for q in [P(math.cos(b) * R, -62 + math.sin(b) * R * 0.78, -652)] if math.hypot(abs(q[0]) - 58, (q[1] + 62) * 0.7) > 34]
    for e in (-1, 1): c = W.unit(P(e * 0.40, 0.25, -0.88)) * 508; [fill(w, c + P(math.cos(b), math.sin(b), 0) * 48, W.unit(c), P(-math.sin(b), math.cos(b), 0), (20, 13, 28), CARDS, "he had a good look at them", 446, 1130) for b in [math.tau * n / 10 for n in range(10)]]; ball(c, P(19, 19, 13), PEOPLE, "he had a good look at them", 15, 9); [fill(w, c + P(-40 * 1 + 27 * j_, 78 + 6 * (j_ == 1), 0), W.unit(c), X, (13, 13, 24), PEOPLE, "he had a good look at them", 446, 1130) for j_ in range(4)]
    # there are cards and they have got all of the letters on, and they go right round
    WD = "TOBYPIGABOXETREYAGO"
    for i in range(19):
        a = math.radians(-90 + 360 * i / 19); d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0]); c = d * 800 + UP * (-560 + 24 * (i % 2)); nn = W.unit(-d + UP * 0.45) * (1 if d[2] > 0 else -1) ; nn = W.unit(d * (1 if d[2] < 0.2 else -1) + UP * 0.35); up_ = W.unit(UP - nn * nn[1]); rt = np.cross(nn, up_)
        [fill(w, c + rt * (x_ - 1) * 66 + up_ * (y_ - 1.5) * 68 - nn * 10, nn, up_, (62, 11, 64), W.BLUE if (x_ + y_) % 2 else CARDS, "he was looking for an O", 446, 1130) for x_ in range(3) for y_ in range(4) if np.linalg.norm(c + rt * (x_ - 1) * 66 + up_ * (y_ - 1.5) * 68) < 1100]
        for r, row in enumerate(FT[WD[i]]):
            for j_, x_ in enumerate(row): q = c + rt * (j_ - 1) * 42 + up_ * (2 - r) * 42 + nn * 14; (fill(w, q, nn, up_, (38, 14, 38), PEOPLE if i % 2 else PIG, "he was looking for an O", 446, 1130) if x_ == "1" and np.linalg.norm(q) < 1105 else None)
    # people came from all over, they said that he was cleverer than the prime minister
    FY = -842
    for r in range(7): R = 60 + 90 * r; k = max(6, round(math.tau * R / 96)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (84, 10, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 5 == 0 else PEOPLE if r % 2 else CARDS, "they came to see him in Piccadilly", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i in range(11): a = math.radians(192 + 15.6 * i); R = 440 + 90 * (i % 2); c = P(math.cos(a) * R, FY + 8, math.sin(a) * R); f = W.unit(P(-c[0], 0, -c[2])); C = (PEOPLE, CARDS)[i % 2]; (man(w, c, UP, f, C, 0.85, ((0.5, 2.0), (0.4, 0.4)), 0.1, part="he was cleverer than the prime minister"), hd(c + UP * 167, 26, f, W.BLUE, C, "he was cleverer than the prime minister", i % 3 == 0), [fill(w, c + UP * (192 + 24 * m), UP, f, (38 if m else 60, 22, 38 if m else 60), C, "he was cleverer than the prime minister", 446, 1130) for m in range(2)] if i % 3 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a good look at them", "he put his nose on it", "he was looking for an O", "he was cleverer than the prime minister")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pig": eye([0, 150, -1950], [0, -20, 0], 66),
    "nose": eye([-400, 100, -1650], [0, -40, -500], 44),
    "cards": eye([300, 350, -1750], [0, -520, -500], 50),
}
PARTS = {"nucleus": "Druse", "membrane": "Kites", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corgi", "Charge", 4), ("Harvestman", "Space", 4), ("Silverfish", "Time", 4), ("Tapirus", "Mass", 2), ("Earwig", "Charge", 4))]
HIVES = []
