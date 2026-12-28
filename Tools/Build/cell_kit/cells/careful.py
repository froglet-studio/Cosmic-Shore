"""It is a king having his tea, and it is all gone hard.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "careful"
SEED = 3090
NAME = "He Only Said It Once"
DESCRIPTION = "He was nice to somebody and so he got a wish. And he said, I want it all to be gold, if I touch it. And you would! He did a twig, and he did a stone, and he did all of the roses. And they stopped smelling of anything. And then it was tea. And he picked up the bread, and it went clink. And the wine went hard in his mouth. And he had got donkey's ears as well, but that is another day. And then his little girl came in, and she ran. And he always picked her up. And I do not want to do that bit. And they said that he had got to go and wash in the river, and it all came off, and it went into the sand. And there really is gold in that river! They dug it up, and they made the first money there was, anywhere. It is only small and it has got a lion on. And my mum says it is not a story about gold. It is because he could not touch anything and leave it how it was. And there is a kind of germ that does it, it sits on some poison and it turns it into a tiny bit of gold. And it does not know. It is only trying to have its tea."
SUBJECT = "King Midas golden touch, daughter turned to gold, river Pactolus, Lydian coins, Cupriavidus metallidurans"
ORIGIN = {
    "maker": "a wish, for being nice to somebody",
    "today": "she is running, and he always picks her up",
    "needs": "a river",
}
GIRL, KING, GOLD = W.TEAMS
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
    palm = P(330, -420, -60)                                                 # if I touch it
    tube(w, [P(1000, -340, -60), P(860, -430, -70), P(660, -500, -80), P(430, -520, -70)], [190, 176, 150, 140], KING, "his sleeve", 20, 52, lambda t, g: GOLD if 1.55 < t < 1.8 or t < 0.25 else (W.BLUE if int(g * 3) % 5 == 0 else KING))
    for i in range(24):                                                      # with some fur on it
        g = math.tau * i / 24
        for m in range(2):
            fill(w, P(620 - 44 * m, -505, -80) + UP * 176 * math.sin(g) + Z * 176 * math.cos(g), X * -0.4 + UP * math.sin(g) + Z * math.cos(g), X, (44, 34, 42), W.BLUE, "his sleeve", 446, 1130)
    for i in range(9):
        for j in range(-4, 5):
            x = 440 - 62 * i
            z = 56 * j - 30
            r = math.hypot(x, z)
            y = -math.sqrt(max(0, 540 ** 2 - min(r, 520) ** 2)) - 6
            if y > -330:
                continue
            for h in range(2):
                fill(w, P(x, y - 40 * h, z), P(x, y, z) * -1, X, (59, 11, 53), GOLD if (i + j) % 2 and h == 0 else W.BLUE, "his hand", 446, 1130)
    for k, (z0, spread, L) in enumerate(((-250, -0.50, 0.95), (-95, -0.18, 1.12), (60, 0.12, 1.10), (200, 0.42, 0.95))):       # and it is all fingers
        pts = []
        for i in range(6):
            a = math.pi * 1.5 - (0.62 + 0.36 * L * i)
            rr = 548
            pts.append(P(rr * math.cos(a), rr * math.sin(a), 0) * (1 if True else 1) + Z * (z0 * (1.0 - 0.06 * i) + spread * 34 * i))
        tube(w, pts, [66, 64, 60, 57, 52, 40], GOLD, "his hand", 11, 44, lambda t, g: W.BLUE if int(t * 4) % 2 or 1.9 < t < 2.1 or int(g * 2) % 6 == 0 else GOLD)
        a = math.pi * 1.5 - (0.62 + 0.36 * L * 4.9)
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 610 + Z * (z0 * 0.7 + spread * 166), o, P(-o[1], o[0], 0), (56, 14, 64), W.BLUE, "his hand", 446, 1130)
    tube(w, [P(420, -440, -250), P(500, -270, -330), P(490, -90, -350), P(450, 60, -330)], [70, 66, 60, 46], GOLD, "his hand", 11, 44, lambda t, g: W.BLUE if 1.5 < t < 1.7 else GOLD)
    c = P(-380, -560, -720)                                                  # and then his little girl came in, and she ran
    f = W.unit(P(0.92, 0, 0.25))
    man(w, c, UP + f * 0.18, f, GIRL, 2.3, ((1.15, 0.75), (1.1, 0.55)), 1.6, part="his little girl")
    s = np.cross(UP, f)
    for m in range(5):
        r = 150 - 18 * m
        n = round(math.tau * r / 40)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, c + UP * (110 + 36 * m) + f * (9 * m - 24) + v * r, v + UP * 0.5, UP - v * 0.5, (math.tau * r / n * 0.92, 13, 37), GOLD if v @ f > 0.45 else (W.BLUE if m == 0 else GIRL), "his little girl", 446, 1130)
    hd = c + (UP + f * 0.18) * 2.25 * 184
    for e in (-1, 1):                                                        # and she has got two plaits
        for i in range(6):
            fill(w, hd - f * (62 + 32 * i) + s * e * (44 + 4 * i) + UP * (6 + 13 * math.sin(i * 1.1 + e)), s, f, (28 - 2 * i, 28 - 2 * i, 30), W.BLUE if i == 4 else GIRL, "his little girl", 446, 1130)
    for q in W.fibonacci(30):
        if q @ f < 0.25 and q[1] > -0.4:
            fill(w, hd + q * 74, q, W.tangent_pair(q)[0], (36, 12, 36), GIRL, "his little girl", 446, 1130)
    def turn(c, prof, dom, part, n=14):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            L = math.hypot(r1 - r0, y1 - y0)
            r = (r0 + r1) / 2
            for i in range(n):
                g = math.tau * i / n
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, c + o * r + UP * (y0 + y1) / 2, o * (y1 - y0) - UP * (r1 - r0), o * (r1 - r0) + UP * (y1 - y0), (math.tau * r / n * 0.92, 12, L * 0.92), W.BLUE if i % 5 == 0 else dom, part, 446, 1130)
    tb = P(120, -740, -560)                                                  # and it was tea
    for m in range(6):
        r = 34 + 52 * m
        n = max(5, round(math.tau * r / 54))
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, tb + o * r * P(1.1, 1, 0.75), UP, o, (math.tau * r / n * 0.92, 14, 48), KING if m == 5 else (W.BLUE if m % 2 else KING), "tea", 446, 1130)
    turn(tb + P(-150, 10, -40), [(52, 0), (16, 14), (12, 74), (44, 96), (54, 140), (46, 172)], GOLD, "tea")          # and the wine went hard
    turn(tb + P(170, 10, -40), [(34, 0), (66, 40), (62, 90), (30, 130), (24, 158), (38, 176)], GOLD, "tea")
    for q in W.fibonacci(44):                                                # and he picked up the bread, and it went clink
        if q[1] > -0.3:
            fill(w, tb + P(10, 40, -60) + q * P(92, 52, 52), q, W.tangent_pair(q)[0], (30, 11, 30), GOLD if q[0] > -0.25 else W.BLUE, "tea", 446, 1130)
    for k in range(9):                                                       # and he did all of the roses
        g = 0.35 + 0.30 * k
        r = 830 + 60 * (k % 2)
        b = P(r * math.cos(g), -640, r * math.sin(g))
        H = 5 + (k * 2) % 4
        for m in range(H):
            fill(w, b + UP * 46 * m + X * 8 * math.sin(m), Z, UP, (13, 13, 43), GIRL, "the roses", 446, 1130)
            if m % 2:
                fill(w, b + UP * 46 * m + X * 32, UP, X, (26, 9, 44), GIRL, "the roses", 446, 1130)
        t = b + UP * 46 * H
        for m in range(3):
            for i in range(5 + m):
                a = math.tau * i / (5 + m) + m
                o = P(math.cos(a), 0, math.sin(a))
                fill(w, t + o * (16 + 24 * m) + UP * (30 - 8 * m), o - UP * 0.3 * m, UP + o * 0.4 * m, (34 + 8 * m, 9, 50), GOLD if k % 2 else KING, "the roses", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his little girl", "limb", "tea", "the roses", "his hand", "his sleeve")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "girl": eye([-280, -140, -1140], [-280, -320, -700], 88),
    "tea": eye([260, -420, -1110], [110, -660, -580], 84),
    "hand": eye([-900, 260, 520], [0, -60, 0], 106),
}
PARTS = {"nucleus": "Bearfishing", "membrane": "Zellige", "cytoplasm": ("Brewup", "even"), "sky": "Notgettingup"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Time", 4), ("Paddlefish", "Charge", 4), ("Kingfisher", "Time", 3), ("WhaleShark", "Mass", 2), ("Mudskipper", "Space", 4))]
HIVES = []
