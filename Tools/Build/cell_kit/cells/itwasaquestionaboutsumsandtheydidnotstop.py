"""There were two rabbits, and it is now the end of the year.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasaquestionaboutsumsandtheydidnotstop"
SEED = 3794
NAME = "He Said That They Would Have to Be Shut In and Never Die"
DESCRIPTION = "There was a boy, and his father had a job in Africa, at the customs, with the hides and the candle wax. And there was a man there who taught him to count. And it only had nine things in it, and it had a round one, for when there was not any. And he thought, we have been doing it with letters, like the Romans, and it is horrible. And he went home to Pisa, and he wrote a big book. And in the middle of it there was a question about some rabbits. And he said, a man had two of them, and he had a wall all round. And they have to be two months old before they do it. And then they have two more every month. And how many are there at the end of the year. And he drew a little list down the side. And it went one, and one, and two, and three, and five. And you do the last one and the one before. And it was eight, and then it was thirteen. And he had not thought about the smell. And there was a rabbit on the wall, and it was looking over. And it was two hundred and thirty three pairs, and one more month, and it was three hundred and seventy seven. And he said, and you can go on like that for ever. And he turned over the page, and he did one about a lion in a pit. And he never said another thing about it. And it was six hundred years, and then somebody was counting the bits on a fir cone. And it was eight, and it was thirteen. And he counted a daisy. And he sat down. And the rabbits had known about it all along."
SUBJECT = "Leonardo of Pisa, called Fibonacci, and the rabbit problem in his Liber Abaci of 1202."
ORIGIN = {
    "maker": "a man with a list down the side",
    "today": "it is the end of the year, and it is a hundred and forty four pairs",
    "needs": "a much bigger wall",
}
RABBITS, WALL, FIELD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # there were two of them, and then there were more, and it goes round like a daisy
    def rabbit(c, f, u, k_, C_, part):
        f = W.unit(f); u = W.unit(u - f * (u @ f)); s_ = np.cross(u, f); ball(c, P(1, 1, 1) * 44 * k_, C_, part, 27 * k_, 10, lambda q: W.BLUE if (q @ f) < -0.75 else C_); h = c + f * 46 * k_ + u * 34 * k_; ball(h, 27 * k_, C_, part, 21 * k_, 9)
        [fill(w, h + u * (46 + 0 * i) * k_ + s_ * 14 * e * k_ - f * 12 * k_, s_ * e, W.unit(u - f * 0.35), (20 * k_, 11, 58 * k_), W.BLUE if e > 0 else C_, part, 446, 1130) for e in (-1, 1) for i in (0,)]; ball(c - f * 50 * k_ + u * 6 * k_, 15 * k_, W.BLUE, part, 12 * k_, 8)
    n_ = 0
    for i in range(89):
        R = math.sqrt(500 ** 2 + 9700 * i); a = i * 2.399963 + 1.2; q = P(math.cos(a) * R, math.sin(a) * R + 40, -60 - 0.0 * i); k_ = 1.02 + 0.003 * i
        if np.linalg.norm(q) > 1050 or q[1] < -500: continue
        C_ = WALL if i % 8 == 0 else FIELD if i % 8 == 4 else RABBITS; rabbit(q, P(-0.55 * math.cos(a), 0, -1), UP, k_, C_, "and you can go on like that for ever")
    # a man had two of them, and he had a wall all round
    for n in range(40):
        a = math.radians(-14 + 208 * n / 39); o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * 900 + UP * (-650 + 70 * m) + P(-math.sin(a), 0, math.cos(a)) * (30 * (m % 2)), -o, UP, (math.radians(208 / 39) * 900 * 0.9, 13, 65), W.BLUE if (n * 3 + m * 2) % 11 == 0 else WALL, "he had a wall all round", 446, 1130) for m in range(5 + (n % 2)) if np.linalg.norm(o * 900 + UP * (-650 + 70 * m)) < 1100]
    for n in range(22):
        x = -760 + 72.4 * n; z = -math.sqrt(max(0, 860 ** 2 - x * x)) * 0.92; [fill(w, P(x, -830 + 60 * m, z), W.unit(P(x / 900, 0, -1)), UP, (66, 13, 56), W.BLUE if (n + 2 * m) % 7 == 0 else WALL, "he had a wall all round", 446, 1130) for m in range(2) if np.linalg.norm(P(x, -830 + 60 * m, z)) < 1105]
    for r in range(5): R = 380 + 112 * r; k = round(math.tau * R / 114); [fill(w, P(math.cos(a) * R, -760, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (106, 11, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 7 == 0 else FIELD, "he had not thought about the smell", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 760) < 1100]
    # it went one, and one, and two, and three, and five
    for row, ct in enumerate((1, 1, 2, 3, 5)):
        for j_ in range(ct): q = P(150 + (j_ - (ct - 1) / 2) * 108, -700, -300 - 118 * row); (rabbit(q, P(0.3 * math.sin(3 * j_ + row), 0, -1), UP, 0.92, RABBITS if (row + j_) % 3 else WALL, "it went one and one and two and three and five") if 560 < np.linalg.norm(q) < 1050 else None)
    # he wrote a big book, and he drew a little list down the side
    b = P(-440, -756, -540); g = W.unit(P(0.7, 0, -0.6)); man(w, b, UP, g, WALL, 1.75, ((1.2, 1.7), (1.0, 1.3)), 0.2, part="he wrote a big book"); h = b + UP * 343; hd(h, 57, g, W.BLUE, FIELD, "he wrote a big book"); tube(w, [h + UP * 30, h + UP * 66, h + UP * 96 - X * 40, h + UP * 70 - X * 110], [68, 74, 50, 14], WALL, "he wrote a big book", 10, 34, lambda t, k: W.BLUE if t < 0.2 else WALL)
    s_ = np.cross(UP, g); c = b + g * 150 + UP * 190; u_ = W.unit(UP * 0.8 + g * 0.6); nn = W.unit(np.cross(s_, u_)); nn = nn if nn @ g < 0 else -nn; nn = W.unit(-Z * 0.9 + UP * 0.45); u_ = W.unit(UP - nn * nn[1]); s2 = np.cross(nn, u_)
    for e in (-1, 1):
        [fill(w, c + s2 * e * (34 + 56 * i) + u_ * (57 * j_ - 57), W.unit(nn - s2 * e * 0.2), u_, (51, 13, 53), W.BLUE, "he wrote a big book", 446, 1130) for i in range(2) for j_ in range(3)]; [fill(w, c + s2 * e * (34 + 26 * i) + u_ * (62 - 27 * j_) + nn * 16, nn, s2, (9, 10, 20), WALL, "he drew a little list down the side", 446, 1130) for j_ in range(5) for i in range(3) if (e < 0 and i <= (0, 0, 1, 2, 2)[j_]) or (e > 0 and i < 2)]
    # there was a lion in a pit, that was the next one
    c = P(560, -700, -560); 
    for n in range(12): v = math.tau * n / 12; fill(w, c + P(math.cos(v) * 150, 26, math.sin(v) * 130), P(-math.cos(v), 0, -math.sin(v)), UP, (68, 14, 90), WALL if n % 3 else W.BLUE, "he did one about a lion in a pit", 446, 1130)
    f = W.unit(P(-0.4, 0, -1)); ball(c + UP * 70, P(54, 50, 54), RABBITS, "he did one about a lion in a pit", 27, 10); h = c + UP * 158 + f * 34; ball(h, 44, RABBITS, "he did one about a lion in a pit", 20, 9); [fill(w, h - f * 10 + (np.cross(UP, f) * math.cos(v) + UP * math.sin(v)) * 66, W.unit(f), np.cross(UP, f) * math.cos(v) + UP * math.sin(v), (28, 14, 46), W.BLUE if i % 3 == 0 else FIELD, "he did one about a lion in a pit", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 12, endpoint=False))]; [disc(h + f * 46 + np.cross(UP, f) * 17 * e + UP * 10, f, 9, W.BLUE, "he did one about a lion in a pit", 10, 9) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it went one and one and two and three and five", "he wrote a big book", "he did one about a lion in a pit", "and you can go on like that for ever")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "list": eye([150, -250, -1700], [150, -640, -520], 46),
    "book": eye([-350, -300, -1650], [-400, -520, -560], 42),
    "daisy": eye([-900, 500, -1500], [0, 50, 0], 64),
}
PARTS = {"nucleus": "Molecule", "membrane": "Compasses", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Time", 4), ("Latimeria", "Mass", 4), ("StickInsect", "Space", 3), ("Lepas", "Charge", 4), ("Uroplatus", "Space", 4))]
HIVES = []
