"""Nobody has moved from where he is since nineteen seventy.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "elevenonsticks"
SEED = 2978
NAME = "He Is Very Good but He Can Not Turn Round"
DESCRIPTION = "There are eleven of them on each side, and they have got no arms. They have got a stick going through them, and the stick goes through all of the others too, so if one of them has a kick then they all have a kick. The goalie is on his own. He can go that way and he can go this way. There is no offside. It is very loud. You are not allowed to spin them round and round, that is the only rule, and everybody does it. And when the ball stops where nobody can reach, right in the middle, then all twenty-two of them just have to stand there and look at it until a big hand comes down. They have been to the same match every night. One of them has lost his head, and he scored on Saturday."
SUBJECT = "Table football, foosball, baby-foot: wooden men on sliding rods, two teams of eleven, goalkeeper, corner of a cafe, no spinning"
ORIGIN = {
    "maker": "somebody in a cafe, on a wet afternoon",
    "today": "the ball has stopped where nobody can reach it",
    "needs": "a big hand to come down",
}
PITCH, HOME, AWAY = W.TEAMS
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

GRASS = -690.0
BAR = -452.0
ROWS = ((-815, 1, 0), (-620, 2, 0), (-400, 3, 1), (-150, 5, 0), (150, 5, 1), (400, 3, 0), (620, 2, 1), (815, 1, 1))


def player(w, c, lean, dom, face, no_head=False):
    """He is made of wood. He has not got any arms, and he has got a stick through him."""
    u = np.array([0, math.cos(lean), math.sin(lean)])
    f = np.array([0, -math.sin(lean), math.cos(lean)]) * face
    at = lambda y, z=0.0, x=0.0: c + u * y + f * z + X * x
    for y, wide, deep, tall in ((58, 92, 52, 36), (20, 104, 62, 36), (-20, 98, 60, 36), (-60, 84, 52, 36), (-100, 74, 48, 36), (-140, 70, 46, 36), (-180, 74, 58, 34)):
        for e in (-1, 1):
            fill(w, at(y, deep / 2 * e), f * e, u, (wide, 15, tall), W.BLUE if y in (-60,) else dom, "players", 440, 1172)
        for e in (-1, 1):
            fill(w, at(y, 0, wide / 2 * e), X * e, u, (deep, 13, tall), dom, "players", 440, 1172)
    if no_head:
        return
    for q in W.fibonacci(22):
        fill(w, at(122) + q * 40, q, W.tangent_pair(q)[0], (28, 13, 28), W.BLUE if q @ f > -0.1 and q[1] < 0.5 else dom, "heads", 440, 1172)


def build(w):
    for k, (z, n, side) in enumerate(ROWS):
        dom = AWAY if side else HOME
        slide = 70 * math.sin(2.3 * k)
        lean = 0.55 * math.sin(1.9 * k + 0.6)
        for i in range(n):
            x = slide + (i - (n - 1) / 2) * (560 / max(1, n - 1) * (1.0 if n < 4 else 1.45) if n > 1 else 0)
            player(w, np.array([x, BAR, z]), lean, dom, -1 if side else 1, no_head=(k == 5 and i == 0))
        half = min(1010.0, math.sqrt(max(0, 1150.0 ** 2 - z * z - BAR * BAR)))
        m = round(2 * half / 46)
        for i in range(m):                                                   # the stick
            x = half * (2 * (i + 0.5) / m - 1) + 0.0
            fill(w, np.array([x, BAR, z]), UP * math.cos(lean) + Z * math.sin(lean), X, (24, 24, 42), W.BLUE, "sticks", 440, 1172)
        e = 1 if side else -1
        for i in range(4):                                                   # and the bit that you hold
            ring(w, np.array([(half - 20 - 36 * i) * e, BAR, z]), X, 32, 8, (13, 32), dom, "handles")
    for i in range(-11, 12):                                                 # the grass. It is only painted
        for j in range(-15, 16):
            x, z = 57.0 * i, 57.0 * j
            line = abs(z) < 20 or abs(math.hypot(x, z) - 230) < 27 or (abs(abs(z) - 800) < 24 and abs(x) < 330) or (abs(abs(x) - 330) < 24 and abs(z) > 800)
            fill(w, np.array([x, GRASS, z]), UP, X, (53, 16, 53), W.BLUE if line else PITCH, "grass", 440, 1165)
    for e in (-1, 1):                                                        # the sides
        for j in range(-15, 16):
            for m in range(6):
                p = np.array([685.0 * e, GRASS + 22 + 46.0 * m, 57.0 * j])
                fill(w, p, X * e, Z, (42, 26, 53), PITCH if m < 5 else W.BLUE, "sides", 440, 1165)
        for i in range(-11, 12):
            for m in range(4):
                if abs(i) > 2 or m > 2:
                    fill(w, np.array([57.0 * i, GRASS + 22 + 46.0 * m, 880.0 * e * (1 - 0.0010 * i * i)]), Z * e, X, (42, 26, 53), PITCH if m < 3 else W.BLUE, "ends", 440, 1168)
        for i in range(10):                                                  # how many it is
            fill(w, np.array([(-230 + 40.0 * i + (90 if i > (6 if e > 0 else 3) else 0)), GRASS + 244, 905.0 * e]), Z, X, (40, 40, 31), HOME if e < 0 else AWAY, "beads", 440, 1168)
    P = lambda a, b, c: np.array([a, b, c], float)                           # and here it comes, at last
    tube(w, [P(-760, 830, 160), P(-600, 760, 130), P(-470, 700, 100)], (118, 122, 128), AWAY, "sleeve", 16, 44.0, lambda u, g: W.BLUE if u > 1.6 else AWAY)
    tube(w, [P(-450, 690, 100), P(-300, 660, 70), P(-160, 610, 40)], (92, 132, 122), HOME, "hand", 16, 40.0)
    for pts, r in ((((-190, 640, -40), (40, 660, -110), (240, 560, -170), (330, 420, -190)), (54, 50, 46, 32)),
                   (((-160, 640, 40), (90, 690, 20), (310, 590, 0), (410, 430, -20)), (54, 52, 48, 34)),
                   (((-170, 640, 120), (60, 680, 160), (270, 580, 180), (370, 420, 180)), (52, 50, 46, 32)),
                   (((-330, 600, -10), (-300, 520, -170), (-180, 470, -300), (-60, 430, -380)), (56, 54, 48, 34))):
        tube(w, [P(*p) for p in pts], r, HOME, "fingers", 9, 34.0, lambda u, g: W.BLUE if u > 2.6 and math.sin(g) > 0.5 else HOME)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "heads", "fingers", "hand", "sleeve", "players", "handles", "sticks", "beads", "ends", "sides", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 230, -1090], [0, -120, 0], 114),
    "players": eye([420, -130, -1000], [-120, -590, -120], 96),
    "hand": eye([-120, 420, -1080], [-60, 480, 0], 92),
    "goal": eye([330, -60, 1110], [-60, -560, 200], 100),
}
PARTS = {"nucleus": "Ropebridge", "membrane": "Cupfinal", "cytoplasm": ("Whelk", "even"), "sky": "Spooks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Time", 3), ("Ant", "Mass", 3))]
HIVES = []
