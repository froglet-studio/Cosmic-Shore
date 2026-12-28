"""It goes all the way down. It is a real one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allthewaydowntothehandle"
SEED = 3003
NAME = "Do Not Say Anything Funny"
DESCRIPTION = "He let my dad hold it first, and it is a real one, and it is as long as my arm and my other arm. And then he puts his head right back, so that he is looking at the roof, and it goes in. And it keeps on going in. You think, well, that must be all of it. And there is still some more. And then there is only the handle. It is not a trick! They did a photograph of the inside of him, and there it is, going past his heart. It pushes his heart over a bit. He said that anybody could do it, only when you put a thing at the back there, you are sick. It is so that you do not choke. It is the first thing that you ever learnt. And so he had to do it with a spoon every day for four years, until it gave up. And he wipes it, before and after. A doctor saw him do it, and that is how they thought of putting a tube down with a light on, to look at people. A real sword man was the first one."
SUBJECT = "a sword swallower in profile with his head tipped back and the sword down his gullet to the stomach, X ray, first endoscopy"
ORIGIN = {
    "maker": "a man with a very straight neck",
    "today": "there is only the handle left, and it is still going in",
    "needs": "nobody to say anything funny",
}
SWORD, MAN_, INSIDE = W.TEAMS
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
    SX, SZ = -210.0, -392.0
    for i in range(47):                                                      # it is a real one, and it goes all the way down
        y = 930 - 36 * i
        if y < -760:
            break
        wide = 86 * (1.0 if y > -600 else max(0.2, (y + 800) / 200))
        fill(w, P(SX, y, SZ - 46), Z, UP, (wide, 14, 33.5), SWORD if i % 9 else W.BLUE, "sword", 424, 1172)
        if wide > 60:
            fill(w, P(SX, y, SZ - 62), Z, UP, (13, 12, 33.5), W.BLUE, "edge", 424, 1172)
    for i in range(-4, 5):                                                   # and then there is only the handle
        fill(w, P(SX + 40 * i, 962, SZ - 40), UP, X, (44, 34, 37), SWORD if abs(i) < 4 else W.BLUE, "handle", 424, 1172)
    for i in range(3):
        ring(w, P(SX, 998 + 27 * i, SZ - 40), UP, 25, 6, (22, 24), W.BLUE if i % 2 else SWORD, "handle")
    rim = [(-430, -1010), (-560, -800), (-500, -500), (-470, -220), (-540, 60), (-520, 280), (-400, 430), (-330, 520), (-350, 620), (-440, 740), (-400, 850), (-310, 860)]
    top = [(-120, 930), (-150, 1010), (-60, 1090), (0, 990), (130, 1010), (300, 930), (400, 780), (390, 620), (330, 500), (480, 400), (590, 200), (600, -100), (520, -420), (590, -700), (520, -960)]
    for line, seen in ((rim, 0), (top, 1)):                                  # that is him from the side, looking at the roof
        pts = [P(x, y, 0) for x, y in line]
        for p, q in zip(pts, pts[1:]):
            v = q - p
            m = max(1, round(np.linalg.norm(v) / 47))
            nn = P(v[1], -v[0], 0)
            for i in range(m):
                c = p + v * (i + 0.5) / m
                for j in range(6):
                    fill(w, c + Z * (-430 + 62 * j), nn, Z, (np.linalg.norm(v) / m * 0.94, 9.8, 58), W.BLUE if j == 0 else MAN_, "outside of him", 424, 1172)
    for m in range(2):                                                       # he is looking up at it
        for i in range(12):
            g = math.tau * i / 12
            fill(w, P(20 + (16 + 36 * m) * math.cos(g), 868 + (16 + 26 * m) * math.sin(g), -400), Z, P(math.cos(g), math.sin(g), 0), ((9, 24)[m], 15, 24), SWORD if m == 0 else W.BLUE, "eyes", 424, 1172)
    for i in range(14):
        g = 0.3 + math.tau * 0.78 * i / 13
        fill(w, P(250 + 52 * math.cos(g), 720 + 74 * math.sin(g), -420), P(math.cos(g), math.sin(g), 0), Z, (26, 17, 44), W.BLUE, "ear", 424, 1172)
    for m in range(42):                                                      # and this is the way down
        y = 850 - 36 * m
        if y < -560:
            break
        for e in (-1, 1):
            for j in range(2):
                fill(w, P(SX + 68 * e + 5 * math.sin(m * 0.9), y, SZ - 56 + 40 * j), X * e, UP, (37, 14, 33), INSIDE if m % 5 else W.BLUE, "gullet", 424, 1172)
    for k, q in enumerate(W.fibonacci(230)):                                 # and his tummy, with his tea in it
        if q[2] < -0.42 or (q[1] > 0.7 and q[0] < -0.2):
            continue
        fill(w, P(-20, -720, -300) + q * P(330 + 60 * q[1], 180, 150), q / P(330, 180, 150), W.tangent_pair(q)[0], (49, 16, 49), INSIDE if k % 9 else W.BLUE, "tummy", 424, 1168)
    for k in range(16):
        q = W.fibonacci(16)[k]
        fill(w, P(60 + 200 * q[0], -800 + 34 * q[1], -330 + 80 * q[2]), UP, X, (50, 26, 50), (SWORD, MAN_)[k % 2], "his tea", 424, 1168)
    for i in range(13):                                                      # it has pushed his heart over a bit
        for j in range(12):
            x, y = (i - 6) / 5, (6 - j) / 5 + 0.1
            if (x * x + y * y - 1) ** 3 - x * x * y ** 3 < 0.05:
                fill(w, P(70 + 36 * (i - 6), 220 + 36 * (6 - j), -470 - 40 * (1 - min(1, x * x + y * y))), Z, UP, (33, 34, 33), INSIDE, "his heart", 424, 1168)
    for k in range(9):                                                       # nobody in the front row is eating
        g = -math.pi / 2 + (k - 4) * 0.24
        q = P(1000 * math.cos(g), -560, 1000 * math.sin(g) * 0.92)
        if abs(k - 4) < 2:
            continue
        man(w, q, UP, -q * P(1, 0, 1), (SWORD, MAN_, INSIDE)[k % 3], 0.95, ((0.4, 0.9), (0.4, 0.9)), part="front row")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sword", "edge", "handle", "eyes", "ear", "his heart", "his tea", "gullet", "tummy", "outside of him", "front row", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 30, -1160], [0, 10, 0], 114),
    "mouth": eye([420, 1000, -760], [-60, 760, -300], 100),
    "tummy": eye([430, -560, -960], [0, -620, -380], 92),
    "side": eye([-900, 560, -720], [0, 80, -60], 104),
}
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Watchers", "cytoplasm": ("Spark", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
