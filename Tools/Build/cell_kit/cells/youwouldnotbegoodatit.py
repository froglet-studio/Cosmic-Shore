"""It is a fence and there is a queue.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youwouldnotbegoodatit"
SEED = 3352
NAME = "It Is Not Every Day You Get to Do One"
DESCRIPTION = "He had been bad, so he had to paint the fence. And it was a Saturday, and it was thirty yards long, and it was taller than he was. And he did one bit, and he looked at the bit that he had done, and he looked at the rest of it, and he sat down on a box. And then his friend came past being a steamboat, and he had an apple. And he said, you have got to work, have you. And he did not say anything. He did a bit, and he stood back, and he put his head on one side, and he did a bit more. And his friend stopped being a steamboat. And he said, can I have a go. And he said, no, I do not think so, it has got to be done very careful, there is not one boy in a thousand who could do it. And he said, I will give you some of my apple. I will give you all of it. And there was another one behind him, and he had a kite. And there was one with a dead rat and a string to swing it on. And by the afternoon he had got twelve marbles, and a key that did not open anything, and a tin soldier, and a cat with one eye, and the handle of a knife. And the fence had been done three times. And it would have been four, but they ran out of paint."
SUBJECT = "Tom Sawyer whitewashing Aunt Polly's fence, Mark Twain: the bucket of whitewash and long brush, the boys who pay to paint, apple core, kite, marbles, dead rat on a string, one eyed kitten, brass doorknob."
ORIGIN = {
    "maker": "a boy who has been bad",
    "today": "it is a Saturday",
    "needs": "a lot more paint",
}
FENCE, BOY, BUCKET = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for h in range(7):                                                        # it is a bucket and it is full
        R = 470 + 24 * h; y = -500 + 84 * h; k = 32; 
        for i in range(k): a = math.tau * i / k; e = P(math.cos(a), 0, math.sin(a)); fill(w, e * R + UP * y, e - UP * 0.28, UP + e * 0.28, (math.tau * R / k * 0.9, 22, 80), BUCKET if h not in (1, 5) else W.BLUE, "a bucket", 446, 1130)
    for r in range(5): k = 5 + 6 * r; [fill(w, P(math.cos(a) * 92 * r, -560, math.sin(a) * 92 * r), UP, P(math.cos(a), 0, math.sin(a)), (86, 24, 88), BUCKET, "a bucket", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    for i in range(27): a = math.pi * i / 26; v = P(math.cos(a), math.sin(a) * 0.86, 0); p = v * 660 + UP * 40; fill(w, p, v, P(-math.sin(a), math.cos(a) * 0.86, 0), (40, 34, 74), W.BLUE if 10 < i < 16 else BUCKET, "a bucket", 446, 1130)
    for g, L in ((-0.9, 5), (-0.35, 9), (0.4, 6), (0.75, 11), (2.4, 7)):      # and it went down the side
        a = -math.pi / 2 + g; e = P(math.cos(a), 0, math.sin(a)); [fill(w, e * (652 - 14 * m) + UP * (10 - 50 * m), e, UP, (64 - 3 * m, 15, 46), W.BLUE, "it ran down the side", 446, 1130) for m in range(L)]
    d = W.unit(P(0.62, 0.7, -0.34)); b0 = P(330, 330, -330)                   # a very long brush
    rod(b0 + d * 190, b0 + d * 720, 40, FENCE, "a brush", 60, 6); s = W.unit(np.cross(d, Z)); q = np.cross(d, s)
    for x in range(-3, 4): [fill(w, b0 + d * (150 - 56 * m) + s * x * 40 * (1 + 0.05 * m) + q * z * 44, q * z, d, (37, 30, 53), BUCKET if m == 0 else W.BLUE if m > 2 else BOY, "a brush", 446, 1130) for z in (-1, 1) for m in range(5)]
    for i in range(-10, 11):                                                  # it was thirty yards long and it was taller than he was
        a = math.radians(90 + 11.5 * i); e = P(math.cos(a), 0, math.sin(a)); s = P(-math.sin(a), 0, math.cos(a)); R = 850
        for m in range(11):
            p = e * R + UP * (-690 + 74 * m); done = i < -1 or (i < 2 and m > 5 - i)
            if np.linalg.norm(p) < 1112: fill(w, p, -e, UP, (148 if m < 10 else 70, 28, 70), W.BLUE if done and (i + m) % 3 else FENCE, "it was thirty yards long", 446, 1130)
        [fill(w, e * (R + 38) + UP * y, e, s, (40, 26, 164), FENCE, "it was thirty yards long", 446, 1130) for y in (-560, -300)]
    yard = -792
    k0 = 1.9; c = P(-500, yard, -540); sit(w, c + UP * 90, P(0.9, 0, -0.3), BOY, k0 * 0.85, ((-0.2, 2.4), (0.9, 0.6)), "he sat down on a box"); [fill(w, c + P(dx * 58, 24, dz * 58), P(dx, 0.4, dz), UP, (54, 30, 62), FENCE, "he sat down on a box", 446, 1130) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]; disc(c + UP * (90 + 124 * k0 * 0.85 + 60), UP + X * 0.2, 104, FENCE, "he sat down on a box", 32, 11, lambda t: W.BLUE if t < 0.4 else FENCE)
    for n in range(6):                                                        # and there was another one behind him
        a = math.radians(-78 + 21 * n); c = P(math.cos(a) * 800, yard, math.sin(a) * 760); c = c * min(1, 1075 / np.linalg.norm(c)); f = W.unit(P(-math.sin(a) * -1, 0, -math.cos(a))); man(w, c, UP, f, (BOY, BUCKET)[n % 2], 1.35 - 0.05 * n, ((1.6, 0.9), (0.3, 0.2)), 0.4, part="there was another one behind him"); h = c + UP * 165 + f * 96
        if n == 0: ball(h, 40, FENCE, "what they gave him", 24, 12, lambda q: W.BLUE if q[0] < -0.5 else FENCE)
        if n == 1: kt = c + P(120, 430, 60); [fill(w, kt + X * x * 40 + UP * y * 40, -Z, UP + X, (37, 11, 37), FENCE if (x + y) % 2 else W.BLUE, "what they gave him", 446, 1130) for x in range(-2, 3) for y in range(-2, 3) if abs(x) + abs(y) < 3]; rod(h, kt - UP * 90, 11, W.BLUE, "what they gave him", 36)
        if n == 2: rod(h, h - UP * 50, 11, W.BLUE, "what they gave him", 25); ball(h - UP * 78, (22, 34, 20), BUCKET, "what they gave him", 17, 11)
        if n == 3: ball(h, 30, FENCE, "what they gave him", 20, 11); [fill(w, h + P(0, 36, 16 * g), P(0, 1, 0), X, (13, 18, 13), FENCE, "what they gave him", 446, 1130) for g in (-1, 1)]
    for i in range(170): a = i * W.GOLDEN; r = 830 * math.sqrt((i + 0.5) / 170); p = P(math.cos(a) * r, yard - 24, math.sin(a) * r * 0.95); fill(w, p, UP + P(0.25 * math.sin(i * 3), 0, 0.25 * math.cos(i * 2)), X, (72, 18, 78), W.BLUE if i % 5 == 0 else BOY if i % 3 else BUCKET, "it was a Saturday", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i in range(12): p = P(-300 + 38 * i * math.cos(i), yard + 22, -690 + 22 * math.sin(i * 4) * 3); ball(p, 17, (FENCE, W.BLUE, BUCKET)[i % 3], "twelve marbles", 13, 11)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he sat down on a box", "what they gave him", "there was another one behind him", "limb", "twelve marbles", "it ran down the side", "a brush")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queue": eye([420, -340, -1480], [200, -560, 0], 68),
    "fence": eye([-1040, 260, -980], [0, -260, 0], 86),
    "above": eye([300, 760, -1040], [0, 0, 0], 84),
}
PARTS = {"nucleus": "Suds", "membrane": "Fourseasons", "cytoplasm": ("Apple", "even"), "sky": "Cloudtops"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 3), ("Bee", "Mass", 4), ("Swift", "Space", 3))]
HIVES = []
