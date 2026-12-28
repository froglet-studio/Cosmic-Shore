"""It is a necklace and it was only a lend.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "tenyearsforthat"
SEED = 3309
NAME = "She Should Have Said Something at the Time"
DESCRIPTION = "She thought that she should have been rich. And her husband got them asked to a party, and he had thought that she would be pleased. And she cried, because she had got nothing to put on. So he gave her all of the money that he had saved up to get a gun. And then she had not got any jewels. And he said, wear some flowers, it is winter. And then he said, you have got a rich friend. So she went, and her friend got the box out, and there was one in black satin, all diamonds. And she said, only that. And at the party everybody wanted to know who she was. And she danced until four in the morning. And they had to walk to get a cab, and it was a horrible one. And she got home and she looked in the mirror, and it was not there. And he went back the whole way on his feet. And they found one just the same in a shop, and it was thirty-six thousand francs. And they borrowed it off everybody. And they put it in the box and they never said. And they moved up into the roof, and she did the floors, and she carried the water up. And it took them ten years. And then she saw her friend in the park, and she told her. And her friend said, oh, you poor thing. Mine was only glass."
SUBJECT = "The Necklace by Guy de Maupassant: the borrowed diamond necklace in its black satin box, Mathilde at the ball, ten years of scrubbing floors and carrying water to pay for it, and it was paste"
ORIGIN = {
    "maker": "somebody who makes bottles as well",
    "today": "it is in a cab",
    "needs": "an honest friend",
}
GEMS, NECK, BOX = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def bust(y):                                                              # she had got a very nice neck
        if y > 640: return 168 + 26 * ((y - 640) / 340) ** 2, 150
        if y > 420: t = (640 - y) / 220; return 168 + 440 * t ** 1.7, 150 + 330 * t ** 1.3
        t = (420 - y) / 1040; return 608 - 60 * t - 120 * t ** 3, 480 - 10 * t
    for h in range(25):
        y = 980 - 66 * h; a0, b0 = bust(y); k = max(12, round(math.tau * (a0 + b0) / 2 / 78))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * a0, y, v[2] * b0); n = W.unit(P(v[0] / a0, 0.0014 if 420 < y < 640 else 0, v[2] / b0))
            if v[2] < 0 and math.hypot(p[0], p[1]) < 640: continue
            if np.linalg.norm(p) < 456 or np.linalg.norm(p) > 1100 or y < -620: continue
            fill(w, p, n, UP, (math.tau * (a0 + b0) / 2 / k * 0.93, 13, 61), W.BLUE if (i * 3 + h) % 5 == 0 else NECK, "she had got a very nice neck", 446, 1130)
    def gem(c, n, R, dm):                                                     # it was all diamonds
        n = W.unit(n); a, b = W.tangent_pair(n)
        fill(w, c + n * R * 0.62, n, a, (R * 0.86, 13, R * 0.86), W.BLUE, "it was all diamonds", 446, 1130)
        for j in range(6): q = math.tau * j / 6; v = a * math.cos(q) + b * math.sin(q); fill(w, c + v * R * 0.74 + n * R * 0.34, v * 0.8 + n * 0.62, -a * math.sin(q) + b * math.cos(q), (R * 0.56, 34, R * 0.80), dm if j % 2 else W.BLUE, "it was all diamonds", 446, 1130); fill(w, c + v * R * 0.56 - n * R * 0.22, v - n * 0.9, -a * math.sin(q) + b * math.cos(q), (R * 0.72, 40, R * 0.62), dm, "it was all diamonds", 446, 1130)
    for i in range(23):
        a = math.pi / 2 + math.tau * (i + 0.5) / 23; s = 0.5 - 0.5 * math.sin(a); R = 482 + 20 * s; p = P(math.cos(a) * R, math.sin(a) * R, -470 + 200 * max(0, math.sin(a)) ** 2); gem(p, P(math.cos(a) * 0.3, math.sin(a) * 0.3, -1), 50 + 30 * s, GEMS)
        if i % 2 == 0 and s > 0.12: d = P(math.cos(a), math.sin(a), -0.1); [fill(w, p + d * (76 + 24 * s + 40 * m), -Z, d, (15, 16, 36), W.BLUE, "it was all diamonds", 446, 1130) for m in range(1 + round(2 * s))]; gem(p + d * (112 + 24 * s + 40 * round(2 * s) + 20), P(0, 0, -1) + d * 0.3, 42 + 34 * s, GEMS)
    for g in (-1, 1):                                                         # and it went right round
        for m in range(8): t = m / 7; p = P(g * (430 - 236 * t ** 0.8), 480 + 220 * t, -270 + 60 * t); gem(p, P(g * 0.3, 0.2, -1), 48 - 12 * t, GEMS) if np.linalg.norm(p) > 480 and m > 1 else None
    bx = P(0, -800, -480)                                                     # there was one in black satin
    for i in range(-6, 7):
        for j in range(-3, 4):
            fill(w, bx + P(i * 80, 0, j * 80), UP, X, (75, 34, 75), W.BLUE if abs(i) == 6 or abs(j) == 3 else GEMS if (i + j) % 2 else BOX, "there was one in black satin", 446, 1130) if np.linalg.norm(bx + P(i * 80, 0, j * 80)) < 1100 else None
        for m in range(2): [fill(w, bx + P(i * 80, 34 + 62 * m, z), Z if z > 0 else -Z, UP, (75, 44, 57), BOX, "there was one in black satin", 446, 1130) for z in (-286, 286) if np.linalg.norm(bx + P(i * 80, 34 + 62 * m, z)) < 1105]
    for r in range(4): [fill(w, bx + P(i * 80, 130 + 66 * r, 330 + 34 * r), P(0, 0.4, -1), X, (75, 44, 66), W.BLUE if r == 3 else BOX, "there was one in black satin", 446, 1130) for i in range(-6, 7) if 452 < np.linalg.norm(bx + P(i * 80, 130 + 66 * r, 330 + 34 * r)) < 1100]
    c = P(-760, -640, -360); f = W.unit(P(0.7, 0, -0.7)); s = np.cross(UP, f)   # and she did the floors
    tube(w, [c + UP * 130 - f * 90, c + UP * 170 + f * 40, c + UP * 130 + f * 150], [70, 74, 52], BOX, "and she did the floors", 10, 44, lambda t, k: W.BLUE if k % 5 == 0 else BOX); ball(c + UP * 170 + f * 236, 56, NECK, "and she did the floors", 28, 13, lambda q: W.BLUE if q[1] < 0 else NECK)
    for g in (-1, 1): tube(w, [c + UP * 120 + f * 130 + s * 50 * g, c + UP * 60 + f * 200 + s * 60 * g, c + UP * 10 + f * 260 + s * 40 * g], [22, 20, 18], W.BLUE, "and she did the floors", 6, 40, lambda t, k: W.BLUE); tube(w, [c + UP * 90 - f * 90 + s * 44 * g, c + UP * 24 - f * 60 + s * 46 * g, c + UP * 14 - f * 170 + s * 46 * g], [44, 34, 26], BOX, "and she did the floors", 7, 42, lambda t, k: BOX)
    [fill(w, c + P(90 * i, -26, 90 * j), UP, X, (84, 20, 84), W.BLUE if (i + j) % 2 else NECK, "and she did the floors", 446, 1130) for i in range(-3, 4) for j in range(-3, 4) if np.linalg.norm(c + P(90 * i, -26, 90 * j)) < 1100]
    for g in (0, 1): pl = c + f * (330 - 640 * g) + s * 60; [fill(w, pl + UP * (24 + 44 * h) + P(math.cos(q), 0, math.sin(q)) * (48 + 8 * h), P(math.cos(q), 0, math.sin(q)), UP, (36, 16, 41), W.BLUE if h == 2 else GEMS, "she carried the water up", 446, 1130) for h in range(3) for q in [math.tau * j / 9 for j in range(9)] if np.linalg.norm(pl) < 1070]
    c = P(740, -660, -330); man(w, c, UP, W.unit(P(-0.6, 0, -0.8)), NECK, 1.7, ((0.9, 1.2), (1.3, 0.8)), 0.3, hat=None, part="everybody wanted to know who she was")
    for m in range(8): [fill(w, c + UP * (180 - 26 * m) + P(math.cos(q), 0, math.sin(q)) * (44 + 24 * m), P(math.cos(q), 0.8, math.sin(q)), UP - P(math.cos(q), 0, math.sin(q)) * 0.9, (32 + 12 * m, 16, 33), W.BLUE if (m + j) % 4 == 0 else BOX, "everybody wanted to know who she was", 446, 1130) for j, q in enumerate([math.tau * z / 10 for z in range(10)])]
    c = P(560, -660, 380); man(w, c, UP, W.unit(P(0.5, 0, -0.6)), BOX, 1.6, ((0.6, 0.4), (1.2, 0.5)), 0.4, hat=W.BLUE, part="he went back the whole way on his feet")
    for n in range(12): a = n * 0.5; disc(P(-300 + 60 * n, -700 + 24 * math.sin(a), 470 + 20 * math.cos(a)), P(0.2, 1, -0.4), 34, GEMS, "it was thirty-six thousand francs", 22, 15, lambda t: W.BLUE if t < 0.5 else GEMS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was all diamonds", "there was one in black satin", "she carried the water up", "and she did the floors", "everybody wanted to know who she was", "it was thirty-six thousand francs", "he went back the whole way on his feet", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "floor": eye([-560, -260, -1260], [-420, -520, -200], 80),
    "ball": eye([900, 240, -1060], [260, -160, -100], 82),
    "behind": eye([160, 700, 1020], [0, 200, 0], 90),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Chandeliers", "cytoplasm": ("Spark", "even"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Mass", 2), ("PeacockSpider", "Charge", 4), ("Theraphosa", "Time", 4), ("ViolinBeetle", "Space", 4), ("Macaw", "Time", 3))]
HIVES = []
