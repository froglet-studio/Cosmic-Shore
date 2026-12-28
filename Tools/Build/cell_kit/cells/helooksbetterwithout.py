"""He has got an umbrella up and there are only three of them left.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "helooksbetterwithout"
SEED = 3286
NAME = "Everybody Knows You Do Not Need Them"
DESCRIPTION = "He used to have some. He had ten, like everybody. And they said to him, one day you might not have any at all, and he said, fish. Fiddle. And his auntie gave him some lavender water with pink in it to drink, because she said it was good for them. And she said, he has got to swim across the sea, and he will be all right as long as he keeps his nose warm. So he had a bit of red flannel round his nose. And he had a bell, and if a ship came he rang it, so that they would know. And all of the sailors shouted at him. And he was nearly there. And a great big green porpoise came along and it took the flannel. And he looked down at his feet, and they were completely gone. All ten. And nobody knows who had them. It could have been the crayfish. It could have been the mermaids. And they took him home in a boat, and his auntie made him an egg and some buttercups. And she said, it is a well known fact. You are happier without."
SUBJECT = "The Pobble Who Has No Toes, Edward Lear: swimming the Bristol Channel with scarlet flannel round his nose, ringing a bell, the sea green porpoise, toes lost to crayfish or mermaids, Aunt Jobiska and her runcible cat"
ORIGIN = {
    "maker": "his auntie, who has read about it",
    "today": "he is nearly there",
    "needs": "a bit of red flannel",
}
POBBLE, FLANNEL, PORPOISE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i, v in enumerate(W.fibonacci(330)):                                  # he had to swim across the sea, and he did it on his back
        q = P(v[0] * 560, v[1] * 500 - 10, v[2] * 620 + 60)
        if q[2] < -40 and math.hypot(q[0], q[1] - 30) < 455 or np.linalg.norm(q) < 452: continue
        fill(w, q, P(v[0] / 560, v[1] / 500, v[2] / 620), W.tangent_pair(v)[0], (84, 22, 84), W.BLUE if q[2] < -120 and i % 2 else FLANNEL if math.sin(v[1] * 13) > 0.45 else POBBLE, "he had ten like everybody", 446, 1130)
    h = P(0, 700, 190)                                                        # with a bit of red flannel round his nose
    ball(h, (230, 200, 190), POBBLE, "he will be all right as long as he keeps his nose warm", 56, 18, lambda q: W.BLUE if q[1] < -0.8 else POBBLE)
    for g in (-1, 1): disc(h + P(92 * g, 74, -160), P(0.3 * g, 0.2, -1), 50, W.BLUE, "he will be all right as long as he keeps his nose warm", 24, 14); ball(h + P(84 * g, 66, -186), 20, PORPOISE, "he will be all right as long as he keeps his nose warm", 13, 12); [fill(w, h + P(g * (216 + 22 * m), 60 + 34 * m, 10), -Z, UP + X * g * 0.6, (66 - 14 * m, 26, 44), POBBLE if m < 2 else W.BLUE, "he had ten like everybody", 446, 1130) for m in range(3)]
    ns = [h + P(0, 0, -180), h + P(-20, -10, -310), h + P(-50, -60, -410), h + P(-60, -130, -460)]; tube(w, ns, [54, 50, 46, 40], FLANNEL, "with a bit of red flannel round his nose", 10, 30, lambda t, k: W.BLUE if k % 4 == 3 else FLANNEL)
    for i in range(9): fill(w, h + P((i - 4) * 28, -92 + 1.4 * (i - 4) ** 2, -176 + 1.2 * (i - 4) ** 2), -Z, X, (18, 16, 26), PORPOISE, "you are happier without", 446, 1130)
    for g in (-1, 1):                                                         # and he looked down at his feet, and they were completely gone, all ten
        f = P(g * 330, -470, -640); n = W.unit(P(-0.10 * g, 0.10, -1)); u = UP
        for i, v in enumerate(W.fibonacci(96)):
            sx = 150 - 34 * v[1] * -1 * 1.0; q = f + P(v[0] * (128 + 34 * v[1]), v[1] * 230, v[2] * 62); arch = v[0] * g < -0.25 and -0.45 < v[1] < 0.35; fill(w, q, P(v[0] / 140, v[1] / 230, v[2] / 62), UP if abs(v[1]) < 0.9 else X, (56, 20, 56), W.BLUE if arch else POBBLE, "he looked down at his feet", 446, 1130)
        for j in range(5):                                                    # this is where they were
            o = f + P(g * (-112 + 56 * j), 266 - 12 * (j - 0.6) ** 2, -10); rr = 40 if j == 0 else 29; [fill(w, o + P(math.cos(b) * rr, math.sin(b) * rr * 1.2, 0), -Z, P(-math.sin(b), math.cos(b), 0), (17, 17, 17), FLANNEL, "they were completely gone", 446, 1130) for b in [math.tau * (k + 0.5) / 7 for k in range(7)]]
        tube(w, [f + P(0, -60, 60), P(g * 470, -520, -300), P(g * 430, -420, 60)], [66, 72, 80], POBBLE, "he looked down at his feet", 10, 50, lambda t, k: W.BLUE if k % 6 == 5 else POBBLE)
    ar = [P(430, 430, 60), P(690, 480, -160), P(760, 640, -240)]; tube(w, ar, [70, 54, 44], POBBLE, "and if a ship came he rang it", 9, 44); bl = ar[2] + P(20, 40, -20)      # he had a bell
    [fill(w, bl + P(math.cos(b) * r, 150 - 40 * m, math.sin(b) * r), P(math.cos(b), 0.3, math.sin(b)), UP, (r * 0.80, 15, 38), W.BLUE if m == 3 else FLANNEL, "and if a ship came he rang it", 446, 1130) for m, r in enumerate((26, 48, 60, 74, 96)) for b in [math.tau * k / 8 for k in range(8)] if np.linalg.norm(bl + P(math.cos(b) * r, 150 - 40 * m, math.sin(b) * r)) < 1110]
    ar = [P(-430, 430, 60), P(-690, 420, -160), P(-700, 560, -280)]; tube(w, ar, [70, 54, 44], POBBLE, "he has got an umbrella up", 9, 44); st = ar[2]; tp = P(-640, 800, -260)
    [fill(w, st + (tp - st) * m / 7, -Z, UP, (16, 16, 36), W.BLUE, "he has got an umbrella up", 446, 1130) for m in range(8)]
    for r in range(4):
        for k in range(8 + 8 * (r > 0)): b = math.tau * k / (8 + 8 * (r > 0)); e = (0.25 + 0.36 * r); v = P(math.cos(b) * math.sin(e), math.cos(e) - 0.55, math.sin(b) * math.sin(e)); q = tp + v * 200 - UP * 10; fill(w, q, P(math.cos(b) * math.sin(e), math.cos(e), math.sin(b) * math.sin(e)), P(math.cos(b) * math.cos(e), -math.sin(e), math.sin(b) * math.cos(e)), (max(26, 72 * math.sin(e) * (1 if r else 1.7)), 14, 66), W.BLUE if r == 3 else (PORPOISE, FLANNEL)[k // (1 + (r > 0)) % 2], "he has got an umbrella up", 446, 1130) if np.linalg.norm(q) < 1105 else None
    pp = [P(560, -300, -740), P(760, -170, -560), P(900, -240, -280), P(930, -440, -20), P(860, -640, 180)]; tube(w, pp, [44, 104, 116, 78, 34], PORPOISE, "a great big green porpoise came along", 14, 46, lambda t, k: W.BLUE if k % 14 in (3, 4) else PORPOISE)    # a great big green porpoise came along
    [fill(w, P(890 + 10 * m, -120 + 40 * m, -330 + 34 * m), X, UP + Z * 0.6, (80 - 24 * m, 24, 46), PORPOISE, "a great big green porpoise came along", 446, 1130) for m in range(3)]; [fill(w, pp[4] + P(-20 * k, 10 + 24 * abs(k), 40 + 14 * k), UP, X * k + Z * 0.7, (52, 18, 70), PORPOISE, "a great big green porpoise came along", 446, 1130) for k in (-1, 1)]; ball(P(640, -160, -690), 17, W.BLUE, "a great big green porpoise came along", 12, 11)
    [fill(w, P(545 - 34 * m, -330 - 26 * math.sin(m * 0.9), -760 + 6 * m), -Z, P(-1, -0.6 * math.cos(m * 0.9), 0), (62, 16, 38), FLANNEL if m % 3 else W.BLUE, "and it took the flannel", 446, 1130) for m in range(5)]
    for h in range(13):                                                       # and all of the sailors shouted at him
        for i in range(27):
            x = (i - 13) * 78; z = (h - 6) * 118 + 80; y = -690 + 44 * math.sin(x * 0.011 + h * 0.8); p = P(x, y, z)
            if np.linalg.norm(p) < 1100: fill(w, p, P(-0.3 * math.cos(x * 0.011 + h * 0.8), 1, 0.3), X, (100, 18, 71), W.BLUE if math.sin(x * 0.011 + h * 0.8) > 0.85 else PORPOISE, "he had to swim across the sea", 446, 1130)
    s = P(-660, -560, -500)
    for i in range(7): x = (i - 3) * 46; [fill(w, s + P(x, 60 * (abs(i - 3) / 3) ** 2 - 40 * math.cos(b), 54 * math.sin(b) * (1.15 - abs(i - 3) / 4)), P(0, -math.cos(b), math.sin(b)), X, (34, 16, 43), FLANNEL if abs(b) < 1 else W.BLUE, "and all of the sailors shouted at him", 446, 1130) for b in (-1.4, -0.6, 0.6, 1.4)]
    for i in (-1, 0, 1): man(w, s + P(80 * i, -10, 0), UP, W.unit(P(0.5, 0.2, 0.6)), (POBBLE, PORPOISE, POBBLE)[i], 0.7, ((2.4, 0.4), (1.5, 0.7)), 0.0, hat=FLANNEL, part="and all of the sailors shouted at him")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "with a bit of red flannel round his nose", "he will be all right as long as he keeps his nose warm", "you are happier without", "they were completely gone", "he looked down at his feet", "and it took the flannel", "a great big green porpoise came along", "and if a ship came he rang it", "he has got an umbrella up", "and all of the sailors shouted at him", "he had ten like everybody")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "feet": eye([60, -240, -1190], [0, -300, 0], 78),
    "face": eye([-420, 860, -920], [0, 480, 0], 84),
    "porpoise": eye([1000, 160, -640], [300, -160, 0], 88),
}
PARTS = {"nucleus": "Hangingten", "membrane": "Fishbones", "cytoplasm": ("Bubbles", "even"), "sky": "Comingdown"}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpinyLobster", "Charge", 4), ("Megaptera", "Space", 2), ("EagleRay", "Mass", 2), ("Gurnard", "Time", 4), ("Lybia", "Time", 4))]
HIVES = []
