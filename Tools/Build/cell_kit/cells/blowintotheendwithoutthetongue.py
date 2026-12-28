"""It is a snake and it is a trumpet and nobody is cross about it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "blowintotheendwithoutthetongue"
SEED = 3034
NAME = "It Is Bent So That His Arms Will Reach"
DESCRIPTION = "It is a snake made out of wood, and somebody has cut it all the way down the middle and scooped it out and glued it back together, and put a leather coat on it. And it has got six holes. And he blows in the end with a rude noise. And it goes right round the corner, and back, and round, and it comes out by his knees, and it is the lowest thing that you ever heard. It is as if a cow was polite. And I said, does it sound like that because it is bent? And he said, no. It does not know that it is bent. The noise only knows how long it is. If you pulled it out straight it would be as tall as the ceiling, and it would be just exactly the same tune, only his arms would not reach. So it is bent for him. And there was a church, a long time ago, and the people at the back could never find the note. So they got a man with one of these, and he sat in the middle of all of them, and he did not play the tune. He played underneath it. And nobody could hear him, only they were not lost. And when he had a cold, they were all lost."
SUBJECT = "the serpent, a bass wind instrument of wood and leather bent in curves, church choirs, cornett family, pipe length sets the pitch"
ORIGIN = {
    "maker": "somebody with a snake to hide and a very low note",
    "today": "nobody can hear him, only they are not lost",
    "needs": "to not get a cold",
}
SNAKE, CHOIR, NOTE = W.TEAMS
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 15, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    pts = [P(-560, 900, -160), P(-330, 960, -120), P(-120, 880, -100), P(-60, 770, -90), P(120, 660, -60), P(440, 600, -30), P(690, 340, 0), P(700, -40, 0),
           P(470, -380, -10), P(80, -560, -20), P(-330, -560, -30), P(-690, -400, -40), P(-830, -60, -60), P(-880, 260, -120)]
    rr = [15, 18, 24, 40, 58, 74, 88, 100, 112, 124, 136, 150, 168, 192]
    def coat(u, g):
        if abs(u % 1 - 0.5) < 0.045 or u > 12.75:
            return W.BLUE
        return NOTE if u < 3 else SNAKE
    tube(w, pts, rr, SNAKE, "a snake", 22, 38, coat)                         # it goes right round the corner, and back, and round
    for i in range(9):                                                       # that is where he blows
        g = math.tau * i / 9
        o = P(0, math.cos(g), math.sin(g))
        for m in range(2):
            fill(w, P(-588 - 26 * m, 893 - 8 * m, -163) + o * (24 + 17 * m), o, X, (17, 12, 24), W.BLUE, "where he blows", 424, 1172)
    holes = [(706, 250, 0), (716, 130, 0), (704, 10, 0), (300, -505, -16), (190, -540, -18), (76, -566, -20)]
    for k, (x, y, z) in enumerate(holes):                                    # and it has got six holes
        r = 100 + (18 if k > 2 else 0)
        c = P(x, y, z - r - 14)
        ring(w, c, Z, 24, 8, (14, 16), W.BLUE, "holes")
        if k in (1, 3, 5):
            continue
        d = P(1, 0.1, -0.5) if k < 3 else P(0.2, -1, -0.5)
        tube(w, [c + P(0, 0, -22), c + W.unit(d) * 100 + P(0, 0, -60), c + W.unit(d) * 210], [24, 28, 32], CHOIR, "his fingers", 8, 30, lambda u, g: W.BLUE if u < 0.35 else CHOIR)
    # the noise only knows how long it is
    end = P(-880, 260, -120)
    for k in range(7):                                                       # and it is the lowest thing that you ever heard
        d = W.unit(P(-0.02 + 0.16 * k, 1, 0.12 * k))
        c = end + d * (70 + 104 * k) + P(24 * k, 0, 0)
        r = 170 + 34 * k
        n = round(math.tau * r / 50)
        x, y = W.tangent_pair(d)
        for i in range(n):
            g = math.tau * i / n
            o = x * math.cos(g) + y * math.sin(g)
            if (i + 2 * k) % 9 < k - 1:
                continue
            fill(w, c + o * r, d, o, (math.tau * r / n * 0.86, 34, 24 + 3 * k), NOTE if k % 2 == 0 else W.BLUE, "the note", 424, 1172)
    G = -880.0
    row = 0
    for rnk, (r, y, m) in enumerate(((560, G, 9), (700, G + 90, 13), (845, G + 180, 16))):                           # and there were all of them
        for i in range(m):
            g = 0.02 + (math.pi - 0.04) * (i + 0.5) / m
            o = P(math.cos(g), 0, math.sin(g))
            q = o * r + UP * y
            if np.linalg.norm(q + UP * 120) > 1120:
                continue
            man(w, q, UP, W.unit(P(-o[0], 0, -o[2] - 0.7)), CHOIR, 1.02, ((0.75, 0.35), (0.75, 0.35)), 0.0, part="the choir")
            c = q + P(-o[0], 0, -o[2] - 0.7) * 34 + UP * 124
            fill(w, c, W.unit(UP + P(0, 0, -0.5)), X, (30, 8, 54), W.BLUE, "books", 424, 1172)
        for i in range(56):
            g = math.pi * (i + 0.5) / 56
            o = P(math.cos(g), 0, math.sin(g))
            for e in range(2):
                fill(w, o * (r - 34 + 66 * e) + UP * (y - 14), UP, o, (math.pi * r / 56 * 0.9, 18, 60), W.BLUE if e == 0 and i % 2 else NOTE, "steps", 424, 1172)
    for k in range(3):                                                       # only they are not lost
        for i in range(70):
            u = i / 69
            g = math.pi * (0.04 + 0.92 * u)
            r = 640 + 70 * k
            y = -470 + 84 * k + 30 * math.sin(9 * u + k)
            q = P(r * math.cos(g), y, r * math.sin(g))
            fill(w, q, UP, P(-math.sin(g), 0, math.cos(g)), (15, 13, math.pi * r / 70 * 0.86), NOTE if k == 0 else W.BLUE, "the tune", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "where he blows", "holes", "his fingers", "a snake", "books", "the choir", "limb", "the tune", "the note", "steps")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1165], [0, 0, 0], 120),
    "bell": eye([-1010, 640, -560], [-500, 100, 0], 100),
    "choir": eye([420, -330, -760], [0, -560, 400], 104),
    "above": eye([300, 1010, -360], [0, -100, 0], 108),
}
PARTS = {"nucleus": "Yourmove", "membrane": "Tracery", "cytoplasm": ("Note", "streams"), "sky": "Nave"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ailurus", "Charge", 4), ("Mammuthus", "Time", 2), ("Colinus", "Space", 4), ("Owl", "Space", 2), ("Hylobates", "Mass", 4))]
HIVES = []
