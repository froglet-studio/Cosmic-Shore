"""It is somebody waving, and it is a whole sentence.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisawholesentence"
SEED = 2991
NAME = "He Is Not Saying Hello"
DESCRIPTION = "There is a man on that hill, and he has got two flags. And there is another man on the next hill. They can not hear each other. They have not got a telephone. So one of them puts his arms out like a clock, and that is a letter, and then he moves them, and that is another letter. It is ten past eight, and it is quarter to three. And he does a whole word, and then he puts them both down in front, and that means that he has finished it. And the other one has got a telescope. My grandad was in the navy, and he can still do it. He does it over the garden. And my gran is at the kitchen window, and she looks, and she puts the kettle on. I learnt it out of a book. It took me all of the holidays. And he did it to me out of the car window when we were going home, all the way down the road, until we went round the corner. I got most of it."
SUBJECT = "Flag semaphore: signallers on hilltops and a ship holding two flags at clock angles to spell letters, telescope, alphabet positions, sailor, optical telegraph"
ORIGIN = {
    "maker": "my grandad, over the garden",
    "today": "he is on the last letter, and the kettle is on",
    "needs": "another hill, and somebody on it with a telescope",
}
JUMPER, DARK, BRIGHT = W.TEAMS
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


def flag(w, a, d, s, size, n, part):
    """A flag on a stick. It is two colours, from corner to corner, so that you can see it against anything."""
    t = size / n
    nrm = W.unit(np.cross(d, s))
    for i in range(n):
        for j in range(n):
            if i + j == n - 1:
                dom = W.BLUE
            else:
                dom = BRIGHT if i + j < n else DARK
            q = a + d * t * (i + 0.5) + s * t * (j + 0.6) + nrm * 16 * math.sin(1.1 * j)
            fill(w, q, nrm, d, (t * 0.9, 14, t * 0.9), dom, part, 424, 1168)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    H = P(0, 620, -40)                                                       # it is a man, and the middle of him is what he is saying
    for q in W.fibonacci(110):
        hat = q[1] > 0.42
        fill(w, H + q * P(136, 150, 130), q, W.tangent_pair(q)[0], (43, 18, 43), JUMPER if hat else W.BLUE, "head", 424, 1168)
    ring(w, H + UP * 74, UP, 172, 26, (22, 38), DARK, "hat")
    for e in (-1, 1):
        fill(w, H + P(50 * e, 14, -140), -Z, UP, (30, 18, 44), DARK, "eyes", 424, 1168)
    for i in range(-3, 4):
        fill(w, H + P(24 * i, -64 + 3.4 * i * i, -128 + 3 * i * i), -Z, X, (18, 18, 22), BRIGHT, "smile", 424, 1168)
    for e in (-1, 1):                                                        # a collar like a sailor
        for i in range(5):
            fill(w, P(e * (70 + 56 * i), 452 - 24 * i, -150 + 16 * i), P(0.25 * e, 0.6, -0.8), P(e, -0.42, 0.2), (62, 20, 54), W.BLUE if i % 2 else DARK, "collar", 424, 1168)
    ten, quarter = math.radians(38), math.radians(-6)                        # that is one arm, and that is the other. It is a letter
    for e, g in ((1, ten), (-1, quarter)):
        d = P(e * math.cos(g), math.sin(g), 0)
        s = P(-e * math.sin(g), math.cos(g), 0)
        tube(w, [P(e * 330, 320, -40), d * 560 + P(0, 40 if e < 0 else 20, -40), d * 700 + P(0, 0, -40)], [104, 74, 52], JUMPER, "arm", 11, 44, lambda u, h: JUMPER if u < 1.72 else W.BLUE)
        for i in range(8):
            fill(w, d * (735 + 46 * i) + P(0, 0, -40), Z, d, (20, 20, 43), W.BLUE, "stick", 424, 1172)
        flag(w, d * 770 + P(0, 0, -44) + s * 10, d, -s if e > 0 else s, 330, 8, "flag")
    for k in range(8):                                                       # and all of the other places that they can go
        g = math.tau * k / 8 + math.radians(-6 if k == 4 else 0)
        d = P(math.cos(g), math.sin(g), 0)
        if k in (0, 2, 3, 6):
            continue
        for i in range(9):
            fill(w, d * (500 + 66 * i) + Z * 190, Z, d, (24, 14, 34), DARK if k % 2 else BRIGHT, "the clock", 424, 1168)
    for e in (-1, 1):
        tube(w, [P(210 * e, -420, 0), P(240 * e, -600, 0), P(250 * e, -760, 0)], [128, 108, 124], DARK, "trousers", 13, 46)
        for i in range(4):
            fill(w, P(252 * e, -806, -100 + 52 * i), UP, Z, (112 - 10 * i, 40, 49), BRIGHT, "shoes", 424, 1168)
    for i in range(-15, 16):                                                 # he is on a hill, and there is another hill
        for j in range(-15, 16):
            x, z = 58.0 * i, 58.0 * j
            r = math.hypot(x, z)
            y = -846 - 0.00016 * r * r - 60 * (r > 520) * math.sin((r - 520) / 200)
            fill(w, P(x, y, z), P(0.0003 * x, 1, 0.0003 * z), X, (53, 8, 53), W.BLUE if (i * 3 + j * 5) % 11 == 0 else JUMPER, "hill", 600, 1172)
    far = [(-760, -330, 560), (0, -240, 930), (720, -420, 600), (-900, -560, -160), (820, -640, -240)]
    for k, (x, y, z) in enumerate(far):                                      # and the next one, and the next one
        c = P(x, y, z)
        for m in range(4):
            r = 60 + 34 * m
            ring(w, c - UP * (22 + 44 * m), UP, r, max(8, round(r / 7.5)), (20, 40), JUMPER if m % 2 else W.BLUE, "hills", 0.5)
        f = W.unit(-c * P(1, 0, 1))
        man(w, c, UP, f, BRIGHT if k % 2 else DARK, 0.78, ((0.0, 0.0), (0.0, 0.0)), part="men")
        s = np.cross(UP, f)
        for e, g in ((1, 0.2 + 0.7 * (k % 3)), (-1, 0.5 - 0.6 * (k % 2))):
            d = s * e * math.cos(g) + UP * math.sin(g)
            flag(w, c + UP * 104 + d * 74, d, UP if g < 0.5 else s * e, 84, 3, "their flags")
    k = P(560, -690, -560)                                                   # my gran is at the kitchen window, and she puts the kettle on
    for a in range(-3, 4):
        for b in range(-3, 4):
            if max(abs(a), abs(b)) == 3 or a == 0 or b == 0:
                fill(w, k + P(38 * a, 38 * b, 0) + Z * 60, Z, UP, (34, 20, 34), W.BLUE if max(abs(a), abs(b)) == 3 else DARK, "window", 440, 1172)
    for m in range(4):
        ring(w, k + P(0, -70 + 24 * m, -20), UP, 58 - 9 * m, 11, (13, 22), BRIGHT, "kettle", 0.3 * m)
    for m in range(5):
        fill(w, k + P(-66 - 13 * m, -48 + 17 * m, -20), Z, P(-0.6, 0.8, 0), (16, 16, 20), BRIGHT, "kettle", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eyes", "smile", "hat", "head", "collar", "flag", "stick", "arm", "their flags", "men", "limb", "kettle", "window", "trousers", "shoes", "the clock", "hills", "hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([140, -40, -1145], [0, 30, 0], 118),
    "flag": eye([330, 60, -1010], [560, 420, 0], 92),
    "hills": eye([-980, 120, -520], [120, -120, 200], 112),
    "gran": eye([140, -520, -1000], [260, -300, -100], 104),
}
PARTS = {"nucleus": "Clocks", "membrane": "Bunting", "cytoplasm": ("Gull", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Ladybird", "Mass", 3), ("Beetle", "Time", 2))]
HIVES = []
