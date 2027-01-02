"""It is a spider and there is a lady and there was some breakfast.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasonlyaskingthetime"
SEED = 3051
NAME = "He Only Wanted to Sit Down"
DESCRIPTION = "It is a tuffet. Nobody knows what that is, it is only for her. And she is on it, and she has got a bowl, and it is all lumps. And down he comes. He comes down on one bit of string, right next to her ear, and he has got all of his legs out, and he is being ever so careful. And she goes! The bowl goes up, and the spoon goes up, and the shoes. And I think that nobody has ever asked him. He was only sitting down beside her. It says so! It does not say that he did anything. And my grandad says that she was a real one. Her dad was a doctor, and he loved spiders, and he wrote the first big book about all of the creepy crawlies in England. And if you had a cold, he gave you one. He did! He gave you a spider on some bread and butter. So it was not that she was silly. She had had it for her tea. And he can not see very much, a spider. He has got eight of them and they are all rubbish. He just knows if you shake. So he was hanging there and all of the world gave a big jump, and there was a lot of milk. And he went back up. He does not like breakfast now."
SUBJECT = "Little Miss Muffet, spider let down on a thread, curds and whey, tuffet, Dr Thomas Muffet"
ORIGIN = {
    "maker": "a doctor, who gave you a spider on some bread and butter",
    "today": "he is hanging there being ever so careful",
    "needs": "to sit down",
}
SPIDER, TUFFET, HER = W.TEAMS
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 5, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for k, q in enumerate(W.fibonacci(560)):                                 # and down he comes. The middle of him is his tummy
        if q[2] < -0.35 and np.hypot(q[0], q[1]) < 0.86:
            continue
        o = q * P(490, 520, 520)
        n = W.unit(q / P(490, 520, 520))
        stripe = abs(q[1] * 5 + 1.3 * abs(math.atan2(q[0], -q[2]))) % 2 < 0.34
        fill(w, o, n, W.tangent_pair(n)[0], (62, 5, 62), W.BLUE if stripe else SPIDER, "his tummy", 424, 1172)
    hd = P(0, -590, -60)
    for q in W.fibonacci(150):                                               # and he can not see very much
        fill(w, hd + q * P(190, 150, 180), q, W.tangent_pair(q)[0], (52, 5.5, 52), SPIDER, "his head", 424, 1172)
    for k, (x, y, r) in enumerate(((-52, -20, 40), (52, -20, 40), (-128, 10, 27), (128, 10, 27), (-46, 66, 23), (46, 66, 23), (-106, 78, 19), (106, 78, 19))):
        z = -math.sqrt(max(0, 1 - (x / 190) ** 2 - (y / 150) ** 2)) * 180    # he has got eight of them and they are all rubbish
        c = hd + P(x, y, z - 12)
        for q in W.fibonacci(14):
            if q[2] < 0.3:
                fill(w, c + q * r * 0.8, q, W.tangent_pair(q)[0], (r * 0.7, 13, r * 0.7), W.BLUE, "eight of them", 424, 1172)
        fill(w, c + P(0, 0, -r * 0.8 - 12), Z, UP, (r * 0.5, 9, r * 0.5), HER, "eight of them", 424, 1172)
    for e in (-1, 1):
        for i in range(4):
            fill(w, hd + P(44 * e, -128 - 28 * i, -110 + 4 * i), Z, UP + X * 0.12 * e, (42 - 7 * i, 34 - 6 * i, 27), W.BLUE if i == 3 else SPIDER, "his head", 424, 1172)
        for k in range(4):                                                   # he has got all of his legs out
            a = hd + P(150 * e, 30 + 12 * k, -90 + 66 * k)
            zz = (-520, -230, 200, 520)[k]
            kn = P(e * (590 + 50 * (k in (1, 2))), 120 + 90 * (k in (1, 2)), zz * 0.72)
            m = P(e * (880 - 60 * (k == 0)), -120, zz)
            f = P(e * (840 - 80 * (k in (0, 3))), -560 + 60 * (k % 2), zz * 1.1)
            tube(w, [a, kn, m, f], [48, 41, 32, 17], SPIDER, "his legs", 8, 38, lambda u, g: W.BLUE if min(abs(u - 1), abs(u - 2)) < 0.12 or int(u * 4) % 4 == 3 and False else SPIDER)
    for i in range(21):                                                      # on one bit of string
        fill(w, P(0, 545 + 30 * i, 0), Z, UP, (15, 15, 27), W.BLUE, "one bit of string", 424, 1172)
    G = -1010.0
    tc = P(-430, -900, -520)                                                 # it is a tuffet. Nobody knows what that is
    tc = P(-420, -860, -470)
    for m in range(4):
        r = (150, 172, 172, 142)[m]
        ring(w, tc + UP * (-36 + 40 * m), UP, r, 24, (24, 38), TUFFET if m % 2 else W.BLUE, "a tuffet", (0.0, 0.0, 0.1, 0.5)[m])
    for r in (30, 86, 130):
        n = round(math.tau * r / 50)
        for i in range(n):
            g = math.tau * i / n
            fill(w, tc + P(r * math.cos(g), 120 - 0.0012 * r * r, r * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * r / n * 0.9, 16, 50), TUFFET, "a tuffet", 424, 1172)
    she = P(-690, -640, -480)                                                # and she goes!
    f = W.unit(P(-0.95, 0, -0.35))
    u = W.unit(UP + f * 0.5)
    man(w, she, u, f, HER, 1.7, ((0.9, 1.0), (0.8, 0.95)), 0.8, part="she goes")
    s = np.cross(u, f)
    for m in range(5):                                                       # her frock
        r = (50 + 15 * m) * 1.5
        n = round(math.tau * r / 38)
        for i in range(n):
            g = math.tau * i / n
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, she + u * (104 - 14 * m) * 1.7 + v * r, v + u * 0.7, u - v * 0.7, (math.tau * r / n * 0.9, 30, 36), W.BLUE if m == 4 else HER, "her frock", 424, 1172)
    for e in (-1, 1):
        for i in range(3):
            fill(w, she + u * (222 + 9 * i) * 1.7 * 0.93 + s * (20 + 21 * i) * e - f * 14, f, s * e + u * 0.4, (34 - 4 * i, 18, 22), W.BLUE, "a bow", 424, 1172)
    bc = P(-160, -660, -640)                                                 # the bowl goes up, and the spoon goes up, and the shoes
    ax = W.unit(P(0.55, 0.62, -0.5))
    x, y = W.tangent_pair(ax)
    for m in range(4):
        r = (38, 68, 88, 98)[m]
        n = round(math.tau * r / 34)
        for i in range(n):
            g = math.tau * i / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, bc + ax * (24 * m) + o * r, o - ax * (1.2 - 0.35 * m), ax + o * (1.2 - 0.35 * m), (math.tau * r / n * 0.9, 13, 29), W.BLUE if m == 3 else TUFFET, "the bowl", 424, 1172)
    for k in range(44):                                                      # and it is all lumps
        v = (k * 0.7549) % 1
        g = math.tau * ((k * 0.618) % 1)
        d = W.unit(ax + (x * math.cos(g) + y * math.sin(g)) * 0.65)
        q = bc + ax * 90 + d * 420 * v - UP * 210 * v * v
        sz = 46 - 20 * v
        fill(w, q, d, W.tangent_pair(d)[0], (sz, sz * 0.8, sz), HER if k % 3 else W.BLUE, "curds", 424, 1172)
    sp = P(40, -780, -700)
    d = W.unit(P(0.7, 0.6, -0.1))
    for i in range(9):
        fill(w, sp + d * 26 * i, Z, d, (15 if i < 6 else 40 - 9 * abs(i - 7), 13, 24), W.BLUE, "the spoon", 424, 1172)
    for i in range(-15, 16):                                                 # and all of the world gave a big jump
        for j in range(-15, 16):
            x0, z0 = 57 * i, 57 * j
            r = math.hypot(x0, z0)
            if r > 700:
                continue
            yy = G + 60 + 18 * math.sin(math.hypot(x0 + 420, z0 + 470) / 46)
            fill(w, P(x0, yy, z0), UP, X, (54, 11, 54), W.BLUE if (i * 3 + j * 7) % 12 == 0 else TUFFET, "the grass", 424, 1172)
    for k in range(3):
        for i in range(48):
            g = math.tau * i / 48
            r = 250 + 90 * k
            if (i + 5 * k) % 6 < 2:
                continue
            q = tc + P(r * math.cos(g), -20, r * math.sin(g))
            fill(w, q, UP, P(-math.sin(g), 0, math.cos(g)), (24, 24, math.tau * r / 48 * 0.8), HER, "he knows if you shake", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eight of them", "his head", "she goes", "limb", "her frock", "a bow", "the bowl", "curds", "the spoon", "a tuffet", "his legs", "his tummy", "one bit of string", "he knows if you shake", "the grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, -40, -1165], [0, -40, 0], 122),
    "faces": eye([-160, -520, -1040], [-120, -620, 0], 96),
    "her": eye([-260, -400, -1060], [-640, -600, -460], 84),
    "above": eye([460, 1000, -360], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Masks", "membrane": "Hauntedhouse", "cytoplasm": ("Teacup", "even"), "sky": "Tallclocks"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Babirusa", "Space", 4), ("Micromys", "Charge", 4), ("Macrotermes", "Time", 4), ("MuskOx", "Mass", 2), ("Weevil", "Charge", 4))]
HIVES = []
