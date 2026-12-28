"""He has not got a microphone. He has got a bell.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehasgotabell"
SEED = 2997
NAME = "Everybody Has to Know by Teatime"
DESCRIPTION = "OYEZ! That is how it starts, and it is not oh yes, it is French and it means listen. And you ring the bell first. He has got a red coat with gold on it, and a hat with three corners and a feather. He stands on the steps, and he gets out a long piece of paper, and he reads it, and you can hear it at the station. It is because nobody could read. So if there was a new king, or if somebody had lost a cow, then he had to go round and shout it at people. And you were not allowed to hit him. That was a law. Even if it was bad news, even if it was about the tax. And when he has finished he nails it up on the door of the pub. That is why it is called a post. They had a competition, and there was one who was louder than a motorbike. He was at the baby's one, outside the hospital, and nobody had asked him to. He just came."
SUBJECT = "Town crier, bellman: a man in a tricorn hat and red and gold coat ringing a handbell and shouting Oyez from a scroll in the market square, proclamation nailed to a door"
ORIGIN = {
    "maker": "a king who wanted everybody to know, and a town that could not read",
    "today": "OYEZ",
    "needs": "a bell first, so that they look",
}
COAT, HAT, GOLD = W.TEAMS
FONT = {"O": ("01110", "10001", "10001", "10001", "01110"), "Y": ("10001", "01010", "00100", "00100", "00100"), "E": ("11111", "10000", "11110", "10000", "11111"),
        "Z": ("11111", "00010", "00100", "01000", "11111"), "!": ("00100", "00100", "00100", "00000", "00100")}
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
    S = P(560, 540, 520)
    mouth = W.unit(P(0, -0.26, -1))
    for k, q in enumerate(W.fibonacci(700)):                                 # he is louder than a motorbike
        m = q - mouth
        if q[2] < 0 and (m[0] / 0.56) ** 2 + (m[1] / 0.50) ** 2 < 1:
            continue
        if q[1] > 0.52:
            continue
        whisker = q[2] > 0.05 or (abs(q[0]) > 0.80 and q[1] > -0.62)
        n = W.unit(q / S)
        fill(w, q * S, n, W.tangent_pair(n)[0], (60, 20, 60), W.BLUE if whisker else GOLD, "wig" if whisker else "face", 424, 1168)
    for i in range(34):                                                      # that is how wide his mouth goes
        g = math.tau * i / 34
        q = W.unit(mouth + P(0.56 * math.cos(g), 0.50 * math.sin(g), 0))
        fill(w, q * S * 1.05, q, P(-math.sin(g), math.cos(g), 0), (44, 40, 50), HAT, "lips", 424, 1168)
    for i in range(-4, 5):
        q = W.unit(P(0.092 * i, 0.12 - 0.006 * i * i, -1))
        fill(w, q * S * 0.99 + P(0, -34, 12), -Z, UP, (42, 20, 58), W.BLUE, "teeth", 420, 1168)
    for e in (-1, 1):
        c = P(196 * e, 262, -478)
        for q in W.fibonacci(40):
            fill(w, c + q * 68, q, W.tangent_pair(q)[0], (31, 14, 31), COAT if q @ W.unit(P(-0.1 * e, 0, -1)) > 0.80 else W.BLUE, "eyes", 424, 1168)
        for i in range(5):
            fill(w, P((92 + 48 * i) * e, 372 + 20 * i - 7 * i * i, -470 + 16 * i), P(0, 0.2, -1), P(e, 0.35 - 0.28 * i, 0), (40, 34, 47), W.BLUE, "eyebrows", 424, 1168)
        for m in range(4):                                                   # curls
            for q in W.fibonacci(24):
                fill(w, P(560 * e, 170 - 150 * m, 30 + 26 * m) + q * P(92, 70, 92), q, W.tangent_pair(q)[0], (43, 16, 43), W.BLUE, "curls", 424, 1168)
    for q in W.fibonacci(46):
        fill(w, P(0, 130, -590) + q * P(76, 92, 96), q, W.tangent_pair(q)[0], (33, 14, 33), HAT if q[2] < -0.55 else GOLD, "nose", 424, 1168)
    for m in range(5):                                                       # a hat with three corners and a feather
        n = 40
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            three = 0.5 + 0.5 * math.cos(3 * (g + math.pi / 2))
            r = 470 + 250 * three * (m / 4) ** 0.8 + 26 * m
            y = 372 + 14 * m + 210 * (1 - three) * (m / 4) ** 1.5
            fill(w, P(r * math.cos(g), y, r * 0.86 * math.sin(g)), UP + P(math.cos(g), 0, math.sin(g)) * (0.9 - three), P(-math.sin(g), 0, math.cos(g)), (72, 18, math.tau * r / n * 0.92), GOLD if m == 4 else HAT, "hat", 424, 1172)
    for m in range(6):
        r = 430 * math.cos(m / 5 * 1.25)
        ring(w, P(0, 440 + 62 * m, 30), UP, r, max(8, round(r / 9.5)), (18, 52), GOLD if m == 0 else HAT, "hat", 0.25 * m)
    for i in range(16):                                                      # and that is the feather
        u = i / 15
        c = P(470 + 260 * math.sin(1.9 * u), 560 + 330 * u - 170 * u * u, 160 + 160 * u)
        d = P(494 * math.cos(1.9 * u), 330 - 340 * u, 160)
        for e in (-1, 1):
            fill(w, c + UP * 0 + Z * 46 * e, P(-d[1], d[0], 0), W.unit(d) + Z * e * 1.1, (30, 11, 84 * math.sin(math.pi * (0.15 + 0.8 * u))), COAT if i % 4 else W.BLUE, "feather", 424, 1172)
    for m in range(5):                                                       # and a coat with gold on it
        r = 330 + 92 * m
        n = round(math.tau * r / 70)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            front = abs((g + math.pi / 2 + math.pi) % math.tau - math.pi) < 0.32
            o = P(math.cos(g), 0, 0.8 * math.sin(g))
            fill(w, o * r + UP * (-650 - 34 * m - 5 * m * m), UP + o * 0.7, o, (math.tau * r / n * 0.86, 20, 90), W.BLUE if front else (GOLD if m in (0, 3) else COAT), "coat", 424, 1172)
    hand = P(-700, -230, -430)                                               # you ring the bell first
    T.limb(w, [P(-560, -640, 0), P(-700, -500, -200), hand], 74, COAT, 48)
    ax = W.unit(P(-0.42, 0.88, -0.1))
    for q in W.fibonacci(34):
        fill(w, hand + q * 74, q, W.tangent_pair(q)[0], (36, 18, 36), W.BLUE, "hand", 424, 1172)
    for i in range(4):
        ring(w, hand + ax * (92 + 38 * i), ax, 26, 6, (16, 35), HAT, "bell")
    for m in range(7):
        r = 60 + 100 * math.sin(m / 6 * 1.3) + 34 * (m == 6)
        ring(w, hand - ax * (96 + 42.0 * m), ax, r, max(8, round(r / 6)), (16, 39), W.BLUE if m == 5 else GOLD, "bell", -0.3)
    for q in W.fibonacci(14):
        fill(w, hand - ax * 400 + X * 34 + q * 34, q, W.tangent_pair(q)[0], (25, 13, 25), HAT, "bell", 424, 1172)
    for i in range(-3, 4):                                                   # a long piece of paper
        for j in range(17):
            y = 60 - 47.0 * j
            z = -470 + 60 * math.sin(j * 0.5) * (j / 16) + 5 * i * i
            fill(w, P(730 + 44 * i, y, z), P(-0.35, 0, -1), UP, (40, 12, 43), (HAT if abs(i) < 3 and j % 2 and (i * 3 + j) % 7 and 1 < j < 15 else W.BLUE), "paper", 424, 1172)
    for e in (-1, 1):
        for i in range(-4, 5):
            ring(w, P(730 + 42 * i, (106 if e > 0 else -742), -470), X, 30, 7, (14, 39), GOLD, "paper")
    for k, ch in enumerate("OYEZ!"):                                         # it is French, and it means listen
        g = -math.pi / 2 + (k - 2) * 0.27
        o = P(math.cos(g), 0, math.sin(g))
        s = P(-math.sin(g), 0, math.cos(g))
        for a, row in enumerate(FONT[ch]):
            for b, on in enumerate(row):
                if on == "1":
                    fill(w, o * 830 + s * 37 * (b - 2) + UP * (-540 + 37 * (2 - a) + 26 * abs(k - 2)), o, UP, (34, 30, 34), COAT, "OYEZ", 424, 1172)
    G = -960.0
    for i in range(-9, 10):
        for j in range(-9, 10):
            fill(w, P(58 * i, G - 10, 58 * j), UP, X, (53, 14, 53), HAT if (i + j) % 2 else W.BLUE, "square", 600, 1172)
    for k in range(11):                                                      # everybody has to know by teatime
        g = -math.pi / 2 + (k - 5) * 0.22
        c = P(560 * math.cos(g), G, 560 * math.sin(g))
        man(w, c, UP, -c * P(1, 0, 1), (HAT, COAT, GOLD)[k % 3], 0.62, ((0.3, 0.6 if k % 4 == 0 else 0), (0.3, 0)), hat=GOLD if k % 3 == 0 else None, part="everybody")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "teeth", "eyes", "eyebrows", "nose", "lips", "OYEZ", "hand", "bell", "paper", "feather", "hat", "curls", "wig", "face", "everybody", "limb", "coat", "square")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-90, 300, -1105], [0, 10, 0], 116),
    "mouth": eye([-260, -330, -980], [40, 60, 0], 100),
    "bell": eye([-330, 160, -1060], [-560, -260, -300], 96),
    "hat": eye([760, 780, -330], [0, 240, 0], 108),
}
PARTS = {"nucleus": "Band", "membrane": "Bigjelly", "cytoplasm": ("Envelope", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Beetle", "Time", 3), ("Swift", "Space", 3))]
HIVES = []
