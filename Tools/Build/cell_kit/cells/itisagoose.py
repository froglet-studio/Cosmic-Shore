"""It is a goose, and it has written all of that.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisagoose"
SEED = 3002
NAME = "He Only Had One and It Was Blotting"
DESCRIPTION = "It came out of a goose. It has to be the left side if you do it with your right hand, because then it bends away and it does not go up your nose. And you do not leave the fluffy bits on, not really, that is only in films. And you put it in hot sand, and then you cut it with a tiny knife. That is why it is a pen knife! And you do a little slit up the middle. And then you dip it. It does not hold very much. It does about six words, and then it is thirsty. So everything that anybody ever wrote, all of the plays and all of the laws, they were six words, and then dip. And when you press then the slit opens and you get a fat line, and when you do not press it is a thin one. If you press too hard then you get a blot. And the cat has walked in it. It was six hundred years ago, that cat. It is still there, right across the page. You can count its toes."
SUBJECT = "Quill pen: a goose feather cut with a penknife, split nib with ink running down the slit, inkwell, parchment manuscript with a medieval cat's inky paw prints, blot"
ORIGIN = {
    "maker": "a goose, and it was the left wing",
    "today": "it is on the fifth word, and it is getting thirsty",
    "needs": "somebody to keep the cat off",
}
WING, INK, BEAK = W.TEAMS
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
    for e in (-1, 1):                                                        # it is a goose, and it has written all of that
        for m in range(9):
            for i in range(11):
                u, v = m / 8, i / 10
                a = 0.10 + 1.30 * u
                root = P(e * (440 + 60 * math.sin(math.pi * u)), 230 - 420 * u, -120 + 330 * u * 0.6)
                d = W.unit(P(e * (0.30 - 0.25 * u), 0.42 - 0.62 * u, 1.0))
                long = 560 - 200 * u
                q = root + d * long * v + P(e * 46 * math.sin(math.pi * v), 0, 0)
                fill(w, q, P(e, 0.35, -0.05), d, (58 - 16 * v, 18, long / 10 * 0.94), W.BLUE if i == 10 or (i == 5 and m % 2) else WING, "wings", 424, 1168)
    for m in range(7):                                                       # what it is sitting with
        r = 500 * math.cos((m - 1) / 7 * 1.3)
        n = max(8, round(math.tau * r / 62))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            y = -190 - 48 * m
            rr = math.sqrt(max(1.0, 520.0 ** 2 - y * y * 1.02))
            fill(w, o * rr + UP * y, W.unit(o * rr + UP * y), UP, (math.tau * rr / n * 0.8, 17, 45), W.BLUE if m == 0 else WING, "belly", 424, 1168)
    for i in range(6):                                                       # and its tail
        for j in range(-2, 3):
            fill(w, P(58 * j * (1 + 0.1 * i), -30 + 40 * i, 520 + 44 * i), P(0, 0.75, -0.65), P(0.05 * j, 0.6, 0.7), (52, 17, 54), WING if i < 5 else W.BLUE, "tail", 424, 1168)
    neck = [P(400, 280, -100), P(350, 500, -130), P(110, 590, -180), P(-170, 540, -260), P(-380, 430, -310)]
    tube(w, neck, [128, 100, 84, 82, 88], WING, "neck", 13, 46, lambda u, g: W.BLUE if 1.5 < u < 1.9 else WING)
    H = P(-480, 340, -340)
    F = W.unit(P(-0.66, -0.40, -0.55))
    S = W.unit(np.cross(UP, F))
    V = np.cross(F, S)
    for q in W.fibonacci(70):
        fill(w, H + q * 108, q, W.tangent_pair(q)[0], (38, 17, 38), WING, "head", 424, 1168)
    for e in (-1, 1):
        for q in W.fibonacci(12):
            fill(w, H + F * 44 + S * 92 * e + V * 34 + q * 25, q, W.tangent_pair(q)[0], (18, 11, 18), W.BLUE if q @ (S * e + F * 0.5) < 0.6 else INK, "eyes", 424, 1172)
    for i in range(5):
        for k in (-1, 1):
            wd = 86 - 13 * i
            fill(w, H + F * (120 + 34 * i) + V * k * (17 + 3 * (4 - i)), V * k, F, (wd, 26, 32), BEAK, "beak", 424, 1172)
    nib = P(-560, -508, -640)                                                # it only had one, and it was blotting
    hold = H + F * 258
    d = W.unit(nib - hold)
    L = np.linalg.norm(nib - hold)
    side = W.unit(np.cross(d, P(0.3, 0, -1)))
    face = np.cross(d, side)
    top = hold - d * 330
    LL = L + 330
    for i in range(30):
        t = (i + 0.5) / 30
        c = top + d * LL * t + face * 0
        fill(w, c, face, d, (30 if t < 0.9 else 40, 28, LL / 30 * 0.95), W.BLUE if t < 0.92 else INK, "quill", 424, 1172)
        if t < 0.62:
            wide = 150 * math.sin(math.pi * min(1, (t + 0.05) / 0.72)) ** 0.7
            for e in (-1, 1):
                for j in range(3):
                    if i % 9 == 4 and e > 0:
                        continue
                    b = side * e
                    ww = wide * (0.7 if e > 0 else 1.0)
                    fill(w, c + b * (24 + ww * (j + 0.5) / 3) - d * ww * 0.35 * (j + 0.5) / 3, face, b - 0.35 * d, (LL / 30 * 0.84, 11, ww / 3 * 0.96), BEAK if j < 2 else W.BLUE, "feather", 424, 1172)
    for e in (-1, 1):
        for i in range(2):
            fill(w, nib - d * (26 - 34 * i) + side * 13 * e, face, d, (19 - 7 * i, 22, 34), INK, "nib", 424, 1172)
    G = -560.0
    TT = lambda x, z: P(x, G + 0.10 * (z + 100), z)                          # the page. It is six hundred years old
    N = W.unit(P(0, 1, -0.10))
    paws = [(120 + 74 * k, -640 + 118 * k + 40 * (k % 2)) for k in range(8)]
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = 56.0 * i, 56.0 * j
            q = TT(x, z)
            rim = abs(i) >= 13 or abs(j) >= 13
            word = -11 <= i <= 11 and j % 2 == 0 and -11 <= j <= 10
            gap = (i * 7 + j * 11) % 9 in (0, 5)
            here = z > nib[2] - 10 or x <= nib[0] + 20
            paw = any(math.hypot(x - a, z - b) < 58 for a, b in paws)
            fill(w, q, N, X, (52, 10, 52), BEAK if rim and (i + j) % 2 else W.BLUE, "page", 440, 1172)
            if word and not gap and here and not paw:
                for a in range(2):
                    fill(w, q + X * (28 * a - 14) + N * 20, N, X, (30 if (i * 3 + a + j) % 4 == 0 else 16, 16, 24), INK, "writing", 440, 1172)
    for a, b in paws:                                                        # you can count its toes
        q = TT(a, b) + N * 22
        for m in range(6):
            h = math.tau * m / 6
            fill(w, q + P(17 * math.cos(h), 0, 17 * math.sin(h)), N, P(math.cos(h), 0, math.sin(h)), (18, 20, 19), INK, "cat was here", 440, 1172)
        for m in range(4):
            h = 0.5 + 0.7 * m
            fill(w, q + P(52 * math.cos(h), 0, 52 * math.sin(h)), N, P(math.cos(h), 0, math.sin(h)), (20, 20, 24), INK, "cat was here", 440, 1172)
    q = TT(-420, -700) + N * 24                                              # and that is a blot
    for m in range(3):
        for a in range(5 + 5 * m):
            h = math.tau * a / (5 + 5 * m)
            r = 16 + 31 * m * (1 + 0.25 * math.sin(3 * h))
            fill(w, q + P(r * math.cos(h), 0, r * math.sin(h)), N, P(math.cos(h), 0, math.sin(h)), (24, 18, 29), INK, "blot", 440, 1172)
    c = TT(640, -330)                                                        # the ink
    for m in range(6):
        ring(w, c + UP * (30 + 32 * m), UP, (118, 122, 118, 92, 60, 72)[m], (17, 17, 17, 13, 9, 10)[m], (17, 30), INK if m not in (3, 5) else BEAK, "ink pot")
    for e in (-1, 1):                                                        # it is standing on the bit that it has done
        f = TT(150 * e, 60) + N * 20
        for a in range(-1, 2):
            v = P(0.55 * a, -0.05, -1)
            for i in range(4):
                fill(w, f + W.unit(v) * (30 + 40 * i), N, v, (30 + 7 * i, 20, 37), BEAK, "feet", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nib", "eyes", "beak", "quill", "feather", "blot", "cat was here", "ink pot", "feet", "writing", "head", "neck", "belly", "wings", "tail", "page")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 180, -1130], [-60, 60, 0], 114),
    "nib": eye([-900, -160, -660], [-330, -330, -400], 96),
    "paws": eye([560, -200, -960], [260, -520, -200], 100),
    "wing": eye([1010, 330, 330], [0, 60, 0], 106),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Script", "cytoplasm": ("Swanlake", "even"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "SpiralAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Monitor", "Charge", 4), ("Myrmeleon", "Space", 4), ("Oryx", "Mass", 2), ("Kangaroo", "Time", 2), ("Sidewinder", "Time", 3))]
HIVES = []
