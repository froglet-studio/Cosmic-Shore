"""A shilling. A WEEK. And I have to find my own dinner.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theywereonthepayrollandtheyweretoldtheywerelazy"
SEED = 4019
NAME = "They Had Got a Job at the Post Office and They Had Paws"
DESCRIPTION = "It is a post office and it is the middle of the night, and it is all cats, and they are at work. And the mice were eating the letters. They ate the money ones the most. And so a man wrote to his boss, and he said, please can I have two shillings to pay for three cats. And the boss wrote back, and he said you may have one shilling, and they must live on mice for the rest of it. And if there are still mice then we will stop their pay. And so there were three cats, and they had a page in the book. And it worked. And then all the post offices wanted one. And there was one called Tibs, and he weighed as much as a big suitcase, and he lived in the basement, and in fourteen years there was not one mouse. And they had to ask for a pay rise and it took ages and it was in Parliament. And now it is all plastic bags and mice cannot do plastic bags."
SUBJECT = "Post Office cats on the payroll, Money Order Office London 1868, one shilling a week, Tibs the Great"
ORIGIN = {
    "maker": "the big one, he is called Tibs",
    "today": "miaow, sign here, miaow, second class",
    "needs": "a pay rise, it is only one and six",
}
CAT, LETTERS, SHELF = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is Tibs, he is as heavy as a suitcase, and he is sitting on all the letters, and the core is his tummy
    PT_ = "he weighed as much as a suitcase and he had never been late"; FY = -800
    for r in range(9):
        y = -430 + 96 * r; R = (560, 585, 580, 560, 535, 515, 500, 470, 400)[r]; k = round(math.tau * R / 86)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k
            if math.sin(a) < -0.62 and abs(y + 20) < 420: continue
            q = P(math.cos(a) * R, y, 40 + math.sin(a) * R); fill(w, q, W.unit(P(math.cos(a), 0.15 * (r - 3) / 3, math.sin(a))), UP, (math.tau * R / k * 0.9, 14, 90), W.BLUE if (r % 3 == 1 and n % 5 == 0) else CAT if r % 3 or math.sin(a) < -0.4 else SHELF, PT_, 446, 1130) if 498 < np.linalg.norm(q) < 1085 else None
    H = P(0, 600, -290); [fill(w, q, W.unit(P(math.cos(b) * math.cos(t) / 250, math.sin(t) / 190, math.sin(b) * math.cos(t) / 200)), P(-math.sin(b), 0, math.cos(b)), (69, 14, math.tau * 225 * math.cos(t) / k * 0.98), W.BLUE if math.sin(b) < -0.78 and -0.75 < t < -0.1 else SHELF if m % 2 and t > 0 else CAT, PT_, 446, 1130) for m in range(8) for t in [math.radians(-77 + 22 * m)] for k in [max(5, round(math.tau * 225 * math.cos(t) / 76))] for n in range(k) for b in [math.tau * (n + 0.5 * (m % 2)) / k] for q in [H + P(math.cos(b) * math.cos(t) * 250, math.sin(t) * 190, math.sin(b) * math.cos(t) * 200)] if np.linalg.norm(q) > 495]
    for e in (-1, 1): [fill(w, H + P(e * (140 + 10 * m), 186 + 50 * m, -30), W.unit(P(0.2 * e, 0.1, -1)), UP, (120 - 34 * m, 26, 48), W.BLUE if m == 1 else CAT, PT_, 446, 1130) for m in range(3)]; ball(H + P(e * 96, 40, -208), P(58, 54, 26), W.BLUE, PT_, 26, 13); fill(w, H + P(e * 96, 40, -246), -Z, UP, (22, 13, 80), SHELF, PT_, 446, 1130); [fill(w, H + P(e * (150 + 60 * g), -66 - 20 * m + 6 * g * (1 - m), -222 + 26 * g), W.unit(P(0, 0.2, -1)), W.unit(P(e, 0.25 * (1 - m), 0)), (10, 11, 54), LETTERS, PT_, 446, 1130) for g in range(3) for m in range(3)]
    fill(w, H + P(0, -30, -240), -Z, X, (30, 16, 44), LETTERS, PT_, 446, 1130); [fill(w, H + P(e * 24, -74, -236), -Z, W.unit(P(1, -0.5 * e, 0)), (12, 14, 46), SHELF, PT_, 446, 1130) for e in (-1, 1)]
    tube(w, [P(540, -480, 120), P(700, -540, -160), P(640, -590, -440), P(420, -610, -600)], [66, 66, 62, 52], CAT, PT_, 10, 72, lambda t, k: W.BLUE if k % 3 == 0 else CAT, th=13); [ball(P(e * 230, -470, -540), P(104, 66, 104), W.BLUE, PT_, 48, 14) for e in (-1, 1)]
    # and those are the other two, they are at work, that one has got a hat on, and there is the mouse
    PW = "they had a page in the book and they had a shilling a week"
    for (i, (x, z, C)) in enumerate(((-560, -520, LETTERS), (560, -640, SHELF))): c = P(x, FY + 90, z); f = W.unit(P(-0.6 * np.sign(x), 0, -0.8)); beast(w, c, UP, f, C, 1.5, legs=52, neck=(44, 34), ears=24, nose=16, tail=((-30, 40), (-20, 80)), part=PW); h = c + f * 100 + UP * 120; [fill(w, h + UP * (24 + 14 * m) + f * (18 if m == 0 else 0), UP, f, (72, 13, 92 - 26 * m), W.BLUE if m else CAT, PW, 446, 1130) for m in range(2)]
    ball(P(60, FY + 40, -800), P(34, 26, 52), W.BLUE, PW, 20, 12); tube(w, [P(60, FY + 30, -750), P(110, FY + 24, -690), P(60, FY + 24, -640)], [6, 6, 6], LETTERS, PW, 4, 36, th=9)
    # and it is all letters, they are in the holes, there is a hole for every town, and there are heaps on the floor
    PL = "that is where the letters go and there is a hole for every town"
    for i in range(15):
        a = math.radians(8 + 164 * i / 14); d = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a))
        for m in range(8):
            q = d * 900 + UP * (FY + 70 + 124 * m)
            if np.linalg.norm(q) > 1060: continue
            fill(w, q - UP * 58, UP, t, (100, 13, 170), SHELF, PL, 446, 1130); fill(w, q + t * 86, t, UP, (100, 13, 104), SHELF, PL, 446, 1130) if m < 7 else None; [fill(w, q + t * (g - 1) * 38 - d * 24 - UP * 6 * (g % 2), W.unit(t + d * 0.4 * (g - 1)), UP, (64, 12, 72), W.BLUE if (g + i + m) % 3 == 0 else LETTERS, PL, 446, 1130) for g in range(3) if (i * 3 + m * 5 + g) % 4]
    for i in range(110):
        b = i * W.GOLDEN; r = 300 + 480 * ((i * 0.7549) % 1); q = P(math.cos(b) * r, FY + 24 + 70 * ((i * 0.5698) % 1), math.sin(b) * r); fill(w, q, W.unit(P(0.4 * math.sin(i), 1, 0.4 * math.cos(2 * i))), W.unit(P(math.cos(i), 0, math.sin(i))), (62, 11, 92), W.BLUE if i % 4 == 0 else LETTERS, "and the mice had eaten the ones with money in", 446, 1130) if np.linalg.norm(q) > 520 else None
    floors.lay(w, "floes", FY - 12, "it was the basement and it was nice and warm", LETTERS, CAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he weighed as much as a suitcase and he had never been late", "they had a page in the book and they had a shilling a week", "that is where the letters go and there is a hole for every town")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tibs": eye([0, 200, -1950], [0, 80, 0], 84),
    "work": eye([-150, -250, -1950], [0, -640, -560], 50),
    "letters": eye([-1300, 200, -1100], [0, -100, 200], 62),
}
PARTS = {"nucleus": "Candles", "membrane": "Signals", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Time", 2), ("Mouse", "Mass", 3), ("WeaverBird", "Space", 4), ("Greyhound", "Charge", 4), ("Musca", "Mass", 4))]
HIVES = []
