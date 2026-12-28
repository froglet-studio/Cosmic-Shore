"""It is a man and he is made of mud, and he has got a word on his head.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "justonelettershort"
SEED = 3130
NAME = "You Only Had to Rub Out One Letter"
DESCRIPTION = "They had to have somebody to look after them. So he went down to the river in the night, and he made a man out of the mud. He made him very big, and he walked round him seven times and he said the letters. And he wrote it on his head. And the word was truth. And he got up. And he could do anything that you told him. He could carry the water and he could stand at the gate. But he could not talk, and he did just what you said. So if you said get some water then he got it, and you had to say stop. And he got bigger. And one day somebody forgot to tell him to have a rest, and he went all down the street and he broke it. And so he had to be turned off. And the word was truth, and if you rub out the first letter it is a different word, and the different word is dead. It is just one letter! It works in theirs, it does not work in ours. And he had got so tall that nobody could reach. So the man said, can you do my shoe up for me. And he bent down. And he was only mud then. And they put him in the attic, and they say nobody is allowed up the stairs. And my cousin does computers. And she says that it is still like that. It does what you said and it does not do what you meant, and there is always one letter. And she has been looking for it since Tuesday."
SUBJECT = "The Golem of Prague, Rabbi Loew, clay man, emet and met, word on the forehead, instructions taken literally"
ORIGIN = {
    "maker": "a man who needed somebody who would never get tired",
    "today": "he is bending down to do up the shoe",
    "needs": "somebody to say stop",
}
MUD, TOWN, WORD = W.TEAMS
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
    for i, q in enumerate(W.fibonacci(360)):                                 # he was made out of mud
        if q[2] < -0.42 and abs(q[0]) < 0.80 and abs(q[1]) < 0.80 or q[1] < -0.86:
            continue
        r = 545 + 30 * math.sin(5 * q[0] + 2) * math.sin(6 * q[1])
        fill(w, q * P(1.12, 1.0, 0.98) * r, q, X + UP * 0.2, (88, 10, 78), W.BLUE if i % 4 == 0 else MUD, "he is made of mud", 446, 1130)
    for k in range(7):                                                       # seven times round him
        a0 = math.tau * k / 7
        for i in range(5):
            a = a0 + 0.17 * i
            q = P(math.cos(a), 0, math.sin(a))
            fill(w, q * 1010 + UP * (-650 + 0 * i), UP, P(-q[2], 0, q[0]), (66, 36, 104), W.BLUE if i == 4 else WORD, "seven times round", 446, 1130)
    h = P(30, 445, -450)
    f = W.unit(P(0.10, -0.38, -0.92)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for ff, a, b, na, nb in ((f, s, u, 4, 4), (-f, s, u, 4, 4), (s, f, u, 4, 4), (-s, f, u, 4, 4), (u, s, f, 4, 4)):
        for i in range(na):
            for j in range(nb):
                q = h + ff * 190 + a * (i - 1.5) * 96 + b * (j - 1.5) * 96
                if ff is f and j == 3:
                    continue
                if ff is f and j == 2 and i in (0, 3):
                    fill(w, q + f * 8, f, u, (56, 16, 44), WORD, "his eyes", 446, 1130)
                    continue
                fill(w, q, ff, b, (91, 13, 91), W.BLUE if ff is f and j == 0 and i in (1, 2) else MUD, "his head", 446, 1130)
    for i in range(-3, 4):                                                   # that is where the word goes
        fill(w, h + f * 196 + s * 58 * i + u * 144, f, u, (54, 16, 100), MUD, "where the word goes", 446, 1130)
    ks = {
     "alef": [((-1, 1), (1, -1)), ((1, 1), (0.25, 0.15)), ((-0.25, -0.15), (-1, -1))],
     "mem": [((-0.8, 1), (-0.4, 0.4)), ((-0.9, -1), (-0.4, 0.5)), ((-0.4, 0.8), (0.9, 0.7)), ((0.9, 0.7), (0.9, -1)), ((0.9, -1), (0, -1))],
     "tav": [((-0.9, 1), (0.9, 1)), ((0.9, 1), (0.9, -1)), ((-0.5, 0.9), (-0.5, -1)), ((-0.5, -1), (-1, -1))]}
    sx = s if (s @ X) > 0 else -s                                            # and you read it from the right
    for L, off in (("alef", 118), ("mem", 0), ("tav", -118)):
        for (p0, p1) in ks[L]:
            A = h + f * 226 + sx * (off + 42 * p0[0]) + u * (144 + 44 * p0[1])
            B = h + f * 226 + sx * (off + 42 * p1[0]) + u * (144 + 44 * p1[1])
            n = max(1, round(np.linalg.norm(B - A) / 42))
            for i in range(n):
                fill(w, A + (B - A) * (i + 0.5) / n, f, B - A, (23, 24, np.linalg.norm(B - A) / n * 0.96), WORD, "the word", 446, 1130)
    for e, pts in ((-1, [P(-620, 260, -60), P(-830, -40, -260), P(-700, -430, -520), P(-440, -640, -680)]), (1, [P(620, 260, -60), P(850, -80, -200), P(800, -460, -420), P(660, -700, -560)])):
        tube(w, pts, [150, 132, 112, 98], MUD, "his arms", 11, 70, lambda t, g: W.BLUE if int(t * 5) % 3 == 2 else MUD)
        ball(pts[-1] + P(0, -30, -30), (104, 70, 104), MUD, "his arms", 50, 22)
        for k in range(3):
            fill(w, pts[-1] + P(-60 + 60 * k, -50, -140), UP, Z, (46, 34, 76), W.BLUE if k == 1 else MUD, "his arms", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(330 * e, -520, 120), P(400 * e, -700, -40), P(380 * e, -770, 260)], [140, 128, 110], MUD, "his knees", 11, 66, lambda t, g: MUD if int(t * 5) % 3 else W.BLUE)
    c = P(120, -770, -700)                                                   # can you do my shoe up for me
    f2 = W.unit(P(-0.1, 0, 0.6))
    man(w, c, UP, f2, WORD, 1.9, ((0.45, 1.5), (0.4, 0.1)), 0.2, hat=W.BLUE, part="can you do my shoe up")
    s2 = np.cross(UP, f2)
    for m in range(8):
        r = 50 + 8 * m
        for i in range(10):
            g = math.tau * i / 10
            v = f2 * math.cos(g) + s2 * math.sin(g)
            fill(w, c + UP * (270 - 32 * m) + v * r, v, UP, (math.tau * r / 10 * 0.9, 20, 31), W.BLUE if i == 0 else WORD, "can you do my shoe up", 446, 1130)
    for i in range(10):                                                      # he went all down the street
        for e in (-1, 1):
            z = -700 + 165 * i
            x = e * (690 - 70 * (i - 4))
            if i < 4 or i > 8:
                continue
            H0 = 4 + (i * 7 + e) % 3
            c = P(x, -770, z)
            if np.linalg.norm(c + UP * 40) > 1090:
                continue
            for j in range(H0):
                for n, a in ((Z, X), (-Z, X), (X, Z), (-X, Z)):
                    for g in (-1, 1):
                        fill(w, c + n * 66 + a * 33 * g + UP * (28 + 52 * j), n, UP, (61, 22, 49), WORD if (j + g) % 3 and j > 0 else (W.BLUE if j == 0 else TOWN), "the street", 446, 1130)
            for j in range(4):
                for n, a in ((X, Z), (-X, Z)):
                    fill(w, c + n * (56 - 17 * j) + UP * (28 + 52 * H0 + 24 * j), n + UP * 0.7, a, (30, 22, 138), WORD if j % 2 else W.BLUE, "the street", 446, 1130)
    for i in range(-16, 17):
        for k in range(-15, 15):
            x, z = 60 * i + 30 * (k % 2), 60 * k
            q = P(x, -800, z)
            if np.linalg.norm(q) < 1105 and (i * 2 + k) % 5:
                fill(w, q, UP, X, (55, 16, 55), W.BLUE if (i + 2 * k) % 7 == 0 else TOWN, "the cobbles", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the word", "his eyes", "where the word goes", "can you do my shoe up", "limb", "his head", "his arms", "he is made of mud", "his knees", "the street", "seven times round", "the cobbles")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "word": eye([80, 240, -1180], [70, 460, -560], 84),
    "man": eye([-300, -380, -1140], [60, -300, -600], 92),
    "above": eye([-520, 960, -420], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Rungs", "cytoplasm": ("Key", "even"), "sky": "Waders"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Time", 4), ("Triturus", "Space", 4), ("Hedgehog", "Mass", 4), ("Ailurus", "Charge", 4), ("OrchidMantis", "Charge", 4))]
HIVES = []
