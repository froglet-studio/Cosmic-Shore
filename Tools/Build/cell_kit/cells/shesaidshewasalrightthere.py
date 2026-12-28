"""It is a bonfire and somebody is jumping over it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shesaidshewasalrightthere"
SEED = 3351
NAME = "They Were All Holding Hands"
DESCRIPTION = "There was an old man and an old woman and they did not have any children, so they made one out of snow. And it opened its eyes. And she was a girl, and she had blue buttons, and she was ever so good at sewing. And she would not sit near the stove. And she said, no, I am alright here. And then it was the spring, and everybody was happy, and she was not. She went and sat down the well. When it hailed she was pleased, and she was running about in it. And then it was the longest day, and all of the girls came for her, and they said, come on. And they had flowers on their heads. And there was a big fire, and it was what you did, you all held hands and you jumped over it. And they said, are you coming, and she said yes. And they went one after the other, and they were screaming and laughing. And the one in front of her heard a noise behind, and it was a small noise, it went like a kettle. And she looked round. And she still had her hand out. And her hand was wet. And they looked behind the trees, and they shouted, and they thought that it was a joke. And there was one little cloud, and it was going up. And there were two blue buttons, and they were very hot."
SUBJECT = "Snegurochka the Snow Maiden, Russian folk tale and Rimsky-Korsakov opera: the girl made of snow melts into a wisp of steam when she jumps over the midsummer Kupala bonfire with the village girls in flower crowns."
ORIGIN = {
    "maker": "some girls who like a dare",
    "today": "it is the longest day",
    "needs": "to keep still",
}
GIRL, FIRE, SNOW = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for n in range(15):                                                       # there was a big fire
        a = math.tau * n / 15; e = P(math.cos(a), 0, math.sin(a)); s = P(-math.sin(a), 0, math.cos(a)); top = 300 + 260 * ((n * 0.618) % 1); hf = 1 if math.sin(a) > 0.1 else 0.62 if math.sin(a) > -0.35 else 0.28; lift = lambda v, hf=hf: v + UP * ((-640 - v[1]) * (1 - hf))
        pts = [e * 420 - UP * 640, lift(e * 560 + s * 40 - UP * 420), lift(e * 620 - s * 60 - UP * 140), lift(e * 590 + s * 90 + UP * (top * 0.45)), lift(e * 640 - s * 50 + UP * top)]
        tube(w, pts, [70, 84, 66, 38, 12] if hf > 0.3 else [40, 44, 34, 22, 10], FIRE, "there was a big fire", 9, 54, lambda t, k, n=n: W.BLUE if t < 0.12 or (k + n) % 3 == 1 else FIRE)
    for n in range(12): a = math.tau * n / 12 + 0.13; e = P(math.cos(a), 0, math.sin(a)); rod(e * 760 - UP * 730, e * 330 - UP * 560, 54, GIRL if n % 2 else W.BLUE, "logs under it", 62, 5)
    arc = lambda t: P(-860 + 1720 * t, -560 + 1560 * t * (1 - t) - 40, -620 + 120 * math.cos((t - 0.5) * 3))      # you all held hands and you jumped over it
    for n, t in enumerate((0.93, 0.75, 0.57)):
        c = arc(t) - UP * 40; f = W.unit(P(1, 0.5 - t, 0)); man(w, c, W.unit(UP + X * (t - 0.5) * -0.5), f, GIRL, 1.05, ((1.5, 1.4), (-1.4, 1.5)), 1.3, part="you all held hands and you jumped over it"); u = W.unit(UP + X * (t - 0.5) * -0.5)
        for h in range(3): R = 34 + 24 * h; k = 9 + 3 * h; [fill(w, c + u * (104 - 26 * h) + P(math.cos(b), 0, math.sin(b)) * R, P(math.cos(b), 0.6, math.sin(b)), P(-math.sin(b), 0, math.cos(b)), (27, 12, math.tau * R / k * 0.9), W.BLUE if h == 2 else GIRL, "you all held hands and you jumped over it", 446, 1130) for b in [math.tau * z / k for z in range(k)]]
        [fill(w, c + u * 216 + P(math.cos(b), 0, math.sin(b)) * 34, P(math.cos(b), 0.5, math.sin(b)), UP, (19, 12, 24), FIRE if i % 2 else W.BLUE, "they had flowers on their heads", 446, 1130) for i, b in enumerate([math.tau * z / 9 for z in range(9)])]
    c = arc(0.37) - UP * 30; u = W.unit(UP + X * 0.12)                        # and she was made of snow, and she still had her hand out
    ball(c + UP * 186, 46, SNOW, "she was made of snow", 24, 12); ball(c + UP * 92, 66, SNOW, "she was made of snow", 28, 12, lambda q: W.BLUE if q[2] < -0.93 else SNOW, lambda q: q[1] > -0.35 or q[0] * 3 % 1 > 0.5); rod(c + P(50, 122, 0), c + P(196, 150, 0), 22, SNOW, "she was made of snow", 30); rod(c + P(-50, 120, 0), c + P(-120, 176, 20), 20, SNOW, "she was made of snow", 28)
    for g in (0, 1): fill(w, c + P(8, 112 - 36 * g, -84), -Z, UP, (18, 14, 18), GIRL, "two blue buttons", 446, 1130); fill(w, c + P(16 - 30 * g, 194, -54), -Z, UP, (11, 12, 13), GIRL, "two blue buttons", 446, 1130)
    for m in range(26): t = m / 25; p = c + P(-60 - 250 * t + 60 * math.sin(t * 8), -10 + 860 * t, 40 * math.cos(t * 7) + 100 * t); [fill(w, p + P(math.cos(b), 0.3 * math.sin(b), math.sin(b)) * (26 + 70 * t) , P(math.cos(b), 0, math.sin(b)), UP + P(-math.sin(b), 0, math.cos(b)), (26, 11, 42), W.BLUE if (i + m) % 3 == 0 else SNOW, "one little cloud and it was going up", 446, 1130) for i, b in enumerate([math.tau * z / 5 + m * 0.5 for z in range(5)])]
    c = arc(0.10) - UP * 60; man(w, c, UP, P(1, 0, 0), GIRL, 1.15, ((1.2, 0.6), (0.3, 0.2)), 0.9, part="you all held hands and you jumped over it")
    for n in range(9): a = math.radians(200 + 17.5 * n + (0 if n < 5 else 20)); c = P(math.cos(a) * 850, -800, 760 * abs(math.sin(a)) * 0.9); man(w, c, UP, P(-c[0], 0, -c[2]), GIRL if n % 2 else SNOW, 1.35, ((1.4, 1.9), (-1.4, 1.9)), 0.2, part="everybody was happy") if np.linalg.norm(c) < 1080 else None
    for i in range(210): a = i * W.GOLDEN; r = 840 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, -822 - 40 * (r / 840) ** 2, math.sin(a) * r * 0.9); fill(w, p, UP + P(0.3 * math.sin(i), 0, 0.3 * math.cos(i * 2)), X, (78, 18, 84), SNOW if i % 2 else GIRL, "it was the longest day", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was made of snow", "two blue buttons", "limb", "you all held hands and you jumped over it", "they had flowers on their heads", "one little cloud and it was going up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-200, -40, -1500], [-160, -260, 0], 58),
    "side": eye([1080, 60, -1040], [60, -200, 0], 82),
    "above": eye([-620, 700, -1080], [0, -120, 0], 84),
}
PARTS = {"nucleus": "Campfires", "membrane": "Pines", "cytoplasm": ("Match", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Time", 4), ("Cicada", "Charge", 4), ("Butterfly", "Space", 3), ("Spoonbill", "Mass", 3), ("Zebra", "Space", 2))]
HIVES = []
