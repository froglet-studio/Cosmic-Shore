"""It is a raft and there is only one of him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehopednobodywouldbreakit"
SEED = 3385
NAME = "He Made a Hook Out of the Torch"
DESCRIPTION = "It was in the war and the ship went down in two minutes. And he could not swim, not really. And he found a raft, and it was about as big as a kitchen table, and there were some biscuits on it, and some water, and a torch. And he thought, I will have two biscuits a day. And after a month there were not any. So he took the spring out of the torch and he made a hook. And he undid a bit of the rope and that was the line. And he got a nail out with his teeth. And he caught a fish, and he cut it up with the biscuit tin, and he hung it up to dry, like washing. And he had the top off his life jacket to catch the rain. And a ship came, and it looked at him, and it went away again. And an aeroplane came. And then there was a storm and all of his fish was gone and the water was salty. So he caught a bird. And then there were sharks, because of the bird. So he caught a shark. And he put a knot in his rope for every day, and then he stopped that and he only did the full moons. And then the water went a different colour. It was brown, and there was weed in it. And it was a river. And there was a man in a little boat with his wife. And it was a hundred and thirty three days. And he walked off it. And they said, that is a record. And he said, I hope that nobody ever has to break it."
SUBJECT = "Poon Lim, Chinese steward who survived 133 days alone on a wooden raft in the South Atlantic after the SS Benlomond was torpedoed in 1942, picked up off Brazil."
ORIGIN = {
    "maker": "somebody who was only on the boat to do the breakfasts",
    "today": "it is a hundred and one, or a hundred and two",
    "needs": "rain, but not that much",
}
WAVE, SHARK, RAFT = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for s in range(9):                                                        # it was a very big sea and there was only one of him
        z = -430 + 108 * s; q0 = (s - 4) / 4; sw = 1 - 0.30 * q0 * q0
        for m in range(26):
            t = m / 25; a = math.radians(-118 + 235 * t); R = (600 + 90 * (1 - t)) * sw + 40; p = P(math.cos(a) * R + 10, math.sin(a) * R - 20, z * (1 - 0.25 * t)); v = P(math.cos(a), math.sin(a), 0)
            fill(w, p, v + Z * 0.25 * q0, P(-v[1], v[0], 0), (102, 26 - 14 * t, 100), W.BLUE if m > 23 or (m + s) % 7 == 0 else WAVE, "and then there was a storm", 446, 1130)
        for q in range(4): a = math.radians(119 + 5 * q); p = P(math.cos(a), math.sin(a), 0) * (600 * sw + 46) + P(-30 * q, -34 * q * q * 0.5 + 40 * math.sin(s * 2 + q), z * 0.75 + 30 * math.sin(q * 3 + s)); fill(w, p, P(math.cos(s + q), math.sin(q * 2), -0.5), P(math.sin(s), math.cos(q), 0.3), (44, 14, 44), W.BLUE, "and then there was a storm", 446, 1130)
    rf = P(-330, -560, -500); u = W.unit(P(0.26, 1, 0.05)); e = W.unit(P(1, -0.26, 0)); s0 = np.cross(e, u)      # it was about as big as a kitchen table
    for x in range(-4, 5): [fill(w, rf + e * 56 * x + s0 * 58 * z, u, s0, (52, 30, 54), W.BLUE if x in (-4, 4) and z % 2 else RAFT, "as big as a kitchen table", 446, 1130) for z in range(-3, 4)]
    for x in (-3, 0, 3): [fill(w, rf - u * 40 + e * 56 * x + s0 * 76 * z, u, s0, (60, 44, 72), RAFT, "as big as a kitchen table", 446, 1130) for z in range(-2, 3)]
    for x, z in ((-4, -3), (4, -3), (-4, 3), (4, 3)): rod(rf + e * 56 * x + s0 * 58 * z, rf + e * 56 * x + s0 * 58 * z + u * 230, 20, RAFT, "as big as a kitchen table", 46)
    [fill(w, rf + u * (244 - 30 * math.cos(x * 0.45) + 26) + e * 56 * x + s0 * 60 * z, u, e, (56, 12, 53), W.BLUE if (x + z) % 2 else SHARK, "the top off his life jacket", 446, 1130) for x in range(-3, 5) for z in range(0, 4)]
    [fill(w, rf + e * (-200 + 58 * q) + u * (176 - 30 * (r > 0) - 28 * r) - s0 * 176, s0, u, (30 - 9 * r, 11, 30), W.BLUE if r == 1 else SHARK, "he hung it up like washing", 446, 1130) for q in range(8) for r in range(3)]; rod(rf + e * -224 + u * 200 - s0 * 176, rf + e * 224 + u * 200 - s0 * 176, 9, W.BLUE, "he hung it up like washing", 50)
    man(w, rf + e * 90 + u * 18 - s0 * 40, u, P(0.8, 0, -0.6), WAVE, 1.5, ((1.0, 1.1), (0.8, 0.6)), 0.2, part="there is only one of him"); ln = rf + e * 210 + u * 200 - s0 * 90; pts = [ln, ln + P(140, -140, -40), ln + P(210, -330, -30)]; tube(w, pts, [7, 7, 7], W.BLUE, "he made a hook out of the torch", 3, 40); [fill(w, pts[-1] + P(-30 * math.sin(q), -34 + 34 * math.cos(q), 0), -Z, P(-math.cos(q), -math.sin(q), 0), (16, 15, 26), RAFT, "he made a hook out of the torch", 446, 1130) for q in [0.5 * z for z in range(9)]]
    def shark(c, f, k):                                                       # and then there were sharks because of the bird
        f = W.unit(f); s = W.unit(np.cross(UP, f)); up = np.cross(f, s); B = [c - f * 230 * k + s * 50 * k, c - f * 110 * k, c + f * 40 * k, c + f * 170 * k, c + f * 250 * k]; tube(w, B, [16 * k, 52 * k, 76 * k, 58 * k, 18 * k], SHARK, "then there were sharks", 11, 42 * k, lambda t, q: W.BLUE if up @ up and q in (4, 5, 6) else SHARK)
        for m in range(3): fill(w, c + up * (78 + 34 * m) * k - f * (10 + 24 * m) * k, s, up - f * 0.5, ((84 - 24 * m) * k, 13, 37 * k), SHARK, "then there were sharks", 446, 1130); [fill(w, c - f * (240 + 20 * m) * k + s * 50 * k + up * g * (28 + 34 * m) * k, s, up * g - f * 0.6, ((42 - 8 * m) * k, 12, 37 * k), W.BLUE if m == 2 else SHARK, "then there were sharks", 446, 1130) for g in (-1, 1)]; [fill(w, c + f * (50 - 24 * m) * k + s * g * (82 + 40 * m) * k - up * 26 * k, up, s * g - f * 0.6, ((60 - 14 * m) * k, 12, 42 * k), SHARK, "then there were sharks", 446, 1130) for g in (-1, 1)]
        [ball(c + f * 176 * k + s * g * 44 * k + up * 20 * k, 11 * k, RAFT, "then there were sharks", 12, 10) for g in (-1, 1)]
    shark(P(300, -800, -560), P(-1, 0.10, -0.25), 1.25); shark(P(-780, -700, -80), P(0.35, 0.1, -1), 1.1); shark(P(80, -890, 320), P(1, 0, 0.3), 1.1); shark(P(620, -840, -60), P(-0.2, 0.1, -1), 1.0)
    for g in (-1, 1): c = P(-560, 470, -470); [fill(w, c + P(g * 44 * m, 34 * math.sin(m * 0.7) + 8, 10 * m), UP, X * g + UP * 0.3 * math.cos(m * 0.7), (54 - 8 * m, 12, 41), W.BLUE if m > 3 else RAFT, "so he caught a bird", 446, 1130) for m in range(1, 6)]
    ball(P(-560, 474, -470), (40, 34, 74), RAFT, "so he caught a bird", 24, 12)
    for x in range(-11, 12): [fill(w, P(x * 84, -930 + 60 * math.sin(x * 0.55 + z * 0.35), z * 84), P(-0.6 * math.cos(x * 0.55 + z * 0.35), 1, -0.2), P(0.3, 0, 1), (79, 20, 79), W.BLUE if (x * 2 + z) % 5 == 0 else WAVE, "and the water went a different colour", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(x * 84, -930, z * 84)) < 1080]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is only one of him", "he made a hook out of the torch", "he hung it up like washing", "limb", "then there were sharks", "so he caught a bird", "as big as a kitchen table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "raft": eye([-420, -260, -1560], [-160, -520, 0], 60),
    "sharks": eye([1040, -420, -1160], [60, -520, 0], 82),
    "above": eye([-860, 560, -1080], [0, -60, 0], 84),
}
PARTS = {"nucleus": "Moon", "membrane": "Breakers", "cytoplasm": ("Minnow", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3))]
HIVES = []
