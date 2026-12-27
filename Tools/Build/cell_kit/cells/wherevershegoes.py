"""It is a lady and she has got bells on her toes and she is on a white horse.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "wherevershegoes"
SEED = 3074
NAME = "You Will Hear Her Before You See Her"
DESCRIPTION = "It is a lady, and she is on a horse, and it is all white, and it is only as big as a rocking one because I am on somebody's knee. That is how you do it. You sit on a knee, and it goes up and down. And she has got rings on every one of her fingers. And she has got bells on her toes! And everybody has come out to see. There is a cross in the middle of the town, and it has got steps, and they are all standing on them. And she shall have music wherever she goes. She does not have to do anything. She only has to go. And I put some bells on my toes, and it is very hard to be quiet, and my brother always knew where I was. And I think that is why. You would not want to be crept up on by a lady on a horse. And then it is the farmer, and he goes jiggety jog, and he goes all over the place, and then you go down between the knees and you scream. And they knocked the cross down. It was four hundred years ago, some people did not like it. They sent a whole crowd of men at dawn with hammers. And they made a new one, because everybody kept on coming to look at it, and it was not there. They came because of the song."
SUBJECT = "Ride a cock horse to Banbury Cross, fine lady upon a white horse, rings on her fingers and bells on her toes"
ORIGIN = {
    "maker": "somebody's knee, going up and down",
    "today": "everybody has come out to see",
    "needs": "bells, one for every toe",
}
CROSS, HORSE, LADY = W.TEAMS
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
    R = P(590, 440, 440)                                                     # and she is on a horse, and it is all white
    for k, q in enumerate(W.fibonacci(420)):
        o = q * R
        if q[2] < -0.1 and np.hypot(o[0], o[1]) < 330:
            continue
        nn = W.unit(q / R)
        fill(w, o, nn, X - nn * nn[0], (54, 15, 60), W.BLUE if (int((q[0] + 1) * 6) + int((q[1] + 1) * 5)) % 4 == 0 else HORSE, "a white horse", 452, 1138)
    nk = [P(-430, 200, -120), P(-600, 400, -190), P(-690, 580, -250)]
    tube(w, nk, [210, 165, 128], HORSE, "its neck", 16, 48, lambda u, g: W.BLUE if 1.0 < u < 1.18 else HORSE)
    h = P(-720, 610, -290)
    f = W.unit(P(-0.72, -0.52, -0.46))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    for i in range(9):
        r = 122 - 8.5 * i
        for k in range(11):
            g = math.tau * k / 11
            v = s * math.cos(g) * 0.8 + u * math.sin(g)
            q = h + f * (-50 + 38 * i) + v * r
            fill(w, q, v, f, (math.tau * r / 11 * 0.9, 14, 36), LADY if i in (2, 6) else (W.BLUE if i == 8 else HORSE), "its face", 452, 1138)
    for e in (-1, 1):
        for i in range(3):
            fill(w, h - f * 40 + u * (116 + 34 * i) + s * 62 * e, f, u, (48 - 14 * i, 18, 33), HORSE, "its face", 452, 1138)
        fill(w, h + f * 40 + s * e * 98 + u * 34, s * e, f, (30, 20, 38), CROSS, "its face", 452, 1138)
    for i in range(17):                                                      # and its hair is all plaited
        v = i / 16
        q = P(-240 - 460 * v, 420 + 300 * v ** 0.8, -100 - 140 * v)
        for m in range(3):
            fill(w, q + P(26 * math.sin(i * 1.5 + m * 2.1), -36 * m, 60 + 24 * m + 20 * math.cos(i * 1.5 + m * 2.1)), Z + X * 0.5, UP + X * 0.5, (30, 15, 50), LADY if m == 1 else W.BLUE, "its mane", 452, 1138)
    for (x, z, x2, y2) in ((-330, -240, -640, -420), (-300, 250, -300, -640), (330, -250, 520, -560), (340, 250, 330, -640)):
        a, b, d = P(x, -300, z), P((x + x2) / 2 + (30 if x > 0 else -40), -480, z), P(x2, y2 - 80, z)
        tube(w, [a, b, d, d + P(20, -70, 0)], [92, 58, 42, 48], HORSE, "its legs", 10, 44, lambda t, g: CROSS if t > 2.4 else (W.BLUE if 1.85 < t < 2.1 else HORSE))
    tube(w, [P(570, 180, 60), P(760, 260, 80), P(850, 60, 80), P(830, -260, 70)], [50, 78, 84, 40], LADY, "its tail", 9, 46, lambda t, g: W.BLUE if int(g * 3) % 3 == 0 else LADY)
    c = P(40, 480, -40)                                                      # it is a lady
    lf = W.unit(P(-0.4, 0, -0.92))
    man(w, c - UP * 60, UP, lf, LADY, 2.6, ((0.9, 0.5), (1.3, 1.0)), 0.2, part="a fine lady")
    for m in range(8):
        v = m / 7
        for i in range(11 + 2 * m):
            g = math.pi * (0.95 + 1.1 * i / (10 + 2 * m))
            r = 120 + 74 * m
            o = P(math.cos(g), 0, math.sin(g))
            y = 520 - 82 * m - 6 * m * m * 0.3
            q = P(40 + o[0] * r * 0.62, y, o[2] * (r * 0.9))
            if np.linalg.norm(q) < 470:
                q *= 472 / np.linalg.norm(q)
            if q[2] < -300 and abs(q[0]) < 330 and q[1] < 330:
                continue
            fill(w, q, o + UP * 0.4, UP - o * 0.5, (math.pi * 1.1 * r * 0.75 / (10 + 2 * m) * 0.9, 13, 76), W.BLUE if (i + m) % 4 == 0 else LADY, "her frock", 452, 1138)
    def bell(c, s2, col):                                                    # and she has got bells on her toes
        for m, (r, y) in enumerate(((0.35, 0), (0.6, -0.35), (0.7, -0.75), (1.0, -1.05))):
            n = max(6, round(math.tau * r * s2 / 26))
            for i in range(n):
                g = math.tau * i / n
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, c + o * r * s2 + UP * y * s2, o + UP * (0.8, 0.4, 0.2, 0.8)[m], UP - o * (0.8, 0.4, 0.2, 0.8)[m], (math.tau * r * s2 / n * 0.92, 10, 0.36 * s2), W.BLUE if m == 3 else col, "bells on her toes", 452, 1138)
        for q in W.fibonacci(8):
            fill(w, c - UP * 1.25 * s2 + q * 0.2 * s2, q, W.tangent_pair(q)[0], (0.2 * s2, 9, 0.2 * s2), W.BLUE, "bells on her toes", 452, 1138)
    for e in (-1, 1):                                                        # there are two feet, and they are both on this side
        fc = P(120 * e + 60, -470, -520)
        for i in range(4):
            fill(w, fc + P(0, 0, -30 * i), UP, Z, (80 - 6 * i, 40 - 6 * i, 28), LADY, "her feet", 452, 1138)
        for k in range(5):
            bell(fc + P(e * (-66 + 33 * k), -36 - 9 * abs(k - 2), -150 + 10 * abs(k - 2)), 38, CROSS)
    for k in range(12):                                                      # and rings on every one of her fingers, and she shall have music
        g = math.tau * k / 12
        bell(P(880 * math.cos(g), 380 + 70 * math.sin(3 * g), 760 * math.sin(g)) if math.sin(g) > -0.6 else P(1000 * math.cos(g) + 0.1, 560, 600 * math.sin(g)), 62, CROSS)
    x0 = P(600, -720, -430)                                                  # there is a cross in the middle of the town, and it has got steps
    for j in range(4):
        n2 = 4 - j
        for a in range(-n2, n2 + 1):
            for b in range(-n2, n2 + 1):
                if max(abs(a), abs(b)) == n2 or j == 3:
                    fill(w, x0 + P(46 * a, 44 * j, 46 * b), UP, X, (43, 40, 43), W.BLUE if (a + b) % 2 else CROSS, "Banbury Cross", 452, 1138)
    for i in range(11):
        fill(w, x0 + UP * (190 + 44 * i), Z, UP, (52 - 2 * i, 52 - 2 * i, 41), W.BLUE if i % 4 == 3 else CROSS, "Banbury Cross", 452, 1138)
    for i in range(-2, 3):
        fill(w, x0 + UP * 590 + X * 44 * i, Z, X, (46, 40, 41), CROSS if i else W.BLUE, "Banbury Cross", 452, 1138)
    for k in range(9):                                                       # and they are all standing on them
        g = math.pi * (0.95 + 0.62 * k / 8) if k < 5 else math.pi * (0.1 + 0.16 * (k - 5))
        q = P(850 * math.cos(g), -780, 760 * math.sin(g))
        man(w, q, UP, W.unit(P(-q[0], 0, -q[2])), (LADY, CROSS)[k % 2], 1.4 + 0.2 * (k % 3), ((1.2, 1.0), (0.6, 0.3)), 0.3, hat=W.BLUE if k % 3 == 0 else None, part="everybody has come out")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bells on her toes", "her feet", "its face", "a fine lady", "limb", "her frock", "its mane", "its neck", "everybody has come out", "Banbury Cross", "its tail", "its legs", "a white horse")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 100, -1168], [0, 0, 0], 124),
    "toes": eye([-100, -300, -1130], [60, -440, -560], 80),
    "lady": eye([-420, 780, -820], [-60, 640, -60], 88),
    "side": eye([-1090, 260, 260], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Carousel", "membrane": "Horseshoes", "cytoplasm": ("Gallop", "even"), "sky": "Cloister"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
