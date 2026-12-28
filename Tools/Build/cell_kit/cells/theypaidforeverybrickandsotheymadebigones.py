"""How many bricks is that? One. It is just a big one.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theypaidforeverybrickandsotheymadebigones"
SEED = 4165
NAME = "It Took Two Men to Lift It and It Counted as One"
DESCRIPTION = "It is a wall and all the bricks at the bottom are little and all the bricks at the top are enormous. And there was a king and he had lost America, and it had cost a lot. And so somebody counted the bricks. And if you made a thousand you had to pay four shillings. And there was a man who had a brick place, and he scratched his head, and he said, a thousand of what? And he made his mould bigger. And it was twice as big. And it was still one brick. And so the house only had half as many, and the bricklayers said, my back. And there was one as big as a baby's bath. And the king's men came with a ruler, and they said, right, if it is bigger than this it is double. And so they went back a bit. And that is how old a house is, you look at the bricks. And some people made it out of wood, and they hung tiles on the front to look like bricks, and they were so good that you had to knock on it. And a tile was not a brick. And then there was a tax on tiles. And it went on for sixty-six years. And there is a wall in Measham, and they are called gobs, and you can go and put your arms round one. And a cat sits on it. And it only needs the one."
SUBJECT = "Brick tax 1784 to 1850, Joseph Wilkes gob bricks Measham, mathematical tiles"
ORIGIN = {
    "maker": "the kiln, it is still warm and the cat knows",
    "today": "scrape, plonk, OOF, scratch, tap tap, one",
    "needs": "a cushion on top of the wall",
}
BRICK, BIG, KINGSMAN = W.TEAMS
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
    # that is the wall, it goes round the core, the bricks get bigger and bigger, and the top one is as big as a bus
    FY = -800; PW = "that is the wall and it starts with little ones"; y = FY + 20; r = 0
    while y < 700:
        t = (y + 780) / 1480; h = 46 + 190 * t ** 1.5; L = h * 2.15; R = min(860, math.sqrt(max(1, 1060 ** 2 - (y + h) ** 2))) if y > 0 else min(860, math.sqrt(max(1, 1060 ** 2 - y ** 2))); n = max(6, int(R * math.radians(252) / (L + 12)))
        for i in range(n + 1):
            a = math.radians(-36) + math.radians(252) * (i + 0.5 * (r % 2)) / n
            if a > math.radians(217): continue
            c = P(math.cos(a) * R, y + h / 2, math.sin(a) * R); b0 = P(math.cos(a), 0, math.sin(a)); C = BRICK if t < 0.42 else BIG; m = max(1, round(L / 96)); s_ = P(-math.sin(a), 0, math.cos(a)); mv = max(1, round(h / 92))
            col = W.BLUE if (i * 3 + r) % 11 == 0 else KINGSMAN if (i * 5 + r * 2) % 9 == 0 else C
            [fill(w, c + s_ * ((k_ - (m - 1) / 2) * L / m) + UP * ((v - (mv - 1) / 2) * h / mv) - b0 * 0, b0, UP, (L / m - (1 if 0 < k_ < m - 1 else 7), 30 + 50 * t, h / mv - 6), col, PW, 446, 1130) for k_ in range(m) for v in range(mv)]
        y += h + 9; r += 1
    # that is the big one, two men are lifting it, that is the king's man with the ruler, and that is the cat
    PB = "that is a big one and it counts as one"; o = P(0, FY + 330, -760); [fill(w, o + P((i - 1.5) * 96, (j - 0.5) * 92, k_ * 60), Z, UP, (95, 16, 90), W.BLUE if (i, j) == (1, 1) and k_ < 0 else BIG, PB, 446, 1130) for i in range(4) for j in range(2) for k_ in (-1, 1)]; [fill(w, o + P((i - 1.5) * 96, 102, 0), UP, X, (104, 16, 92), BIG, PB, 446, 1130) for i in range(4)]
    PL = "those are the men and one of them has got a bad back"
    for (x, s_) in ((-310, 1), (310, -1)): c = P(x, FY + 14, -720); f = P(s_, 0, 0); man(w, c, W.unit(P(-0.1 * s_, 1, 0)), f, BRICK, 1.8, ((0.9, 1.4), (0.9, 1.4)), 0.3, part=PL); hd(c + P(-0.1 * s_ * 352, 352, 0), 50, f, W.BLUE, KINGSMAN, PL, False); fill(w, c + P(-0.1 * s_ * 400, 406, 0), UP, X, (112, 18, 96), BRICK, PL, 446, 1130)
    PK = "that is the king's man and he has come with a ruler"; c = P(-560, FY + 14, -470); f = W.unit(P(0.8, 0, -0.6)); man(w, c, UP, f, KINGSMAN, 1.8, ((0.9, 2.0), (0.7, 1.4)), 0.0, part=PK); hd(c + UP * 352, 50, f, W.BLUE, W.BLUE, PK, True); [fill(w, c + UP * 410 + P(math.cos(b), 0, math.sin(b)) * 58, W.unit(P(math.cos(b), 0.15, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (70, 15, 112), KINGSMAN, PK, 446, 1130) for m in range(3) for b in [math.tau * m / 3 + 0.2]]; [fill(w, c + f * 176 + UP * (30 + 62 * g), f, UP, (34, 13, 58), W.BLUE if g % 2 else KINGSMAN, PK, 446, 1130) for g in range(9)]
    PC = "and that is the cat and it only needs the one"; c = P(0, FY + 486, -760); ball(c, P(70, 50, 44), KINGSMAN, PC, 24, 12); ball(c + P(-84, 54, -6), P(38, 36, 36), KINGSMAN, PC, 21, 12); [fill(w, c + P(-84 + 22 * e, 100, -6), Z, UP, (20, 12, 26), W.BLUE, PC, 446, 1130) for e in (-1, 1)]; [fill(w, c + P(82 + 16 * g, 0 + 30 * g, 0), X, UP, (16, 16, 32), W.BLUE if g == 3 else KINGSMAN, PC, 446, 1130) for g in range(4)]
    for i in range(20): a = math.radians(18 * i + 4); c = P(math.cos(a) * 560, FY + 40, math.sin(a) * 560); [fill(w, c + UP * 38 * g + P(math.cos(2 * i + g), 0, math.sin(2 * i + g)) * 12, UP, P(math.cos(i + 0.3 * g), 0, math.sin(i + 0.3 * g)), (48, 32, 92), W.BLUE if g == 2 else BRICK, "and those are some little ones, there are lots", 446, 1130) for g in range(1 + i % 4)]

    floors.lay(w, "herringbone", FY - 6, "star", KINGSMAN, BRICK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the cat and it only needs the one", "that is a big one and it counts as one", "that is the king's man and he has come with a ruler")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wall": eye([-60, 160, -1950], [0, 20, 0], 92),
    "big one": eye([-60, -200, -1950], [0, -500, -740], 48),
    "side": eye([-1200, 900, -1300], [0, 0, 0], 80),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Gaslights", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Space", 2), ("Minnow", "Charge", 5), ("Beaver", "Mass", 2), ("Manatee", "Time", 2), ("Podiceps", "Mass", 4))]
HIVES = []
