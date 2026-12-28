"""It is a pancake and it is rolling and there is a whole village after it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somebodyputittooneartheedge"
SEED = 3064
NAME = "It Has Not Been Eaten Yet"
DESCRIPTION = "It is a pancake and it has got out. It was in the pan, and there was a mother and there were seven children, and they were all looking at it. And they all said, oh please, and they said, oh please, dear nice good mother. And it heard. And it did a jump, and it stood up on its edge, and it went out of the door. And it is rolling down the road like a wheel. And here is a man, and it went past him. And here is a hen, and a duck, and a goose. And it has got a bit of grass stuck in it. And it is ever so fast, because it is thin, and it is downhill, and it never has to stop and turn round. If you roll it slowly it falls over. And if you roll it fast then it only leans, and then it goes round the corner that way, and it is up again. It mends itself! That is what a bicycle does. And nobody is steering it. And there is a pig at the bottom, and there is a stream. And they have got as far as the stream. And I know what happens next, and I have got my finger in the page. And I have not turned it over. And my nan said, are you not going to? And I said, no. It is still going. He has only just said get on my snout."
SUBJECT = "The runaway pancake Norwegian folk tale, rolling pancake chased by a mother and seven children, a rolling disc stays upright"
ORIGIN = {
    "maker": "a mother, with seven children looking at it",
    "today": "it has got a bit of grass stuck in it",
    "needs": "you not to turn the page over",
}
PAN, THEM, GRASS = W.TEAMS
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
    ax = W.unit(P(0.42, 0.10, -0.90))                                        # it stood up on its edge
    x = W.unit(np.cross(UP, ax))
    y = np.cross(ax, x)
    for m in range(8):                                                       # it is a pancake and it has got out
        rr = 440 + 44 * m
        n = round(math.tau * rr / 54)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            d = x * math.cos(g) + y * math.sin(g)
            wob = 26 * math.sin(5 * g) * (m / 7) ** 2 + 14 * math.sin(3 * g + m)
            brown = math.sin(3 * g + 0.02 * rr) + math.cos(5 * g - 0.013 * rr) > 0.72
            fill(w, d * rr + ax * wob, ax, d, (math.tau * rr / n * 0.93, 26 if m == 7 else 18, 43), W.BLUE if m == 7 else (THEM if brown else PAN), "a pancake", 424, 1172)
    way = lambda u: P(-900 + 1800 * u, -770 + 175 * (1 - u) ** 1.4 * 1.0 + 0, -330 + 500 * (u - 0.5) ** 2 * 0 - 260 * math.sin(math.pi * u))
    for i in range(40):                                                      # and it is rolling down the road like a wheel
        u = (i + 0.5) / 40
        t = W.unit(way(u + 0.01) - way(u - 0.01))
        s = W.unit(np.cross(UP, t))
        nn = np.cross(t, s)
        for j in range(-6, 7):
            q = way(u) + s * 53 * j
            fill(w, q, nn, t, (50, 14, 49), W.BLUE if abs(j) == 3 else (THEM if abs(j) < 3 else GRASS), "the road", 424, 1172)
            if abs(j) > 3 and (i * 3 + j) % 3 == 0:
                for k in range(2):
                    fill(w, q + nn * (22 + 24 * k) + t * 8 * k, s, nn + t * 0.4 * k, (16 - 7 * k, 9, 27), GRASS, "the road", 424, 1172)
    for k in range(3):
        d = x * math.cos(0.7 + 0.12 * k) + y * math.sin(0.7 + 0.12 * k)
        for i in range(4):
            fill(w, d * (775 + 34 * i) + ax * 10, ax, d + x * 0.2 * i, (22 - 4 * i, 9, 33), GRASS, "a bit of grass", 424, 1172)
    f0 = lambda u: W.unit(way(u + 0.01) - way(u - 0.01))
    u = 0.24
    man(w, way(u) + UP * 8 + Z * -70, W.unit(UP + X * 0.25), f0(u), THEM, 2.0, ((1.3, 1.1), (1.2, 0.8)), 1.2, part="a mother")
    c = way(u) + Z * -70
    for m in range(4):
        r = 104 - 17 * m
        for i in range(11):
            g = math.tau * i / 11
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, c + UP * (52 + 36 * m) + X * 9 * m + v * r, v + UP * 0.4, UP - v * 0.4, (math.tau * r / 11 * 0.92, 11, 37), W.BLUE if m == 0 else GRASS, "a mother", 424, 1172)
    pn = c + P(215, 420, -30)                                                # it was in the pan
    for m in range(3):
        rr = 26 + 34 * m
        for i in range(5 + 6 * m):
            g = math.tau * i / (5 + 6 * m)
            fill(w, pn + P(rr * math.cos(g), rr * math.sin(g) * 0.9, 0), P(0.2, 0.1, -1), P(math.cos(g), math.sin(g), 0), (math.tau * rr / (5 + 6 * m) * 0.92, 14, 31), W.BLUE if m == 2 else THEM, "a pan", 424, 1172)
    for i in range(5):
        fill(w, pn + P(-100 - 26 * i, -60 - 22 * i, 0), Z, P(1, 0.85, 0), (18, 18, 32), W.BLUE, "a pan", 424, 1172)
    for k in range(7):                                                       # and there were seven children
        u = 0.03 + 0.028 * k
        zz = (-1) ** k * 75 + (150 if k % 3 == 0 else -30)
        man(w, way(u) + Z * zz, W.unit(UP + X * 0.2), f0(u), (GRASS, THEM, PAN)[k % 3], 1.05 + 0.1 * (k % 3), ((1.2, 0.9), (0.9, 1.1)), 1.1, hat=W.BLUE if k % 3 == 1 else None, part="seven children")
    for k, (u, s2, dom) in enumerate(((0.36, 1.0, GRASS), (0.43, 0.8, W.BLUE), (0.50, 1.15, THEM))):        # and here is a hen, and a duck, and a goose
        c = way(u) + Z * -190 + UP * 62 * s2
        t = f0(u)
        for q in W.fibonacci(30):
            fill(w, c + (t * q[0] * 66 + UP * q[1] * 46 + Z * q[2] * 44) * s2, t * q[0] / 66 + UP * q[1] / 46 + Z * q[2] / 44, t, (29 * s2, 11, 29 * s2), dom, "a hen and a duck and a goose", 424, 1172)
        for i in range(4 + (k == 2) * 2):
            fill(w, c + (t * (56 + 8 * i) + UP * (36 + 25 * i)) * s2, Z, UP + t * 0.3, (30 * s2, 28 * s2, 23 * s2), dom if i < 3 + 2 * (k == 2) else PAN, "a hen and a duck and a goose", 424, 1172)
        for e in (-1, 1):
            fill(w, c - UP * 50 * s2 + t * 18 * e, Z, UP, (9, 9, 26 * s2), PAN, "a hen and a duck and a goose", 424, 1172)
    c = way(0.80) + P(0, 40, -120)                                            # and there is a pig at the bottom
    beast(w, c, UP, X * -1, THEM, 1.7, legs=30, neck=(16, 10), ears=22, nose=34, tail=((-12, 10), (-20, 24)), part="a pig")
    for i in range(-3, 4):                                                   # and there is a stream
        for j in range(16):
            q = P(760 + 26 * math.sin(j * 0.9) + 50 * i * 0.6, -640 - 16 * abs(i), 20 + 40 * j)
            fill(w, q, UP, Z, (28, 12, 37), W.BLUE if (i + j) % 5 == 0 else PAN, "a stream", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a pan", "a mother", "limb", "seven children", "a hen and a duck and a goose", "a pig", "a bit of grass", "a pancake", "the road", "a stream")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "chase": eye([-560, -260, -1030], [-520, -500, -400], 100),
    "pig": eye([420, -420, -1080], [560, -700, -400], 92),
    "edge": eye([-1060, 260, 320], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Toaster", "membrane": "Weathercocks", "cytoplasm": ("Chimneys", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
