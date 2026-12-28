"""It is a shoe, and there is washing coming out of the top.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shedidnotknowwhattodo"
SEED = 3049
NAME = "There Is a Bed in the Toe"
DESCRIPTION = "It is a boot, and it is as big as a house, because it is a house. And it has got a chimney, and it has got a door in the heel, and it has got windows all the way up where the holes for the laces were. And there are children coming out of every one. There are children down the tongue like a slide. And there is an old lady and she did not know what to do. I would have started with the washing. It goes all the way from the top of it to a tree, and there are nineteen pairs of trousers, and they go down in size like an organ. And the ones that are in the toe have got the best bed, because it is warm, but you have to go to sleep in a line. And she gave them some soup. And my nan says that they did not have bread because there was not any bread, and it was not that she was cross. People leave that bit out. And whose was it? That is what nobody ever says. It is a shoe. So there is somebody, and he has got one foot that is as big as a street, and he is hopping. He has been looking for it for three hundred years. And they are all keeping very quiet and hoping that he does not try it on."
SUBJECT = "there was an old woman who lived in a shoe, boot house, washing line of trousers, children sliding down the tongue"
ORIGIN = {
    "maker": "somebody with one foot as big as a street",
    "today": "he is hopping, and they are all keeping very quiet",
    "needs": "more trousers",
}
SHOE, CHILDREN, HOUSE = W.TEAMS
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
    def body(a, b, c, rx, rz, dom, part, win):
        pass
    secs = []                                                                # it is a boot, and it is as big as a house
    for j in range(30):
        y = -800 + 52 * j
        if y > 640:
            break
        if y < -330:                                                         # the foot of it goes a long way to the left
            t = (y + 800) / 470
            toe = -960 + 90 * t ** 2 + 260 * max(0, t - 0.55) ** 1.0
            heel = 500 - 20 * t
        else:
            t = min(1, (y + 330) / 330)
            toe = -960 + 207 + (1 - (1 - t) ** 2) * 240
            heel = 480 + 10 * math.sin(y / 200)
        half = 330 + (120 * min(1, max(0, (y + 330) / 200)))
        secs.append((y, toe, heel, half))
    for j, (y, toe, heel, half) in enumerate(secs):
        cx, rx = (toe + heel) / 2, (heel - toe) / 2
        m = 74
        pts = []
        for i in range(m * 4):
            g = math.tau * i / (m * 4)
            cg, sg = math.cos(g), math.sin(g)
            pts.append(P(cx + rx * np.sign(cg) * abs(cg) ** 0.8, y, half * np.sign(sg) * abs(sg) ** 0.8))
        L = [0.0]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            L.append(L[-1] + np.linalg.norm(b - a))
        n = round(L[-1] / 54)
        for i in range(n):
            s = (i + 0.5 * (j % 2)) * L[-1] / n
            k = min(len(pts) - 1, int(np.searchsorted(L, s)))
            a, b = pts[k - 1], pts[k % len(pts)]
            q = a + (b - a) * ((s - L[k - 1]) / max(1e-6, L[k] - L[k - 1]))
            t = b - a
            o = np.cross(UP, t)
            o = o if o @ (q - P(cx, y, 0)) > 0 else -o
            if q[2] < -200 and np.hypot(q[0] + 30, y - 10) < 400:            # cut open, so that you can see who is in
                continue
            up = 0.0
            if -380 < y < -250 and q[0] < -400:
                up = 0.9
            fill(w, q, W.unit(o) + UP * up, UP - W.unit(o) * up, (L[-1] / n * 0.92, 18, 49), W.BLUE if j in (1, 2) or j == len(secs) - 1 else SHOE, "a shoe", 424, 1172)
        if j < 1:
            for i in range(26):
                for zz in range(-5, 6):
                    fill(w, P(toe + 20 + 56 * i, y - 26, 60 * zz), UP, X, (56, 16, 52), W.BLUE, "the sole", 424, 1172) if toe + 20 + 56 * i < heel else None
    for k in range(8):                                                       # windows all the way up where the holes for the laces were
        y = -270 + 118 * k
        toe = np.interp(y, [s[0] for s in secs], [s[1] for s in secs])
        for e in (-1, 1):
            c = P(toe + 74, y, 235 * e)
            ax = W.unit(P(-0.75, 0.1, 0.66 * e))
            ring(w, c + ax * 34, ax, 44, 11, (15, 24), HOUSE, "windows")
            if k < 7:
                b = P(np.interp(y + 118, [s[0] for s in secs], [s[1] for s in secs]) + 40, y + 118, -235 * e)
                a = P(toe - 20, y, 235 * e)
                for i in range(11):
                    q = a + (b - a) * (i + 0.5) / 11
                    fill(w, q - X * 44, X, b - a, (30, 16, 40), W.BLUE, "laces", 424, 1172)
    for i in range(9):                                                       # and it has got a door in the heel
        for j in range(5):
            y = -760 + 50 * i
            if i > 6 and abs(j - 2) > 8 - i:
                continue
            fill(w, P(300 + 48 * j - 60, y, -352), Z, UP, (45, 22, 47), HOUSE if j not in (0, 4) and i < 8 else W.BLUE, "a door", 424, 1172)
    for j in range(9):                                                       # and it has got a roof, and it has got a chimney
        u = (j + 0.5) / 9
        rx, rz = 560 * (1 - u) + 30, 520 * (1 - u) + 30
        n = round(math.pi * (rx + rz) / 58)
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            q = P(-20 + rx * math.cos(g), 660 + 360 * u, rz * math.sin(g))
            fill(w, q, P(math.cos(g) * 0.55, 1, math.sin(g) * 0.55), P(-math.sin(g) * rx, 0, math.cos(g) * rz), (56, 16, 53), W.BLUE if (i + j) % 5 == 0 else HOUSE, "a roof", 424, 1172)
    for j in range(7):
        ring(w, P(330, 760 + 40 * j, 0), UP, 58, 9, (18, 38), W.BLUE if j == 6 else HOUSE, "a chimney")
    r = 0
    a, b = P(-540, 600, -330), P(-1010, -120, -520)                          # there are nineteen pairs of trousers, and they go down in size like an organ
    for i in range(40):
        u = (i + 0.5) / 40
        q = a + (b - a) * u - UP * 110 * math.sin(math.pi * u)
        fill(w, q, Z, (b - a) - UP * 110 * math.pi * math.cos(math.pi * u), (9, 9, 20), W.BLUE, "a washing line", 424, 1172)
    for k in range(10):
        u = (k + 0.6) / 10.4
        q = a + (b - a) * u - UP * 110 * math.sin(math.pi * u)
        s = 1.25 - 0.075 * k
        d = W.unit(P((b - a)[0], (b - a)[1] * 0.3, (b - a)[2]))
        for e in (-1, 1):
            for m in range(4):
                fill(w, q + d * 15 * s * e * (1 + 0.12 * m) - UP * (20 + 31 * m) * s, np.cross(d, UP), UP, (26 * s, 13, 29 * s), CHILDREN if k % 2 == 0 else (W.BLUE if m % 2 else HOUSE), "nineteen pairs of trousers", 424, 1172)
    for i in range(12):                                                      # from the top of it to a tree
        fill(w, P(-1000 - 0.0 * i, -700 + 48 * i, -520) * 0.985, Z, UP, (54 - 2 * i, 50 - 2 * i, 46), HOUSE, "a tree", 424, 1172)
    kids = [(-690, -262, -120, 0.4), (-780, -330, 60, 1.3), (-880, -385, -90, 2.0), (-420, -800, -520, 0.9), (-250, -800, -600, 2.4), (-60, -800, -520, 0.2), (150, -800, -640, 1.7), (520, -800, -470, 2.8), (640, -800, -260, 0.6), (700, -800, 60, 1.9),
            (-560, 90, 180, 2.9), (-620, -80, 260, 0.1)]
    for k, (x, y, z, g) in enumerate(kids):                                  # and there are children coming out of every one
        man(w, P(x, y + 6, z), UP, P(math.cos(g), 0, -math.sin(g)), CHILDREN, 0.95, ((0.8, 0.9), (0.6, 0.2)) if k % 2 else ((0.3, 0.9), (0.9, 0.7)), 0.5 if k % 3 else 0.1, part="children")
    man(w, P(330, -800, -560), UP, Z * -1, HOUSE, 1.5, ((0.7, 0.35), (0.7, 0.35)), 0.0, part="an old lady")
    G = -845.0
    for i in range(-15, 16):
        for j in range(-13, 14):
            x, z = 57 * i, 57 * j
            if math.hypot(x, z) > 830:
                continue
            fill(w, P(x, G, z), UP, X, (54, 12, 54), W.BLUE if (i * 5 + j * 3) % 11 == 0 else CHILDREN, "the garden", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "an old lady", "children", "limb", "nineteen pairs of trousers", "a washing line", "windows", "laces", "a door", "a chimney", "a shoe", "the sole", "a roof", "a tree", "the garden")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-100, 60, -1165], [-60, -20, 0], 122),
    "toe": eye([-640, 60, -940], [-520, -300, 0], 104),
    "door": eye([560, -520, -900], [240, -560, -200], 96),
    "roof": eye([-420, 1000, -460], [-40, 300, 0], 104),
}
PARTS = {"nucleus": "Boots", "membrane": "Chimneytops", "cytoplasm": ("Sock", "even"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 2), ("Gallus", "Mass", 4), ("Poodle", "Space", 4), ("Squirrel", "Mass", 3), ("Quetzal", "Time", 4))]
HIVES = []
