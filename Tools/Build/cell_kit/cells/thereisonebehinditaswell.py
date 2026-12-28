"""It is a chair and there are two people hiding in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thereisonebehinditaswell"
SEED = 3307
NAME = "He Jumped Out of the Window onto the Carnations"
DESCRIPTION = "They are getting married today and he is on the floor with a ruler, and he is seeing if the bed will fit. And she is trying a hat on. And there is a boy who loves everybody. He loves the maid and the countess and the gardener's girl, all of them, he can not help it. And he came in to say so, and then the count was coming, so he got behind the chair. And the count sat down in it, and he said some things that he should not. And then somebody else was coming, so the count got behind the chair. And the boy went round the front and he got in it, and she put a frock over him. And then the count got so cross that he came out. And he said, I found that boy yesterday, he was under a tablecloth, I just lifted it up, like this. And he lifted it up. And later on the boy got shut in a cupboard, and he jumped out of the window. And the gardener came in with a pot, and he said, somebody has landed on my carnations. And it went on like that all day. And there was a pin. And in the garden in the dark they had all got each other's coats on. And the count went down on his knees in front of everybody. And he said sorry. And she said, all right then."
SUBJECT = "The Marriage of Figaro by Mozart: Cherubino the page hiding in the armchair under a dress with the Count behind it, Figaro measuring for the bed, the jump from the window onto the carnations"
ORIGIN = {
    "maker": "an upholsterer, for sitting on",
    "today": "the count is behind it",
    "needs": "a bigger house",
}
CHAIR, WALLS, FROCK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    pad = lambda p, n, u, s, dm=None, part="it is a chair": fill(w, p, n, u, s, dm if dm is not None else CHAIR, part, 446, 1130)
    for i in range(-6, 7):                                                    # it is a chair and there are two people hiding in it
        x = i * 82; top = 640 + 130 * math.cos(x / 540 * 1.5)
        for r in range(17):
            y = -400 + 66 * r
            if y > top or abs(x) > 520 + 60 * math.sin((y + 400) / 1040 * 3.0): continue
            z = 470 + 60 * (y / 640) - 46 * math.cos(x / 520 * 1.4); bt = (i % 2 == 0) == (r % 2 == 0) and abs(i) < 6 and y < top - 80
            pad(P(x, y, z), P(-0.2 * math.sin(i * math.pi / 2), 0, -1), UP, (77, 30, 61), W.BLUE if bt and (i + 2 * r) % 4 == 0 else CHAIR)
            if (i + r) % 2 == 0: pad(P(x, y, z + 74), Z, UP, (77, 16, 61), WALLS)
        t = i / 6; pad(P(x, top + 40, 500), UP + X * 0.5 * t, Z, (84, 40, 120), W.BLUE if i % 3 == 0 else FROCK, "it has got gold all round it")
    for i in range(-6, 7):
        for j in range(8): x = i * 78; z = -470 + 116 * j; p = P(x, -500 + 26 * math.cos(x / 460 * 1.4) * math.sin((j + 0.5) / 8 * math.pi), z); pad(p, UP, X, (73, 36, 109), W.BLUE if (i * 2 + j) % 9 == 0 else CHAIR) if np.linalg.norm(p) > 456 else None
        pad(P(i * 78, -575, -520), -Z, UP, (73, 30, 92), FROCK if i % 3 else W.BLUE, "it has got gold all round it"); pad(P(i * 78, -575 , 470), Z, UP, (73, 24, 92), CHAIR)
    for g in (-1, 1):
        for j in range(8):
            z = -480 + 116 * j
            for a in [math.pi * q / 5 for q in range(6)]: p = P(g * 590 + math.cos(a) * 76, -150 + math.sin(a) * 76, z); pad(p, P(math.cos(a), math.sin(a), 0), Z, (46, 26, 109), W.BLUE if j % 4 == 0 and a > 1 else CHAIR)
            for r in range(6): pad(P(g * (656), -190 - 66 * r, z), X * g, UP, (109, 24, 61), W.BLUE if (r + j) % 6 == 0 else CHAIR); pad(P(g * 540, -190 - 66 * r, z), -X * g, UP, (109, 16, 61), WALLS if (r + j) % 2 else CHAIR) if r < 4 else None
        disc(P(g * 590, -150, -546), -Z, 88, FROCK, "it has got gold all round it", 28, 26, lambda t: W.BLUE if 0.3 < t < 0.7 else FROCK)
        for r in range(6): pad(P(g * 590, -270 - 60 * r, -540), -Z, UP, (92 - 6 * r, 30, 56), FROCK if r % 2 else W.BLUE, "it has got gold all round it")
        for z in (-470, 420): tube(w, [P(g * 560, -620, z), P(g * 610, -700, z - 40), P(g * 570, -800, z - 10), P(g * 620, -880, z - 60)], [54, 46, 30, 42], FROCK, "it has got gold all round it", 8, 40, lambda t, k: W.BLUE if k % 4 == 0 else FROCK)
    for i in range(-9, 10):                                                   # and she put a frock over him
        t = i / 9; a = -math.pi / 2 + t * 1.05
        for m in range(8):
            R = 474 + 15 * m + 26 * math.sin(i * 1.7) * m / 7; y = 330 - 92 * m; v = P(math.cos(a), 0, math.sin(a)); p = v * R + UP * y * 1.0
            if abs(t) < 0.42 + 0.05 * m and m < 7 and abs(t) < 0.5: continue
            if np.linalg.norm(p) > 452 and p[1] > -430: pad(p, v + P(-v[2], 0, v[0]) * 0.5 * math.cos(i * 1.7), UP, (58 + 3 * m, 15, 86), W.BLUE if (i + 2 * m) % 7 == 0 else FROCK, "she put a frock over him")
    for m in range(14): t = m / 13; a = math.pi * (0.12 + 0.76 * t); p = P(math.cos(a) * 480, math.sin(a) * 480, -240); [pad(p + Z * 74 * q, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (68, 15, 76), W.BLUE if (m + q) % 5 == 0 else FROCK, "she put a frock over him") for q in range(-1, 3)]
    hp = P(-60, 560, -330); disc(hp, W.unit(P(-0.15, 0.6, -0.8)), 190, WALLS, "she is trying a hat on", 42, 14, lambda t: W.BLUE if 0.5 < t < 0.75 else WALLS); [pad(hp + P(-14, 46 + 0 * m, -60) + P(20 + 30 * m, 40 + 30 * m, 6 * m), -Z, P(1, 1 - 0.3 * m, 0), (54 - 5 * m, 14, 42), W.BLUE if m % 2 else FROCK, "she is trying a hat on") for m in range(6)]
    for g in (-1, 1):                                                         # he thought that nobody could see his boots
        c = P(160 * g, -440, -590); tube(w, [c + UP * 10, c + P(10 * g, -110, -40), c + P(16 * g, -240, -30)], [44, 40, 42], WALLS, "you can see his boots", 9, 40, lambda t, k: W.BLUE if t < 0.2 else WALLS); [pad(c + P(16 * g, -280, -60 - 34 * m), UP, Z, (76 - 14 * m, 44 - 8 * m, 40), WALLS if m else W.BLUE, "you can see his boots") for m in range(3)]
    c = P(-210, 330, 640); man(w, c, UP, W.unit(P(0.2, 0, -1)), FROCK, 2.0, ((0.9, 0.9), (0.9, 0.9)), 0.0, hat=None, part="so the count got behind the chair") if np.linalg.norm(c + UP * 460) < 1120 else None
    c = P(830, -700, -340); man(w, c, UP, W.unit(P(-0.9, 0, -0.4)), WALLS, 1.7, ((1.7, -0.4), (1.4, -0.7)), 0.1, hat=W.BLUE, part="he was seeing if the bed would fit"); [pad(c + P(-60 - 62 * m, 0, -90), UP, X, (30, 16, 57), W.BLUE if m % 2 else FROCK, "he was seeing if the bed would fit") for m in range(9)]
    c = P(-840, -700, -330); man(w, c, UP, W.unit(P(0.8, 0, -0.6)), WALLS, 1.55, ((1.5, 0.2), (1.3, 0.2)), 0.1, hat=FROCK, part="somebody has landed on my carnations"); pt = c + P(90, 160, -110)
    for h in range(4): [pad(pt + UP * 34 * h + P(math.cos(a), 0, math.sin(a)) * (46 + 9 * h), P(math.cos(a), -0.2, math.sin(a)), UP, (34, 14, 31), CHAIR if h < 3 else W.BLUE, "somebody has landed on my carnations") for a in [math.tau * j / 9 for j in range(9)]]
    for n in range(7): a = n * 2.4; q = pt + P(math.cos(a) * 34, 170 + 20 * (n % 3), math.sin(a) * 34); [fill(w, q + v * 26, v, W.tangent_pair(v)[0], (28, 13, 28), FROCK if j % 3 else W.BLUE, "somebody has landed on my carnations", 446, 1130) for j, v in enumerate(W.fibonacci(9))]
    for i in range(-5, 6):                                                    # and he measured the floor
        for j in range(-5, 6): p = P(i * 150, -930, j * 150); pad(p, UP, X + Z, (100, 20, 100), W.BLUE if (i + j) % 2 else WALLS, "he is on the floor with a ruler") if np.linalg.norm(p) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "so the count got behind the chair", "she is trying a hat on", "somebody has landed on my carnations", "he was seeing if the bed would fit", "you can see his boots", "it has got gold all round it", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "count": eye([-620, 980, -760], [-60, 420, 200], 86),
    "ruler": eye([980, -420, -1040], [320, -420, 0], 82),
    "behind": eye([420, 360, 1180], [-60, 120, 0], 88),
}
PARTS = {"nucleus": "Shears", "membrane": "Orchestra", "cytoplasm": ("Onthestoop", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lacewing", "Charge", 5), ("Butterfly", "Space", 3), ("Colinus", "Time", 4), ("Equus", "Mass", 2), ("Hedgehog", "Mass", 3))]
HIVES = []
