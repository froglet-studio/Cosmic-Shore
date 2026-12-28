"""It is a goose and it is gold and there are seven people stuck to it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheonlywantedafeather"
SEED = 3057
NAME = "Do Not Touch Him Either"
DESCRIPTION = "It is a goose, and all of its feathers are gold. And there is a boy, and he has got it under his arm, and he is only walking along. He has not noticed. And there is a girl who has got hold of it by the wing, because she only wanted one, and she can not let go. And there is her sister, and she said, let go, and she got hold of her. And there is the other one. And then there is a vicar! He said, you ought to be ashamed, running after a boy, and he got hold of her by the back of her cardigan. And now he is running after a boy. And there is another man who only wanted to tell him that it was time for the christening. And two men with a spade. And they all have to go wherever he goes. They go through a hedge and they go through a pond and he sits down for his sandwich and they all fall over. And there is a king who has got a girl who never laughs. She has not ever laughed, not once, and he has had all the clowns in. And she looks out of the window. And that did it! She could not stop. And it was the vicar that did it, he had one shoe. And you know how he got the goose? There was a little grey man in the wood, and he asked for a bit of cake. And his brothers had said no. That is all. It was ash cake, and it was horrible, and he said, you can have half."
SUBJECT = "The Golden Goose, seven people stuck in a line behind a boy, the princess who never laughed, Brothers Grimm"
ORIGIN = {
    "maker": "a little grey man who asked for a bit of cake",
    "today": "the vicar has lost a shoe",
    "needs": "nobody else to touch anybody",
}
SKY, THEM, GOLDEN = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for k, q in enumerate(W.fibonacci(470)):                                 # it is a goose, and all of its feathers are gold
        R = P(600, 455, 440)
        o = q * R
        if q[2] < -0.1 and np.hypot(o[0] + 30, o[1] - 10) < 330:
            continue
        n = W.unit(q / R)
        al = X - n * n[0]
        fill(w, o + UP * -20, n + X * 0.22, al, (58, 14, 74), W.BLUE if k % 11 == 0 else GOLDEN, "a goose", 424, 1172)
    neck = [P(-480, 180, -60), P(-700, 390, -130), P(-700, 620, -170), P(-560, 760, -190)]
    tube(w, neck, [170, 112, 88, 84], GOLDEN, "its neck", 14, 44, lambda u, g: W.BLUE if 1.35 < u < 1.5 else GOLDEN)
    hd = P(-590, 800, -200)
    for q in W.fibonacci(70):
        fill(w, hd + q * P(130, 98, 96), q, W.tangent_pair(q)[0], (44, 14, 44), GOLDEN, "its face", 424, 1172)
    for i in range(6):
        for e in (-1, 1):
            fill(w, hd + P(-130 - 30 * i, -10 + e * (24 - 3 * i) - 8 * i, -10), UP * e, X, (84 - 11 * i, 17, 29), SKY, "its face", 424, 1172)
    for e in (-1, 1):
        fill(w, hd + P(-44, 34, 94 * e), Z * e, X, (34, 16, 34), W.BLUE, "its face", 424, 1172)
        fill(w, hd + P(-50, 34, 106 * e), Z * e, X, (15, 14, 15), THEM, "its face", 424, 1172)
    for e in (-1, 1):                                                        # somebody has got hold of it by the wing
        for r in range(4):
            for i in range(11 - r):
                u = i / 10
                a = 0.25 + 0.5 * u
                q = P(-120 + 560 * u - 40 * r, 330 + 330 * u - 105 * r * (0.6 + 0.6 * u), e * (330 + 190 * math.sin(u * 1.8) + 14 * r))
                fill(w, q, P(-0.2, 0.15, e), P(math.cos(a), -math.sin(a) * 1.4, 0), (56, 13, 122), W.BLUE if r == 3 else GOLDEN, "its wing", 424, 1172)
    for i in range(-3, 4):
        for j in range(3):
            fill(w, P(590 + 74 * j, 130 + 46 * j, 62 * i * (1 + 0.25 * j)), UP + X * -0.5, X + UP * 0.6 + Z * 0.2 * i, (56, 14, 80), W.BLUE if j == 2 else GOLDEN, "its tail", 424, 1172)
    tr = lambda u: P(-760 + 1560 * u, -770 + 200 * math.sin(math.pi * u) * 0.5 + 26 * math.sin(9 * u), -620 + 300 * abs(2 * u - 1) ** 2)      # and there are seven people stuck to it
    for i in range(34):
        u = (i + 0.5) / 34
        t = W.unit(tr(u + 0.01) - tr(u - 0.01))
        s = np.cross(UP, t)
        for j in range(-3, 4):
            fill(w, tr(u) + s * 52 * j - UP * 12, UP, t, (49, 12, 46), W.BLUE if abs(j) == 3 else SKY, "the road", 424, 1172)
    for k in range(8):
        u = 0.05 + 0.128 * k
        c = tr(u)
        t = W.unit(tr(u + 0.02) - tr(u - 0.02))
        lean = W.unit(UP - t * (0.10 + 0.05 * k) if k else UP)
        boy = k == 0
        man(w, c, lean, -t, THEM if k % 3 != 2 else SKY, 1.85 + 0.12 * (k % 2), ((1.35, 0.35), (0.3, 1.35)) if not boy else ((0.5, 0.2), (1.2, 0.9)), 0.7, hat=W.BLUE if k in (3, 5, 6) else None, part="stuck")
        for i in range(-2, 3):
            fill(w, c + lean * 100 * 1.8 + P(0, 0, 0) - t * 0 + np.cross(t, UP) * 0 + t * 62 + lean * 24 * i, t, lean, (74 - 8 * abs(i), 12, 22), W.BLUE, "a cardigan", 424, 1172)
    sh = P(330, -560, -760)                                                  # he had one shoe
    for i in range(4):
        fill(w, sh + X * 26 * i, UP, X, (30, 34 - 7 * i, 24), W.BLUE, "a shoe", 424, 1172)
    tw = P(690, 0, 330)                                                      # and there is a king who has got a girl who never laughs
    for j in range(21):
        for i in range(20):
            g = math.tau * (i + 0.5 * (j % 2)) / 20
            o = P(math.cos(g), 0, math.sin(g))
            y = -700 + 56 * j
            if 11 <= j <= 14 and o @ W.unit(P(-0.35, 0, -1)) > 0.86:
                continue
            fill(w, tw + UP * y + o * 168, o, UP, (49, 20, 52), W.BLUE if j in (10, 20) else SKY, "a tower", 424, 1172)
    for j in range(7):
        rr = 215 - 29 * j
        n = max(5, round(math.tau * rr / 50))
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, tw + UP * (490 + 46 * j) + o * rr, o + UP * 0.6, UP - o * 0.6, (math.tau * rr / n * 0.9, 15, 50), THEM, "a tower", 424, 1172)
    man(w, tw + P(-30, -120, -100), UP, W.unit(P(-0.35, 0, -1)), THEM, 1.35, ((1.2, 0.9), (1.2, 0.9)), 0.3, part="she could not stop")
    for k in range(16):
        g = 0.8 * k
        q = tw + P(-90 - 17 * k, 130 + 11 * k + 30 * math.sin(g), -230 - 22 * k + 24 * math.cos(g))
        fill(w, q, Z, X + UP * math.cos(g), (20, 9, 20), W.BLUE, "ha", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its face", "stuck", "limb", "a cardigan", "a shoe", "she could not stop", "its wing", "its neck", "its tail", "a goose", "a tower", "the road", "ha")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1165], [0, 0, 0], 122),
    "line": eye([-240, -420, -1130], [40, -560, -400], 106),
    "goose": eye([-1000, 560, -560], [-300, 300, 0], 96),
    "her": eye([440, 160, -560], [690, -20, 330], 88),
}
PARTS = {"nucleus": "Clutch", "membrane": "Geniescloud", "cytoplasm": ("Shoe", "even"), "sky": "Wildflowers"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3), ("Bee", "Mass", 3))]
HIVES = []
