"""It is a barrel and there is a boy in it and there is one apple.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "leavetheapples"
SEED = 3188
NAME = "He Had Only Gone to Get an Apple"
DESCRIPTION = "It was nearly empty. You had to get right in. And he got in, and it was dark, and the ship was going up and down, and he sat there with his apple and he nearly went to sleep. And then somebody sat down on the outside of it, bump. And he knew who it was. It was his friend. It was the cook, and he had got one leg, and he had got a parrot, and he had always been so nice to him, and he always said, come and have a chat. And he was saying it to somebody else. He was saying just the same things, in just the same voice, you are smart as paint, you are. And then he said what they were going to do. And he said who they were going to do it to. And he did not breathe. And one of them said, get us an apple out of there, will you. And he heard him get up. And he had not got any legs, it felt like, he could not have run anyway. And another one said, oh, leave the apples, have some rum. And then the moon came in on him. It came right down in the barrel and it was all white. And somebody up at the top shouted out, land. And everybody ran. I was behind the settee once, and I had a biscuit, and they were talking about me."
SUBJECT = "Treasure Island, Jim Hawkins hidden in the apple barrel, Long John Silver, parrot, mutiny"
ORIGIN = {
    "maker": "a sleepy boy, and one apple",
    "today": "he has heard all of it",
    "needs": "somebody to shout out land",
}
BARREL, COOK, BOY = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def R(y):
        return 470 + 150 * math.cos(y / 640 * 1.25)
    NS = 34
    for i in range(NS):                                                      # you had to get right in
        a = math.tau * i / NS
        v = P(math.cos(a), 0, math.sin(a)); tg = P(-math.sin(a), 0, math.cos(a))
        for m in range(15):
            y = -610 + 86 * m
            if v[2] < -0.40 and abs(v[0]) < 0.80 - 0.05 * (i % 2) and -330 - 60 * math.sin(i * 1.7) < y < 420 + 70 * math.sin(i * 2.3):
                continue
            q = v * R(y) + UP * y
            if np.linalg.norm(q) < 1112:
                fill(w, q, v + UP * 0.35 * y / 640, UP - v * 0.35 * y / 640, (math.tau * R(y) / NS * 0.88, 11, 80), W.BLUE if (i * 5 + m * 3) % 19 == 0 else BARREL, "it is a barrel", 446, 1130)
    for y in (-520, -300, 440, 590):                                         # hoops
        for i in range(60):
            a = math.tau * i / 60
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, v * (R(y) + 34) + UP * y, v, P(-v[2], 0, v[0]), (52, 22, math.tau * (R(y) + 34) / 60 * 0.95), W.BLUE if i % 6 else BOY, "it is a barrel", 446, 1130)
    c = P(-70, -640, -430)                                                   # there is a boy in it
    hd = sit(w, c, P(0.35, 0, -1), BOY, 2.0, ((0.75, 0.25), (0.8, 0.5)), "he did not breathe")
    ap = c + P(120, 210, -240)                                               # and there is one apple
    for q in W.fibonacci(80):
        fill(w, ap + q * P(84, 76, 84) * (1 - 0.16 * max(0, q[1]) ** 6), q, W.tangent_pair(q)[0], (34, 15, 34), W.BLUE if q[0] > 0.72 else BOY, "there is one apple", 446, 1130)
    rod(ap + UP * 70, ap + P(20, 136, 0), 15, W.BLUE, "there is one apple", 32)
    fill(w, ap + P(56, 124, 0), P(-0.4, 1, 0), X, (36, 13, 66), COOK, "there is one apple", 446, 1130)
    s0 = P(690, -420, -330)                                                  # it was the cook and he had got one leg
    hs = sit(w, s0, P(0.55, 0, -0.85), COOK, 3.1, ((0.9, 0.4), (0.6, -0.1)), "come and have a chat, he said")
    ff = W.unit(P(0.55, 0, -0.85)); sd = np.cross(UP, ff)
    for m in range(5):
        r = 138 if m == 0 else 100 - 8 * m
        for i in range(14):
            a = math.tau * i / 14
            v = ff * math.cos(a) + sd * math.sin(a)
            q = hs + UP * (56 + 30 * m) + v * r
            fill(w, q, v + UP * (3 if m == 0 else 0), v if m == 0 else UP, (math.tau * r / 14 * 0.92, 16, 62 if m == 0 else 28), W.BLUE if m == 1 else COOK, "he had always been so nice", 446, 1130)
    for i in range(-2, 3):
        fill(w, hs + ff * 92 + sd * 24 * i - UP * (34 + (6 - 3 * abs(i))), ff, sd, (18, 22, 22), W.BLUE, "he had always been so nice", 446, 1130)
    for e in (-1, 1):
        fill(w, hs + ff * 92 + sd * e * 34 + UP * 16, ff, UP, (22, 24, 22), BARREL, "he had always been so nice", 446, 1130)
    pr = hs + UP * 70 - sd * 190 + P(0, -90, 0)                              # and he had got a parrot
    pr = pr * min(1, 1060 / np.linalg.norm(pr))
    ball(pr, (44, 64, 44), BOY, "he had got a parrot", 26, 13, lambda q: W.BLUE if q[1] < -0.6 else BOY)
    ball(pr + UP * 82 + ff * 12, 38, BOY, "he had got a parrot", 22, 13)
    for i in range(3):
        fill(w, pr + UP * (84 - 16 * i) + ff * (54 + 6 * i), ff, UP, (24 - 5 * i, 28, 22), W.BLUE, "he had got a parrot", 446, 1130)
        for e in (-1, 1):
            fill(w, pr + sd * e * 50 - UP * (10 + 36 * i), sd * e, UP, (32, 13, 34), W.BLUE if i == 2 else BARREL, "he had got a parrot", 446, 1130)
    for i in range(4):
        fill(w, pr - ff * (30 + 10 * i) - UP * (70 + 40 * i), ff, UP, (34 - 4 * i, 13, 38), BOY if i % 2 else W.BLUE, "he had got a parrot", 446, 1130)
    rod(s0 + P(60, -430, -200), s0 + P(150, 130, -220), 30, W.BLUE, "he had only got one leg", 48)
    for i in range(-2, 3):
        fill(w, s0 + P(150, 144, -220) + sd * 34 * i, UP, sd, (34, 26, 32), COOK, "he had only got one leg", 446, 1130)
    for n, (x, z, a0, k) in enumerate(((-610, -420, 0.2, 1.75), (-700, -60, 0.0, 1.6), (-330, -720, 0.5, 1.45))):    # he said who they were going to do it to
        q0 = P(x, -840, z)
        ff2 = W.unit(P(1, 0, -0.3 + a0 - 0.2))
        man(w, q0, UP, ff2, COOK, k, ((0.8, 0.5 - 0.3 * n), (0.5, -0.1)), 0.2, hat=BARREL if n == 1 else None, part="one of them said, get us an apple")
        for i in range(8):
            a = 0.2 + 2.0 * i / 7
            h = q0 + UP * k * 112 + ff2 * 90
            if n != 1:
                fill(w, h + ff2 * 60 * math.sin(a) * k * 0.7 + UP * 100 * (1 - math.cos(a)) * k * 0.6, np.cross(UP, ff2), UP * math.sin(a) + ff2 * math.cos(a), (22, 14, 26), W.BLUE, "one of them said, get us an apple", 446, 1130)
    for i in range(-13, 14):                                                 # the ship was going up and down
        for k in range(-13, 14):
            q = P(74 * i, -690 - 170 + 0.00010 * (74 * i) ** 2, 66 * k)
            if np.linalg.norm(q) < 1108 and (i * 0.7549 + (k // 3) * 0.37) % 1 > 0.05:
                fill(w, q, UP, Z, (69, 18, 62), W.BLUE if i % 5 == 0 else COOK if (i + k // 4) % 2 else BOY, "the ship was going up and down", 446, 1130)
    for i in range(-12, 13):
        for e in (1,):
            q = P(72 * i, -640, 690)
            if np.linalg.norm(q) < 1112:
                for m in range(4):
                    fill(w, q + UP * 58 * m, -Z, UP, (28, 28, 53), W.BLUE, "the ship was going up and down", 446, 1130)
                fill(w, q + UP * 236, UP, X, (48, 26, 68), COOK, "the ship was going up and down", 446, 1130)
    mo = P(-430, 830, 200)                                                   # and then the moon came in on him
    ball(mo, 116, BOY, "the moon came in on him", 40, 14, lambda q: W.BLUE if (q @ P(0.6, 0.2, -0.77)) < 0.35 else BOY)
    for j in range(5):
        a = P(-330 + 40 * j, 700 - 6 * j, 90 - 60 * j)
        b = P(-170 + 110 * j, 560, -230 - 60 * j)
        rod(a, b, 13, W.BLUE, "the moon came in on him", 50)
    st = P(330, 640, 480)                                                    # somebody up at the top shouted out land
    rod(P(330, -820, 700) * 0.98, P(330, 980, 380), 58, BARREL, "somebody shouted out, land", 56, 6)
    for m in range(3):
        for i in range(13):
            a = math.tau * i / 13; v = P(math.cos(a), 0, math.sin(a))
            q = P(330, 700, 430) + v * (84 + 12 * m) + UP * 42 * m
            if np.linalg.norm(q) < 1112:
                fill(w, q, v, UP, (40, 14, 39), W.BLUE if m == 2 else COOK, "somebody shouted out, land", 446, 1130)
    man(w, P(330, 700, 400) + X * 30, UP, P(0.3, 0, -1), BOY, 0.95, ((0.9, 0.9), (1.0, 0.2)), 0.1, part="somebody shouted out, land")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is one apple", "he did not breathe", "he had got a parrot", "he had always been so nice", "limb", "he had only got one leg", "come and have a chat, he said", "one of them said, get us an apple", "somebody shouted out, land", "the moon came in on him", "it is a barrel", "the ship was going up and down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([-40, -300, -1290], [-40, -460, -400], 78),
    "cook": eye([880, 60, -1090], [560, -160, -260], 88),
    "them": eye([-900, -380, -1000], [-360, -520, -200], 90),
}
PARTS = {"nucleus": "Whichofus", "membrane": "Vineyard", "cytoplasm": ("Salt", "even"), "sky": "Portholes"}
FLORA = [
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Moonwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoonMoth", "Space", 4), ("Firefish", "Mass", 4), ("Anglerfish", "Charge", 2), ("Comet", "Time", 4), ("Flittermouse", "Space", 3))]
HIVES = []
