"""It is a ship and there is only one man on it and he is tied on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thecaptainwastiedon"
SEED = 3140
NAME = "The Only One Who Got Off Was a Dog"
DESCRIPTION = "There was a storm and everybody was up on the cliff watching. And a ship came in, and it had got all of its sails up, and that was mad. And it was going straight for the rocks, and then the wind went round and it came in between the walls like it had been posted. And they put the big light on it. And there was a man at the wheel, and his head was going from side to side. And he was dead. He had tied his own hands on. He had done the knots with his teeth. And a big dog jumped off the front and it ran up the hill to the church, and nobody saw it again. And he had got a bottle in his pocket with a bit of paper in. And it said that there had been nine of them. And one went, and then one went, and they thought that there was a tall thin man who they had not counted. And it was foggy all the way and they could never see a thing. And he stayed. And all that there was on it was some boxes, and it was just mud in them. And it was for a garden. And it was in the summer, and the man who made it up was only there on his holidays. And he went to the library, and he got the name out of a book there. And there was a real ship on that beach, it was a Russian one and it had got sand in it, and they all got off. He just took them out one at a time."
SUBJECT = "Dracula arriving at Whitby on the Demeter, dead captain lashed to the wheel, black dog, boxes of earth, Bram Stoker"
ORIGIN = {
    "maker": "a captain, who said that he would not leave it",
    "today": "it has come in by itself and nobody is steering",
    "needs": "somebody to undo the knots",
}
WHEEL, SHIP, NIGHT = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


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
    n = W.unit(P(0, 0.10, -1)); b = W.unit(np.cross(UP, n)); u = np.cross(n, b); C = P(0, 0, 0)      # he had tied his own hands on
    for h in range(3):
        R = 474 + 56 * h
        for i in range(64):
            a = math.tau * i / 64
            v = b * math.cos(a) + u * math.sin(a)
            fill(w, v * R - Z * (20 if h == 1 else 0), n if h == 1 else n + v * (h - 1) * 0.8, -b * math.sin(a) + u * math.cos(a), (52, 40 if h == 1 else 26, math.tau * R / 64 * 0.93), W.BLUE if i % 8 == 4 or h == 1 and i % 2 else WHEEL, "the wheel", 446, 1130)
    for k in range(8):
        a = math.tau * k / 8 + 0.12
        v = b * math.cos(a) + u * math.sin(a)
        for i in range(5):
            fill(w, v * (632 + 44 * i), n, v, ((34, 46, 52, 44, 30)[i], (30, 40, 46, 40, 26)[i], 41), W.BLUE if i == 0 else WHEEL, "the wheel", 446, 1130)
    c = P(560, -800, -330)                                                   # there was a man at the wheel
    f = W.unit(P(-0.95, 0, -0.18)); s = np.cross(UP, f)
    man(w, c, UP, f, SHIP, 3.3, ((0.75, 0.80), (0.75, 0.30)), 0.25, part="there was a man at the wheel")
    for m in range(7):
        r = 92 + 9 * m
        for i in range(13):
            g = math.tau * i / 13
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, c + UP * (470 - 44 * m) + v * r, v, UP, (math.tau * r / 13 * 0.92, 14, 42), W.BLUE if i == 0 and m % 2 else SHIP, "there was a man at the wheel", 446, 1130)
    hd = c + UP * 3.3 * 184
    for i in range(14):
        g = math.tau * i / 14
        v = f * math.cos(g) + s * math.sin(g)
        fill(w, hd + v * 92 + UP * 52, UP, v, (40, 16, 46), W.BLUE if i % 7 == 0 else SHIP, "there was a man at the wheel", 446, 1130)
        fill(w, hd + v * 84 + UP * 84, v, UP, (35, 14, 44), SHIP, "there was a man at the wheel", 446, 1130)
    for (y, k) in ((130, 0), (-70, 1)):                                       # he had done the knots with his teeth
        p = P(505, y, -110)
        for i in range(16):
            g = 0.9 * i
            fill(w, p + P(10 * i - 70, 52 * math.sin(g), 52 * math.cos(g) - 40), P(0, math.sin(g), math.cos(g)), P(0.3, math.cos(g), -math.sin(g)), (15, 14, 42), W.BLUE if i % 3 else WHEEL, "he had done the knots", 446, 1130)
    def bow(x, z0):                                                          # it had got all of its sails up
        return x
    for m in range(3):
        for i in range(-7, 8):
            for j in range(4):
                yy = (330, 560, 770)[m] + 50 * j * (1 - 0.15 * m); hw = 1 - 0.16 * m - 0.03 * j
                q = P(66 * i * hw, yy, 470 + 80 * m * 0 - 110 * math.cos(i * 0.2) * math.sin(math.pi * (j + 0.5) / 4))
                tear = (i * 7 + j * 5 + m * 3) % 13 == 0
                if not tear and np.linalg.norm(q) < 1090:
                    fill(w, q, -Z, UP, (62 * hw, 13, 47), W.BLUE if i % 4 == 0 else NIGHT, "all of its sails", 446, 1130)
        fill(w, P(0, (322, 552, 762)[m], 470), Z, X, (22, 22, 60), WHEEL, "all of its sails", 446, 1130)
    for i in range(27):
        q = P(0, -780 + 62 * i, 560)
        if np.linalg.norm(q) < 1085:
            fill(w, q, Z, UP, (52, 52, 58), W.BLUE if i % 5 == 0 else WHEEL, "all of its sails", 446, 1130)
    for e in (-1, 1):
        for i in range(15):
            q = P(e * (680 - 40 * i), -640 + 100 * i, 500)
            if np.linalg.norm(q) < 1085:
                fill(w, q, Z, P(-0.4 * e, 1, 0), (13, 13, 100), W.BLUE, "all of its sails", 446, 1130)
            if i % 2 == 0 and np.linalg.norm(q) < 1085:
                fill(w, q - X * e * 40, Z, X, (13, 13, 88), W.BLUE, "all of its sails", 446, 1130)
    for i in range(-8, 9):                                                   # and this is the deck
        for k in range(-15, 13):
            t = max(0, (-k - 3) / 13)
            hw = 7.6 * (1 - t ** 2)
            if abs(i) > hw:
                continue
            q = P(62 * i, -822 + 40 * t * t, 62 * k)
            if np.linalg.norm(q) < 1100:
                fill(w, q, UP, Z, (56, 14, 60), W.BLUE if (k + i * 3) % 6 == 0 else SHIP, "the deck", 446, 1130)
    for k in range(-14, 12):
        t = max(0, (-k - 3) / 13)
        x = 62 * 7.9 * (1 - t ** 2)
        for e in (-1, 1):
            for j in range(3):
                q = P(e * x, -790 + 46 * j + 60 * t * t, 62 * k)
                if np.linalg.norm(q) < 1100 and (j != 1 or k % 2 == 0):
                    fill(w, q, P(e, 0, -t), P(-e * t * 1.1, 0.05, 1), (42, 18, 62), W.BLUE if j == 2 else WHEEL, "the deck", 446, 1130)
    for (x, z, r) in ((-330, -330, 0.2), (-280, -80, -0.3), (290, 60, 0.1), (-300, 210, 0.4)):      # and it was just mud in them
        a = P(math.cos(r), 0, math.sin(r)); bb = np.cross(UP, a); cc = P(x, -745, z)
        for j in range(2):
            for i in range(-2, 3):
                for e in (-1, 1):
                    fill(w, cc + a * 48 * i + bb * 62 * e + UP * 46 * j - UP * 20, bb * e, a, (43, 14, 45), W.BLUE if abs(i) == 2 else WHEEL, "some boxes", 446, 1130)
        for i in range(-2, 3):
            fill(w, cc + a * 48 * i + UP * 62, UP, a, (116, 14, 45), NIGHT if i % 2 else W.BLUE, "some boxes", 446, 1130)
    d = W.unit(P(-0.80, 0.26, -0.55))                                        # and a big dog jumped off the front
    beast(w, P(-500, -480, -560), W.unit(UP - d * (d @ UP)), d, NIGHT, 1.55, legs=84, neck=(54, 40), ears=30, nose=46, tail=((-44, 8), (-84, 14)), horns=None, trim=WHEEL, part="a big dog", head_turn=0.0)
    for i in range(-15, 16):                                                 # there was a storm
        for k in range(-15, 16):
            x, z = 66 * i, 66 * k
            if abs(x) < 540 * (1 - max(0, (-z - 180) / 900) ** 2):
                continue
            y = -800 + 70 * math.sin(x / 120 + 0.6 * math.sin(z / 150)) * math.cos(z / 260)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1100:
                fill(w, q, UP - X * 0.55 * math.cos(x / 120 + 0.6 * math.sin(z / 150)), Z, (60, 14, 62), W.BLUE if y > -768 else NIGHT, "there was a storm", 446, 1130)
    cl = P(-790, -560, 330)                                                  # it ran up the hill to the church
    for j in range(8):
        for i in range(-3, 4):
            q = cl + P(62 * i + 20 * math.sin(j * 2 + i), -170 + 58 * j, -30 * abs(i) + 14 * math.cos(i + j * 3))
            if np.linalg.norm(q) < 1085:
                fill(w, q, -Z + X * 0.5, UP, (60, 34, 55), W.BLUE if (i + 2 * j) % 7 == 0 else SHIP, "the cliff", 446, 1130)
    for i in range(4):
        for j in range(5):
            q = cl + P(-90 + 66 * i, 330 + 52 * j, 40)
            if (j < 3 or i in (0, 3)) and not (j < 2 and i in (1, 2)) and np.linalg.norm(q) < 1085:
                fill(w, q, -Z, UP, (52, 40, 49), W.BLUE if j == 4 else WHEEL, "the church", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a man at the wheel", "limb", "he had done the knots", "a big dog", "beast", "the wheel", "some boxes", "all of its sails", "the church", "the cliff", "the deck", "there was a storm")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "captain": eye([300, 160, -1140], [460, -80, -200], 90),
    "dog": eye([-760, -200, -1050], [-360, -420, -400], 90),
    "above": eye([420, 960, -560], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Shipinabottle", "membrane": "Bats", "cytoplasm": ("Treasurefleet", "even"), "sky": "Heavysea"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaDragon", "Mass", 4), ("Cowfish", "Charge", 4), ("Puffin", "Charge", 4), ("Fregata", "Time", 4), ("Zalophus", "Space", 2))]
HIVES = []
