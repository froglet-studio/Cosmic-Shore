"""He has got all of our knives, and there are sparks.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allofourknives"
SEED = 3000
NAME = "He Rings a Bell and You Bring Him the Scissors"
DESCRIPTION = "There is a man with a bicycle and it does not go anywhere. He stands it up on its leg, and then he sits on it and he pedals, and it is a big round stone that goes round. And you bring him all your scissors and your knives, and the thing for the hedge. And he holds it on there, just touching, and there are sparks. They come off like a firework, only all in one line, and they go all over his arm. He says that they do not hurt. They are too small to be hot. And he looks along it with one eye shut, and then he does the other side. And then he gets a hair out of his own head and he cuts it. There! My mum did not cut herself for a whole year with the old ones, and then she did it with the bread the same night. He goes round all of the streets. He has got a whistle like a bird. And everybody runs in to look in the drawer."
SUBJECT = "Knife grinder, scissor sharpener: a street tradesman pedalling a bicycle-mounted grindstone, shower of sparks from the blade, whetstone, afilador with a pan flute"
ORIGIN = {
    "maker": "a man with a bicycle that does not go anywhere",
    "today": "he has got the big one, and he is only just touching",
    "needs": "everybody to run in and look in the drawer",
}
MAN_, STONE, SPARK = W.TEAMS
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
    T0 = 0.80                                                                # that is where it touches
    for z in (-70, 70):                                                      # it is a big round stone that goes round
        for m in range(5):
            r = 446 + 54.0 * m
            n = round(math.tau * r / 64)
            for i in range(n):
                g = math.tau * (i + 0.5 * (m % 2)) / n
                spin = (g * 6 / math.tau + m * 0.13) % 1 < 0.14
                fill(w, P(r * math.cos(g), r * math.sin(g), z), Z * np.sign(z), P(math.cos(g), math.sin(g), 0), (math.tau * r / n * 0.9, 12, 49), W.BLUE if spin else STONE, "stone", 424, 1168)
    for i in range(66):
        g = math.tau * i / 66
        for e in (-1, 1):
            fill(w, P(692 * math.cos(g), 692 * math.sin(g), 36 * e), P(math.cos(g), math.sin(g), 0), Z, (60, 15, 64), W.BLUE if i % 11 == 0 else STONE, "stone", 424, 1168)
    c = P(math.cos(T0), math.sin(T0), 0)
    t = P(math.sin(T0), -math.cos(T0), 0)                                    # which way the knife is
    lie = W.unit(t * 0.80 + P(0.45, 0.10, -0.42))
    edge = c * 706
    up = W.unit(c - lie * (c @ lie))
    flat = np.cross(lie, up)
    for i in range(14):                                                      # just touching
        for j in range(4):
            tip = max(0, 3 - i) * 0.9
            if j > 3 - tip:
                continue
            q = edge - lie * 170 + lie * 45 * i + up * (16 + 39 * j)
            fill(w, q, flat, lie, (35, 16 if j else 10, 42), W.BLUE if j < 3 else MAN_, "knife", 424, 1172)
    for i in range(6):
        q = edge + lie * (490 + 44 * i) + up * 80
        fill(w, q, flat, lie, (84, 52, 40), SPARK if i % 2 else STONE, "handle", 424, 1172)
    for k in range(150):                                                     # they come off like a firework, only all in one line
        a = (k * 0.7549) % 1
        s = 40 + 900 * ((k * 0.5698 + 0.1) % 1)
        fan = (a - 0.5) * 0.42
        d = W.unit(-t * math.cos(fan) + c * (math.sin(fan) + 0.12) + Z * 0.34 * math.sin(9.1 * k))
        q = edge + d * s - UP * (s / 900) ** 2 * 260
        v = d - UP * 2 * s / 900 * 260 / 900
        big = 1.35 - s / 1100
        fill(w, q, np.cross(v, Z), v, (17 * big, 15 * big, 74 * big), SPARK if k % 6 else W.BLUE, "sparks", 440, 1168)
    G = -850.0
    for e in (-1, 1):                                                        # it is a bicycle, standing up on its leg
        fill(w, P(0, 0, 110 * e) * 1.0 + P(430, -40, 0), Z, X, (40, 30, 60), MAN_, "frame", 424, 1172)
        for a, b in ((P(470, -30, 118 * e), P(620, -640, 118 * e)), (P(-470, -30, 118 * e), P(-560, -880, 150 * e)), (P(620, -640, 118 * e), P(480, -900, 190 * e)), (P(-500, -420, 118 * e), P(620, -640, 118 * e))):
            v = b - a
            m = max(2, round(np.linalg.norm(v) / 56))
            for i in range(m):
                fill(w, a + v * (i + 0.5) / m, Z, v, (38, 34, np.linalg.norm(v) / m * 0.94), MAN_, "frame", 424, 1172)
    for z in (0,):
        ring(w, P(640, -660, z), Z, 96, 17, (24, 40), SPARK, "pedals")
        for e in (-1, 1):
            fill(w, P(640 + 62 * e, -660 + 90 * e, 60 * e), Z, P(62, 90, 0), (24, 22, 110), W.BLUE, "pedals", 424, 1172)
            fill(w, P(640 + 100 * e, -660 + 146 * e, 100 * e), UP, Z, (56, 20, 84), SPARK, "pedals", 424, 1172)
    for i in range(24):                                                      # the belt
        u = i / 23
        for e in (-1, 1):
            q = P(640 * u + 0, -660 * u, 0) + W.unit(P(660, 640, 0)) * (130 * (1 - u) + 96 * u) * e
            fill(w, q, W.unit(P(660, 640, 0)), P(640, -660, 0), (34, 13, 36), W.BLUE, "belt", 470, 1172)
    m0 = P(900, -300, -300)                                                    # and he has got one eye shut
    man(w, m0, UP, P(-1, 0, 0.15), MAN_, 2.6, ((0.3, 1.0), (0.3, 1.0)), 0.6, hat=STONE, part="him")
    for i in range(-10, 11):
        for j in range(-10, 11):
            fill(w, P(58 * i, G - 12, 58 * j), UP, X, (53, 14, 53), MAN_ if (i + j) % 7 else W.BLUE, "street", 600, 1172)
    for k in range(7):                                                       # and everybody has run out with theirs
        q = P(-560 + 112 * k, G, -440 - 36 * (k % 2))
        man(w, q, UP, P(1, 0, 0.5), (SPARK, STONE, MAN_)[k % 3], 1.15, ((0.5, 0.75), (0.2, 0.0)), part="everybody")
        h = q + P(70, 236, -24)
        for i in range(3):
            fill(w, h + UP * (22 + 26 * i), Z, UP, (22 - 4 * i, 8, 24), W.BLUE, "theirs", 424, 1172)
    for k in range(5):                                                       # the houses
        c0 = P(-600 + 300 * k, G, 640 - 90 * abs(k - 2))
        dom = (SPARK, STONE, MAN_, SPARK, STONE)[k]
        for i in range(-2, 3):
            for j in range(7):
                win = i in (-1, 1) and j in (2, 4)
                door = i == 0 and j < 2
                fill(w, c0 + P(52 * i, 28 + 54 * j, 0), -Z, UP, (47, 18, 49), W.BLUE if win or door else dom, "houses", 440, 1172)
        for j in range(3):
            for i in range(-2 + j, 3 - j):
                fill(w, c0 + P(52 * i, 406 + 46 * j, 0), -Z, UP, (47, 18, 41), STONE if dom != STONE else SPARK, "houses", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knife", "handle", "sparks", "pedals", "stone", "frame", "belt", "him", "theirs", "everybody", "limb", "houses", "street")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-220, 60, -1125], [0, 0, 0], 116),
    "sparks": eye([-760, 720, -460], [200, 420, 0], 104),
    "him": eye([260, -160, -1080], [440, -260, 0], 96),
    "street": eye([-960, -620, -200], [0, -200, 0], 112),
}
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Itisallhers", "cytoplasm": ("Lookup", "streams"), "sky": "Atouchoffthetop"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 3), ("Moth", "Space", 4), ("Beetle", "Time", 3))]
HIVES = []
