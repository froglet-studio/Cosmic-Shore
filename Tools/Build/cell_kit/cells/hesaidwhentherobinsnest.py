"""It is a paper wall and there are three holes in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidwhentherobinsnest"
SEED = 3347
NAME = "She Has Not Sat Down Since Yesterday"
DESCRIPTION = "He was a sailor and he had a house on a hill for nine hundred and ninety-nine years, but he could stop whenever he liked. And it was the same with his wife. And she was fifteen. And she did not know that, he had not said it to her. And he went off home and he said, I will be back when the robins nest. And it was three years. And she had asked somebody, do they not nest as often over there. And she had a little boy and he had got yellow hair. And one day there was a gun, in the harbour, and she got the telescope, and it was his ship. It was that one. And she was so happy. And they picked all of the flowers. They did not leave a single one in the garden, and they threw them all over the floor. And she put her wedding things on. And then she made three holes in the paper, one was high up and one was in the middle and one was very low, and they all looked through. And it got dark. And the little boy fell asleep, and then the maid did. And she did not. She just stood there. She did not move at all. And there was somebody humming, a long way off. And it went all the way round to being light. And he did come. He came up the hill and he had got a lady with him. And he had come for the boy."
SUBJECT = "Madame Butterfly by Puccini: Cio-Cio-San keeps vigil all night at the paper shoji screen with three holes in it, watching Nagasaki harbour for Pinkerton's ship, flower petals strewn over the floor"
ORIGIN = {
    "maker": "a marriage broker",
    "today": "it has gone quiet in there",
    "needs": "a robin",
}
FRAME, SHIP, SILK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    hole = lambda x, y: (math.hypot(x, y) < 505) or math.hypot(x + 560, y - 440) < 96 or math.hypot(x - 560, y + 400) < 80      # it is a paper wall
    for i in range(-12, 13):
        for j in range(-8, 9):
            x, y = i * 78, j * 78; z = -30 - 0.00018 * x * x
            if hole(x, y) or np.linalg.norm(P(x, y, z)) > 1080: continue
            fr = i % 4 == 0 or j % 4 == 0; fill(w, P(x, y, z - (16 if fr else 0)), P(0.00036 * x, 0, -1), UP, (74, 14 if fr else 11, 74), (SILK if i % 8 == 4 else FRAME) if fr else W.BLUE, "it is a paper wall", 446, 1130)
    for cx, cy, R, n in ((0, 0, 520, 40), (-560, 440, 112, 14), (560, -400, 96, 12)):      # and it has got three holes in it
        for i in range(n): a = math.tau * i / n; v = P(math.cos(a), math.sin(a), 0); fill(w, P(cx, cy, -60 - 0.00018 * cx * cx) + v * (R + 6 * math.sin(i * 2.7)), P(0, 0, -1) - v * 0.9, v + P(-v[1], v[0], 0) * 0.4 * math.sin(i * 1.9), (math.tau * R / n * 0.8, 11, 46 + 16 * math.sin(i * 3.1)), W.BLUE if i % 3 else SHIP, "three holes in the paper", 446, 1130)
    for x in range(-11, 12):                                                  # and they picked all of the flowers
        for z in range(-9, 9): p = P(x * 82, -850, z * 90 + 40); fill(w, p, UP, X, (78, 18, 86), SHIP if (x // 3 + z // 2) % 2 else W.BLUE, "she did not sit down", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i in range(130): a = i * W.GOLDEN; r = 840 * math.sqrt((i * 0.7549) % 1); p = P(math.cos(a) * r, -822 + 14 * (i % 3), math.sin(a) * r * 0.8 - 60); [fill(w, p + P(math.cos(b), 0, math.sin(b)) * 15, UP + P(math.cos(b), 0, math.sin(b)) * -0.7, P(math.cos(b), 0.3, math.sin(b)), (20, 11, 28), SHIP if i % 3 else W.BLUE, "they picked all of the flowers", 446, 1130) for b in [math.tau * q / 4 + i for q in range(4)][: 2 + i % 3]] if np.linalg.norm(p) < 1090 else None
    c = P(-40, -838, -560); f = P(0, 0, 1); k0 = 2.05                         # she just stood there
    for h in range(9): R = 128 - 11 * h + (24 if h == 0 else 0); y = 24 + 46 * h; k = max(8, round(math.tau * R / 42)); [fill(w, c + P(math.cos(a) * R, y, math.sin(a) * R * 0.75), P(math.cos(a), 0.2, math.sin(a)), UP, (math.tau * R / k * 0.92, 16, 44), SHIP if h in (5, 6) else W.BLUE if (i + h) % 5 == 0 else SILK, "she just stood there", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)])]
    for q in (-1, 0, 1): [fill(w, c + P(34 * q, 268 + 34 * r, -96 - 12 * (1 - abs(q))), P(0, 0, -1), UP, (32, 24, 32), W.BLUE if q == 0 and r == 1 else SHIP, "she just stood there", 446, 1130) for r in range(3)]
    for g in (-1, 1): tube(w, [c + P(g * 60, 372, 0), c + P(g * 128, 300, 20), c + P(g * 120, 220, 60)], [40, 44, 40], SILK, "she just stood there", 9, 38, lambda t, k: W.BLUE if k % 4 == 3 else SILK); [fill(w, c + P(g * (122 + 8 * q), 200 - 40 * m, 40 - 30 * q), P(g, 0, 0), UP, (28, 13, 38), SHIP if m == 3 else W.BLUE if q == 0 else SILK, "she just stood there", 446, 1130) for m in range(4) for q in range(3)]
    hd = c + UP * 462; ball(hd, 52, W.BLUE, "she just stood there", 24, 12, lambda q: FRAME if q[2] < 0.3 else W.BLUE); ball(hd + P(0, 54, -20), 42, FRAME, "she just stood there", 22, 12); [rod(hd + P(g * 20, 60, -30), hd + P(g * 110, 100, -40), 11, SHIP, "she just stood there", 28) for g in (-1, 1)]
    for x, z, dom, k1 in ((-330, -560, FRAME, 1.5), (330, -640, SHIP, 1.0)):   # and then the maid did
        c = P(x, -832, z); sit(w, c, P(0, 0, 1), dom, k1, ((0.5, -0.2), (0.5, -0.2)), "the little boy fell asleep and the maid did"); [fill(w, c + P(math.cos(b), 0, math.sin(b)) * 56 * k1 + UP * 16, P(math.cos(b), 0.6, math.sin(b)), UP, (42 * k1, 13, 44 * k1), W.BLUE if i % 4 == 0 else dom, "the little boy fell asleep and the maid did", 446, 1130) for i, b in enumerate([math.tau * q / 9 for q in range(9)])]
    sh = P(620, 330, 330)                                                     # and it was his ship
    for i in range(-5, 6): t = i / 5; [fill(w, sh + P(i * 58, -40 - 38 * r + 40 * t * t, g * (50 * math.sqrt(1 - 0.85 * t * t) - 8 * r)), P(0, -0.2, g), X, (36, 18, 55), W.BLUE if r == 0 else SHIP, "it was his ship it was that one", 446, 1130) for r in range(3) for g in (-1, 1) if np.linalg.norm(sh + P(i * 58, 0, 0)) < 1080]
    for q in range(2): [fill(w, sh + P(-60 + 110 * q + math.cos(b) * 24, 40 + 44 * m, math.sin(b) * 24), P(math.cos(b), 0, math.sin(b)), UP, (24, 13, 42), W.BLUE if m == 2 else SHIP, "it was his ship it was that one", 446, 1130) for m in range(3) for b in [math.tau * z / 6 for z in range(6)]]
    for m in range(6): ball(sh + P(-90 - 62 * m, 196 + 20 * m, 0), 34 + 5 * m, W.BLUE, "it was his ship it was that one", 28, 12) if np.linalg.norm(sh + P(-90 - 62 * m, 196 + 20 * m, 0)) > 560 else None
    for x in range(-12, 13): [fill(w, P(x * 80, 640 + 34 * r, -120 + 74 * r), P(0, 1, -0.45), X, (80, 34, 76), W.BLUE if x % 4 == 0 else FRAME, "a house on a hill", 446, 1130) for r in range(4) if np.linalg.norm(P(x * 80, 640 + 34 * r, -120 + 74 * r)) < 1085]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "three holes in the paper", "she just stood there", "the little boy fell asleep and the maid did", "limb", "it was his ship it was that one", "they picked all of the flowers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-300, -340, -1480], [-20, -560, 0], 66),
    "ship": eye([900, 360, -1140], [420, 120, 0], 78),
    "above": eye([-560, 620, -1180], [0, -120, 0], 84),
}
PARTS = {"nucleus": "Waterlilies", "membrane": "Halfofitsgone", "cytoplasm": ("Papercrane", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tridacna", "Time", 4), ("Hymenocera", "Space", 4), ("Hammerhead", "Charge", 2), ("Llama", "Mass", 2), ("Badger", "Space", 4))]
HIVES = []
