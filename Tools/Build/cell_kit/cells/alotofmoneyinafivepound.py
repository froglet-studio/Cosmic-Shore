"""It is a boat and it is pea green and somebody is being serenaded.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "alotofmoneyinafivepound"
SEED = 3053
NAME = "The Pig Was Paid a Shilling"
DESCRIPTION = "It is a boat and it is green. And there is an owl in it, and there is a cat, and they have been to sea for a year and a day. And he is looking up at the stars, and he has got a small guitar, and he is telling her that she is beautiful. And she is steering. Somebody has to. And they have only brought honey, and some money, and the money is wrapped up in more money. And she says that they ought to get married. It was her who said it! And they have not got a ring. So they go to where the trees are all funny, and there is a pig in a wood, and he has got a ring in his nose. And he sells it. It was on the end of him, and he sold it for a shilling, and he did not even mind. And then there is a turkey who does it. And they had mince for tea. And I asked, what sort of a spoon is that? And nobody knows! He made it up. The man who did it made up the word, and now it is in the dictionary, and you can buy one. And he was a very sad man, my dad says. He had fits, and he never told anybody, and nobody ever married him. And he had a cat, and it had half a tail. And he put them in the boat, and he gave them all of it, and the moon as well."
SUBJECT = "The Owl and the Pussycat in a pea green boat, small guitar, runcible spoon, Edward Lear, piggy wig ring"
ORIGIN = {
    "maker": "a man with a cat that had half a tail",
    "today": "he is telling her that she is beautiful, and she is steering",
    "needs": "a ring, and somebody with one in his nose",
}
BOAT, CAT, OWL = W.TEAMS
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
    keel = lambda x: -720 + 300 * abs(x / 1020) ** 2.6                       # it is a boat and it is green
    rim = lambda x: -440 + 250 * abs(x / 1020) ** 2.2
    beam = lambda x: 370 * (1 - abs(x / 1040) ** 2.4)
    for i in range(37):
        x = -990 + 55 * i
        for j in range(8):
            v = (j + 0.5) / 8
            for e in (-1, 1):
                hw = beam(x) * math.sin(math.pi / 2 * v) ** 0.7
                y = keel(x) + (rim(x) - keel(x)) * (1 - math.cos(math.pi / 2 * v)) ** 0.8
                hw2 = beam(x) * math.sin(math.pi / 2 * min(1, v + 0.05)) ** 0.7
                y2 = keel(x) + (rim(x) - keel(x)) * (1 - math.cos(math.pi / 2 * min(1, v + 0.05))) ** 0.8
                t = W.unit(P(0, y2 - y + 0.01, e * (hw2 - hw)))
                nn = P(0.5 * np.sign(x) * abs(x / 1020) ** 3, -abs(t[2]), e * t[1])
                L = math.hypot(beam(x), rim(x) - keel(x)) * 1.15 / 8
                fill(w, P(x, y, e * hw), nn, X, (L * 0.95, 17, 52), W.BLUE if j == 7 or i in (0, 36) else BOAT, "pea green", 424, 1172)
        fill(w, P(x, rim(x) + 14, beam(x)), UP, X, (54, 22, 52), W.BLUE, "pea green", 424, 1172)
        fill(w, P(x, rim(x) + 14, -beam(x)), UP, X, (54, 22, 52), W.BLUE, "pea green", 424, 1172)
        if abs(x) < 800:
            for z in range(-3, 4):
                if abs(z * 58) < beam(x) - 60:
                    fill(w, P(x, -585 + 60 * abs(x / 1000) ** 2, 58 * z), UP, X, (54, 14, 52), BOAT if z % 2 else W.BLUE, "a floor", 424, 1172)
    c = P(-650, -110, 0)                                                     # and there is an owl in it
    f = W.unit(P(0.72, 0.12, -0.70))
    s = np.cross(UP, f)
    for k, q in enumerate(W.fibonacci(300)):
        o = P(q[0] * 208, q[1] * 300, q[2] * 200)
        v = q @ f
        n = W.unit(P(q[0] / 208, q[1] / 300, q[2] / 200))
        chest = v > 0.55 and q[1] < 0.35
        fill(w, c + o, n, UP - n * n[1], (50, 17, 50), W.BLUE if chest and (k % 3 == 0) else OWL, "an owl", 424, 1172)
    hd = c + UP * 330
    for q in W.fibonacci(170):
        fill(w, hd + q * P(196, 166, 186), q, W.tangent_pair(q)[0], (46, 17, 46), OWL, "his face", 424, 1172)
    for e in (-1, 1):
        ec = hd + f * 176 + s * 82 * e + UP * 20
        for m in range(3):
            r = 24 + 25 * m
            n = max(6, round(math.tau * r / 24))
            for i in range(n):
                g = math.tau * i / n
                fill(w, ec + (s * math.cos(g) + UP * math.sin(g)) * r + f * (22 - 9 * m), f, s * math.cos(g) + UP * math.sin(g), (math.tau * r / n * 0.9, 14, 22), (CAT, W.BLUE, OWL)[m], "his face", 424, 1172)
        for i in range(3):
            fill(w, hd + UP * (150 + 36 * i) + s * (108 + 14 * i) * e, f, UP + s * 0.4 * e, (50 - 13 * i, 24, 35), OWL if i < 2 else W.BLUE, "his face", 424, 1172)
        wg = c + s * 200 * e + UP * 60                                       # he has got a small guitar
        tube(w, [wg, wg + f * 130 + s * 60 * e - UP * 120, wg + f * 250 - s * 60 * e - UP * (150 if e < 0 else 60)], [84, 70, 40], OWL, "his wings", 11, 40, lambda u, g: W.BLUE if u > 1.7 else OWL)
    for i in range(3):
        fill(w, hd + f * (200 + 10 * i) - UP * (28 + 30 * i), f + UP * 0.4, UP, (42 - 11 * i, 30, 30), W.BLUE, "his face", 424, 1172)
    gc = c + f * 262 - UP * 110
    ga = W.unit(s * 0.92 + UP * 0.40)
    gb = np.cross(f, ga)
    for i in range(20):
        hw = (50, 76, 84, 78, 60, 56, 66, 58)[i] if i < 8 else 14
        k = max(1, round(2 * hw / 44))
        for j in range(k):
            hole = i == 5 and k > 2 and j == k // 2
            fill(w, gc + ga * (28 * i - 170) + gb * (2 * (j + 0.5) / k - 1) * hw, f, ga, (2 * hw / k * 0.92, 38 if i < 8 else 20, 26), CAT if hole else (BOAT if i < 8 else W.BLUE), "a small guitar", 424, 1172)
    k0 = P(650, -140, 0)                                                     # and there is a cat, and she is steering
    f = W.unit(P(-0.78, 0.05, -0.62))
    s = np.cross(UP, f)
    for k, q in enumerate(W.fibonacci(260)):
        o = P(q[0] * 180, q[1] * 290, q[2] * 180)
        o = o * (1 - 0.22 * q[1])
        n = W.unit(P(q[0] / 180, q[1] / 290, q[2] / 180))
        fill(w, k0 + o, n, UP - n * n[1], (48, 17, 48), W.BLUE if math.sin(o[1] / 30) > 0.72 and q @ f < 0.6 else CAT, "a cat", 424, 1172)
    hd = k0 + UP * 326
    for q in W.fibonacci(140):
        fill(w, hd + q * P(160, 132, 150), q, W.tangent_pair(q)[0], (43, 16, 43), CAT, "her face", 424, 1172)
    for e in (-1, 1):
        for i in range(4):
            fill(w, hd + UP * (112 + 30 * i) + s * 94 * e, f, UP + s * 0.15 * e, (72 - 18 * i, 22, 29), CAT if i < 3 else W.BLUE, "her face", 424, 1172)
        fill(w, hd + f * 144 + s * 56 * e + UP * 22, f, UP, (38, 20, 44), OWL, "her face", 424, 1172)
        fill(w, hd + f * 157 + s * 56 * e + UP * 22, f, UP, (10, 14, 36), W.BLUE, "her face", 424, 1172)
        for m in range(3):
            for i in range(3):
                fill(w, hd + f * 150 + s * (46 + 34 * i) * e - UP * (30 + 16 * m) + UP * 5 * i * (1 - m), f, s * e + UP * 0.25 * (1 - m), (7, 8, 31), W.BLUE, "her face", 424, 1172)
    fill(w, hd + f * 160 - UP * 18, f, s, (18, 16, 26), OWL, "her face", 424, 1172)
    tube(w, [k0 + P(120, -200, 60), k0 + P(230, -100, 110), k0 + P(270, 90, 120), k0 + P(200, 210, 110)], [40, 38, 34, 28], CAT, "her tail", 8, 36, lambda u, g: W.BLUE if u > 2.5 else CAT)
    a = k0 + s * -150 + UP * 40
    tl = P(890, -260, -330)
    tube(w, [k0 + P(60, 60, -150), k0 + P(130, -20, -260), tl], [44, 38, 32], CAT, "her paw", 9, 36, lambda u, g: W.BLUE if u > 1.7 else CAT)
    for i in range(17):                                                      # somebody has to
        q = tl + P(0.6, -1, -0.1) * (30 * i - 110)
        fill(w, q, Z, P(0.6, -1, -0.1), (24 if i < 11 else 74, 20, 32), BOAT if i > 10 else W.BLUE, "steering", 424, 1172)
    for m in range(5):                                                       # and they have only brought honey
        ring(w, P(330, -550 + 34 * m, -250), UP, 58 if m < 4 else 44, 10, (18, 32), W.BLUE if m == 4 else OWL, "honey")
    for i in range(4):
        for j in range(3):
            fill(w, P(-250 + 44 * i, -545 + 34 * j, -270 + 8 * math.sin(i * 2)), Z, X, (31, 10, 41), W.BLUE if (i + j) % 2 else OWL, "money", 424, 1172)
    sea = lambda x, z: -640 + 40 * math.sin((x + 0.4 * z) / 120) + 24 * math.sin((z - 0.5 * x) / 80 + 1)
    for i in range(-17, 18):                                                 # and they have been to sea for a year and a day
        for j in range(-17, 18):
            x, z = 56 * i, 56 * j
            if math.hypot(x, z) > 930 or abs(z) < beam(max(-1020, min(1020, x))) + 60 and abs(x) < 1000:
                continue
            y = sea(x, z)
            nx, nz = (sea(x + 5, z) - sea(x - 5, z)) / 10, (sea(x, z + 5) - sea(x, z - 5)) / 10
            fill(w, P(x, y, z), P(-nx, 1, -nz), X, (53, 14, 53), W.BLUE if y > -600 else CAT, "the sea", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his face", "a small guitar", "his wings", "an owl", "her face", "her paw", "her tail", "a cat", "steering", "honey", "money", "pea green", "a floor", "the sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1165], [0, -20, 0], 122),
    "owl": eye([-330, 160, -900], [-640, 40, 0], 92),
    "cat": eye([330, 160, -900], [640, 40, 0], 92),
    "above": eye([200, 1040, -420], [0, -100, 0], 110),
}
PARTS = {"nucleus": "Foramortgage", "membrane": "Isthisoneanybodys", "cytoplasm": ("Note", "streams"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Lantern", "Charge", 4), ("Crab", "Mass", 3))]
HIVES = []
