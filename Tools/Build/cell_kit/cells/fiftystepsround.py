"""It is an egg and it is as big as a church.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fiftystepsround"
SEED = 3183
NAME = "He Thought That It Was a Roof"
DESCRIPTION = "They had all gone without him. He had only had a little sleep, and the ship was gone. And he climbed up a tree, and there was sea, and there was sky, and there was a big white thing. And he went to look. And it was smooth, and it had not got a door, and he walked all of the way round it and it was fifty steps. And then it got dark. And it was not a cloud. It was its mum. And she came down, and she sat on it, and she went to sleep, and her foot was like a tree. And he thought, she must go somewhere. So he took off his turban, and he unrolled it, and he tied himself on to her toe. And he did not sleep in case she went. And in the morning she shouted, and she went up, and up, until he could not see the ground, and she came down in a valley, and she picked up a snake that was as big as a bus. And he undid himself quick. And it was all diamonds. The whole floor was. And there was no way out of it and it was full of snakes. And my dad says, never undo your seat belt until it has stopped."
SUBJECT = "Sinbad the sailor and the giant Roc's egg, tied by his turban to the bird's leg, valley of diamonds and snakes"
ORIGIN = {
    "maker": "a story that somebody told, to put off the morning",
    "today": "it is just coming in to sit down",
    "needs": "a very long turban",
}
ROC, EGG, GEM = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    for m in range(17):                                                      # it was smooth and it had not got a door
        t = (m + 0.5) / 17
        th = math.pi * t
        y = 560 * math.cos(th) * (1.10 if t < 0.5 else 0.98); r = 520 * math.sin(th) * (1 - 0.10 * math.cos(th))
        n = max(5, round(math.tau * r / 78))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = P(math.cos(a), 0, math.sin(a))
            zig = 0.16 * (1 if (i + m) % 2 else -1)
            if v[2] < -0.12 and (v[0] / 0.80) ** 2 + ((t - 0.46) / (0.30 + zig * 0.25)) ** 2 < 1:
                continue
            q = v * r + UP * y
            fill(w, q, v * math.sin(th) / 520 + UP * math.cos(th) / 560, UP * math.sin(th) - v * math.cos(th) + X * 0.001, (min(76, math.tau * r / n * 0.94), 15, 92), W.BLUE if (i * 7 + m * 4) % 15 == 0 else EGG, "it was fifty steps round", 446, 1130)
    hd = P(-60, 860, -470)                                                   # and it was not a cloud
    tube(w, [P(0, 700, 300), P(0, 790, 60), P(-40, 850, -220), hd], [230, 200, 140, 106], ROC, "it was its mum", 14, 56, lambda t, g: W.BLUE if g % 7 == 0 else ROC)
    f = W.unit(P(-0.1, -0.55, -0.9)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(hd, 112, ROC, "it was its mum", 40, 15)
    for i in range(6):
        for j in (-1, 0, 1):
            fill(w, hd + f * (104 + 34 * i) + s * j * (34 - 5 * i) + u * (22 - 5 * i - 1.4 * i * i), u, f, (32 - 4 * i, 40 - 4 * i, 33), W.BLUE if i == 5 else GEM, "it was its mum", 446, 1130)
            if i < 4:
                fill(w, hd + f * (100 + 32 * i) + s * j * (30 - 6 * i) - u * (30 + 5 * i), u, f, (28 - 4 * i, 24, 31), GEM, "it was its mum", 446, 1130)
    for e in (-1, 1):
        for i in range(8):
            a = math.tau * i / 8
            fill(w, hd + f * 66 + s * e * 84 + u * 40 + (f * math.cos(a) + u * math.sin(a)) * 26, s * e, f, (20, 24, 20), GEM, "it was its mum", 446, 1130)
        fill(w, hd + f * 68 + s * e * 92 + u * 40, s * e, f, (24, 24, 24), W.BLUE, "it was its mum", 446, 1130)
        for r in range(4):                                                   # and she came down, and she sat on it
            nf = (11, 12, 12, 11)[r]
            for i in range(nf):
                t = (i + 0.5) / nf
                b0 = P(e * (200 + 640 * t), 740 + 110 * math.sin(math.pi * t) - 40 * r - 60 * t, 220 - 330 * t + 26 * r)
                dn = W.unit(P(e * (0.10 + 0.34 * t), -1.0, -0.10 + 0.05 * r))
                L = (3, 5, 9, 15)[r] - (2 if t < 0.2 else 0)
                for k in range(L):
                    q = b0 + dn * (40 + 62 * k + (30 if r > 2 else 0)) + P(e * 0.4 * k * k, 0, 0)
                    if 575 < np.linalg.norm(q) < 1118:
                        fill(w, q, W.unit(P(e * 0.35, 0.35, -1)), dn, (62, 13, 59), W.BLUE if k == L - 1 or (r == 0 and i % 2) else ROC, "she came down and she sat on it", 446, 1130)
        ft = P(e * 330, -640, -430)                                          # and her foot was like a tree
        tube(w, [P(e * 420, 130, -330) * 1.12, P(e * 460, -200, -400), P(e * 380, -500, -420), ft], [96, 72, 62, 66], GEM, "her foot was like a tree", 10, 50, lambda t, g: W.BLUE if g == 0 or 0.9 < t < 1.05 else GEM)
        for k in range(-1, 3):
            aa = -1.57 + 0.62 * k if k < 2 else 1.57
            v = P(math.cos(aa) * 1.0, 0, math.sin(aa))
            tube(w, [ft + v * 40 - UP * 20, ft + v * 150 - UP * 36, ft + v * 250 - UP * 96], [48, 40, 30], GEM, "her foot was like a tree", 8, 44, lambda t, g: GEM)
            for i in range(3):
                q = ft + v * (268 + 22 * i) - UP * (118 + 34 * i)
                if np.linalg.norm(q) < 1118:
                    fill(w, q, v, UP, (34 - 9 * i, 24, 34), W.BLUE, "her foot was like a tree", 446, 1130)
    c = P(330, -560, -760)                                                   # he tied himself on to her toe
    man(w, c, W.unit(P(0.1, 1, 0.25)), P(-0.3, 0.1, -1), EGG, 1.5, ((0.3, 1.5), (0.2, 1.5)), 0.7, part="he tied himself on to her toe")
    for i in range(3):
        for k in range(12):
            a = math.tau * k / 12
            v = P(math.cos(a), 0.12 * math.sin(3 * a), math.sin(a))
            fill(w, c + P(0, 268, 60) + UP * (34 * i + 20) + v * (66 - 12 * i), v, P(-math.sin(a), 0, math.cos(a)), (32, 15, 34 - 5 * i), W.BLUE if (k + i) % 3 == 0 else EGG, "a very long turban", 446, 1130)
    for i in range(24):
        a = math.tau * i / 9
        q = ft * P(1, 1, 1) + P(math.cos(a) * 96, 40 + 7 * i, math.sin(a) * 96)
        fill(w, q, P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0.1, math.cos(a)), (26, 14, 62), W.BLUE if i % 4 == 0 else EGG, "a very long turban", 446, 1130)
    for i in range(16):
        t = i / 15
        q = P(400, -560, -520) + P(380 * t, -150 * t + 50 * math.sin(6 * t), -60 + 130 * t)
        fill(w, q, UP + Z * math.sin(7 * t), P(1, -0.3 + 0.9 * math.cos(6 * t), 0), (54, 13, 34), W.BLUE if i % 4 == 0 else EGG, "a very long turban", 446, 1130)
    for i in range(210):                                                     # and it was all diamonds
        g = i * W.GOLDEN; r = 330 * 0 + 52 * math.sqrt(i + 0.5)
        q = P(math.cos(g) * r, -870 - 0.00005 * r * r + 0.00032 * max(0, r - 380) ** 2, math.sin(g) * r)
        if np.linalg.norm(q) > 1105 or np.linalg.norm(q) < 480:
            continue
        v = W.unit(P(0.5 * math.sin(3 * i), 1, 0.5 * math.cos(5 * i)))
        fill(w, q, v, W.tangent_pair(v)[0] + W.tangent_pair(v)[1], (58, 44, 58), (W.BLUE, EGG, W.BLUE, GEM)[i % 4], "the whole floor was diamonds", 446, 1130)
    for n, (x, z, a0) in enumerate(((-330, -600, 0.4), (640, 60, 2.4), (-620, 120, 4.0), (60, 600, 5.0))):  # and it was full of snakes
        p = [P(x + 34 * i * math.cos(a0) - 60 * math.sin(a0) * math.sin(1.25 * i), -800 + (7 * max(0, i - 7) ** 2), z + 34 * i * math.sin(a0) + 60 * math.cos(a0) * math.sin(1.25 * i)) for i in range(-3, 11)]
        p = [q * min(1.0, 1060 / np.linalg.norm(q)) for q in p]
        tube(w, p, [16 + 3.2 * min(i, 6) for i in range(14)], ROC, "it was full of snakes", 8, 40, lambda t, g: W.BLUE if int(t * 2) % 3 == 0 else ROC)
        ball(p[-1] + UP * 20, (44, 32, 50), ROC, "it was full of snakes", 24, 13)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he tied himself on to her toe", "a very long turban", "limb", "it was its mum", "her foot was like a tree", "it was full of snakes", "she came down and she sat on it", "it was fifty steps round", "the whole floor was diamonds")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([420, -420, -1290], [330, -480, -500], 80),
    "wing": eye([-1090, 300, -520], [-200, 200, 0], 100),
    "under": eye([-260, -640, -1130], [0, 200, 0], 104),
}
PARTS = {"nucleus": "Clutch", "membrane": "Dinghies", "cytoplasm": ("Eggshell", "even"), "sky": "Bothsides"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zalophus", "Time", 2), ("BoxJelly", "Space", 4), ("Fregata", "Mass", 4), ("Firefish", "Charge", 4), ("Tridacna", "Space", 4))]
HIVES = []
