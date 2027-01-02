"""It goes ding, and that is how you know it is still there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "dinginthefog"
SEED = 3014
NAME = "Nobody Is Ringing It, It Is Only the Sea"
DESCRIPTION = "It is a bell in a cage on a sort of a fat bottle, and it is all on its own in the middle of the sea. And there is nobody in it. There are four hammers, and they just hang there. And when a wave comes, it leans over, and one of the hammers falls on it. Ding. And then it leans back, and it is a different one. Dong. So it never does a tune, and it never does it when it is flat. If it is flat then you do not need it. The worse it is, the more it rings! And it is so that the boats know where the rock is when it is foggy. You turn the engine off and you all go shh. And there is a sea lion on it. There is always a sea lion. He is fast asleep, with a bell going in his ear, and he does not mind. And it has got a chain that goes down and down to a big lump on the bottom, and the chain has got a whole town growing on it. My uncle said that when they took one away to be painted, nobody on the beach could get to sleep."
SUBJECT = "a bell buoy rocking in fog with four loose hammers, a sleeping sea lion, chain and sinker, warning off a rock"
ORIGIN = {
    "maker": "the sea, and there is nobody else out there",
    "today": "it is leaning over, and that is the next ding",
    "needs": "some fog",
}
CAGE, BELL, LION = W.TEAMS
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
    A = 0.22                                                                 # when a wave comes, it leans over
    ex, ey, ez = P(math.cos(A), -math.sin(A), 0), P(math.sin(A), math.cos(A), 0), P(0, 0, 1)
    L = lambda x, y, z: ex * x + ey * y + ez * z
    n = 44
    for m in range(19):                                                      # the bell, with a piece out so that you can look
        t = m / 18
        y = 440 - 800 * t
        r = 446 + 26 * t + 150 * t ** 4 if t > 0.12 else 330 + 900 * t
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            if abs((g + math.pi / 2 + 0.25 + math.pi) % math.tau - math.pi) < 0.85 and 0 < m:
                continue
            o = L(math.cos(g), 0, math.sin(g))
            fill(w, o * r + ey * y, o, ey, (math.tau * r / n * 0.92, 30 if m == 18 else 12, 42), W.BLUE if m in (5, 14) else BELL, "bell", 424, 1172)
        for e in (-1, 1):
            g = -math.pi / 2 - 0.25 + 0.88 * e
            o = L(math.cos(g), 0, math.sin(g))
            if m:
                fill(w, o * r + ey * y, L(-math.sin(g), 0, math.cos(g)), ey, (56, 18, 42), W.BLUE, "cut", 424, 1172)
    for m in range(5):
        r = 40 + 64 * m
        c = round(math.tau * r / 60)
        for i in range(c):
            g = math.tau * i / c
            o = L(math.cos(g), 0, math.sin(g))
            fill(w, o * r + ey * (484 - 5 * m), ey, o, (math.tau * r / c * 0.9, 14, 59), BELL, "bell", 424, 1172)
    for k in range(4):                                                       # it is in a cage
        g = math.pi / 4 + math.pi / 2 * k
        a = L(700 * math.cos(g), -470, 700 * math.sin(g))
        b = L(210 * math.cos(g), 860, 210 * math.sin(g))
        for i in range(29):
            q = a + (b - a) * (i + 0.5) / 29
            fill(w, q, L(math.cos(g), 0.4, math.sin(g)), b - a, (33, 33, 44), W.BLUE if i % 7 == 0 else CAGE, "cage", 424, 1172)
        ham = L(math.cos(g + math.pi / 4), 0, math.sin(g + math.pi / 4))     # there are four hammers, and they just hang there
        near_ = ham[0] > 0.5
        top = ham * 520 + ey * 430
        d = W.unit(-UP + X * 0.0)
        d = W.unit(d - ham * (d @ ham) * (1 if near_ else 0) + ham * (0.03 if near_ else 0.0))
        for i in range(9):
            fill(w, top + d * 42 * i + ham * 70, ham, d, (16, 16, 39), W.BLUE, "hammers", 424, 1172)
        for q in W.fibonacci(40):
            fill(w, top + d * 440 + ham * 74 + q * 60, q, W.tangent_pair(q)[0], (31, 15, 31), LION if near_ else CAGE, "hammers", 424, 1172)
    for y, r in ((180, 474), (560, 330), (860, 226)):
        for k in range(4):
            g = math.pi / 4 + math.pi / 2 * k
            a, b = L(r * math.cos(g), y, r * math.sin(g)), L(r * math.cos(g + math.pi / 2), y, r * math.sin(g + math.pi / 2))
            if y == 180:
                continue
            m = max(3, round(np.linalg.norm(b - a) / 46))
            for i in range(m):
                fill(w, a + (b - a) * (i + 0.5) / m, ey, b - a, (34, 34, np.linalg.norm(b - a) / m * 0.93), CAGE, "cage", 424, 1172)
    for m in range(6):                                                       # and a light on top
        ring(w, ey * (900 + 36 * m), ey, 84 - 11 * abs(m - 2), 12, (15, 33), LION if m in (1, 2, 3) else CAGE, "light")
    for m in range(9):                                                       # it is a sort of a fat bottle
        y = -500 - 47 * m
        r = (800, 830, 830, 790, 700, 560, 420, 290, 180)[m]
        c = round(math.tau * r / 62)
        for i in range(c):
            g = math.tau * i / c
            o = L(math.cos(g), 0, math.sin(g))
            fill(w, o * r + ey * y, o - ey * (0.0 if m < 3 else 0.7), ey, (math.tau * r / c * 0.92, 8, 45), W.BLUE if m == 1 else CAGE, "bottle", 424, 1172)
    for m in range(10):
        r = 300 + 56 * m
        c = round(math.tau * r / 62)
        for i in range(c):
            g = math.tau * i / c
            o = L(math.cos(g), 0, math.sin(g))
            fill(w, o * r + ey * -478, ey, o, (math.tau * r / c * 0.92, 7, 52), CAGE if (m + i // 3) % 5 else W.BLUE, "bottle", 424, 1172)
    tube(w, [L(-420, -428, -640), L(-240, -400, -700), L(-10, -390, -700), L(190, -410, -660), L(330, -440, -600)], [24, 74, 92, 70, 30], LION, "sea lion", 14, 38)   # there is always a sea lion
    hd = L(-450, -395, -620)
    for q in W.fibonacci(54):
        fill(w, hd + q * P(68, 56, 60), q, W.tangent_pair(q)[0], (28, 14, 28), LION, "sea lion", 424, 1172)
    for q in W.fibonacci(18):
        fill(w, hd + P(-62, -8, -22) + q * 32, q, W.tangent_pair(q)[0], (22, 11, 22), W.BLUE, "nose", 424, 1172)
    fill(w, hd + P(-18, 22, -60), Z, X, (12, 14, 34), BELL, "nose", 424, 1172)
    for e in (-1, 1):
        for i in range(4):
            fill(w, L(-190 + 30 * i, -442, -700 - 74 - 26 * i), ey, X * 0.5 - Z, (54, 13, 36), LION, "sea lion", 424, 1172)
            fill(w, L(350 + 34 * i, -450, -590 + e * (16 + 20 * i)), ey, X + Z * e * 0.6, (34, 13, 36), LION, "sea lion", 424, 1172)
    for k in range(9):                                                       # and a chain, with a whole town on it
        q = -ey * (880 + 0 * k) + P(-230 - 52 * k, -10 - 19 * k, 0) * 0.62
        ring(w, q, Z if k % 2 else UP + X * 0.6, 32, 8, (15, 22), W.BLUE if k % 3 else BELL, "chain")
    for k in range(17):                                                      # it is never flat out there
        for i in range(56):
            r = 620 + 34 * k
            g = math.tau * i / 56
            x, z = r * math.cos(g), r * math.sin(g)
            y = -600 + 110 * math.sin(x / 250 + 0.5) + 40 * math.sin(z / 170)
            d = P(0.44 * math.cos(x / 250 + 0.5), -1, 0.23 * math.cos(z / 170))
            inside = np.linalg.norm(P(x, y, z) - ey * ey.dot(P(x, y, z))) < 870
            if inside or (i * 3 + k * 7) % 6 == 0:
                continue
            fill(w, P(x, y, z), -d, P(-math.sin(g), 0, math.cos(g)), (31, 7, math.tau * r / 56 * 0.88), W.BLUE if y > -500 else BELL, "sea", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nose", "hammers", "sea lion", "bell", "cut", "light", "cage", "bottle", "chain", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 130, -1140], [0, 0, 0], 116),
    "lion": eye([-560, -160, -1000], [-120, -330, -400], 92),
    "above": eye([-520, 940, -420], [0, 0, 0], 108),
    "hammer": eye([1060, 220, -260], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Suds", "membrane": "Carillon", "cytoplasm": ("Bubbles", "layers"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Crab", "Mass", 3), ("Swift", "Space", 3))]
HIVES = []
