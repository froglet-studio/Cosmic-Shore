"""It is some scales and there is a feather on one side.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "asheavyasafeather"
SEED = 3126
NAME = "They Kept the Heart and Threw Away the Brain"
DESCRIPTION = "It is a feather, and on the other side it is your heart. And there is a man with the head of a dog and he is looking at the string, to see that it is straight. And there is one with a bird's head and he is writing it down. And you have to say all of the things you did not do. There are forty two. You have to say, I did not steal any bread, and I did not make anybody cry, and I did not stop the water when it was going to run. And if it is as light as the feather then you can go in. And if it is not then there is somebody waiting. She has got the front of a crocodile, and the middle of a lion, and the back is a hippo. That is all the things that could eat you, all in one. She sits next to it the whole time and looks at the plate. And so when they did a mummy they had to be careful. They took out all the bits and they put them in jars. And they left your heart in, because you were going to need it. And they pulled the brain out down your nose with a hook. And they threw it in the bin! They did not even have a jar for it. They thought that it was only stuffing. And some of them put a beetle on, a stone one, on top of your heart. And it had writing on the bottom. And it says, do not tell them. It says, oh my heart, do not say anything about me when we get there."
SUBJECT = "Egyptian weighing of the heart, Anubis, feather of Maat, Ammit the devourer, Thoth, heart scarab, mummification"
ORIGIN = {
    "maker": "somebody who thought that it would all be written down",
    "today": "it has nearly stopped moving",
    "needs": "your heart, and for it to say nothing",
}
GOLD, DOG, EATER = W.TEAMS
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
    h = P(0, 560, -270)                                                      # there is a man with the head of a dog
    f = W.unit(P(-0.62, -0.22, -0.75)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(h, (128, 118, 124), DOG, "the man with the dog's head", 38, 14)
    for m in range(9):
        r = (80, 76, 68, 60, 54, 48, 44, 40, 30)[m]
        for i in range(9):
            a = math.tau * i / 9
            v = s * math.cos(a) * 0.8 + u * math.sin(a)
            fill(w, h + f * (92 + 28 * m) - u * (10 + 5 * m) + v * r, v, f, (math.tau * r / 9 * 0.92, 13, 28), GOLD if m == 8 else DOG, "the man with the dog's head", 446, 1130)
    for e in (-1, 1):
        for m in range(7):
            fill(w, h - f * (20 + 4 * m) + s * e * (66 + 9 * m) + u * (116 + 44 * m), f, u + s * e * 0.15, (74 - 9 * m, 22, 45), DOG if m not in (1, 2, 3) else GOLD, "the man with the dog's head", 446, 1130)
        fill(w, h + f * 84 + s * e * 78 + u * 34, s * e + f * 0.7, f, (24, 13, 56), GOLD, "the man with the dog's head", 446, 1130)
        fill(w, h + f * 96 + s * e * 82 + u * 34, s * e + f * 0.7, f, (13, 13, 20), W.BLUE, "the man with the dog's head", 446, 1130)
    for m in range(4):                                                       # and he is looking at the string
        r = 505 + 60 * m
        n = round(math.tau * r / 66)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(a), math.sin(a), 0)
            if o[1] > 0.72 and m > 0 or (o[1] < -0.2 and m == 3):
                continue
            fill(w, o * r - Z * (110 - 44 * m), -Z + o * 0.5, o, (math.tau * r / n * 0.93, 17, 55), (GOLD, W.BLUE, DOG, GOLD)[m] if i % 4 else (DOG, GOLD, GOLD, W.BLUE)[m], "his collar", 446, 1130)
    tilt = 0.03
    for i in range(-18, 19):                                                 # it is some scales
        q = P(54 * i, -455 + 54 * i * tilt, -500)
        fill(w, q, Z, X + UP * tilt, (44, 44, 51), W.BLUE if i % 6 == 0 else GOLD, "some scales", 446, 1130)
    for i in range(9):
        fill(w, P(0, -505 - 50 * i, -500), Z, UP, (52, 52, 47), W.BLUE if i % 4 == 0 else GOLD, "some scales", 446, 1130)
    for i in range(5):
        fill(w, P(0, -455 + 0 * i, -500) + P(math.cos(i * 1.257), math.sin(i * 1.257), 0) * 62, -Z, P(math.cos(i * 1.257), math.sin(i * 1.257), 0), (46, 60, 40), DOG, "some scales", 446, 1130)
    pans = [P(-800, -455 - 24, -500), P(800, -455 + 24, -500)]
    pc = []
    for k, t in enumerate(pans):
        c = t - UP * 270
        pc.append(c)
        for i in range(3):
            a = math.tau * i / 3 + 0.5
            rod(t - UP * 20, c + P(math.cos(a), 0, math.sin(a)) * 150, 13, W.BLUE, "some scales", 40)
        for m in range(4):
            r = 40 + 38 * m
            n = max(5, round(math.tau * r / 42))
            for i in range(n):
                a = math.tau * i / n
                v = P(math.cos(a), 0, math.sin(a))
                fill(w, c + v * r + UP * (4 * m * m - 34), UP - v * 0.24 * m, v, (math.tau * r / n * 0.93, 14, 36), W.BLUE if m == 3 and i % 3 == 0 else GOLD, "some scales", 446, 1130)
    c = pc[0]
    fd = W.unit(P(0.25, 0.96, -0.1))
    for i in range(10):                                                      # it is a feather
        L = 78 * math.sin(math.pi * (0.16 + 0.80 * i / 9)) ** 0.7
        fill(w, c + fd * (34 * i + 20), Z, fd, (11, 13, 32), W.BLUE, "a feather", 446, 1130)
        for e in (-1, 1):
            b = W.unit(np.cross(Z, fd) * e + fd * 0.6)
            for m in range(2):
                fill(w, c + fd * (34 * i + 20) + b * L * (0.28 + 0.5 * m), Z, b, (27, 10, max(13, L * 0.47)), W.BLUE if m and i % 3 == 0 else EATER, "a feather", 446, 1130)
    c = pc[1] + UP * 66                                                      # and it is your heart
    for q in W.fibonacci(90):
        dent = 1 - 0.34 * math.exp(-((q[0]) / 0.28) ** 2) * (q[1] > 0.35)
        sh = P(1.0 + 0.10 * (q[1] > 0), 1.0, 0.85) * (1.0 if q[1] > -0.1 else 1 - 0.35 * abs(q[0]))
        fill(w, c + q * sh * 100 * dent, q, UP - q * q[1] + X * 0.01, (34, 14, 34), W.BLUE if q[2] < -0.8 and q[0] < 0 else DOG, "your heart", 446, 1130)
    c = P(430, -760, -640)                                                   # and there is somebody waiting
    f = W.unit(P(0.86, 0.06, -0.42)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in W.fibonacci(110):                                               # the back is a hippo
        fill(w, c - f * 190 + (f * q[0] * 130 + u * q[1] * 116 + s * q[2] * 112), f * q[0] / 130 + u * q[1] / 116 + s * q[2] / 112, u + f * 0.01, (37, 14, 37), W.BLUE if q[1] < -0.6 else EATER, "somebody waiting", 446, 1130)
    ball(c - f * 40, (100, 92, 88), EATER, "somebody waiting", 34, 13)       # the middle of a lion
    for i in range(40):
        a = math.tau * i / 20
        v = s * math.cos(a) + u * math.sin(a)
        fill(w, c + f * (30 - 34 * (i // 20)) + v * (118 + 10 * (i // 20)), v + f * 0.5, f * -1 + v, (32, 13, 62), GOLD if i % 3 else W.BLUE, "somebody waiting", 446, 1130)
    for m in range(9):                                                       # and the front of a crocodile
        for e, tl in ((1, 0.16), (-1, -0.12)):
            d = W.unit(f + u * tl)
            fill(w, c + f * 60 + d * (30 + 32 * m) + u * 12 * e, u * e, d, (96 - 6.5 * m, 22, 31), EATER if (m + e) % 4 else W.BLUE, "somebody waiting", 446, 1130)
            if m > 0:
                for i in (-1, 1):
                    fill(w, c + f * 60 + d * (30 + 32 * m) + s * i * (42 - 3 * m) - u * 8 * e, s, u, (12, 12, 26), W.BLUE, "its teeth", 446, 1130)
    for e in (-1, 1):
        ball(c + f * 74 + s * e * 36 + u * 52, 21, GOLD, "somebody waiting", 18, 11)
        for (d, r) in ((-230, 32), (-60, 24)):
            for i in range(3):
                fill(w, c + f * d + s * e * 74 - u * (92 + 32 * i), f, u, (r * 2, r * 2, 30), W.BLUE if i == 2 else EATER, "somebody waiting", 446, 1130)
    c = P(-430, -790, -640)                                                  # and one with a bird's head is writing it down
    f = W.unit(P(-0.55, 0, -0.75))
    man(w, c, UP, f, GOLD, 1.85, ((0.95, 0.25), (0.8, 0.5)), 0.2, part="writing it down")
    s = np.cross(UP, f)
    hd = c + UP * 1.85 * 184
    for i in range(9):
        fill(w, hd + f * (56 + 20 * i) - UP * (2 + 1.7 * i * i), UP + f * 0.18 * i, f - UP * 0.17 * i, (26 - 2 * i, 24 - 1.6 * i, 25), W.BLUE if i % 3 == 2 else DOG, "writing it down", 446, 1130)
    for m in range(5):
        for i in range(-2, 3):
            fill(w, hd - f * (30 + 8 * m) + s * 21 * i + UP * (38 - 34 * m), f, UP, (19, 13, 32), DOG if i % 2 else W.BLUE, "writing it down", 446, 1130)
    for j in range(4):
        fill(w, c + f * 150 + s * 40 + UP * (190 + 36 * j), f, UP, (92, 12, 34), W.BLUE if j % 2 else EATER, "writing it down", 446, 1130)
    for i in range(-15, 16):
        for k in range(-13, 12):
            x, z = 62 * i, 62 * k
            q = P(x, -905, z)
            if np.linalg.norm(q) < 1095 and i % 3:
                fill(w, q, UP, X, (59, 13, 59), W.BLUE if (i + k) % 2 else EATER, "the hall", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its teeth", "a feather", "your heart", "writing it down", "limb", "somebody waiting", "the man with the dog's head", "some scales", "his collar", "the hall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "heart": eye([780, -380, -1050], [560, -640, -520], 84),
    "feather": eye([-780, -380, -1050], [-560, -620, -520], 84),
    "head": eye([-360, 620, -1040], [0, 420, -260], 88),
}
PARTS = {"nucleus": "Cupid", "membrane": "Mindthecarpet", "cytoplasm": ("Repeatafterme", "even"), "sky": "Shehasbeenreadysincesix"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weta", "Space", 4), ("Manis", "Time", 4), ("Kudu", "Mass", 2), ("Olm", "Charge", 4), ("Echidna", "Mass", 3))]
HIVES = []
