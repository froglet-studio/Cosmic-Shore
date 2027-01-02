"""It is two men and one tree and a road.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedefinitelysaidsaturday"
SEED = 3320
NAME = "Perhaps It Was a Different Tree"
DESCRIPTION = "They are waiting for somebody. And he said by the tree. And there is only the one. And they do not know what he looks like, and they do not know what he wants them for, and one of them is not sure that it was today. And the other one can not get his boot off. And he pulls it and he looks in it, and there is nothing in there. And his friend looks in his hat. And they had a carrot. And they thought about going, but they can not. And a man came past with another man on a rope, and he was carrying all of the bags, and a stool, and a chicken. And they said, why does he not put them down. And they put a hat on him, and he started thinking, out loud, and he could not stop, so they had to take it off him again. And then a boy came. And he said, he is not coming tonight. But he will come tomorrow. And the moon came up all at once. And the next day the tree had got some leaves on it. Four or five. And they swapped hats, for something to do. And the man came back on the rope and now he could not see. And the boy came, and he said that it was not him who came before. And one of them said, well, shall we go. And the other one said yes. And they did not move."
SUBJECT = "Waiting for Godot by Samuel Beckett: Vladimir and Estragon by a country road with one bare tree, the boot, the bowler hats, Pozzo and Lucky on a rope, the boy, and the moon"
ORIGIN = {
    "maker": "somebody who was asked to be here",
    "today": "one of them has got a carrot",
    "needs": "a name, or a day",
}
MEN, TREE, BOOT = W.TEAMS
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
    rd = lambda t: P(math.sin(-1.0 + 4.6 * t) * 850, -815 + 1900 * max(0.0, t - 0.42) ** 1.1, -math.cos(-1.0 + 4.6 * t) * (660 + 150 * t))      # it is a road, and it comes back
    for m in range(66):
        t = m / 65; p, d = rd(t), W.unit(rd(t + 0.01) - rd(t - 0.01)); s = W.unit(np.cross(UP, d))
        for q in range(-2, 3): fill(w, p + s * q * 62, np.cross(d, s), d, (57, 18, 76), W.BLUE if q == 0 and m % 2 else MEN, "well shall we go", 446, 1130)
    tr = [P(-600, -860, 60), P(-690, -520, 30), P(-650, -140, 0), P(-700, 200, -30), P(-560, 440, -60), P(-270, 590, -90), P(80, 610, -120), P(380, 540, -170)]
    tube(w, tr, [150, 88, 76, 70, 58, 44, 32, 18], TREE, "and there is only the one", 11, 54, lambda t, k: W.BLUE if k % 6 == 0 else TREE)
    for a0, v, L in ((3, P(-0.55, 0.7, -0.4), 260), (4, P(-0.2, 1, 0.3), 230), (5, P(0.1, 0.9, -0.4), 220), (5, P(0.3, -0.5, -0.75), 180), (6, P(0.3, 0.8, 0.1), 210), (6, P(0.4, -0.25, -0.9), 170), (2, P(-0.8, 0.45, -0.4), 250), (7, P(0.9, 0.1, -0.1), 230), (7, P(0.75, -0.6, -0.2), 210)):
        a = tr[a0]; v = W.unit(v); s = W.tangent_pair(v)[0]; tube(w, [a + v * 40, a + v * L * 0.5 + s * 26, a + v * L], [26, 18, 10], TREE, "and there is only the one", 6, 42, lambda t, k: TREE)
        for g in (-1, 1): rod(a + v * L * 0.55 + s * 26, a + v * L * 0.95 + s * g * 92, 14, TREE, "and there is only the one", 40)
    for n, c in enumerate((P(-120, 520, -250), P(180, 470, -330), P(420, 380, -300), P(560, 300, -210))):      # four or five
        for m in range(4): [fill(w, c + P(q * 27, -30 * m, 0), P(0.3 * q, 0.3, -1), P(0.25 * q, -1, 0), (25, 14, 28), W.BLUE if q == 0 else BOOT, "it had got some leaves on it", 446, 1130) for q in ((0,), (-1, 0, 1), (-1, 0, 1), (0,))[m]]
    b = P(330, -770, -430)                                                    # there is nothing in there
    for h in range(9):
        y = 40 + 52 * h; R = 118 + (16 if h > 6 else 0) + 3 * h; k = 13
        for i in range(k): v = P(math.cos(math.tau * i / k), 0, math.sin(math.tau * i / k)); fill(w, b + P(120 - 5 * h, y, 0) + v * R, v, UP, (math.tau * R / k * 0.92, 18, 49), W.BLUE if h == 7 or (h % 2 and i in (7, 8)) else BOOT, "he can not get his boot off", 446, 1130)
    tube(w, [b + P(40, 96, 0), b + P(-70, 80, 0), b + P(-180, 64, 0), b + P(-250, 52, 0)], [104, 86, 80, 50], BOOT, "he can not get his boot off", 13, 44, lambda t, k: W.BLUE if k == 5 else BOOT)
    [fill(w, b + P(x, -26, z), UP, X, (62, 34, 62), W.BLUE, "he can not get his boot off", 446, 1130) for x in range(-270, 260, 66) for z in (-66, 0, 66)]
    for m in range(6): fill(w, b + P(150 + 24 * m, 380 + 34 * m - 14 * m * m, -150 - 8 * m), -Z, P(1, 1.2 - 0.75 * m, 0), (16, 12, 38), W.BLUE, "he can not get his boot off", 446, 1130)
    c = P(60, -800, -640); man(w, c, UP, P(0.9, 0, -0.2), MEN, 1.75, ((1.5, 0.9), (1.4, 1.0)), 0.3, part="he looks in it")
    def bowler(c, k, part): disc(c, UP, 58 * k, BOOT, part, 20 * k, 11, lambda t: BOOT); ball(c + UP * 10 * k, 36 * k, BOOT, part, 20 * k, 12, None, lambda q: q[1] > 0.1)
    bowler(c + UP * 212 * 1.75, 1.7, "they swapped hats")
    c = P(-310, -800, -600); man(w, c, UP, P(0.4, 0, -0.9), MEN, 1.75, ((1.3, 1.1), (1.2, 1.2)), 0.2, part="his friend looks in his hat"); bowler(c + P(70, 330, -150), 1.7, "they swapped hats")
    for n, (t, a) in enumerate(((0.57, (0.3, 0.3)), (0.68, (1.2, 0.4)))):     # a man on a rope, and he was carrying all of the bags
        p = rd(t) + UP * 14; d = rd(t + 0.01) - rd(t - 0.01); d[1] = 0; man(w, p, UP, d, TREE if n else MEN, 1.2, (a, a), 0.5, part="with another man on a rope"); bowler(p + UP * 254, 1.1, "they swapped hats")
        if n == 0: [fill(w, p + W.unit(np.cross(UP, d)) * g * 76 + UP * (60 - 0 * q), W.unit(np.cross(UP, d)), UP, (74, 38, 62), BOOT, "carrying all of the bags", 446, 1130) for g in (-1, 1) for q in (0,)]
    a, z = rd(0.57) + UP * 200, rd(0.68) + UP * 160; pts = [a + (z - a) * i / 6 - UP * 40 * math.sin(math.pi * i / 6) for i in range(7)]; tube(w, pts, [8] * 7, W.BLUE, "with another man on a rope", 4, 30, lambda t, k: W.BLUE)
    p = rd(0.45) + UP * 14; man(w, p, UP, P(-p[0], 0, -p[2]), BOOT, 0.8, ((0.4, 1.0), (0.2, 0.1)), part="he is not coming tonight")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got some leaves on it", "he can not get his boot off", "he looks in it", "his friend looks in his hat", "they swapped hats", "with another man on a rope", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "them": eye([-260, -240, -1300], [40, -480, 0], 72),
    "boot": eye([1000, -240, -1060], [340, -560, -200], 74),
    "road": eye([1150, 360, -700], [300, 0, 0], 86),
}
PARTS = {"nucleus": "Pumice", "membrane": "Hourglasses", "cytoplasm": ("Bowler", "even"), "sky": "Poplars"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ichneumon", "Mass", 4), ("SwordBill", "Time", 4), ("Triturus", "Space", 4), ("Equus", "Charge", 2), ("Wasp", "Mass", 4))]
HIVES = []
