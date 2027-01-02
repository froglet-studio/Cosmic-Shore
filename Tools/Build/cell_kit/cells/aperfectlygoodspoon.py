"""He has bent it with his mind, and it was a perfectly good spoon.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aperfectlygoodspoon"
SEED = 3022
NAME = "My Nan Wants to Know Who Is Going to Pay for That"
DESCRIPTION = "He was on the television and he had a spoon, and he only stroked it. With one finger. And he looked at it very hard, and it went all soft at the neck, like a flower that wants some water. And its head fell off. And everybody at home went and got a spoon! My gran did a whole drawer. She rang up. All of the lines were busy, and there were clocks starting that had been stopped for years, and somebody's fork was in the shape of a question. And my grandad says that he can do it. You do it before. You bend it and you bend it when nobody is looking, forwards and backwards, about twenty times, until it is nearly tired of being a spoon, and then you stop. And it looks just the same as the others. And then in front of everybody you only have to ask it nicely. Metal remembers. It is all the little bits inside sliding over one another, and every time they slide they get in a worse muddle, until there is a crack that you can not see. An aeroplane did that. So now somebody goes round and listens to all of the wings."
SUBJECT = "a spoon bender on television, metal fatigue in a teaspoon neck, slip and cracks, drooping spoons"
ORIGIN = {
    "maker": "a man on the television, with one finger",
    "today": "it has gone all soft at the neck",
    "needs": "somebody to pay for my nan's spoons",
}
SPOON, HAND, TIRED = W.TEAMS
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
    n = 52
    for m in range(13):                                                      # you can see yourself in it, only upside down
        a = math.pi / 2 * (m + 0.5) / 13.4
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            ring_ = math.cos(a)
            step = 1 if ring_ > 0.62 else (2 if ring_ > 0.3 else 4)
            if i % step:
                continue
            o = P(520 * math.cos(g) * ring_, 660 * math.sin(g) * ring_ * (1 - 0.10 * math.sin(g)), 470 * math.sin(a))
            nn = o / P(520 ** 2, 660 ** 2, 470 ** 2)
            t = P(-520 * math.sin(g), 660 * math.cos(g), 0)
            fill(w, o * 1.04, nn, t, (54, 9, np.linalg.norm(t) * ring_ * math.tau / n * step * 0.9), W.BLUE if m in (4, 8) else SPOON, "spoon", 424, 1172)
    for i in range(72):                                                      # that is its edge
        g = math.tau * i / 72
        o = P(545 * math.cos(g), 690 * math.sin(g) * (1 - 0.10 * math.sin(g)), -16)
        t = P(-545 * math.sin(g), 690 * math.cos(g), 0)
        fill(w, o, np.cross(t, Z), t, (40, 46, np.linalg.norm(t) * math.tau / 72 * 0.92), W.BLUE, "edge", 424, 1172)
    bend = [P(0, 650, 0), P(30, 800, 0), P(170, 910, 0), P(370, 880, 0), P(540, 690, 0), P(680, 380, 0), P(770, 0, 0), P(815, -360, 0), P(800, -720, 0)]
    path = []
    for a, b in zip(bend, bend[1:]):
        k = max(2, round(np.linalg.norm(b - a) / 12))
        path += [a + (b - a) * i / k for i in range(k)]
    path = np.array(path + [bend[-1]])
    for _ in range(12):
        path[1:-1] = (path[:-2] + path[1:-1] * 2 + path[2:]) / 4
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    at = lambda s: P(*[np.interp(s, L, path[:, j]) for j in range(3)])
    S = L[-1]
    m = 48
    for i in range(m):                                                       # like a flower that wants some water
        s = S * (i + 0.5) / m
        q, t = at(s), W.unit(at(s + 6) - at(s - 6))
        side = np.cross(Z, t)
        u = s / S
        wide = 30 + 86 * max(0, (u - 0.35) / 0.65) ** 1.3 + 60 * max(0, 0.05 - u) / 0.05
        soft = 0.06 < u < 0.28                                               # it is nearly tired of being a spoon
        k = 2 if wide < 70 else 3
        for j in range(k):
            for e in (-1, 1):
                slip = (11 * math.sin(i * 2.4 + e)) if soft else 0
                fill(w, q + side * ((2 * (j + 0.5) / k - 1) * wide * 0.9 + slip) + Z * 15 * e, Z, t, (2 * wide * 0.9 / k * 0.93, 24, S / m * 0.8), TIRED if soft else (W.BLUE if i % 12 == 0 else SPOON), "neck" if soft else "handle", 424, 1172)
    for k in range(34):                                                      # and all the little bits are in a worse muddle
        s = S * (0.05 + 0.24 * ((k * 0.7549) % 1))
        d = W.fibonacci(34)[k]
        fill(w, at(s) + d * (76 + 70 * ((k * 0.5698) % 1)), d, W.tangent_pair(d)[0], (38, 38, 38), TIRED if k % 4 else W.BLUE, "little bits", 424, 1172)
    tip = P(110, 868, -118)                                                  # he only stroked it. With one finger
    tube(w, [tip, P(-10, 850, -190), P(-150, 830, -230), P(-290, 760, -240)], [28, 36, 43, 50], HAND, "one finger", 11, 38, lambda u, g: W.BLUE if u < 0.22 or 0.95 < u < 1.05 else HAND)
    fill(w, tip + P(4, 34, -14), P(0.2, 1, -0.3), X, (36, 10, 34), TIRED, "nail", 424, 1172)
    for q in range(3):
        c = P(-240 - 26 * q, 690 - 78 * q, -250)
        tube(w, [c, c + P(120, 6, -70), c + P(96, -40, -130), c + P(-10, -40, -110)], [42, 39, 35, 30], HAND, "fist", 10, 38)
    tube(w, [P(-270, 760, -250), P(-370, 660, -230), P(-500, 520, -220), P(-700, 330, -220), P(-900, 130, -220)], [78, 112, 82, 98, 118], HAND, "his arm", 14, 46, lambda u, g: W.BLUE if 1.9 < u < 2.35 else (TIRED if u > 2.35 and int(u * 5) % 3 == 0 else HAND))
    G = -790.0
    for i in range(-12, 13):                                                 # my gran did a whole drawer
        for j in range(-12, 13):
            x, z = 62.0 * i, 62.0 * j
            fill(w, P(x, G, z), UP, X, (58, 6, 58), W.BLUE if i % 6 == 0 else HAND, "drawer", 424, 1172)
    for k in range(11):                                                      # and somebody's fork was in the shape of a question
        x, z = -520 + 104 * k, -560 + 130 * (k % 2) - 0.0
        if k > 9:
            continue
        lean = (-1) ** k
        c = P(x, G + 8, z)
        far = 0.9 + 1.5 * ((k * 0.7549) % 1)
        q, a = c, 0.0
        for i in range(11):
            d = P(math.sin(a) * lean, math.cos(a), 0)
            fill(w, q + d * 15, Z, d, (23, 20, 28), TIRED, "spoons at home", 424, 1172)
            q = q + d * 30
            if i > 4:
                a += far / 6
        d = P(math.sin(a) * lean, math.cos(a), 0)
        s = np.cross(d, Z)
        if k % 4 == 2:
            for e in (-1, 0, 1):
                for i in range(3):
                    fill(w, q + s * 24 * e + d * (14 + 27 * i), Z, d, (13, 12, 25), SPOON, "spoons at home", 424, 1172)
        else:
            for v in range(3):
                for h in range(6 + 5 * v if v else 1):
                    b = math.tau * h / max(1, 6 + 5 * v)
                    fill(w, q + d * 52 + (s * math.cos(b) * 0.72 + d * math.sin(b)) * 24 * v + Z * 9 * (2 - v), Z, s * math.cos(b) + d * math.sin(b), (25, 11, 23), SPOON, "spoons at home", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nail", "one finger", "neck", "edge", "fist", "his arm", "spoons at home", "handle", "spoon", "little bits", "drawer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 130, -1160], [40, 40, 0], 116),
    "finger": eye([-330, 1020, -700], [60, 700, 0], 96),
    "side": eye([-980, 60, -560], [0, 60, 0], 108),
    "home": eye([240, -480, -1040], [0, -560, 0], 100),
}
PARTS = {"nucleus": "Magnet", "membrane": "Itisallhers", "cytoplasm": ("Spoon", "even"), "sky": "Whosnext"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Grapevine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Helix", "Charge", 4), ("Mouse", "Time", 3), ("Micromys", "Mass", 4), ("Raphus", "Charge", 4))]
HIVES = []
