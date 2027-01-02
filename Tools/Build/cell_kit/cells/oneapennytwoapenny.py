"""It is a stall and it is hot cross buns.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "oneapennytwoapenny"
SEED = 3081
NAME = "If You Have No Daughters"
DESCRIPTION = "It is a man with a tray on his head, and he has got a bell. And it is all buns. And they are hot and they have got a cross on, and it is one a penny, and it is two a penny. So that is not the same! I asked and it is, because there are big ones and there are little ones. And it says that if you have not got any daughters then you give them to your sons. And I have got a brother and he said, what if you have got both? And there is a pub, and there was a lady there, and her son was a sailor. And he said keep me a bun for Easter, because I am coming home. And he did not come. So she kept it. And next year she did one more, and she hung it up with the old one. And she did it every year. And then she died, and the pub has still got them in a net on the ceiling. They are all black and they are like stones. And a sailor comes every Good Friday and he puts a new one in. And she is not there and he is not there, and nobody knows what he was called. They just do not want to be the ones that stopped."
SUBJECT = "Hot cross buns street seller, the Widow's Son pub with buns in a net, sailor's bun, Good Friday"
ORIGIN = {
    "maker": "her, every year",
    "today": "he has brought this year's",
    "needs": "one more, next Easter",
}
ROPE, SAILOR, BUN = W.TEAMS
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
    def bun(c, r, up, old=0):                                                # they have got a cross on
        up = W.unit(up)
        a, b = W.tangent_pair(up)
        n = max(26, int(r * 0.62))
        for q in W.fibonacci(n):
            o = a * q[0] + b * q[2] + up * q[1] * 0.68
            nn = W.unit(a * q[0] + b * q[2] + up * q[1] / 0.68)
            sz = 3.35 * r / math.sqrt(n)
            fill(w, c + o * r, nn, a, (sz * 0.9, 12, sz * 0.9), BUN if q[1] > -0.25 else W.BLUE, "buns", 440, 1130)
        for v in (a, b):
            m = max(5, int(r * 2.4 / 26))
            for i in range(m):
                t = -1.25 + 2.5 * (i + 0.5) / m
                fill(w, c + (v * math.sin(t) + up * math.cos(t) * 0.68) * (r + 15), v * math.sin(t) + up * math.cos(t), v * math.cos(t) - up * math.sin(t), (r * 0.26, 11, r * 2.5 / m * 0.92), W.BLUE, "a cross on", 440, 1130)
    # the pub has still got them in a net
    N = 18
    def net(g, v):
        y = 560 - 1080 * v
        r = 60 + 575 * math.sin(math.pi * min(1, v * 0.98 + 0.02)) ** 0.62
        if v > 0.93:
            r = 210
        return P(r * math.cos(g), y, r * math.sin(g))
    for i in range(N):
        for m in range(17):
            for e in (-1, 1):
                v0, v1 = 0.02 + 0.055 * m, 0.02 + 0.055 * (m + 1)
                g0 = math.tau * (i + 0.5 * m * e) / N
                g1 = math.tau * (i + 0.5 * (m + 1) * e) / N
                a, b = net(g0, v0), net(g1, v1)
                d = b - a
                L = np.linalg.norm(d)
                o = W.unit((a + b) / 2)
                if L < 12 or (o[2] < -0.62 and abs((a + b)[1]) < 560 and abs((a + b)[0]) < 620):
                    continue
                k = max(1, round(L / 55))
                for h in range(k):
                    fill(w, a + d * (h + 0.5) / k + o * 9 * e, o, d, (13, 11, L / k * 0.86), ROPE if e > 0 else W.BLUE, "a net", 446, 1130)
    r2 = np.random.default_rng(5)
    for k in range(34):                                                      # they are all black and they are like stones
        v = 0.30 + 0.62 * ((k * 0.7549) % 1)
        g = k * W.GOLDEN
        q = net(g, v)
        o = W.unit(q)
        if o[2] < -0.72 and abs(q[1]) < 260 and abs(q[0]) < 260:
            continue
        bun(q + o * (74 + 6 * (k % 3)), 60 + 7 * (k % 4), o + UP * 0.4)
    for i in range(12):                                                      # on the ceiling
        for j in range(-9, 10):
            x, z = -605 + 110 * i, 58 * j
            if x * x + z * z > 560 ** 2:
                continue
            fill(w, P(x, 760, z), UP, Z, (60 if i % 2 else 100, 14 if i % 2 else 10, 55), ROPE if i % 2 else W.BLUE, "the ceiling", 446, 1130)
    for i in range(6):
        fill(w, P(0, 590 + 30 * i, 0), X, UP, (40, 40, 27), BUN, "a net", 446, 1130)
    for i in range(-15, 16):                                                 # there is a pub
        for m in range(7):
            x = 56 * i
            z = -560 + 0.00030 * x * x
            fill(w, P(x, -790 + 44 * m, z), -Z, X, (53, 9, 41), W.BLUE if m in (1, 5) else (SAILOR if (i % 5 == 0) else ROPE), "a pub", 446, 1130)
        for m in range(3):
            fill(w, P(56 * i, -492, -600 + 0.0003 * (56 * i) ** 2 + 52 * m), UP, X, (53, 9, 49), W.BLUE if m == 1 else ROPE, "a pub", 446, 1130)
    c = P(270, -480, -620)                                                   # and a sailor comes, and he puts a new one in
    f = W.unit(P(-0.55, 0, 0.35))
    man(w, c, UP, f, SAILOR, 2.6, ((0.55, 1.25), (0.55, 1.35)), 0.3, part="a sailor")
    s = np.cross(UP, f)
    hd = c + UP * 2.6 * 184
    for i in range(16):
        g = math.tau * i / 16
        v = f * math.cos(g) + s * math.sin(g)
        fill(w, hd + UP * 70 + v * 72, v, UP, (27, 14, 34), W.BLUE if i % 4 else SAILOR, "a sailor", 446, 1130)
        if i % 2 == 0:
            fill(w, hd + UP * 94 + v * 40, UP, v, (40, 12, 56), W.BLUE, "a sailor", 446, 1130)
    for i in range(-2, 3):
        for m in range(3):
            fill(w, c + UP * (330 - 30 * m) - f * 82 + s * 36 * i, f, UP, (34, 11, 28), W.BLUE if m == 1 else SAILOR, "a sailor", 446, 1130)
    bun(c + f * 104 + UP * 600, 74, UP + f * -0.3 - Z * 0.9)
    c = P(-420, -470, -640)                                                  # and there was a lady there, and she is not there
    f = W.unit(P(0.5, 0, -0.86))
    man(w, c, UP, f, ROPE, 2.2, ((1.0, 0.25), (1.0, 0.25)), 0.0, part="a lady")
    s = np.cross(UP, f)
    for q in W.fibonacci(30):
        if q @ f < 0.2:
            fill(w, c + UP * 2.2 * 188 + q * 74, q, W.tangent_pair(q)[0], (36, 12, 36), W.BLUE if q[1] < 0.2 else ROPE, "a lady", 446, 1130)
    for i in range(-3, 4):
        for j in range(3):
            fill(w, c + f * (150 + 44 * j) + UP * 292 + s * 44 * i, UP, f, (41, 13, 41), SAILOR if abs(i) == 3 or j in (0, 2) else W.BLUE, "a lady", 446, 1130)
    for k in range(3):
        bun(c + f * 190 + UP * 336 + s * (k - 1) * 90, 42, UP - Z * 0.6)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a cross on", "a sailor", "a lady", "limb", "buns", "a pub", "the ceiling", "a net")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sailor": eye([420, -40, -1100], [180, -160, -560], 92),
    "lady": eye([-360, -60, -1130], [-400, -220, -640], 90),
    "side": eye([-1080, 200, 240], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Toaster", "membrane": "Casements", "cytoplasm": ("Lantern", "even"), "sky": "Whosnext"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cobra", "Charge", 2), ("Vulture", "Time", 2), ("FrilledLizard", "Charge", 3), ("Bactrianus", "Space", 2), ("Orycteropus", "Mass", 4))]
HIVES = []
