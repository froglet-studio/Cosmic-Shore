"""It is a wood and they will not let you stop.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhavegottokeepdancing"
SEED = 3328
NAME = "It Is Only Until the Clock Goes"
DESCRIPTION = "If you were going to get married, and he did not turn up, and you were so sad that you died, then you go and live in the wood with the others. And there are hundreds of them. And they have all still got their dresses on. And at midnight they come up out of the ground, and they have got very small wings, and they go across on tiptoe and they do not touch it. And if there is a man in the wood, he has got to dance. He is not allowed to sit down. And they had one already and he danced until he fell in the lake. And there was a new one that night. And she had been a girl who liked dancing, and they told her not to because of her heart. And he had said that he was only a farmer, and he was a duke, and he was getting married to somebody else, and it was all in one afternoon. And he came with some lilies, for her grave. And they said, here is one. And the queen had a branch and she pointed it. And he danced and he danced, and he fell over, and he got up again because he had to. And the girl came and she held him up. She went in front of him. And she danced his bits for him, so that he could have a breath. All night. And then the clock went four. And it got light, and they had to go back in. And she did as well."
SUBJECT = "Giselle, the ballet: the Wilis, ghosts of jilted brides in white tutus and veils, rise at midnight in the forest and make Albrecht dance to death, Queen Myrtha with her branch of myrtle"
ORIGIN = {
    "maker": "a hundred girls who were stood up",
    "today": "he is on his ninth hour",
    "needs": "for it to be four o'clock",
}
DRESS, WOOD, MAN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    ax = W.unit(P(-0.42, 0.88, -0.32)); e1, e2 = W.tangent_pair(ax)            # they have all still got their dresses on
    for h, r in enumerate((478, 545, 615, 685, 750, 805)):
        k = round(math.tau * r / 62)
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = e1 * math.cos(a) + e2 * math.sin(a); p = v * r + ax * (-20 - 0.00016 * r * r + 22 * math.sin(a * 11) * h / 5); fill(w, p, ax + v * 0.3, v, (math.tau * r / k * 0.9, 14, 64), W.BLUE if h == 5 or (i + h) % 6 == 0 else DRESS, "they have still got their dresses on", 446, 1130) if np.linalg.norm(p) < 1120 else None
    tube(w, [P(-250, 400, -190), P(-370, 440, -300), P(-480, 500, -380)], [96, 112, 88], DRESS, "she went across on tiptoe", 16, 44, lambda t, k: W.BLUE if k == 0 else DRESS)
    hd = P(-600, 560, -470); ball(hd, 78, DRESS, "she went across on tiptoe", 32, 14, lambda q: W.BLUE if q[0] < 0.1 and q[2] < 0.3 else DRESS); ball(hd + P(60, 66, 40), 40, DRESS, "she went across on tiptoe", 24, 13)
    [fill(w, hd + (P(0.3, 0.7, 0.2) + P(math.cos(a), 0, math.sin(a)) * 0.9) * 74, P(math.cos(a), 0.8, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (30, 24, 34), MAN if i % 2 else W.BLUE, "she went across on tiptoe", 446, 1130) for i, a in enumerate([math.tau * j / 12 for j in range(12)])]
    for pts in ([P(-430, 520, -430), P(-600, 400, -600), P(-820, 380, -640), P(-950, 420, -560)], [P(-420, 540, -240), P(-340, 640, -60), P(-220, 760, 120), P(-120, 860, 200)]): tube(w, pts, [36, 32, 28, 20], DRESS, "she went across on tiptoe", 9, 42, lambda t, k: W.BLUE if k % 3 else DRESS)
    tube(w, [P(330, 330, 160), P(560, 460, 170), P(780, 560, 160), P(930, 600, 130), P(1000, 560, 110)], [66, 60, 50, 38, 20], DRESS, "she went across on tiptoe", 12, 46, lambda t, k: W.BLUE if k % 3 else DRESS)
    tube(w, [P(60, -470, -30), P(40, -600, -50), P(20, -760, -40), P(10, -880, -30), P(10, -1000, -30)], [66, 58, 50, 34, 18], DRESS, "she went across on tiptoe", 12, 44, lambda t, k: W.BLUE if t < 0.86 and k % 3 else DRESS)
    for g in (-1, 1): [fill(w, P(-300 + 30 * q, 560 + 20 * q, -170) + P(0.2, 0.5, 0.55) * 34 * m + P(0.5, -0.2, 0) * g * 26 * m, P(0.8, 0.2, -0.5), P(0.3, 0.6, 0.6), (40, 11, 32), W.BLUE if m % 2 else DRESS, "they have got very small wings", 446, 1130) for q in range(2) for m in range(1, 6)]
    for m in range(22):                                                       # her veil
        t = m / 21; [fill(w, P(-560 + 1240 * t, 650 + 150 * math.sin(t * 5) - 90 * t, -380 + 620 * t) + P(0.1, 0, 0.6) * 44 * q + UP * 10 * math.sin(m + q), P(0.2, 1, -0.4), P(1, 0.6 * math.cos(t * 5), 0.5), (41, 11, 64), W.BLUE if q == 0 else DRESS, "they have still got their dresses on", 446, 1130) for q in (-1, 0, 1)]
    n = 0
    for r, (R, c0, k0) in enumerate(((760, 13, 0.92), (560, 9, 0.8))):        # there are hundreds of them
        for i in range(c0):
            a = math.tau * (i + 0.5 * r) / c0 + 0.24; c = P(math.cos(a) * R, -820 + 30 * r, math.sin(a) * R * 0.94)
            if abs(c[0]) < 170 and c[2] < 0: continue
            f = P(-c[0], 0, -c[2]); man(w, c, UP, f, WOOD, k0, ((0.7, 2.0), (0.7, 2.0)), 0.3, part="they come up out of the ground"); m0 = c + UP * 84 * k0
            for q in range(12): b = math.tau * q / 12; v = P(math.cos(b), 0, math.sin(b)); [fill(w, m0 + v * (44 + 40 * s) * k0 - UP * 10 * s * s, UP + v * 0.4 * (s + 0.4), v, ((24 + 22 * s) * k0, 11, 37 * k0), W.BLUE if s else WOOD, "they have still got their dresses on, all of them", 446, 1130) for s in (0, 1)]
    c = P(-20, -850, -640); man(w, c, UP, P(0.5, 0, -0.8), MAN, 1.35, ((1.2, 1.9), (-0.8, 1.6)), 0.9, part="he fell over and he got up again"); c = P(150, -850, -600); man(w, c, UP, P(-0.8, 0, -0.6), DRESS, 1.25, ((1.2, 0.9), (1.0, 1.7)), 0.3, part="she held him up")
    for i in range(110): a = i * W.GOLDEN; r = 850 * math.sqrt((i + 0.5) / 110); p = P(math.cos(a) * r, -900, math.sin(a) * r * 0.75); fill(w, p, UP, X, (88, 24, 88), W.BLUE if i % 6 == 0 else MAN if i % 2 else WOOD, "it is a wood", 446, 1130) if np.linalg.norm(p) < 1115 else None
    ck = P(760, -120, -420)                                                   # and then the clock went four
    disc(ck, P(-0.5, 0, -1), 130, MAN, "and then the clock went four", 40, 20, lambda t: W.BLUE if 0.2 < t < 0.8 else MAN); f = W.unit(P(-0.5, 0, -1)); s = W.unit(np.cross(UP, f)); rod(ck + f * 26, ck + f * 26 + UP * 96, 18, DRESS, "and then the clock went four", 30); rod(ck + f * 26, ck + f * 26 + (-s * 0.86 - UP * 0.5) * 64, 22, DRESS, "and then the clock went four", 30)
    for y in range(1, 7): [fill(w, ck + P(0, -130 - 60 * y, 0) + s * 38 * g, f, UP, (66, 60, 56), W.BLUE if y == 1 or y == 6 else MAN, "and then the clock went four", 446, 1130) for g in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then the clock went four", "she held him up", "he fell over and he got up again", "limb", "they have got very small wings", "they come up out of the ground", "she went across on tiptoe")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-760, 520, -1260], [-200, 160, 0], 76),
    "him": eye([60, -460, -1420], [40, -700, 0], 62),
    "clock": eye([1080, 160, -1060], [200, -240, 0], 84),
}
PARTS = {"nucleus": "Lastoneleft", "membrane": "Dancers", "cytoplasm": ("Petal", "even"), "sky": "Headstones"}
FLORA = [
    {"species": "SpiderLily", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 4), ("Butterfly", "Space", 3), ("Spoonbill", "Time", 3), ("Parasaurolophus", "Mass", 2), ("FlyingFrog", "Time", 3))]
HIVES = []
