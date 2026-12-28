"""There is a big box at the bottom of the sea and he has got the key.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehasgotitalldownthere"
SEED = 3282
NAME = "Everything You Ever Dropped Off a Boat"
DESCRIPTION = "If you drop something off a boat, it is his. It does not matter if it was an accident. He has got a big box down there, and it goes on for miles, and it is where it all goes. There are anchors and there are spoons. There is somebody's glasses. There are three hundred and one cannons and there is a piano. And there are quite a lot of sailors. They do not mind. It is ever so quiet. And he has got great big round eyes like saucers and three rows of teeth, and horns, and a tail, and blue smoke comes out of his nose. And when there is going to be a storm he goes and sits up in the rigging, just to have a look at what is coming. And nobody knows what his first job was. Some people say that he had a pub, and that you went in for a drink, and you woke up at sea. And he had a big cupboard, and that was where he put you. So it is the same sort of thing really. He has just got a bigger one."
SUBJECT = "Davy Jones's locker: the sailors' devil of the deep with saucer eyes, three rows of teeth, horns and tail, sitting at his great sea chest on the sea bed full of drowned ships, anchors, cannons and lost things"
ORIGIN = {
    "maker": "sailors, who needed somebody to blame",
    "today": "it is all in there",
    "needs": "a bigger box",
}
GOLD, CHEST, DEVIL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def panel(o, u, v, nu, nv, su, sv, dom, part, band):                      # he has got a big box down there
        n = W.unit(np.cross(u, v)); [fill(w, o + u * (i - (nu - 1) / 2) * su + v * (j - (nv - 1) / 2) * sv, n, v, (su * 0.94, 26, sv * 0.94), band(i, j, nu, nv) or dom, part, 446, 1130) for i in range(nu) for j in range(nv)]
    bd = lambda i, j, a, b: GOLD if i in (0, a - 1) or j in (0, b - 1) else W.BLUE if i % 4 == 0 else None
    panel(P(0, -610, -470), X, UP, 17, 5, 74, 70, CHEST, "he has got a big box down there", bd); panel(P(0, -610, 470), X, UP, 17, 5, 74, 70, CHEST, "he has got a big box down there", bd)
    for g in (-1, 1): panel(P(g * 640, -610, 0), Z, UP, 12, 5, 76, 70, CHEST, "he has got a big box down there", bd)
    panel(P(0, -790, 0), X, Z, 16, 11, 78, 78, CHEST, "he has got a big box down there", lambda i, j, a, b: W.BLUE if i % 4 == 0 else None)
    for i in range(18):                                                       # and the lid of it is up
        x = (i - 8.5) * 70
        for j in range(12): b = math.pi * (j / 11); q = P(x, 190 + 250 * math.cos(b) * 1.15, 470 + 250 * math.sin(b)); fill(w, q, P(0, math.cos(b), math.sin(b)), X, (66, 24, 78), GOLD if i in (0, 17) or j in (0, 11) else W.BLUE if i % 4 == 1 else CHEST, "and the lid of it is up", 446, 1130) if np.linalg.norm(q) < 1100 else None
    for r in range(3):                                                        # and three rows of teeth
        for i in range(19 - r): x = (i - (18 - r) / 2) * 64; [fill(w, P(x, y0 + s * (22 + 28 * m), z0 + 34 * r), -Z, UP, (44 - 20 * m, 20, 30), W.BLUE if m or r == 1 else GOLD, "and three rows of teeth", 446, 1130) for y0, z0, s in ((-405, -500 + 40, 1),) for m in range(2)]
    h = P(0, 735, -70)                                                        # great big round eyes like saucers
    ball(h, (250, 200, 170), DEVIL, "he has got great big round eyes like saucers", 52, 18, lambda q: W.BLUE if q[1] > 0.88 else DEVIL)
    for g in (-1, 1):
        for rr, dm in ((100, GOLD), (70, W.BLUE), (30, CHEST)): disc(h + P(112 * g, 40, -200 + (78 - rr) * -0.5), -Z, rr, dm, "he has got great big round eyes like saucers", 24, 14)
        for m in range(8): a = 0.28 * m; fill(w, h + P(g * (190 + 150 * math.sin(a)), 90 + 30 * m, -20 - 14 * m), -Z, UP + X * g * math.cos(a), (70 - 7 * m, 50 - 5 * m, 48), GOLD if m % 2 else W.BLUE, "and horns", 446, 1130)
        ar = [h + P(g * 210, -120, 60), P(g * 640, 400, 60), P(g * 760, 60, -260), P(g * 560, -330, -520)]; tube(w, ar, [84, 78, 64, 52], DEVIL, "it does not matter if it was an accident", 11, 50, lambda t, k: W.BLUE if k % 6 == 0 else DEVIL)
        for j in range(4): d = W.unit(P(-g * (0.25 + 0.3 * j), -0.9 + 0.24 * j, -0.25)); [fill(w, ar[3] + d * (44 + 40 * m), -Z, d, (30 - 6 * m, 26, 39), GOLD if m == 3 else DEVIL, "it does not matter if it was an accident", 446, 1130) for m in range(4)]
        for j in range(3): [fill(w, h + P(g * (30 + 14 * m), -60 + 24 * m + 12 * j, -180 - 30 * m) + X * 16 * math.sin(m + j), -Z, UP, (24 + 7 * m, 16, 30), W.BLUE, "blue smoke comes out of his nose", 446, 1130) for m in range(6)]
    for r in range(3): [fill(w, h + P((i - 5.5 + r % 2 * 0.5) * 27, -84 - 22 * r - 0.9 * (i - 5.5) ** 2 * -1, -176 + 12 * r), -Z, UP, (23, 18, 21), GOLD if r == 1 else W.BLUE, "and three rows of teeth", 446, 1130) for i in range(12)]
    tl = [P(330, -930, 330), P(720, -780, 330), P(930, -420, 160), P(980, 60, -60), P(860, 330, -130)]; tube(w, tl, [70, 58, 46, 34, 22], DEVIL, "and a tail", 9, 46, lambda t, k: W.BLUE if k % 5 == 0 else DEVIL); [fill(w, tl[4] + P(g * 30, 40, 0), -Z, UP + X * g * 0.7, (52, 20, 84), GOLD, "and a tail", 446, 1130) for g in (-1, 1)]
    def anchor(c, u, k, dm):
        s = W.unit(np.cross(u, Z)); [fill(w, c + u * 42 * k * m, -Z, u, (24 * k, 24 * k, 40 * k), dm, "there are anchors and there are spoons", 446, 1130) for m in range(-3, 4)]; [fill(w, c + u * (140 * k) + s * 34 * k * m, -Z, s, (22 * k, 24 * k, 32 * k), dm, "there are anchors and there are spoons", 446, 1130) for m in (-2, -1, 1, 2)]; [fill(w, c - u * (120 - 60 * abs(math.sin(b))) * k * 1.0 + (s * math.sin(b) * 110 - u * 20) * k, -Z, s * math.cos(b) + u * math.sin(b), (28 * k, 24 * k, 40 * k), W.BLUE if abs(b) > 1.2 else dm, "there are anchors and there are spoons", 446, 1130) for b in (-1.35, -0.9, -0.45, 0, 0.45, 0.9, 1.35)]
    for i, (x, y, z, k) in enumerate(((-520, -240, -480, 1.25), (510, -170, 560, 1.1), (-820, -640, -140, 1.3), (780, -620, -340, 1.2))): anchor(P(x, y, z), W.unit(P(math.sin(i * 1.9) * 0.6, 1, 0)), k, (GOLD, DEVIL)[i % 2])
    for n in range(7):                                                        # and three hundred and one cannons
        a = -math.pi / 2 + (n - 3) * 0.42; c = P(math.cos(a) * 860, -850 + 90 * (n % 2), math.sin(a) * 640); c = c * min(1, 1010 / np.linalg.norm(c)); d = W.unit(P(math.cos(a), 0.45, math.sin(a) - 0.3)); q1, q2 = W.tangent_pair(d); [fill(w, c + d * (m - 1.5) * 50 + (q1 * math.cos(b) + q2 * math.sin(b)) * (46 - 5 * m), q1 * math.cos(b) + q2 * math.sin(b), d, (40 - 4 * m, 15, 47), GOLD if m == 3 else W.BLUE if m == 1 else (CHEST, DEVIL)[n % 2], "three hundred and one cannons", 446, 1130) for m in range(4) for b in [math.tau * j / 7 for j in range(7)]]
    for n in range(4):                                                        # and quite a lot of sailors, they do not mind
        c = P((-430, -170, 210, 450)[n], (430, 520, 470, 540)[n] - 900 + 60, -560 - 20 * (n % 2)); man(w, c - UP * 250, UP, -Z, (GOLD, CHEST)[n % 2], 1.1, ((2.0, 0.4), (0.7, 0.5)), 0.1, hat=(DEVIL, W.BLUE)[n % 2], part="and there are quite a lot of sailors") if np.linalg.norm(c) < 900 else None
    for n in range(14): v = W.fibonacci(14)[n]; p = P(v[0] * 900, abs(v[1]) * 520 + 60, v[2] * 800 - 60); d = W.unit(P(math.sin(n * 2), 0.8, math.cos(n))); ([fill(w, p + d * 27 * m, -Z, d, (12, 10, 26), GOLD, "there are anchors and there are spoons", 446, 1130) for m in range(4)] + [fill(w, p + d * 130, -Z, d, (46, 16, 60), W.BLUE, "there are anchors and there are spoons", 446, 1130)]) if 520 < np.linalg.norm(p) < 1040 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he has got great big round eyes like saucers", "and three rows of teeth", "blue smoke comes out of his nose", "and horns", "it does not matter if it was an accident", "there are anchors and there are spoons", "and there are quite a lot of sailors", "three hundred and one cannons", "and a tail", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 520, -1100], [0, 460, 0], 84),
    "box": eye([620, 560, -960], [0, -260, 0], 92),
    "back": eye([-760, 260, 860], [0, 0, 0], 94),
}
PARTS = {"nucleus": "Brassdiver", "membrane": "Dinghies", "cytoplasm": ("Coin", "even"), "sky": "Mermaids"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Turtle", "Time", 2), ("Chimaera", "Mass", 4), ("Wobbegong", "Charge", 4), ("Octopus", "Space", 4), ("WhaleShark", "Time", 2))]
HIVES = []
