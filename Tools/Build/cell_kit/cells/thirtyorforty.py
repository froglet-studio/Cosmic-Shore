"""It is a windmill and there is a man on a horse, and he is coming.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thirtyorforty"
SEED = 3092
NAME = "Those Are Not Giants"
DESCRIPTION = "He has got a tin hat on and it is a shaving bowl. And he has got a horse and it is very thin. And he read so many books that he did not go to bed, and his brain dried up. And he looks over there and he says, giants! There are thirty of them, and they have got long arms. And his friend is on a donkey. And his friend says that they are windmills. And he says that you do not know anything about giants. And he goes, and he goes as fast as the horse can. And the wind gets up. And his spear goes in the sail, and it picks him up, and it picks up the horse as well. And his friend comes, and he does not say I told you. He says sit up a bit, you are all on one side. And my gran read it to me, and she said that she laughed at him when she was at school. And then she read it when she was fifty and she cried. And now she is eighty, and she does not think he is mad at all. She thinks that he knew. And he wrote it in prison, the man who did it. And the friend starts to see them, later on. That is the best bit. The man goes home and he gets better. And it is his friend who is crying, and he says get up, there are giants."
SUBJECT = "Don Quixote tilting at windmills, Sancho Panza on a donkey, Rocinante, barber's basin helmet"
ORIGIN = {
    "maker": "too many books",
    "today": "the wind has just got up",
    "needs": "somebody to come",
}
MILL, HORSE, HIM = W.TEAMS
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
    for j in range(19):                                                      # it is a windmill
        y = -800 + 58 * j
        r = 450 - 7.5 * j
        n = 30
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            q = P(r * math.cos(g), y, 330 + r * 0.72 * math.sin(g))
            if np.linalg.norm(q) < 490:
                continue
            fill(w, q, P(math.cos(g), 0.13, math.sin(g)), UP, (math.tau * r / n * 0.86, 12, 54), W.BLUE if (i * 3 + j) % 7 == 0 else MILL, "a windmill", 446, 1130)
    for m in range(6):
        r = 340 - 56 * m
        n = max(6, round(math.tau * r / 60))
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g) * 0.8)
            fill(w, P(0, 290 + 58 * m, 330) + o * r, o + UP * 0.9, UP - o * 0.9, (math.tau * r / n * 0.9, 13, 80), HIM if m % 2 == 0 else W.BLUE, "a windmill", 446, 1130)
    for k in range(4):                                                       # and they have got long arms
        a = 0.42 + math.pi / 2 * k
        d = P(math.cos(a), math.sin(a), 0)
        t = P(-math.sin(a), math.cos(a), 0)
        for i in range(13):
            fill(w, d * (455 + 50 * i) + Z * -120, Z, d, (36, 30, 47), MILL, "its arms", 446, 1130)
        for i in range(11):
            for h in range(1, 5):
                q = d * (520 + 52 * i) + t * (46 * h - 6) + Z * (-120 + 9 * h)
                torn = k == 0 and i in (6, 7) and h > 1
                if torn:
                    continue
                fill(w, q, Z - t * 0.2, d, (43, 8, 49), W.BLUE if (h == 4 or i in (0, 10)) else (HORSE if (i // 2) % 2 == 0 else W.BLUE), "its arms", 446, 1130)
    for i in range(20):
        g = math.tau * i / 20
        o = P(math.cos(g), math.sin(g), 0)
        fill(w, o * 456 + Z * -120, o, Z, (138, 22, 46), W.BLUE if i % 2 else MILL, "its arms", 446, 1130)
    c = P(-430, -560, -640)                                                  # and he goes, and he goes as fast as the horse can
    f = W.unit(P(0.92, 0.14, 0.16))
    beast(w, c, UP, f, HORSE, 2.0, legs=104, neck=(52, 74), ears=24, nose=40, tail=((-46, 12), (-88, -26)), trim=W.BLUE, part="a very thin horse")
    s = np.cross(UP, f)
    for i in range(5):
        for e in (-1, 1):
            fill(w, c + f * (-76 + 36 * i) + UP * 272 + s * 78 * e, s * e, UP, (9, 9, 86), W.BLUE, "a very thin horse", 446, 1130)
    k = 1.9
    hp = c + UP * 362
    T.limb(w, [hp, hp + UP * 40 * k + f * 8, hp + UP * 72 * k + f * 14], 25 * k, HIM, 20 * k)
    hd = hp + UP * 108 * k + f * 20
    for q in W.fibonacci(30):
        fill(w, hd + q * 27 * k, q, W.tangent_pair(q)[0], (32, 12, 32), W.BLUE, "a man with a tin hat on", 446, 1130)
    for m in range(3):                                                       # it is a shaving bowl
        r = (84, 56, 34)[m]
        for i in range(14):
            g = math.tau * i / 14
            v = f * math.cos(g) + s * math.sin(g)
            if m == 0 and v @ f > 0.92:
                continue
            fill(w, hd + UP * (30 + 17 * m) + v * r, UP + v * 0.3 * m, v, (math.tau * r / 14 * 0.94, 12, 34), HIM, "a man with a tin hat on", 446, 1130)
    for i in range(4):
        fill(w, hd + f * (48 + 3 * i) - UP * (26 + 22 * i), f, UP, (34 - 8 * i, 13, 21), W.BLUE, "a man with a tin hat on", 446, 1130)
    for e in (-1, 1):
        T.limb(w, [hp + s * 40 * e, hp + s * 90 * e + f * 70 - UP * 30, hp + s * 98 * e + f * 60 - UP * 170], 24, HIM, 34)
    a0 = hp + UP * 90 + s * 74 - f * 190                                     # and his spear goes in the sail
    a1 = d0 = P(math.cos(0.42), math.sin(0.42), 0) * 850 + Z * -150 + P(0, 40, 0)
    a1 = P(560, 120, -420)
    for i in range(18):
        u = (i + 0.5) / 18
        fill(w, a0 + (a1 - a0) * u, UP, a1 - a0, (20 - 0.4 * i, 20 - 0.4 * i, np.linalg.norm(a1 - a0) / 18 * 0.94), W.BLUE if i % 5 == 4 else HIM, "a spear", 446, 1130)
    v = W.unit(a1 - a0)
    for i in range(3):
        fill(w, a1 + v * (14 + 28 * i), UP, v, (46 - 15 * i, 16, 29), HIM, "a spear", 446, 1130)
    for q in W.fibonacci(40):                                                # and a shield
        if q[2] < -0.1:
            fill(w, hp + UP * 70 - s * -98 * 0 + P(-20, 0, -118) + q * P(84, 96, 34), q, UP, (32, 13, 32), HIM if q[0] * q[0] + q[1] * q[1] > 0.45 else W.BLUE, "a man with a tin hat on", 446, 1130)
    c = P(560, -640, -600)                                                   # and his friend is on a donkey
    f = W.unit(P(-0.75, 0, -0.5))
    beast(w, c, UP, f, HORSE, 1.35, legs=62, neck=(40, 40), ears=62, nose=30, tail=((-14, -14), (-20, -52)), trim=W.BLUE, part="a donkey")
    man(w, c + UP * 62, UP, f, MILL, 1.35, ((1.2, 1.4), (1.1, 1.3)), 0.0, hat=None, part="his friend")
    for q in W.fibonacci(50):
        fill(w, c + UP * 208 + q * P(66, 58, 62), q, W.tangent_pair(q)[0], (30, 12, 30), MILL if abs(q[1]) > 0.15 else W.BLUE, "his friend", 446, 1130)
    for i in range(-18, 19):
        for j in range(-18, 19):
            x, z = 54 * i + (27 if j % 2 else 0), 56 * j
            y = -680 + 40 * math.sin(x / 260 + 1) + 26 * math.cos(z / 190)
            q = P(x, y - 60, z)
            if np.linalg.norm(q) > 1085:
                continue
            fill(w, q, UP, X, (51, 10, 53), W.BLUE if (i + 2 * j) % 5 < 3 else (HIM if j % 3 else HORSE), "the hill", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a spear", "a man with a tin hat on", "his friend", "limb", "a very thin horse", "a donkey", "its arms", "a windmill", "the hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-260, -60, -1160], [-280, -280, -640], 92),
    "friend": eye([660, -260, -1080], [520, -460, -580], 86),
    "sails": eye([900, 520, -560], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Stagecoach", "membrane": "Swords", "cytoplasm": ("Lantern", "even"), "sky": "Errantry"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Swift", "Space", 4), ("Bee", "Mass", 3))]
HIVES = []
