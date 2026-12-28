"""She said that he ought to have deer, so he had deer.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydidnotmindthehatsbuttheydidnotlikethewind"
SEED = 3712
NAME = "She Said It Was Very Nice but It Wanted Some Deer"
DESCRIPTION = "He was a vicar, and he had a garden in the country, and a lady came to tea, and she was a very grand lady. And she looked out of the window. And she said, it is charming. And she said, but a park ought to have deer. And he said, oh, I quite agree. And he had not got any deer. He had got two donkeys. And she was coming again on the Thursday. So he sent out for some antlers, and they were good ones, with a great many points on, and he got some straps. And the donkeys stood quite still while he did it. And then he thought, why stop at that, and he had a box of oranges, and he tied them on the bay trees, all over, with string. And he put her chair by the window. And she came, and she had her tea, and she looked out. And it was very hot, for England, with all those oranges. And two deer came out from behind the hedge. And they stood on the grass and they looked at her. And one of them opened its mouth. And he had not thought about that. And it was very loud and it went on for a long time, and it finished with a sort of squeak. And she put down her cup. And he said, they do that at this time of year."
SUBJECT = "The Reverend Sydney Smith at Combe Florey, who strapped antlers on his donkeys Jack and Jill and tied oranges to the shrubs."
ORIGIN = {
    "maker": "a grand lady, who said that it wanted some deer",
    "today": "thursday, at tea time",
    "needs": "another box of oranges",
}
FRUIT, GARDEN, DONKEY = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # he tied them on the bay trees all over with string: this is the big one, and the core is in the top of it
    for i, q in enumerate(W.fibonacci(430)):
        if q[2] < -0.70 or q[1] < -0.62: continue
        R = 590 + 34 * math.sin(6 * q[0] + 2) * math.cos(5 * q[1]); fill(w, q * R, W.unit(q + 0.3 * W.tangent_pair(q)[0] * math.sin(i)), W.tangent_pair(q)[1], (64, 10, 104), W.BLUE if i % 6 == 0 else GARDEN, "it was a bay tree", 446, 1130)
    for i, q in enumerate(W.fibonacci(46)):
        if q[2] < -0.62 and abs(q[1]) < 0.55 and abs(q[0]) < 0.6 or q[1] < -0.55: continue
        ball(q * 690, 50, FRUIT, "he tied them on all over with string", 27, 11); rod(q * 690 + UP * 54, q * 690 + UP * 92, 9, W.BLUE, "he tied them on all over with string", 40, 0)
    tube(w, [P(0, -470, 60), P(20, -640, 60), P(0, -800, 60)], [74, 62, 88], FRUIT, "it was a bay tree", 10, 52, lambda t, k: W.BLUE if k % 3 == 0 else FRUIT)
    # the grass, mown in rings
    for r in range(6):
        R = 180 + 104 * r; k = round(math.tau * R / 108)
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, -810, math.sin(a) * R); (fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (92, 10, 98), W.BLUE if (n + r) % 5 == 0 else GARDEN, "she looked out at the grass", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    # two deer came out from behind the hedge
    def antler(o, g, u, k):
        t = np.cross(u, g)
        for e in (-1, 1):
            p = [o + (u * 40 + t * 16 * e) * k, o + (u * 96 + t * 66 * e - g * 24) * k, o + (u * 166 + t * 104 * e - g * 16) * k, o + (u * 238 + t * 92 * e + g * 20) * k]; tube(w, p, [13 * k, 12 * k, 10 * k, 6 * k], FRUIT, "he got some antlers with a great many points on", 6, 30)
            for m, (q, d) in enumerate(((p[1], g * 70 + u * 40), (p[1], t * 74 * e + u * 20), (p[2], g * 60 + u * 40), (p[2], t * 70 * e + u * 36), (p[3], g * 44 + u * 40))): rod(q, q + d * k, 10 * k, FRUIT, "he got some antlers with a great many points on", 34, 0)
    for n, (c, f, k, nk) in enumerate(((P(-400, -770, -470), W.unit(P(-0.35, 0, -1)), 2.5, (52, 92)), (P(430, -770, -430), W.unit(P(-0.65, 0, -0.8)), 2.5, (72, 60)))):
        beast(w, c, UP, f, DONKEY, k, neck=nk, ears=86, nose=46, part="there were two donkeys and they did not mind", trim=W.BLUE); o = c + (f * (72 + nk[0]) + UP * (118 + nk[1])) * k; antler(o, f, UP, k * 0.92)
        [fill(w, o + (f * 6 + (UP * math.cos(v) + np.cross(UP, f) * math.sin(v)) * 40) * k, UP * math.cos(v) + np.cross(UP, f) * math.sin(v), f, (30 * k, 8 * k, 12 * k), GARDEN, "he got some straps", 446, 1130) for v in [math.tau * m / 8 for m in range(8)]]
    # it was very loud and it went on for a long time
    o = P(-400, -770, -470) + (W.unit(P(-0.35, 0, -1)) * 230 + UP * 200) * 2.5 * 0.86
    for r in range(3):
        for m in range(9): v = math.radians(-60 + 120 * m / 8); g = W.unit(P(-0.8, 0.5, -0.4)); a1 = W.unit(np.cross(g, Z)); q = P(-520, -230, -640) + (g * math.cos(v) + a1 * math.sin(v)) * (110 + 74 * r); (fill(w, q, W.unit(np.cross(g, a1)), -g * math.sin(v) + a1 * math.cos(v), (17, 13, 24 + 15 * r), DONKEY, "it opened its mouth and he had not thought about that", 446, 1130) if np.linalg.norm(q) < 1090 else None)
    # she had her tea and she looked out, and he was very pleased
    c = P(-250, -760, 600); f = W.unit(P(0.3, 0, -1)); sit(w, c + UP * 40, f, DONKEY, 1.7, ((1.1, 0.9), (0.6, 0.3)), "she put down her cup"); hd(c + UP * 250, 58, f, W.BLUE, FRUIT, "she put down her cup", 0.8); [fill(w, c + UP * 312 + P(math.cos(v) * 80, 8 * math.sin(3 * v), math.sin(v) * 80), UP, P(math.cos(v), 0, math.sin(v)), (52, 11, 70), GARDEN, "she put down her cup", 446, 1130) for v in [math.tau * m / 10 for m in range(10)]]
    b = P(0, -800, -640); f = W.unit(P(0.4, 0, -0.9)); man(w, b, UP, f, DONKEY, 1.55, ((0.6, 1.0), (0.6, 1.0)), 0.0, part="he said oh I quite agree"); hd(b + UP * 303, 54, f, W.BLUE, W.BLUE, "he said oh I quite agree")
    # the little ones, in a row, in pots
    for n in range(8): a = math.radians(-8 + 196 * n / 7); c = P(math.cos(a) * 890, -330, math.sin(a) * 890); ball(c, 104, GARDEN, "it was a bay tree", 38, 10); [ball(c + q * 118, 24, FRUIT, "he tied them on all over with string", 15, 8) for q in W.fibonacci(8)]; rod(c - UP * 110, c - UP * 260, 22, FRUIT, "it was a bay tree", 50, 0)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got some antlers with a great many points on", "it opened its mouth and he had not thought about that", "he said oh I quite agree", "she put down her cup", "he got some straps")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "park": eye([0, 80, -2150], [0, -160, 0], 72),
    "deer": eye([-150, -500, -1650], [0, -540, -400], 64),
    "tea": eye([-700, -200, 1500], [-100, -350, 0], 76),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Birdcages", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weevil", "Charge", 5), ("Squirrel", "Mass", 3), ("Micromys", "Space", 4), ("Wasp", "Time", 4), ("Gallus", "Mass", 4))]
HIVES = []
