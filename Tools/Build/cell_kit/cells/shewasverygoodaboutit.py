"""It is a leg and it has got its own grave.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasverygoodaboutit"
SEED = 3539
NAME = "It Went Off One Way and He Went Home the Other Way"
DESCRIPTION = "There was a very big battle, and it was nearly the end, and he was sitting on his horse next to the duke. And there was a bang. And he said, by God, sir, I have lost my leg. And the duke had a look, and he said, by God, sir, so you have. And then he went back to looking through his telescope. And they put him on a kitchen table, and he did not make a sound. He only said that the knives were not very sharp. And the man whose house it was said, can I have it. And he put it in a box, and he buried it in the garden, and he planted a tree on it, and he put a stone up. And it said, here lies the leg. And people came. There was a king who came, and there was a prince, and they paid some money, and they had a look at the chair, and they had a look at the boot. And the man with one leg came as well, and he brought his boys, and he had his dinner on that table. And he had got a new leg made, and it was wood, and it bent at the knee, and it bent at the foot, and it even did the toes. And he danced on it. And later on there was a big storm, and the tree fell over, and it came up again."
SUBJECT = "Lord Uxbridge's leg, shot off at Waterloo beside Wellington, 18 June 1815, and buried under a willow in Monsieur Paris's garden with its own tombstone; the Anglesey articulated wooden leg by James Potts."
ORIGIN = {
    "maker": "a man who made very good wooden ones",
    "today": "somebody has just paid to have a look at the boot",
    "needs": "a willow tree",
}
LEG, LORD, TREE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    up_ = [P(-760, 520, -120), P(-420, 700, -170), P(-40, 760, -190), P(330, 700, -200)]; kn = P(505, 590, -210); lo = [P(600, 420, -210), P(660, 120, -220), P(660, -220, -210), P(620, -480, -200)]   # and he had got a new leg made
    tube(w, up_, [190, 182, 160, 132], LEG, "he had got a new leg made", 20, 58, lambda t, k: W.BLUE if t < 0.08 or t > 0.93 or (k * 3 + int(t * 17)) % 23 == 0 else LORD if 0.08 < t < 0.18 else LEG)
    ball(kn, 128, LORD, "it bent at the knee", 42, 15, lambda q: W.BLUE if abs(q[2]) > 0.86 else LORD); disc(kn + P(0, 0, -140), P(0, 0, -1), 66, W.BLUE, "it bent at the knee", 28, 22, lambda t: LEG if t < 0.4 else W.BLUE)
    tube(w, lo, [116, 152, 122, 86], LEG, "he had got a new leg made", 18, 56, lambda t, k: W.BLUE if t < 0.08 or t > 0.93 or (k * 3 + int(t * 17)) % 23 == 0 else LEG); ball(P(610, -570, -200), 86, LORD, "it bent at the foot", 34, 14, lambda q: W.BLUE if abs(q[2]) > 0.86 else LORD)
    tube(w, [P(640, -640, -200), P(480, -650, -230), P(300, -680, -260), P(170, -710, -280)], [92, 98, 92, 74], LEG, "it bent at the foot", 14, 52, lambda t, k: W.BLUE if (k * 3 + int(t * 9)) % 13 == 0 else LEG)
    [ball(P(110 - 6 * abs(n), -716 + 0 * n, -290 + 52 * n - 30), (52 - 5 * abs(n - 1), 40, 27), LEG if n % 2 else LORD, "it even did the toes", 22, 13, lambda q: W.BLUE if q[0] < -0.8 else LEG if n % 2 else LORD) for n in range(-1, 3)]
    [tube(w, [P(620, 440, -80), P(700, 100, -60), P(640, -520, -110)], [11, 11, 11], W.BLUE, "it bent at the knee", 5, 48) for _ in (0,)]; rod(P(420, 640, -60), P(620, 470, -70), 13, W.BLUE, "it bent at the knee", 40)
    tr = [P(-640, -780, 260), P(-660, -380, 240), P(-560, 60, 220), P(-600, 420, 200)]; tube(w, tr, [130, 96, 84, 74], TREE, "he planted a tree on it", 13, 62, lambda t, k: W.BLUE if (k * 3 + int(t * 15) * 2) % 13 == 0 else TREE)   # and he planted a tree on it
    for n in range(26):
        a = math.tau * n / 26 + 0.2; R = 190 + 330 * ((n * 0.618) % 1); q = P(-600 + math.cos(a) * R, 560 + 60 * math.sin(n * 2.1), 220 + math.sin(a) * R * 0.8); L_ = 520 + 420 * ((n * 0.7549) % 1)
        pts = [P(-600, 470, 200), q, q + P(math.cos(a) * 70, -L_ * 0.5, math.sin(a) * 60), q + P(math.cos(a) * 60, -L_, math.sin(a) * 50)]
        for j in range(3):
            d = pts[j + 1] - pts[j]; L = np.linalg.norm(d); k = max(1, round(L / 62))
            for i in range(k): p = pts[j] + d * (i + 0.5) / k; (fill(w, p, P(math.cos(a), 0.2, math.sin(a)), d + P(26 * math.sin(i * 2.0), 0, 0) * (j > 0), (22 if j == 0 else 40, 13, L / k * 0.94), W.BLUE if (i + n) % 8 == 0 else TREE, "he planted a tree on it", 446, 1130) if 470 < np.linalg.norm(p) < 1120 and p[2] > -330 else None)
    for i in range(-3, 4):                                                    # and it said, here lies the leg
        for m in range(7):
            if m == 6 and abs(i) == 3: continue
            fill(w, P(-430 + 56 * i, -790 + 60 * m, -560), P(0, 0.05, -1), X, (54, 46, 50), LORD if m in (2, 3, 4) and abs(i) < 3 and (i + m) % 2 else W.BLUE if abs(i) == 3 or m == 6 else TREE, "it said, here lies the leg", 446, 1130)
    for r in range(6): R = 260 - 40 * r; [fill(w, P(-130 + math.cos(q) * R * 1.3, -800 + 22 * r, -620 + math.sin(q) * R * 0.5), P(math.cos(q) * 0.5, 1, math.sin(q) * 0.5), P(-math.sin(q), 0, math.cos(q)), (52, 20, 68), W.BLUE if (z + r) % 7 == 0 else LORD, "he buried it in the garden", 446, 1130) for z in range(max(4, round(math.tau * R / 74))) for q in [math.tau * z / max(4, round(math.tau * R / 74))]]
    m0 = P(-90, -690, -610); man(w, m0, UP, W.unit(P(-0.4, 0.2, -0.8)), LORD, 1.9, ((1.1, 2.4), (0.8, 1.9)), 0.9, hat=W.BLUE, part="he danced on it")
    dk = P(-860, -640, -120); man(w, dk, UP, W.unit(P(1, 0.1, -0.4)), LORD, 2.2, ((1.4, 1.7), (1.4, 1.6)), 0.1, part="he went back to looking through his telescope"); rod(dk + P(120, 370, -70), dk + P(330, 400, -150), 32, W.BLUE, "he went back to looking through his telescope", 46, 2); [fill(w, dk + P(0, 470, 0) + P(math.cos(q) * r, 0.10 * r * abs(math.cos(q)) , math.sin(q) * r * 0.5), UP, P(math.cos(q), 0, math.sin(q)), (44, 14, 46), LEG, "he went back to looking through his telescope", 446, 1130) for r in (30, 80) for q in [math.tau * z / 9 for z in range(9)]]
    for x in range(-12, 13): [fill(w, P(x * 92, -866, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else TREE if (x + z) % 2 else LEG, "there was a very big battle", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -866, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it even did the toes", "it said, here lies the leg", "he danced on it", "he buried it in the garden", "he went back to looking through his telescope", "it bent at the knee", "it bent at the foot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "leg": eye([0, 60, -2050], [0, 0, 0], 78),
    "toes": eye([-240, -420, -1550], [80, -300, -40], 68),
    "stone": eye([-760, -160, -1550], [-200, -220, 0], 72),
}
PARTS = {"nucleus": "Boots", "membrane": "Onelegtogo", "cytoplasm": ("Leaf", "even"), "sky": "Headstones"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
