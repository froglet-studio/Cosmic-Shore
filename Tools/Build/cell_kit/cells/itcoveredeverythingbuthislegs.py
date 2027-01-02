"""It is a man and he has got a bucket on his head.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itcoveredeverythingbuthislegs"
SEED = 3323
NAME = "He Had Forgotten About His Legs"
DESCRIPTION = "He said that the police were always picking on his mum. And there were four of them in the gang, and one was his little brother. And they had been to some banks. And they burned all of the papers that said who owed what, so people liked them. And then they made the suits. And they did it out of ploughs. They just went round the farms and they took the bits off, and they hammered them round a log in the night, and it went clang, clang. And it was as heavy as a grown up. And they made a slot to look out of. And they had everybody in the pub, and they were dancing, and he was waiting for a train. And the teacher said, can I go home, my wife is poorly. And he went and he stood on the line with a candle and a red scarf. So the train stopped. And in the morning it was all foggy, and the police were behind the trees. And something came out of the fog. And it had got no head. It was just a tall thing with a flat top and a slit in it. And they shot it and it went ding. And it laughed. And it banged on its own chest with a gun. And one of them said, it is a ghost. And one said, it is the bunyip. And then one of them looked down. And he thought, hang on. It has got ordinary legs."
SUBJECT = "Ned Kelly's last stand at Glenrowan, 1880: the bushranger in home-made plough-iron armour and a helmet with a slit walks out of the fog, the inn, the special train stopped with a candle and a red scarf"
ORIGIN = {
    "maker": "a blacksmith who did it at night",
    "today": "it goes ding",
    "needs": "a pair of iron trousers",
}
IRON, POLICE, FIRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    k = 36                                                                    # it was as heavy as a grown up
    for h in range(-6, 7):
        y = 66 * h
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.sin(a), 0, -math.cos(a)); R = 478 if h < 6 else 470
            if h in (1, 2) and abs(a if a < math.pi else a - math.tau) < 0.92: continue
            fill(w, v * R + UP * y, v, UP, (math.tau * R / k * 0.93, 16, 61), W.BLUE if h in (-6, 6) or (i % 9 == 0) else IRON, "it had got no head", 446, 1130)
    for g, y in ((-1, 44), (1, 160)): [fill(w, P(math.sin(a) * 505, y, -math.cos(a) * 505), P(math.sin(a), 0, -math.cos(a)), P(math.cos(a), 0, math.sin(a)), (30, 30, 62), FIRE, "a slit in it", 446, 1130) for a in [-0.94 + 1.88 * i / 15 for i in range(16)]]
    for a in range(-4, 5): [fill(w, P(math.sin(a * 0.26 + 0.1) * 512, y, -math.cos(a * 0.26 + 0.1) * 512), P(math.sin(a * 0.26), 0, -math.cos(a * 0.26)), UP, (24, 24, 24), FIRE, "they shot it and it went ding", 446, 1130) for y in (-350, 350)]
    for n, (a, y) in enumerate(((-0.55, -120), (0.32, -210), (0.75, -60), (-0.15, 262), (0.6, 290))):      # ding
        v = P(math.sin(a), 0, -math.cos(a)); c = v * 520 + UP * y; s = np.cross(UP, v); [fill(w, c + (s * math.cos(b) + UP * math.sin(b)) * r, v, s * math.cos(b) + UP * math.sin(b), (13, 14, 34), W.BLUE if r > 50 else FIRE, "they shot it and it went ding", 446, 1130) for b in [math.tau * i / 8 + n for i in range(8)] for r in (34, 74)]
    for h in range(6):                                                        # they did it out of ploughs
        y = -470 - 74 * h; rx = 560 - 22 * h; rz = 400 - 14 * h; k = round(math.tau * (rx + rz) / 2 / 84)
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = W.unit(P(math.cos(a) / rx, 0, math.sin(a) / rz)); p = P(math.cos(a) * rx, y, math.sin(a) * rz); fill(w, p, v, UP, (math.tau * math.hypot(rx * math.sin(a), rz * math.cos(a)) / k * 0.92, 16, 69), W.BLUE if h == 0 or abs(p[0]) < 26 else IRON, "they did it out of ploughs", 446, 1130)
    for g in (-1, 1):
        [fill(w, P(g * (590 + 40 * m), -450 - 16 * m * m, z), P(g * (0.2 + 0.25 * m), 1, 0), Z, (62, 18, 78), IRON if (m + z // 80) % 3 else W.BLUE, "they did it out of ploughs", 446, 1130) for m in range(5) for z in range(-160, 161, 80)]
        el = P(g * 830, -690, -240 if g > 0 else -60); hn = P(700, -330, -640) if g > 0 else P(-560, -640, -520)
        tube(w, [P(g * 690, -520, 0), el, hn], [82, 74, 56], FIRE, "it banged on its own chest", 12, 48, lambda t, j: W.BLUE if j % 5 == 0 else FIRE); ball(hn, 62, POLICE, "it banged on its own chest", 32, 14)
    rod(P(700, -300, -640), P(640, 60, -830), 34, IRON, "it banged on its own chest", 44, 4)
    for g in (-1, 1): tube(w, [P(g * 190, -890, 0), P(g * 200, -1010, -20)], [130, 120], FIRE, "it has got ordinary legs", 14, 44, lambda t, j: W.BLUE if j % 4 == 0 else FIRE)
    for n in range(9):                                                        # the police were behind the trees
        a = (-2.75 + 0.36 * n) if n < 5 else (0.62 + 0.34 * (n - 5) - 0.75); r = 930; y0 = -330 + 40 * (n % 3); b = P(math.cos(a) * r, y0, math.sin(a) * r * 0.9)
        if abs(b[0]) < 640 and b[2] < 0: continue
        tube(w, [b, b + P(14, 190, 0), b + P(-10, 380, 0), b + P(26, 540, 0) * 1.0], [40, 32, 28, 16], POLICE, "the police were behind the trees", 8, 52, lambda t, j: W.BLUE if j % 3 == 0 else POLICE)
        for q in range(5): v = P(math.cos(q * 1.257 + n), 0.5, math.sin(q * 1.257 + n)); tube(w, [b + UP * (330 + 40 * q), b + UP * (330 + 40 * q) + v * 110], [14, 9], POLICE, "the police were behind the trees", 5, 40, lambda t, j: POLICE); [fill(w, b + UP * (330 + 40 * q) + v * 128 + u * P(70, 34, 70), u, W.tangent_pair(u)[0], (46, 13, 46), W.BLUE if u[1] > 0.7 else POLICE, "the police were behind the trees", 446, 1130) for u in W.fibonacci(11) if np.linalg.norm(b + UP * (330 + 40 * q) + v * 128) < 1050]
        d = P(-b[0], 0, -b[2] - 300); f = W.unit(d); c = b + np.cross(UP, f) * 92 + f * 30 + UP * 6; man(w, c, UP, f, POLICE, 1.05, ((1.5, 1.0), (1.4, 1.0)), 0.3, part="he thought hang on"); rod(c + UP * 160 + f * 40, c + UP * 168 + f * 170, 13, FIRE, "he thought hang on", 40)
    for i in range(-9, 10): p = P(i * 88, 590 + 40 * math.cos(i * 0.35), 300 - 0.0003 * (i * 88) ** 2); [fill(w, p + P(0, 0, q * 70), UP + P(0.3 * math.sin(i + q), 0, 0), X, (64, 20, 84), W.BLUE if (i + q) % 3 == 0 else FIRE if (i + q) % 3 == 1 else POLICE, "in the morning it was all foggy", 446, 1130) for q in (-1, 0, 1) if np.linalg.norm(p) < 1060] if False else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a slit in it", "they shot it and it went ding", "he thought hang on", "limb", "it banged on its own chest")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "slit": eye([-560, 60, -1240], [0, 40, 0], 70),
    "police": eye([-300, 420, -1250], [-560, -60, 0], 84),
    "above": eye([700, 760, -1050], [0, -80, 0], 84),
}
PARTS = {"nucleus": "Railway", "membrane": "Baretrees", "cytoplasm": ("Ash", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 4), ("Colinus", "Time", 4), ("Owl", "Space", 2), ("Lacewing", "Charge", 5), ("Tarsier", "Mass", 4))]
HIVES = []
