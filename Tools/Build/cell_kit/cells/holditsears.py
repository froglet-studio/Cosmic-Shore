"""You hold on to its ears, and there is a face on it, and it is not worried.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "holditsears"
SEED = 2971
NAME = "You Hold On to Its Ears"
DESCRIPTION = "It is orange. It has got a face on, and it is always the same face, it looks as if it knows. And it has got two ears, only they are not ears, they are for holding. And you sit on it and you go. You can not steer it. It goes where it was going to go. It is slower than walking, and it is much harder than walking, and there was a race, and there were eleven of us, and nobody won, because there was a hedge. A man in Italy thought of it, he was making exercise balls for ladies, and he put a handle on one. When it is left out all winter it goes a bit soft, and then you sit on it, and you go down, and you do not come up. But the face does not mind."
SUBJECT = "A space hopper: an orange rubber bouncing ball with two ribbed ear handles and a kangaroo face, Aquilino Cosani, children's race on a lawn"
ORIGIN = {
    "maker": "a man who made exercise balls for ladies, and put a handle on one",
    "today": "it is a race, and there is a hedge",
    "needs": "somebody to hold its ears",
}
LAWN, KIDS, HOPPER = W.TEAMS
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

FLOOR = -560.0


def ears(w, c, k, dom):
    for e in (-1, 1):
        for m in range(8):                                                   # they are ribbed, so that you do not slip off
            r = (34 + (7 if m % 2 else 0)) * k
            p = c + (X * e * (118 + 13 * m + 1.2 * m * m) + UP * (30 * m)) * k
            ring(w, p, W.unit(X * e * (0.4 + 0.04 * m) + UP), r, max(6, round(math.tau * r / (24 if k > 0.5 else 17))), (15 if k > 0.5 else 9, 26 * k), dom, "ears")


def hop(w, c, k, dom, who, lean=0.0):
    """A small one, with somebody on it."""
    for q in W.fibonacci(round(64)):
        fill(w, c + np.array([q[0] * 88, q[1] * 78, q[2] * 88]) * k, q, W.tangent_pair(q)[0], (34 * k, 13, 34 * k), W.BLUE if q[2] < -0.72 and abs(q[1]) < 0.3 and abs(abs(q[0]) - 0.32) < 0.17 else dom, "little ones", 440, 1172)
    ears(w, c + UP * 74 * k, 0.40 * k, dom)
    man(w, c + UP * 34 * k + Z * 34 * k, UP + X * lean, -Z, who, 1.05 * k, ((0.75, -0.55), (0.75, -0.55)), part="who")


def build(w):
    for m in range(17):                                                      # it is a very big one. It is made of rubber
        a = math.pi * (m + 0.5) / 17
        y, r = 462 * math.cos(a), 478 * math.sin(a)
        n = max(6, round(math.tau * r / 62))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.sin(a) * math.cos(g), math.cos(a), math.sin(a) * math.sin(g)])
            p = np.array([r * math.cos(g), y, r * math.sin(g)])
            if m % 4 == 2 and i % 3 == 0 and o[2] > -0.45:                   # so that you can see in
                continue
            fill(w, p, o, UP - o * o[1] + 0.01 * X, (math.tau * r / n * 0.9, 9, 80), HOPPER, "ball", 430, 1172)
    for e in (-1, 1):                                                        # the face. It is always the same face
        c = W.unit(np.array([0.33 * e, 0.28, -0.90]))
        x = W.unit(np.cross(UP, c))
        y = np.cross(c, x)
        for r, d in ((74, W.BLUE), (44, W.BLUE), (20, KIDS)):
            n = max(6, round(math.tau * r / 27))
            for i in range(n):
                g = math.tau * i / n
                fill(w, c * 508 + (x * math.cos(g) * 0.72 + y * math.sin(g) * 1.2) * r, c, -x * math.sin(g) + y * math.cos(g), (25, 16, math.tau * r / n * 0.86), d, "face", 430, 1172)
        for i in range(7):
            u = (i - 3) / 3
            fill(w, c * 512 + x * 70 * u + y * (134 - 26 * u * u), c, x - y * 0.7 * u, (18, 16, 24), KIDS, "face", 430, 1172)
    for i in range(19):
        u = (i - 9) / 9
        c = W.unit(np.array([0.56 * u, -0.40 + 0.26 * u * u, -0.88]))
        fill(w, c * 512, c, X + UP * 0.8 * u, (24, 16, 31), KIDS, "face", 430, 1172)
        if 3 < i < 15:
            c = W.unit(np.array([0.42 * u, -0.50 + 0.20 * u * u, -0.88]))
            fill(w, c * 512, c, X + UP * 0.6 * u, (26, 14, 25), W.BLUE, "face", 430, 1172)
    for i in range(5):
        c = W.unit(np.array([0.05 * (i - 2), -0.02 - 0.02 * abs(i - 2), -1.0]))
        fill(w, c * 514, c, X, (22, 16, 22), KIDS, "face", 430, 1172)
    ears(w, UP * 470, 1.45, HOPPER)
    c = np.array([0.0, 470.0, 210.0])                                        # and somebody is on it
    man(w, c, UP, -Z, KIDS, 1.95, ((1.0, -0.15), (1.0, -0.15)), stride=0.0, part="rider")
    for e in (-1, 1):
        T.limb(w, [c + np.array([40 * e, 118, -10]), np.array([330.0 * e, 500, 130]), np.array([500.0 * e, 250, 60]), np.array([560.0 * e, 60, -30])], 32, W.BLUE, 40)
        for m in range(4):
            fill(w, np.array([566.0 * e, 34, -52 - 28.0 * m]), X * e, Z, (44, 40, 26), KIDS, "shoes", 440, 1172)
    for i, (x, z, y, d, l) in enumerate(((-800, -420, 90, KIDS, 0.2), (770, -470, 20, KIDS, -0.15), (-690, 560, 170, KIDS, 0.2), (660, 620, 60, KIDS, -0.2))):
        hop(w, np.array([x, FLOOR + 110 + y, z], float), 1.15, d, LAWN if d is KIDS else KIDS, l)
        for m in range(9):                                                   # where it has been
            u = (m + 0.5) / 9
            q = np.array([x + 0.0, FLOOR + 14, z + 60 + 0.0]) + np.array([0, y * math.sin(math.pi * u), 250 * u])
            fill(w, q, UP, Z, (16, 10, 20), W.BLUE, "bounce", 440, 1172)
    for i in range(-18, 19):                                                 # the lawn. It has been cut in stripes
        for j in range(-18, 19):
            p = np.array([58.0 * i, FLOOR - 22 + 7 * math.sin(0.5 * i + 0.8 * j), 58.0 * j])
            fill(w, p, UP + 0.06 * X * math.cos(0.5 * i), Z, (51, 7.5, 53), LAWN if (i // 3) % 2 or j % 4 else W.BLUE, "lawn", 480, 1150)
            if (i * 7 + j * 11) % 9 == 0:
                fill(w, p + UP * 26, X + 0.4 * Z, UP + 0.3 * X, (13, 10, 38), LAWN, "grass", 480, 1150)
    for i in range(44):                                                      # that is the hedge
        g = -0.95 + 1.9 * i / 43
        for m in range(5):
            r = 985 + 24 * math.sin(3.3 * i + m)
            p = np.array([r * math.sin(g), FLOOR + 30 + 50.0 * m, r * math.cos(g)])
            fill(w, p, np.array([math.sin(g), 0.4 * math.sin(i + 2 * m), math.cos(g)]), UP + 0.4 * X * math.sin(2.0 * i + m), (47, 24, 47), LAWN if (i + 2 * m) % 6 else KIDS, "hedge", 440, 1168)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "face", "ears", "shoes", "rider", "who", "limb", "ball", "little ones", "bounce", "hedge", "grass", "lawn")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1168], [0, 60, 0], 116),
    "face": eye([-240, -120, -1100], [0, 60, -300], 86),
    "race": eye([-560, -180, -1010], [-600, -240, 200], 96),
    "above": eye([620, 900, -380], [0, 200, 0], 104),
}
PARTS = {"nucleus": "Suds", "membrane": "Thisisyourcard", "cytoplasm": ("Balloon", "even"), "sky": "Longears"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Butterfly", "Time", 4), ("Swift", "Space", 3), ("Bee", "Mass", 3))]
HIVES = []
