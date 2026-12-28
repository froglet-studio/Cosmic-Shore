"""You are not allowed to lift the pencil up, because there is not one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twoknobs"
SEED = 2982
NAME = "You Can Not Do a Circle"
DESCRIPTION = "There are two knobs. That one goes along, and that one goes up and down. And there is a little line that comes out wherever you go, and you can never take it off. So if you want to do a house, and then a tree, the house and the tree have to be joined on. I did some stairs. Everybody can do stairs. If you want to do a circle then you have to turn both of them at the same time, and one has to be slowing down while the other one is speeding up, and it comes out like a potato. It is silver dust in there. It sticks to the glass, and the point scrapes it off, so the line is not really a line, it is a gap, and you are looking in at the dark. And when you are fed up you turn it over and shake it, and it is all gone. My sister did a whole castle. It took her all of Sunday. Then the dog sat on it."
SUBJECT = "Etch A Sketch drawing toy: two knobs moving a stylus by strings and pulleys on X and Y rails, scraping aluminium powder off the inside of a glass screen, one unbroken line drawing a castle and a staircase, Andre Cassagnes 1959, red frame, X-Y plotter"
ORIGIN = {
    "maker": "somebody with two knobs and all of Sunday",
    "today": "there is a castle, and the dog has not sat on it yet",
    "needs": "one hand to slow down while the other one speeds up",
}
SILVER, LINE, FRAME = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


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

STEP = 41.0
GLASS = -505.0
# one line, and it is never lifted off: stairs, a castle, a door, a potato
WAY = [(1, 1), (4, 1), (4, 3), (6, 3), (6, 5), (8, 5), (8, 16), (10, 16), (10, 14), (12, 14), (12, 16), (14, 16), (14, 11), (16, 11), (16, 9), (18, 9),
       (18, 11), (20, 11), (20, 9), (22, 9), (22, 18), (24, 18), (24, 16), (26, 16), (26, 18), (28, 18), (28, 1), (20, 1), (20, 6), (16, 6), (16, 1), (11, 1)]


def line():
    out = []
    for (a, b), (c, d) in zip(WAY, WAY[1:]):
        n = max(abs(c - a), abs(d - b))
        out += [(a + (c - a) * k // n, b + (d - b) * k // n) for k in range(n)]
    return out + [WAY[-1]] + [(31 + round(2.2 * math.cos(g)), 5 + round(2.9 * math.sin(g))) for g in np.linspace(0, math.tau, 30)] + [(29, 5)]


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    at = lambda i, j: P((i - 16.5) * STEP, GLASS, -690 + j * STEP)
    drawn = set(line())
    for i in range(34):                                                      # silver dust, and where the point has been
        for j in range(30):
            on = (i, j) in drawn
            fill(w, at(i, j) - UP * (0 if on else 26), UP, X, (STEP * 0.9, 34 if on else 13, STEP * 0.9), LINE if on else SILVER, "line" if on else "silver", 440, 1160)
    for k in range(44):                                                      # the red bit round the outside
        for e in (-1, 1):
            z = -760 + 42.0 * k
            if z > 640:
                continue
            for r, y in ((745, GLASS + 26), (800, GLASS + 6)):
                fill(w, P(e * r, y, z), UP + X * 0.35 * e * (r > 750), Z, (52, 44, 39), FRAME, "frame", 440, 1172)
            x = -880 + 42.0 * k
            for r in (0, 56):
                fill(w, P(x, GLASS + 26 - r * 0.4, 590 + r), UP, X, (52, 44, 39), FRAME, "frame", 440, 1172)
                fill(w, P(x, GLASS + 26 - r * 0.4, -748 - r), UP, X, (52, 44, 39), FRAME, "frame", 440, 1172)
    for e in (-1, 1):                                                        # that one goes along, and that one goes up and down
        c = P(560 * e, GLASS + 74, -806)
        for m in range(4):
            ring(w, c + UP * 26 * m, UP, 92 - 5 * m, 16, (20, 23), W.BLUE if m % 2 else SILVER, "knob")
        for q in range(7):
            g = math.tau * q / 7
            if q:
                fill(w, c + UP * 100 + P(math.cos(g), 0, math.sin(g)) * 46, UP, X, (38, 14, 38), SILVER, "knob", 440, 1172)
        fill(w, c + UP * 104, UP, X, (30, 14, 30), LINE, "knob", 440, 1172)
    for e in (-1, 1):                                                        # there are two bars in there, and the point is where they cross
        for u in np.arange(455, 1080, 48):
            fill(w, P(e * u, 24, 0), UP, X, (30, 30, 44), FRAME, "along", 440, 1160)
            if e > 0:
                fill(w, P(0, -24, e * u), UP, Z, (30, 30, 44), LINE, "across", 440, 1160)
            if u < 1000:
                fill(w, P(e * u, 24 - 0.9 * (u - 455), 300 + 0.4 * u), X, P(e, -0.9, 0.4), (12, 12, 54), W.BLUE, "string", 440, 1160)
                fill(w, P(e * 330 + e * 0.5 * (u - 455), 330 + 0.9 * (u - 455), 90), Z, P(0.5 * e, 0.9, 0), (12, 12, 54), W.BLUE, "string", 440, 1160)
    for e in (-1, 1):
        for a, dom in ((P(e * 1010, 24, 0), FRAME), (P(0, -24, 1010), LINE))[:2 if e > 0 else 1]:
            ring(w, a, X if a[0] else Z, 92, 18, (24, 34), dom, "pulley")
            ring(w, a, X if a[0] else Z, 58, 11, (14, 22), W.BLUE, "pulley")
    for m in range(3):
        ring(w, P(0, -424 - 19 * m, 0), UP, 60 - 20 * m, 10 - 2 * m, (13, 17), LINE, "point")
    beast(w, P(-420, GLASS + 52, 700), UP, P(0.6, 0, -1), LINE, 2.0, 60, (50, 62), 44, 44, ((-24, 26), (-34, 60)), trim=FRAME, part="dog", head_turn=0.2)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "point", "line", "knob", "dog", "limb", "pulley", "frame", "along", "across", "string", "silver")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 330, -1110], [0, -300, -240], 98),
    "castle": eye([-120, 40, -1010], [-60, -520, -420], 100),
    "knob": eye([900, -120, -900], [400, -480, -560], 96),
    "dog": eye([420, -160, 940], [-300, -330, 500], 96),
}
PARTS = {"nucleus": "Onlyaminute", "membrane": "Stilldrawingit", "cytoplasm": ("Pencil", "even"), "sky": "Window"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Stapelia", "element": "Time", "count": 3, "cap": 6, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Space", 2), ("Oryx", "Charge", 2), ("Monitor", "Time", 4), ("Geococcyx", "Mass", 4), ("Gazelle", "Time", 4))]
HIVES = []
