"""I hit it, and it did not fall off.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itdidnotfalloff"
SEED = 2984
NAME = "They Have Glued That One On"
DESCRIPTION = "You get three balls for a pound. They are wooden ones. And over there there are some coconuts, sitting up on sticks, in cups, like eggs. And all you have to do is to knock one off. I hit one! It went tock, and it rocked, and it sat back down again. The man said bad luck. And he did not look at it when he said it. My dad did his with his jacket off. He hit the sheet, and he hit the next-door coconut, and he hit the man. And there is a face on every coconut, have you seen? There are two eyes and a mouth, and it is a bit surprised. That is where it would have started growing from. It only needs one of them, the other two are just shut. And then a very small girl did it underarm. We took it home on the bus, and nobody knew how to get in it. We did it with the drill in the end. It was about a cup."
SUBJECT = "Coconut shy fairground stall: coconuts on cups on striped posts, wooden balls thrown at them, sheet behind, bunting, the three pores or eyes of a coconut, germination pore, village fete"
ORIGIN = {
    "maker": "a man in an apron, with a pot of something sticky under the counter",
    "today": "it went tock, and it rocked, and it sat back down",
    "needs": "a very small girl, throwing underarm",
}
CLOTH, BALLS, NUT = W.TEAMS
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


def nut(w, c, r, n, dom, part, holes=(), face=None):
    """A coconut is hair, all lying the same way, from one end of it to the other."""
    for k, q in enumerate(W.fibonacci(n)):
        if any(q @ h > cut for h, cut in holes):
            continue
        down = -UP - q * (-UP @ q)
        if np.linalg.norm(down) < 0.12:
            down = X - q * q[0]
        al = W.unit(W.unit(down) + 0.30 * math.sin(3 * q[0] + 5 * q[1]) * W.unit(np.cross(q, down)))
        wide = r * 3.3 / math.sqrt(n)
        fill(w, c + q * (r + 0.03 * r * math.sin(k * 2.4)) * P3(1, 1.1, 1), q, al, (wide * 0.62, r * 0.045 + 4, wide * 1.3), W.BLUE if k % 13 == 0 else dom, part, 424, 1172)


def P3(a, b, c):
    return np.array([a, b, c], float)


def build(w):
    P = P3
    eyes = [W.unit(P(-0.42, 0.30, -0.85)), W.unit(P(0.42, 0.30, -0.85)), W.unit(P(0.02, -0.34, -0.94))]
    nut(w, P(0, 0, 0), 505, 1150, NUT, "coconut", [(eyes[0], 0.962), (eyes[1], 0.962), (eyes[2], 0.945)])
    for k, (h, r) in enumerate(zip(eyes, (152, 152, 184))):                  # two eyes and a mouth, and it is a bit surprised
        ring(w, h * P(492, 540, 492) + h * 26, h, r, 20 if k < 2 else 24, (22, 46), CLOTH, "eyes")
    for e in (-1, 1):
        for i in range(-2, 3):
            fill(w, P(e * 225 + 46 * i, 418 + e * 0 - 5 * i * i, -478 + 9 * i * i), P(0, 0.4, -1), X + UP * -0.1 * i, (30, 22, 42), CLOTH, "eyebrows", 440, 1160)
    for m in range(4):                                                       # it is in a cup, like an egg
        ring(w, UP * (-436 - 42 * m), UP, 450 - 62 * m, 44 - 6 * m, (30, 40), W.BLUE if m == 0 else CLOTH, "cup", 0.6)
    for m in range(9):                                                       # and that is the stick
        ring(w, UP * (-622 - 60.0 * m), UP, 128, 13, (22, 55), W.BLUE if m % 2 else BALLS, "stick")
    for k, (x, y, z, r) in enumerate(((-800, -20, 330, 150), (800, -20, 330, 150), (-640, -40, 760, 130), (640, -40, 760, 130))):
        c = P(x, y, z)                                                       # the other ones
        nut(w, c, r, 110, NUT, "others")
        f = W.unit(P(-0.3 * np.sign(x), 0, -1))
        s = np.cross(UP, f)
        for a, b in ((0.42, 0.3), (-0.42, 0.3), (0, -0.35)):
            d = W.unit(f + s * a + UP * b)
            fill(w, c + d * (r + 24) * P(1, 1.08, 1), d, UP, (34, 14, 34), CLOTH, "their eyes", 440, 1172)
        for m in range(2):
            ring(w, c - UP * (r * 0.9 + 28 * m), UP, r * (0.85 - 0.25 * m), 16, (16, 26), W.BLUE if m else CLOTH, "their cups", 0.5)
        for m in range(14):
            ring(w, c - UP * (r + 76 + 46.0 * m), UP, 42, 7, (14, 42), W.BLUE if m % 2 else BALLS, "their sticks")
    def big(c, r, dom, part):
        n = round(4 * math.pi * r * r / 1500)
        for k, q in enumerate(W.fibonacci(n)):
            fill(w, c + q * r, q, W.tangent_pair(q)[0], (35, 17, 35), W.BLUE if abs(q[1] + 0.3 * q[0]) < 0.13 else dom, part, 440, 1160)
    big(P(-600, 340, -560), 120, BALLS, "hit it")                            # that is mine. I hit it
    big(P(640, 460, -400), 116, BALLS, "missed")
    big(P(560, -560, -640), 104, BALLS, "under")
    for k, (a, b) in enumerate(((P(-600, 340, -560), P(-0.55, 0.55, -0.62)), (P(640, 460, -400), P(0.6, 0.25, -0.75)), (P(560, -560, -640), P(0.35, -0.75, -0.55)))):
        u = W.unit(b)
        x, y = W.tangent_pair(u)
        for e in range(5):
            o = (x * math.cos(1.257 * e) + y * math.sin(1.257 * e)) * 96
            for i in range(4):
                fill(w, a + o + u * (150 + 48 * i), o, u, (15, 15, 40), W.BLUE, "whoosh", 440, 1160)
    q = W.unit(P(-0.62, 0.36, -0.70))                                        # tock
    x, y = W.tangent_pair(q)
    for e in range(11):
        g = math.tau * e / 11
        o = x * math.cos(g) + y * math.sin(g)
        for i in range(2):
            fill(w, q * 560 + o * (205 + 52 * i), q, o, (24 - 8 * i, 18, 46), CLOTH, "tock", 440, 1160)
    for i in range(-13, 14):                                                 # the sheet. My dad hit that
        for j in range(-6, 13):
            x, y = 66.0 * i, 66.0 * j - 40
            fill(w, P(x, y, 830 - 0.32 * abs(x) + 26 * math.sin(i * 1.1)), P(0.28 * math.cos(i * 1.1), 0, -1), UP, (59, 12, 61), CLOTH if (i // 2) % 2 else W.BLUE, "sheet", 440, 1160)
    G = -880.0
    man(w, P(-330, G, -560), UP, P(0.3, 0, 1), CLOTH, 1.0, ((0.9, 0.2), (0.2, -0.2)), 0.5, part="girl")
    man(w, P(-560, G, -330), UP, P(1, 0, -0.1), BALLS, 1.5, ((0.1, -0.4), (0.4, 0.9)), hat=CLOTH, part="man")
    for i in range(-9, 10):
        for j in range(-9, 10):
            fill(w, P(62 * i, G - 16, 62 * j), UP, X, (56, 14, 56), BALLS if (i * 5 + j * 3) % 7 < 4 else CLOTH, "grass", 600, 1160)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eyes", "their eyes", "eyebrows", "hit it", "missed", "under", "tock", "whoosh", "coconut", "others", "cup", "their cups", "stick", "their sticks", "girl", "man", "limb", "sheet", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, -60, -1145], [0, -70, 0], 102),
    "face": eye([-300, -250, -1050], [20, 40, 0], 96),
    "girl": eye([-40, -700, -900], [-260, -420, -100], 100),
    "side": eye([1060, 260, -430], [0, -40, 160], 106),
}
PARTS = {"nucleus": "Lamp", "membrane": "Brollies", "cytoplasm": ("Confetti", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Mass", 3), ("Mouse", "Time", 3), ("Musca", "Charge", 4), ("Badger", "Space", 4), ("Tyrannosaurus", "Space", 2))]
HIVES = []
