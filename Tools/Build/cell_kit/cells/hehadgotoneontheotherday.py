"""It is a bear and he is losing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotoneontheotherday"
SEED = 3337
NAME = "It Was His Idea to Have a Ring"
DESCRIPTION = "There was a boy who lived up a mountain, and there was not anybody else up there. It was only him and an old lady, and she had found him. And he was all red, and he was ever so strong. He was only about as big as a bucket and he had an axe that was bigger than he was. And he had not got any clothes on, just a sort of a bib with a word on. And he had a stool that was a tree, he had pulled it up. And he was lonely. So he got to know everybody. There was the bear, and the monkey, and the hare, and the deer. And they could all talk, and he could do it back. And he said, let us have a wrestling match, and I will be the one who says go. And they made a ring, and they had rice balls for a prize. And the monkey went with the hare, and the hare won, and the monkey said it was not fair. And then the bear said, what about you. And he was as big as the house. And the boy got him round one leg. And everybody stopped eating. And the bear started to go. And they came to a river on the way home and there was no bridge, so he gave a big tree a push and it fell over across it. And there was a man on the other side who had only stopped for a drink. And he worked for somebody important. And he said, how old is he. And he went to be a knight, and he used to send the old lady things."
SUBJECT = "Kintaro the Golden Boy, Japanese folk hero of Mount Ashigara: the superhumanly strong red child in a bib with a huge axe sumo wrestles a bear while monkey, hare and deer look on"
ORIGIN = {
    "maker": "some animals, with their feet",
    "today": "somebody has gone over on his back",
    "needs": "a bigger bear",
}
BOY, RING, BEAR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for q in W.fibonacci(330):                                                # and he was as big as the house
        if q[2] < -0.5 and q[1] < 0.72: continue
        p = q * P(560, 545, 540) + P(0, 0, 40); fill(w, p, q, UP + X * 0.2 * math.sin(q[1] * 9), (62, 24, 72), W.BLUE if q[2] < -0.36 and q[1] < 0.7 else BEAR, "he was as big as the house", 446, 1130)
    hd = P(150, 700, -170); ball(hd, (178, 160, 160), BEAR, "the bear said what about you", 46, 18); sn = hd + P(20, -50, -170); ball(sn, (82, 62, 84), W.BLUE, "the bear said what about you", 32, 14); ball(sn + P(4, 34, -84), 28, BOY, "the bear said what about you", 20, 12)
    for g in (-1, 1): ball(hd + P(g * 140, 120, 10), 62, BEAR, "the bear said what about you", 30, 14, lambda q: W.BLUE if q[2] < -0.4 else BEAR); [fill(w, hd + P(g * 78 + 15 * a, 28 + 15 * b, -156), -Z, X, (17, 24, 17), RING, "the bear said what about you", 446, 1130) for a, b in ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1))]
    for g, e, h in ((-1, P(-820, 330, -150), P(-930, 560, -240)), (1, P(800, 140, -280), P(700, -140, -560))):      # and the bear started to go
        tube(w, [P(g * 480, 300, -60), (P(g * 480, 300, -60) + e) / 2 + UP * 30, e, h], [118, 112, 98, 84], BEAR, "the bear started to go", 14, 50, lambda t, k: W.BLUE if k % 5 == 0 else BEAR); d = W.unit(h - e); ball(h + d * 50, 88, BEAR, "the bear started to go", 34, 14); [fill(w, h + d * 150 + W.tangent_pair(d)[0] * 34 * q, W.tangent_pair(d)[1], d, (18, 18, 44), W.BLUE, "the bear started to go", 446, 1130) for q in (-1, 0, 1)]
    for g, kn, ft in ((-1, P(-440, -700, -330), P(-250, -720, -560)), (1, P(520, -560, -430), P(690, -400, -640))): tube(w, [P(g * 300, -440, 0), kn, ft], [140, 118, 96], BEAR, "he got him round one leg", 14, 50, lambda t, k: W.BLUE if k % 5 == 0 else BEAR); d = W.unit(ft - kn); disc(ft + d * 60, d, 92, W.BLUE, "he got him round one leg", 34, 16, lambda t: RING if 0.4 < t < 0.75 else W.BLUE)
    c = P(-20, -850, -660); f = P(-0.95, 0, 0.3); man(w, c, UP, f, BOY, 1.65, ((1.7, 0.5), (1.6, 1.0)), 0.9, part="he was only about as big as a bucket"); hd = c + UP * 182 * 1.65      # and the boy got him round one leg
    [fill(w, hd + (P(math.cos(a), 0, math.sin(a)) * 34 + UP * 34) * 1.3, P(math.cos(a), 0.9, math.sin(a)), UP, (30, 14, 34), RING, "he was only about as big as a bucket", 446, 1130) for a in [math.tau * i / 7 for i in range(7)]]
    [fill(w, c + UP * (92 + 34 * r) * 1.3 + P(-0.6, 0, -0.8) * 72 + P(-0.8, 0, 0.6) * 31 * q, P(-0.6, 0, -0.8), UP, (28, 14, 42), W.BLUE if q == 0 and r == 1 else RING, "just a sort of a bib", 446, 1130) for r in range(3) for q in (-1, 0, 1)]
    ax = P(600, -770, -360); rod(ax, ax + P(-20, 330, -30), 20, W.BLUE, "he had an axe that was bigger than he was", 46); [fill(w, ax + P(-20 + g * (40 + 34 * m), 330 + 30 * (q - 1) * (1 + 0.5 * m), -30), -Z, UP, (32, 20 - 4 * m, 30 * (1 + 0.5 * m)), W.BLUE if m == 2 else BOY, "he had an axe that was bigger than he was", 446, 1130) for g in (-1,) for m in range(3) for q in range(3)]
    k = 46                                                                    # and they made a ring
    for r, R in enumerate((800, 860)): [fill(w, P(math.cos(a) * R, -760 + 24 * r, math.sin(a) * R * 0.8), P(math.cos(a), 1 - r, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (54, 46, math.tau * R / k * 0.9), W.BLUE if i % 4 == 0 else RING, "they made a ring", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -760, math.sin(a) * R * 0.8)) < 1110]
    for i in range(150): a = i * W.GOLDEN; r = 760 * math.sqrt((i + 0.5) / 150); p = P(math.cos(a) * r, -885, math.sin(a) * r * 0.86); fill(w, p, UP, X, (80, 22, 80), W.BLUE if i % 7 == 0 else BOY if i % 3 else RING, "they made a ring", 446, 1130) if np.linalg.norm(p) < 1112 else None
    beast(w, P(-880, -480, -250), UP, P(0.9, 0, -0.4), RING, 1.15, 110, (50, 96), 30, 38, ((-16, 10), (-20, 0)), None, BOY, "the hare and the deer"); [tube(w, [P(-770, -220, -300) + P(0, 0, g * 14), P(-750 + 10 * g, -130, -300 + 60 * g), P(-700, -60, -300 + 80 * g)], [13, 12, 9], BOY, "the hare and the deer", 5, 34, lambda t, k: BOY) for g in (-1, 1)]
    hr = P(880, -520, -120); tube(w, [hr, hr + P(-6, 80, -10), hr + P(-20, 140, -20)], [66, 58, 40], RING, "the hare and the deer", 11, 36, lambda t, k: W.BLUE if k == 0 else RING); ball(hr + P(-40, 196, -40), 50, RING, "the hare and the deer", 26, 13); [tube(w, [hr + P(-30, 236, -40 + 22 * g), hr + P(-10, 330, -36 + 36 * g)], [16, 14], BOY, "the hare and the deer", 6, 36, lambda t, k: W.BLUE if k == 1 else BOY) for g in (-1, 1)]
    mk0 = P(-690, -600, 330); sit(w, mk0, P(0.7, 0, -0.7), BOY, 1.2, ((0.9, 1.9), (0.8, 1.9)), "the monkey said it was not fair")
    for n in range(3): ball(P(330 + 62 * n, -838 + 0 * n, -560 + 20 * n), (36, 30, 32), W.BLUE if n % 2 else RING, "they had rice balls for a prize", 22, 12)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the bear said what about you", "he was only about as big as a bucket", "just a sort of a bib", "he had an axe that was bigger than he was", "limb", "the hare and the deer", "they had rice balls for a prize")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([200, -480, -1460], [-20, -640, 0], 64),
    "bear": eye([-300, 260, -1400], [40, 240, 0], 76),
    "ring": eye([1020, 420, -1040], [100, -260, 0], 84),
}
PARTS = {"nucleus": "Hedgehogs", "membrane": "Woodside", "cytoplasm": ("Acorn", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Swift", "Space", 4), ("Bee", "Mass", 3))]
HIVES = []
