"""It is a bag and nobody is allowed to look in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycouldseethesmokefromthechimneys"
SEED = 3480
NAME = "They Were Nearly Home and They Thought It Was His Money"
DESCRIPTION = "There was a man who was in charge of all of the winds, and he lived on an island, and it floated. And they stopped there for a month, and he was very nice to them. And when they went he gave him a present. And he had got all of the bad winds, and he had put them in a bag, and it was made out of a whole ox. And he tied it up with a bit of silver string, so that not even a puff would get out. And he left the nice one out, to blow them home. And they went for nine days. And he did not let anybody else steer, and he did not go to sleep, and he did not tell them what was in it. He should have told them. And on the tenth day they could see it. They could see people on the hill, and they had got fires on. And he sat down, just for a minute. And they looked at him. And they looked at the bag. And somebody said, he gets everything, and what have we got. And somebody said, it is gold, I bet you that it is gold. So they undid the string. And they went all the way back again. And they had to go and knock. And the man opened the door, and he said, what, again."
SUBJECT = "The bag of winds given to Odysseus by Aeolus, keeper of the winds, on his floating island Aeolia: an ox-hide tied with a silver cord, opened by the crew within sight of Ithaca, Odyssey book ten, Zephyr."
ORIGIN = {
    "maker": "the man who looks after the winds",
    "today": "somebody has just undone the string",
    "needs": "somebody to sit on it, and quickly",
}
BAG, WINDS, CREW = W.TEAMS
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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    B = np.array([610, 560, 580]); C = P(0, -40, 40)                           # it was made out of a whole ox
    rows(C, B, 78, 17, "it was made out of a whole ox", lambda q, m, i: W.BLUE if (m * 3 + i * 7) % 23 == 0 else CREW if min(np.linalg.norm(q - W.unit(P(*c))) for c in ((0.9, 0.1, -0.3), (-0.8, 0.5, -0.2), (-0.7, -0.6, -0.3), (0.6, -0.7, -0.4), (0.2, 0.3, 0.9), (-0.4, -0.2, 0.9))) < 0.27 else BAG, lambda q: q[1] < 0.86 and not (q[2] < 0 and math.hypot(q[0] * 610, q[1] * 560 - 40) < 442) and np.linalg.norm(C + q * B) > 460)
    for i in range(48): a = math.tau * i / 48; fill(w, P(math.cos(a) * 468, math.sin(a) * 462, -440 + 30 * math.sin(6 * a)), -Z, P(-math.sin(a), math.cos(a), 0), (50, 30, 56), W.BLUE if i % 2 else WINDS, "it was made out of a whole ox", 446, 1130)
    for h in range(4): R = (300, 210, 250, 340)[h]; k = 22; [fill(w, P(math.cos(a) * R * (1 + 0.1 * (i % 2)), 470 + 74 * h, 40 + math.sin(a) * R * (1 + 0.1 * (i % 2))), P(math.cos(a), (0.8, 0, -0.6, -0.8)[h], math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * (-0.8, -0.1, 0.6, 0.9)[h], (R * 6.28 / k * 0.8, 15, 78), W.BLUE if i % 4 == 0 else BAG, "it was made out of a whole ox", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    tube(w, [P(-200, 560, -100), P(-60, 550, -190), P(120, 560, -180), P(330, 470, -330), P(420, 330, -480), P(400, 190, -540)], [15, 15, 15, 14, 13, 9], W.BLUE, "a bit of silver string", 5, 42)
    for n in range(7):                                                        # all of the bad winds
        a0 = math.tau * n / 7 + 0.3; pts = []
        for t in [z / 11 for z in range(12)]: r = 140 + 700 * t ** 1.2; a = a0 + 1.5 * t; pts.append(P(math.cos(a) * r, 760 + 130 * math.sin(2.6 * t) - 380 * t * t, 40 + math.sin(a) * r * 0.9))
        pts = [p if np.linalg.norm(p) < 1030 else p * 1030 / np.linalg.norm(p) for p in pts]; tube(w, pts, [34 + 46 * math.sin(math.pi * z / 12) for z in range(12)], WINDS, "all of the bad winds", 8, 60, lambda t, k, n=n: W.BLUE if (k + int(t * 14) + n) % 4 == 0 else WINDS)
        e = pts[-1]; d_ = W.unit(pts[-1] - pts[-3]); ball(e + d_ * 0, 82, WINDS, "all of the bad winds", 33, 13, lambda q: W.BLUE if q[1] > 0.6 else WINDS); s_ = W.unit(np.cross(UP, d_)); [ball(e + d_ * 72 + UP * 22 + s_ * 32 * g, 16, W.BLUE, "all of the bad winds", 11, 11) for g in (-1, 1)]; tube(w, [e + d_ * 78 - UP * 24, e + d_ * 104 - UP * 26], [22, 18], CREW, "all of the bad winds", 6, 24)
    for x in range(-9, 10):                                                   # they were nearly home
        t = x / 9; hw = 260 * (1 - abs(t) ** 2.4); lift = 210 * abs(t) ** 3
        for m in range(3): [fill(w, P(x * 88, -860 + 66 * m + lift, -120 + g * (hw * (0.6 + 0.2 * m) + 40)), P(0, -0.4, g), X, (62, 18, 84), W.BLUE if m == 2 and x % 2 else CREW, "they were nearly home", 446, 1130) for g in (-1, 1) if np.linalg.norm(P(x * 88, -860 + 66 * m + lift, -120 + g * (hw * (0.6 + 0.2 * m) + 40))) < 1095]
        fill(w, P(x * 88, -905 + lift, -120), UP, X, (min(330, hw * 1.3 + 40), 18, 84), W.BLUE if x % 3 == 0 else CREW, "they were nearly home", 446, 1130) if abs(x) < 9 else None
    for n, x in enumerate((-560, -330, 120, 360, 590)): man(w, P(x, -800 + 0.0002 * x * x, -190), UP, W.unit(P(-x, 0, -260)), CREW if n % 2 else WINDS, 1.7, ((0.8, 2.2), (0.9, 2.0 if n % 2 else 1.1)), 0.3, hat=W.BLUE, part="somebody said it is gold")
    sl = P(-90, -800, -260); tube(w, [sl + P(-170, 10, 0), sl + P(-60, 16, 0), sl + P(60, 20, 0)], [34, 52, 58], WINDS, "he sat down, just for a minute", 11, 44); ball(sl + P(150, 40, 0), 52, W.BLUE, "he sat down, just for a minute", 25, 12, lambda q: CREW if q[1] > 0.3 else W.BLUE)
    for n in range(5): x = -720 + 30 * n; [fill(w, P(-820 + 70 * n, -420 - 26 * abs(n - 2) - 60 * m, 520), P(0.2 * (n - 2), 1, -0.4), X, (68, 20, 90), W.BLUE if m == 0 and n == 2 else BAG, "people on the hill, and they had got fires on", 446, 1130) for m in range(3 - abs(n - 2) // 2)]; [fill(w, P(-790 + 120 * n, -340 + 34 * m, 510), Z, UP, (30 - 8 * m, 13, 44), CREW if m % 2 == 0 else W.BLUE, "people on the hill, and they had got fires on", 446, 1130) for n in range(3) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "all of the bad winds", "a bit of silver string", "somebody said it is gold", "he sat down, just for a minute", "people on the hill, and they had got fires on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bag": eye([40, 160, -1900], [0, 40, 0], 70),
    "winds": eye([-620, 1040, -1180], [0, 260, 0], 78),
    "crew": eye([420, -560, -1580], [0, -460, 0], 68),
}
PARTS = {"nucleus": "Storm", "membrane": "Pinwheels", "cytoplasm": ("Feather", "even"), "sky": "Heavysea"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SugarGlider", "Space", 3), ("Samara", "Space", 4), ("Kestrel", "Charge", 2), ("Archaeopteryx", "Time", 4), ("Tapejara", "Mass", 2))]
HIVES = []
