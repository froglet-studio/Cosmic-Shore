"""It is a dog and it is in somebody's dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedoesnotevenlikehay"
SEED = 3331
NAME = "He Is Not Going to Eat It Though"
DESCRIPTION = "It is hay. It is for the cows. They have been out all day, and they did all the pulling, and it got dark and they came home and they were thinking about it all the way up the lane. And there is a dog in it. He got in it at dinner time because it was warm and it was in the sun. And it has got a dent in it now, that is his shape. And the big one put her nose over the edge and he went for it. And she said, are you having that. And he said, no. And she said, are you going to have it later on. And he said, I am a dog. And she said, so can we. And he showed her all of his teeth. And they stood there. There were three of them and they were each as big as a car, and he was about as big as one of their heads. And they could smell it. And one of them tried round the back. And he can turn round very quickly. And the hen said, somebody should tell the man. And he was hungry as well, he had not had his dinner. It was in the house. It was in a bowl and it was on the step and he could see it from there. And he was not going to go and get it, because then they would have the hay. And that was how it was still, when it got light."
SUBJECT = "The dog in the manger, Aesop's fable: a snarling dog lies on the hay in the cattle trough and will not let the hungry oxen eat, though he cannot eat it himself"
ORIGIN = {
    "maker": "a dog",
    "today": "there is still nobody eating it",
    "needs": "a different dog",
}
COW, HAY, DOG = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    pth = [P(math.sin(a) * 600, -245 + 60 * math.cos(a * 0.5) - 34 * abs(math.sin(a)), -math.cos(a) * 600) for a in [-0.42 + 0.45 * i for i in range(13)]]      # it has got a dent in it that is his shape
    tube(w, pth, [120, 128, 124, 118, 116, 120, 128, 132, 130, 118, 90, 62, 30], DOG, "he got in it because it was warm", 18, 50, lambda t, k: W.BLUE if k % 6 == 0 else DOG)
    f = W.unit(P(-0.72, 0.02, -0.7)); s = W.unit(np.cross(UP, f)); hd = P(-330, -40, -690)
    ball(hd, 122, DOG, "somebody should tell the man", 38, 16)                # he showed her all of his teeth
    tube(w, [hd + f * 90 - UP * 6, hd + f * 170 - UP * 4, hd + f * 250 + UP * 2], [72, 58, 50], DOG, "he showed her all of his teeth", 12, 40, lambda t, k: DOG)
    tube(w, [hd + f * 70 - UP * 84, hd + f * 140 - UP * 112, hd + f * 215 - UP * 124], [44, 40, 34], DOG, "he showed her all of his teeth", 10, 38, lambda t, k: DOG)
    ball(hd + f * 268 + UP * 26, 30, W.BLUE, "he showed her all of his teeth", 20, 12)
    for g in (-1, 1):
        for m in range(6): [fill(w, hd + f * (118 + 30 * m) + s * g * (52 - 4 * m) - UP * (66 - 3 * m if q == 0 else 92 + 4 * m), s * g, UP, (18, 13, 34 if m == 4 else 24), HAY if q == 0 else W.BLUE, "he showed her all of his teeth", 446, 1130) for q in (0, 1)]
        fill(w, hd + (f * 0.84 + s * g * 0.42 + UP * 0.36) * 136, f + s * g * 0.4, s * g + UP * 0.5, (30, 16, 46), HAY, "he showed her all of his teeth", 446, 1130); fill(w, hd + (f * 0.84 + s * g * 0.42 + UP * 0.6) * 142, f, s * g + UP * 0.6, (18, 16, 62), W.BLUE, "he showed her all of his teeth", 446, 1130)
        for m in range(4): fill(w, hd + s * g * (88 + 26 * m) + UP * (96 - 6 * m * m) - f * 20, UP + s * g * 0.6, s * g - UP * 0.2 * m, (76 - 14 * m, 18, 31), W.BLUE if m == 3 else DOG, "somebody should tell the man", 446, 1130)
    for i in range(520):                                                      # it is hay, it is for the cows
        a = i * W.GOLDEN; r = 860 * math.sqrt((i * 0.7549) % 1); y = -400 - 0.00016 * r * r - 90 * ((i * 0.5698) % 1); p = P(math.cos(a) * r, y - (90 if r < 480 else 0), math.sin(a) * r * 0.8)
        d = P(math.cos(i * 2.3), 0.35 * math.sin(i * 1.1), math.sin(i * 2.3)); fill(w, p, UP + P(0.2 * math.sin(i), 0, 0), d, (17, 13, 100), W.BLUE if i % 6 == 0 else HAY, "it is for the cows", 446, 1130) if 470 < np.linalg.norm(p) < 1100 else None
    for g in (-1, 1):                                                         # the trough
        for r in range(4): [fill(w, P(x * 90, -520 - 74 * r, g * (700 - 46 * r)), P(0, -0.5, g), X, (69, 28, 86), W.BLUE if (x + 2 * r) % 5 == 0 else COW, "there is a dog in it", 446, 1130) for x in range(-9, 10) if np.linalg.norm(P(x * 90, -520 - 74 * r, g * (700 - 46 * r))) < 1110]
    for g in (-1, 1): [fill(w, P(g * (850 - 30 * r), -520 - 74 * r, z * 88), P(g, -0.4, 0), Z, (69, 28, 84), W.BLUE if (z + r) % 4 == 0 else COW, "there is a dog in it", 446, 1130) for r in range(4) for z in range(-6, 7) if np.linalg.norm(P(g * (850 - 30 * r), -520 - 74 * r, z * 88)) < 1110]
    for n, (c, f0) in enumerate(((P(760, 250, -330), P(-0.86, -0.28, -0.42)), (P(-820, 330, -60), P(0.8, -0.3, -0.5)), (P(250, 560, -430), P(-0.3, -0.5, -0.8)))):      # they were each as big as a car
        f0 = W.unit(f0); s0 = W.unit(np.cross(UP, f0)); u0 = np.cross(f0, s0)
        tube(w, [c - f0 * 210 + UP * 40, c - f0 * 90 + UP * 16, c, c + f0 * 100, c + f0 * 170], [118, 112, 104, 82, 76], COW, "they could smell it", 16, 46, lambda t, k: W.BLUE if k == 3 else COW)
        disc(c + f0 * 186, f0, 74, W.BLUE, "they could smell it", 30, 16); [fill(w, c + f0 * 200 + s0 * g * 32, f0, u0, (26, 14, 34), HAY, "they could smell it", 446, 1130) for g in (-1, 1)]
        for g in (-1, 1):
            fill(w, c + s0 * g * 98 + u0 * 50 + f0 * 30, s0 * g + f0 * 0.5, f0, (36, 18, 42), W.BLUE, "they could smell it", 446, 1130); fill(w, c + s0 * g * 108 + u0 * 50 + f0 * 38, s0 * g + f0 * 0.5, f0, (20, 18, 22), DOG, "they could smell it", 446, 1130)
            [fill(w, c + s0 * g * (112 + 32 * m) + u0 * (70 - 12 * m) - f0 * 50, f0 + u0, s0 * g - u0 * 0.3, (62 - 10 * m, 14, 34), W.BLUE if m == 2 else COW, "they could smell it", 446, 1130) for m in range(3)]
            tube(w, [c + s0 * g * 60 + u0 * 100 - f0 * 40, c + s0 * g * 130 + u0 * 150 - f0 * 30, c + s0 * g * 140 + u0 * 220 - f0 * 10], [24, 18, 10], HAY, "they could smell it", 7, 34, lambda t, k: HAY)
    c = P(560, -430, -700); ball(c, (54, 46, 40), DOG, "the hen said somebody should", 22, 12); ball(c + P(-44, 58, 0), 26, W.BLUE, "the hen said somebody should", 17, 11); [fill(w, c + P(56 + 18 * m, 20 + 22 * m, 0), Z, P(0.6, 1, 0), (30, 12, 34), DOG, "the hen said somebody should", 446, 1130) for m in range(3)]; fill(w, c + P(-78, 54, 0), UP, X, (13, 12, 24), HAY, "the hen said somebody should", 446, 1130); fill(w, c + P(-44, 92, 0), Z, X, (22, 12, 32), HAY, "the hen said somebody should", 446, 1130)
    st = P(130, -860, -590); disc(st, UP, 92, COW, "it was in a bowl and it was on the step", 34, 18, lambda t: HAY if t < 0.6 else COW)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he showed her all of his teeth", "somebody should tell the man", "the hen said somebody should", "they could smell it", "he got in it because it was warm", "it was in a bowl and it was on the step")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dog": eye([-700, 200, -1500], [-380, -60, -300], 62),
    "cows": eye([160, 60, -1420], [200, 140, 0], 78),
    "above": eye([-300, 860, -1080], [0, -160, 0], 84),
}
PARTS = {"nucleus": "Meetinthemiddle", "membrane": "Pawprints", "cytoplasm": ("Threshing", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.58},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Helix", "Space", 4), ("Babirusa", "Time", 4), ("Monitor", "Charge", 4), ("Lycosa", "Mass", 4))]
HIVES = []
