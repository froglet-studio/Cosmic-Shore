"""It is a spider and it is going up a pipe, and there is a lot of rain.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "upthespoutagain"
SEED = 3060
NAME = "Out Came the Sun and Dried Up All the"
DESCRIPTION = "It is a spider and she is going up the pipe. It is the pipe on the side of the house, and it is as big as a church to her, and she is nearly at the top. And it is raining. And it is raining on the whole of the roof! And all of it goes to the same place. All of it comes down here. So one drop is nothing, but there is a roof full of them, and they are all in a hurry. And down she goes. And then it is sunny. And then she does it again. She does not even look cross. And I said, why does she not go up the wall? The wall is right there. And my grandad said, it is dark in there and it is nice and there are flies, and it is only wet when it is wet. And we got a chair and we watched. And there was a king, and he was hiding in a cave, and he had lost six times, and there was a spider and she was doing it. She was trying to swing across. And she missed and she missed. And on number seven she got it. So he got up. And he said that is what made him, but I think he was only bored of the cave. And you can do her with your fingers. Your thumb goes on that finger and that thumb goes on that one, and you go up. And if there is a baby, it laughs at the same place every time."
SUBJECT = "Incy Wincy Itsy Bitsy spider climbing a waterspout drainpipe, rain washing her out, Robert the Bruce and the spider"
ORIGIN = {
    "maker": "a whole roof full of rain, and all of it goes to the same place",
    "today": "she is nearly at the top",
    "needs": "the sun, and then to do it again",
}
WET, HER, PIPE = W.TEAMS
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
    n = 44                                                                   # it is the pipe on the side of the house
    for j in range(31):
        y = -840 + 56 * j
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            face = abs(((g + math.pi / 2 + math.pi) % math.tau) - math.pi)
            if face < 0.95 - 0.10 * math.sin(j * 1.7) and -560 < y < 760:    # and it is as big as a church to her
                continue
            band = j in (4, 5, 15, 16, 26, 27)
            r = 640 + (34 if band else 0)
            if y > 620:
                r += 0.9 * (y - 620)
            fill(w, o * r + UP * y, o, UP, (math.tau * r / n * 0.93, 11 if band else 6, 52), W.BLUE if band and (j % 11 in (4, 5)) and i % 4 == 0 else PIPE, "the pipe", 424, 1172)
    for e in (-1, 1):
        for j in range(25):
            y = -700 + 57 * j
            g = -math.pi / 2 + e * 1.02
            if abs(y) < 760:
                fill(w, P(655 * math.cos(g), y, 655 * math.sin(g)), P(math.cos(g), 0, math.sin(g)), UP, (26, 40, 52), W.BLUE, "the pipe", 424, 1172)
    r2 = np.random.default_rng(5)
    for k in range(11):                                                      # all of it comes down here
        g = math.pi / 2 + (k - 5) * 0.36
        rr = 560
        for i in range(27):
            y = 760 - 56 * i
            gg = g + 0.10 * math.sin(i * 0.7 + k * 1.9)
            o = P(math.cos(gg), 0, math.sin(gg))
            if (i + 3 * k) % 9 == 8:
                continue
            fill(w, o * rr + UP * y, o, UP + P(-o[2], 0, o[0]) * 0.07 * math.cos(i * 0.7 + k * 1.9) * -10 * 0.1, (62, 18, 51), W.BLUE if (i * 2 + k) % 7 == 0 else WET, "all the rain", 424, 1172)
    for k in range(46):                                                      # so one drop is nothing
        g = math.tau * ((k * 0.618) % 1)
        y = 800 - 1500 * ((k * 0.7549) % 1)
        r = 450 + 110 * ((k * 0.5698) % 1)
        q = P(r * math.cos(g), y, r * math.sin(g))
        if q[2] < -250 and abs(q[0]) < 330 and -500 < y < 420:
            continue
        for i in range(4):
            s = (44, 38, 26, 12)[i]
            fill(w, q + UP * (19 * i), P(math.cos(g), 0, math.sin(g)), UP, (s, s * 0.8, 18), W.BLUE if i == 3 else WET, "a drop", 424, 1172)
    c = P(40, -60, -560)                                                     # it is a spider and she is going up the pipe
    up = W.unit(P(0.18, 1, 0.0))
    f = P(0, 0, -1)
    s = np.cross(up, f)
    c = P(0, -520, -520)
    for q in W.fibonacci(150):                                               # and it is sitting under the core, holding on
        o = s * q[0] * 178 + up * q[1] * 165 + f * q[2] * 150
        nn = W.unit(s * q[0] / 178 + up * q[1] / 165 + f * q[2] / 150)
        mark = abs(q[0]) < 0.24 and q[2] > 0.35
        fill(w, c - up * 90 + o, nn, up - nn * (nn @ up), (44, 16, 44), W.BLUE if mark and int((q[1] + 1) * 6) % 2 else HER, "a spider", 424, 1172)
    hd = c + up * 118 + f * 30
    for q in W.fibonacci(80):
        fill(w, hd + (s * q[0] * 108 + up * q[1] * 86 + f * q[2] * 92), s * q[0] + up * q[1] + f * q[2], W.tangent_pair(q)[0], (36, 14, 36), HER, "a spider", 424, 1172)
    for x, yy, z in ((-38, 34, 26), (38, 34, 26), (-84, 24, 18), (84, 24, 18), (-26, 74, 14), (26, 74, 14)):
        for i in range(2):
            fill(w, hd + s * x + up * yy + f * (80 + 12 * i - abs(x) * 0.25), f, up, (z * (1 - 0.45 * i) * 1.5, 13, z * (1 - 0.45 * i) * 1.5), (W.BLUE, PIPE)[i], "her eyes", 424, 1172)
    for e in (-1, 1):
        for k in range(4):                                                   # and up she goes
            rise = (700, 330, -60, -330)[k]
            out = (440, 590, 600, 400)[k]
            a = c + up * (90 - 40 * k) + s * e * 110
            kn = c + s * e * (out + 40) + up * (rise * 0.55 + 90) + f * 200
            tip = c + s * e * out * (0.86 if k == 0 else 1.0) + up * rise - f * 10
            if np.linalg.norm(tip) > 1120:
                tip *= 1120 / np.linalg.norm(tip)
            tube(w, [a, (a + kn) / 2 + UP * 40, kn, (kn + tip) / 2, tip], [24, 22, 20, 17, 13], HER, "her legs", 6, 42, lambda u, g: W.BLUE if 1.85 < u < 2.2 or u > 3.6 else HER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her eyes", "her legs", "a spider", "a drop", "all the rain", "the pipe")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "her": eye([-420, -160, -1080], [0, -420, -480], 92),
    "side": eye([-1100, 160, -200], [0, 0, 0], 108),
    "down": eye([160, 1080, -330], [0, -100, 0], 104),
}
PARTS = {"nucleus": "Weathervane", "membrane": "Guestsfordinner", "cytoplasm": ("Fly", "even"), "sky": "Croakers"}
FLORA = [
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Mass", 2), ("Cobra", "Charge", 2), ("Armadillo", "Space", 4), ("Phrynosoma", "Time", 4), ("Fennec", "Space", 3))]
HIVES = []
