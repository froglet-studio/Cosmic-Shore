"""It is three cards and the last one is wrong.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheisblinkingatyou"
SEED = 3345
NAME = "It Was Supposed to Be an Ace"
DESCRIPTION = "There was an old countess, and she knew three cards. If you put your money on them, one after the other, then you won. And she had never told her sons. And there was a man who never played, he only watched. He sat up all night and he watched, and he said, I can not risk what I need. And he heard about it and he could not think of anything else. So he pretended to be in love with the girl who lived there. And she told him where the door was. And he hid behind the stove. And the old lady came home from a ball, and they took her hair off, and her dress, and she was tiny, and she sat in the chair by herself and rocked. And he came out and he said, do not be frightened, tell me the three cards. And she said, it was a joke. And he got a gun out, and it had nothing in it. And she fell over backwards. And three nights after that somebody looked in at his window. And she came in, in her slippers. And she said, three, and seven, and ace. And he put it all on the three. And it won. And the next night he put it all on the seven. And the whole room stopped to look. And then it was the ace. And he turned his card over and he said, ace wins. And the man said, your queen has lost. And he looked, and it was the queen. And she winked at him."
SUBJECT = "The Queen of Spades by Pushkin and Tchaikovsky: Hermann the gambler, the old countess's secret of three cards, three, seven, ace, her ghost, and the queen of spades that winks"
ORIGIN = {
    "maker": "the old lady, in her slippers",
    "today": "she is winking",
    "needs": "to have stopped at two",
}
GOWN, SPADE, GOLD = W.TEAMS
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
    for i in range(-8, 9):                                                    # and it was the queen
        for j in range(-11, 9):
            p = P(i * 74, j * 74 - 40, 190 + 0 * i); ed = abs(i) == 8 or j in (-11, 8)
            if 456 < np.linalg.norm(p) < 1112: fill(w, p, -Z, UP, (70, 22, 70), GOLD if ed else W.BLUE if (i + j) % 2 else SPADE, "your queen has lost", 446, 1130)
    def spade(c, k, dom, part, u=1):
        for r, row in enumerate(("0001000", "0011100", "0111110", "1111111", "1111111", "0101010", "0011100")): [fill(w, c + P((q - 3) * k, u * (3 - r) * k, 0), -Z, UP, (k * 0.94, 20, k * 0.94), dom, part, 446, 1130) for q in range(7) if row[q] == "1"]
    spade(P(-430, 470, 130), 30, GOLD, "it was the queen of spades"); spade(P(430, -690, 130), 30, GOLD, "it was the queen of spades", -1)
    on = lambda x, y, r=486: P(x, y, -math.sqrt(max(0.0, r * r - x * x - y * y)))      # and she winked at him
    for m in range(9): t = m / 8; p = on(-270 + 200 * t, 40 + 40 * math.sin(math.pi * t), 490); fill(w, p, p, P(1, 0.6 * math.cos(math.pi * t), 0), (22, 18, 29), SPADE, "she is winking", 446, 1130); p = on(-270 + 200 * t, 40 - 44 * math.sin(math.pi * t), 490); fill(w, p, p, P(1, -0.6 * math.cos(math.pi * t), 0), (22, 18, 29), SPADE, "she is winking", 446, 1130)
    [fill(w, on(-170 + 24 * a, 40 + 24 * b, 492), on(-170, 40), UP, (22, 18, 22), GOLD, "she is winking", 446, 1130) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b or True]
    for m in range(9): t = m / 8; p = on(70 + 210 * t, 50 - 46 * math.sin(math.pi * t), 490); fill(w, p, p, P(1, -0.6 * math.cos(math.pi * t), 0), (28, 20, 30), SPADE, "she is winking", 446, 1130); [fill(w, p - UP * 30, p, P(0.3 * (t - 0.5), -1, 0), (12, 14, 28), SPADE, "she is winking", 446, 1130)] if m % 2 else None
    for g in (-1, 1): [fill(w, on(g * (80 + 34 * m), 150 + (40 if g < 0 else 4) + 22 * math.sin(m * 0.6), 490), on(g * (80 + 34 * m), 160), X, (20, 18, 33), GOLD, "she is winking", 446, 1130) for m in range(6)]
    for m in range(9): x = -100 + 25 * m; p = on(x, -210 - 24 * math.cos(x / 64) + 0.12 * x, 490); [fill(w, p + UP * 22 * q, p, X, (20, 18, 24), GOLD, "she is winking", 446, 1130) for q in (0, 1)]
    for m in range(4): p = on(0, 30 - 40 * m, 492 + 7 * m); fill(w, p, p, UP, (16 + 6 * m, 20, 38), SPADE, "she is winking", 446, 1130)
    for i in range(24):                                                       # the crown
        a = math.radians(-105 + 210 * i / 23); v = P(math.sin(a), 0, -math.cos(a)); [fill(w, v * (420 + 12 * r) + UP * (300 + 52 * r), v + UP * 0.3, UP, (70, 22, 49), W.BLUE if r == 1 and i % 2 else GOLD, "she had got a crown on", 446, 1130) for r in range(3)]
        if i % 4 == 2: [fill(w, v * (460 + 6 * m) + UP * (456 + 44 * m), v, UP, (74 - 20 * m, 20, 41), GOLD, "she had got a crown on", 446, 1130) for m in range(3)]; ball(v * 480 + UP * 610, 26, SPADE, "she had got a crown on", 18, 11)
    for g in (-1, 1):                                                         # her hair, and then her dress
        for q in range(4): tube(w, [P(g * (440 + 26 * q), 280 - 10 * q, -150 + 60 * q), P(g * (520 + 26 * q), 60, -160 + 60 * q), P(g * (500 + 30 * q), -200, -170 + 60 * q), P(g * (560 + 24 * q), -330, -190 + 60 * q)], [30, 34, 32, 18], SPADE, "they took her hair off", 7, 48, lambda t, k, q=q: W.BLUE if (k + q) % 5 == 0 else SPADE)
    for h in range(7):
        y = -440 - 72 * h; R = 330 + 78 * h - 4 * h * h; k = round(math.radians(230) * R / 74)
        for i in range(k): a = math.radians(-115 + 230 * (i + 0.5) / k); v = P(math.sin(a), 0, -math.cos(a) * 0.8); p = v * R + UP * y; fill(w, p, v + UP * 0.7, UP - v * 0.6, (math.radians(230) * R / k * 0.93, 20, 76), GOLD if (i + h) % 7 == 0 or abs(a) < 0.12 else W.BLUE if (i - h) % 7 == 0 else GOWN, "tiny in the chair by herself", 446, 1130) if 460 < np.linalg.norm(p) < 1105 and p[2] < 160 else None
    for h in range(2): [fill(w, (P(math.sin(a), 0, -math.cos(a)) * (380 + 80 * h)) + UP * (-420 + 26 * h + 20 * (i % 2)), UP + P(math.sin(a), 0, -math.cos(a)) * 0.2, P(math.sin(a), 0.1, -math.cos(a)), (44, 13, 74), W.BLUE if h else GOWN, "tiny in the chair by herself", 446, 1130) for i, a in enumerate([math.radians(-110 + 220 * z / 29) for z in range(30)])]
    num = {"3": ("111", "001", "111", "001", "111"), "7": ("111", "001", "010", "010", "010"), "A": ("010", "101", "111", "101", "101")}
    for n, ch in enumerate("37A"):                                            # three, and seven, and ace
        c = P(-760 + 20 * n, 330 - 330 * n, -200 - 90 * n) if n < 2 else P(-690, -350, -420); f = W.unit(P(0.45, 0, -1)); s = W.unit(np.cross(UP, f))
        [fill(w, c + s * i * 44 + UP * j * 46, f, UP, (41, 14, 43), GOLD if abs(i) == 2 or abs(j) == 3 else W.BLUE, "three and seven and ace", 446, 1130) for i in range(-2, 3) for j in range(-3, 4)]; [fill(w, c + f * 22 - s * (q - 1) * -32 + UP * (2 - r) * 32, f, UP, (30, 16, 30), GOWN, "three and seven and ace", 446, 1130) for r, row in enumerate(num[ch]) for q in range(3) if row[q] == "1"]
    c = P(690, -800, -330); man(w, c, UP, P(-0.75, 0, -0.6), GOWN, 2.0, ((0.9, 1.9), (0.6, 2.0)), 0.2, part="he turned his card over"); 
    c = P(810, -180, -170); sit(w, c, P(-0.7, 0, -0.7), SPADE, 1.4, ((0.6, 0.1), (0.6, 0.1)), "somebody looked in at his window"); [fill(w, c + P(0.5, 0, 0.5) * 70 + UP * (20 + 50 * r) + P(0.7, 0, -0.7) * 36 * q, P(0.7, 0, 0.7), UP, (30, 14, 48), GOLD, "somebody looked in at his window", 446, 1130) for r in range(4) for q in (-1, 0, 1)]; [fill(w, c - UP * (72 - 26 * math.cos(b) * -1 + 40) + P(0.7, 0, 0.7) * -130 * math.sin(b) + P(0.7, 0, -0.7) * 50 * g, UP, P(0.7, 0.3 * math.sin(b), 0.7), (18, 16, 36), GOLD, "somebody looked in at his window", 446, 1130) for g in (-1, 1) for b in [-0.9 + 0.3 * z for z in range(7)]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she is winking", "three and seven and ace", "it was the queen of spades", "she had got a crown on", "limb", "he turned his card over", "somebody looked in at his window")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-260, 60, -1380], [0, 20, 0], 66),
    "him": eye([1100, -260, -1080], [400, -420, 0], 78),
    "cards": eye([-1060, 160, -1080], [-440, -20, 0], 78),
}
PARTS = {"nucleus": "Orderinthecourt", "membrane": "Suits", "cytoplasm": ("Pawn", "even"), "sky": "Candlelight"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Anglerfish", "Charge", 2), ("Tomopteris", "Mass", 4), ("Ailurus", "Space", 4), ("Whale", "Space", 2))]
HIVES = []
