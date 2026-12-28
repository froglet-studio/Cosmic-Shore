"""He is throwing it as high as the ceiling and it is only the dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "holesintheceiling"
SEED = 3039
NAME = "You Must Not Use Your Fingernails"
DESCRIPTION = "It was a ball, and he hit it with the bottoms of his hands, and it was a plate. And then he puts it on the backs of his fists, like a hat for a boxer, and he goes round. And it gets bigger. He is not pulling it! He does not pull it at all. He throws it up, and it is spinning, and the edge wants to go off in a straight line, everywhere, all at once. All of the edge does. And the middle says, no, you do not. And so it stretches. It does it all by itself, up there. And it is very fair, it is the same all the way round, because nobody is choosing. And you could read a newspaper through it. And there is a fat bit left all round the outside, so that you have got something to hold on to when it is a pizza. And he looks out of the window. He is not even looking. He says, you can hear if it is wrong. And it went on the ceiling, once, when he was a boy, and it stayed there, and it came down on a Wednesday on a priest. And then it is tomatoes, and it goes into the fire on a big flat spade. And it is ninety seconds. It took him nine years, and it is ninety seconds, and I had finished mine before he sat down."
SUBJECT = "tossing pizza dough, centrifugal stretching of a spinning disc, pizzaiolo, wood fired oven and peel"
ORIGIN = {
    "maker": "a man who is looking out of the window",
    "today": "the edge wants to go off everywhere, all at once",
    "needs": "to not go on the ceiling again",
}
OVEN, HIM, DOUGH = W.TEAMS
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
    N = W.unit(P(0.16, 0.84, 0.46))                                         # it is spinning, and the edge wants to go off in a straight line
    x, y = W.tangent_pair(N)
    m = 12
    for k in range(m):
        r = 446 + 43 * k
        n = round(math.tau * r / 52)
        for i in range(n):
            g = math.tau * i / n + 0.055 * k * 1.0
            wob = 40 * math.sin(3 * g) * ((r - 440) / 480) ** 1.3 - 70 * ((r - 440) / 480) ** 2
            o = x * math.cos(g) + y * math.sin(g)
            fat = k > m - 3
            swirl = (g * 8 / math.tau + 0.13 * k) % 1 < 0.13
            fill(w, o * r + N * (wob + (12 if fat else 0)), N - o * 0.12, o, (math.tau * r / n * 0.93, 44 if fat else 12, 42), W.BLUE if swirl and not fat or (fat and i % 9 == 0) else DOUGH, "dough", 424, 1172)
    for k in range(5):                                                       # there is a skirt of flour coming off it
        for i in range(44):
            g = math.tau * i / 44 + 0.3 * k
            if (i * 7 + k * 3) % 5 < 2:
                continue
            r = 985 + 34 * k
            o = x * math.cos(g) + y * math.sin(g)
            t = np.cross(N, o)
            fill(w, o * r + t * 24 * k + N * (30 * math.sin(3 * g) - 70), N, o + t * 1.1, (14, 12, 46 - 5 * k), W.BLUE if k % 2 else DOUGH, "flour", 424, 1172)
    c = P(60, -1130, 190)                                                    # he is not even looking
    c = P(-40, -1050, 250)
    hd = P(-60, -640, 60)
    for q in W.fibonacci(150):
        fill(w, hd + q * P(112, 128, 116), q, W.tangent_pair(q)[0], (36, 15, 36), W.BLUE if q[1] > 0.42 else HIM, "his head", 424, 1172)
    F = W.unit(P(-0.75, 0.1, -0.65))                                         # he looks out of the window
    s = np.cross(UP, F)
    for e in (-1, 1):
        fill(w, hd + F * 116 + s * 40 * e + UP * 22, F, UP, (22, 18, 22), W.BLUE, "his face", 424, 1172)
        for i in range(4):                                                   # that is his moustache
            fill(w, hd + F * 122 + s * e * (14 + 22 * i) + UP * (-30 + 4 * i * i * 0.6), F, s, (17 - 2 * i, 18, 23), W.BLUE, "his face", 424, 1172)
    fill(w, hd + F * 134 + UP * -4, F, UP, (22, 34, 34), HIM, "his face", 424, 1172)
    for m2 in range(3):
        ring(w, hd + UP * (112 + 34 * m2), UP, 104 + 8 * m2, 14, (18, 32), OVEN if m2 != 1 else W.BLUE, "his hat")
    tube(w, [P(-60, -770, 90), P(-60, -880, 110), P(-60, -1010, 120)], [150, 210, 220], HIM, "him", 22, 46, lambda u, g: W.BLUE if abs(g - 4.7) < 0.7 and u > 0.7 else HIM)
    for e in (-1, 1):                                                        # and he puts it on the backs of his fists
        a = P(-60 + 200 * e, -830, 90)
        b = P(520 * e - 30, -760, -40)
        d = P(560 * e, -470 + (40 if e > 0 else 0), -120)
        tube(w, [a, b, d], [82, 66, 50], HIM, "his arms", 13, 42, lambda u, g: W.BLUE if 1.05 < u < 1.25 else HIM)
        for q in W.fibonacci(44):
            fill(w, d + P(0, 56, -10) + q * 66, q, W.tangent_pair(q)[0], (31, 14, 31), HIM, "his fists", 424, 1172)
    oc = P(560, 120, 720)                                                    # it goes into the fire on a big flat spade
    Z2 = W.unit(P(-0.5, 0.05, -0.85))
    sx = np.cross(UP, Z2)
    for k in range(5):
        for i in range(25):
            g = -0.2 + (math.pi + 0.4) * i / 24
            r = 330 - 0.0 * k
            o = sx * math.cos(g) + UP * math.sin(g)
            fill(w, oc + o * r - Z2 * 56 * k, o, Z2, (math.pi * 330 / 24 * 0.9, 40, 52), OVEN if k or i % 3 else W.BLUE, "oven", 424, 1172)
    for i in range(25):
        g = math.pi * i / 24
        o = sx * math.cos(g) + UP * math.sin(g)
        fill(w, oc + o * 200 + Z2 * 26, Z2, o, (math.pi * 200 / 24 * 0.9, 36, 62), W.BLUE if i % 2 else OVEN, "oven", 424, 1172)
        fill(w, oc + o * 272 + Z2 * 20, Z2, o, (math.pi * 272 / 24 * 0.9, 36, 66), OVEN, "oven", 424, 1172)
    for k in range(13):                                                      # and that is the fire
        for i in range(4):
            q = oc + sx * (-150 + 25 * k) + UP * (20 + 36 * i) + Z2 * (-30 + 14 * math.sin(k * 2.1 + i))
            if i > 1 + (k * 7) % 3:
                continue
            fill(w, q, Z2, UP + sx * 0.3 * math.sin(k + i), (24 - 5 * i, 14, 33), DOUGH, "fire", 424, 1172)
    for j in range(8):
        for i in range(12):
            q = oc + sx * (-340 + 62 * i) - UP * (40 + 58 * j)
            fill(w, q, Z2, sx, (54, 36, 58), OVEN if (i + j) % 6 else W.BLUE, "oven", 424, 1172)
    pc = oc + Z2 * 210 + UP * 10
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 13:
                fill(w, pc + sx * 40 * i + Z2 * 40 * j, UP, Z2, (38, 12, 38), W.BLUE if i * i + j * j > 8 else HIM, "a big flat spade", 424, 1172)
    for i in range(9):
        fill(w, pc + Z2 * (160 + 34 * i) + UP * 4 * i, UP, Z2, (24, 18, 32), W.BLUE, "a big flat spade", 424, 1172)
    cc = P(-300, 1010, 420)                                                  # and it stayed there, and it came down on a Wednesday
    for r in range(5):
        n = max(1, round(math.tau * 44 * r / 42))
        for i in range(n):
            g = math.tau * i / n
            fill(w, cc + P(44 * r * math.cos(g), -9 * r * r * (0.4 + 0.6 * math.sin(3 * g) ** 2) * 0.5, 44 * r * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (40, 13, 41), DOUGH if r < 4 else W.BLUE, "it stayed there", 424, 1172)
    for i in range(-12, 13):
        for j in range(-6, 7):
            if (i * 5 + j * 3) % 9 == 0:
                continue
            fill(w, P(58 * i, 1056 - 0.00045 * (58 * i) ** 2, 240 + 58 * j), UP, X, (54, 12, 54), OVEN if (i + j) % 2 else W.BLUE, "ceiling", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his face", "his hat", "his head", "his fists", "his arms", "him", "fire", "a big flat spade", "dough", "it stayed there", "oven", "ceiling", "flour")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1160], [0, 0, 0], 120),
    "him": eye([-460, -420, -960], [-40, -560, 0], 96),
    "above": eye([-360, 1000, -420], [0, 0, 0], 108),
    "oven": eye([-260, 700, -160], [520, 120, 700], 104),
}
PARTS = {"nucleus": "Pizzatoss", "membrane": "Slices", "cytoplasm": ("Ancientgames", "whorl"), "sky": "Jugglers"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colugo", "Space", 4), ("Cockroach", "Time", 4), ("Samara", "Space", 5), ("Yi", "Mass", 4), ("Raphus", "Charge", 4))]
HIVES = []
