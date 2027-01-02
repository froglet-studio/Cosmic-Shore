"""It is a belt and it does not say seven what.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sevenatoneblow"
SEED = 3132
NAME = "Nobody Ever Asked Him Seven What"
DESCRIPTION = "They were on his jam. He had only put it down for a minute, and he was finishing off a button. And he got a cloth and he went bang. And he lifted it up and he counted and there were seven! So he made himself a belt and he sewed it on, seven at one go. And he thought, the whole town ought to know about this. He thought, why only the town? So he went off to see the world. And there was a giant sitting on a hill. And he read it. And he did not say, seven what. He thought that it was men. And after that everybody did, there was a king and he had a whole army, and they all said that they were leaving. And not one of them said it. And he never told a fib. I went through it with a pencil. He just let them. And I have tried it, and I have never got one. My brother says it is because they are too quick, but it is not that. They are not quick, we are slow. They see it all a bit at a time. If you wave your hand it is like when you see a big ship coming. It has got loads of time, and it thinks, oh look, here comes that hand. And it gets its legs ready for the way that it is going to go. So you have to do it where it will be. And he did not know that. He just got a bit of cloth and he was cross. And seven is still a lot. I think that I would have got a belt."
SUBJECT = "The Brave Little Tailor, seven at one blow, flies on jam, giant, flicker fusion and how flies see time"
ORIGIN = {
    "maker": "a tailor, who only wanted his jam",
    "today": "he has just finished sewing it on",
    "needs": "somebody to say, seven what",
}
COAT, BELT, FLY = W.TEAMS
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
    for i in range(60):                                                      # it is a belt
        a = math.tau * i / 60
        o = P(math.cos(a), 0, math.sin(a))
        for h in range(-2, 3):
            if o[2] < -0.93 and abs(h) < 3:
                continue
            fill(w, o * 520 + UP * (52 * h - 60), o, UP, (52, 18, 48), W.BLUE if abs(h) == 2 and i % 2 else BELT, "it is a belt", 446, 1130)
    for i in range(-4, 5):                                                   # it says seven
        for j in range(-4, 5):
            if max(abs(i), abs(j)) == 4:
                fill(w, P(52 * i, 52 * j - 60, -560), -Z, UP, (48, 22, 48), W.BLUE, "it says seven", 446, 1130)
    for (a, b) in (((-110, 80), (110, 80)), ((110, 80), (-20, -210))):
        A, B = P(a[0], a[1], -590), P(b[0], b[1], -590)
        n = round(np.linalg.norm(B - A) / 48)
        for i in range(n + (1 if a[0] < 0 else 0)):
            fill(w, A + (B - A) * (i + 0.5) / n, -Z, B - A, (46, 24, np.linalg.norm(B - A) / n * 0.94), FLY, "it says seven", 446, 1130)
    for i, q in enumerate(W.fibonacci(420)):                                 # and that is the tailor
        if q[2] < -0.45 and abs(q[0]) < 0.62 or abs(q[1] * 540 + 60) < 150:
            continue
        fill(w, q * P(545, 560, 530), q, UP - q * q[1] + X * 0.01, (66, 15, 70), W.BLUE if (q[1] > 0 and abs(math.sin(8 * math.atan2(q[2], q[0]))) > 0.93) or i % 11 == 0 else COAT, "he made himself a belt", 446, 1130)
    for k in range(3):
        disc(P(-265, 330 - 86 * k, -470), W.unit(P(-0.4, 0.3, -1)), 32, BELT, "he made himself a belt", 26, 14)
    h = P(0, 640, -130)
    f = W.unit(P(0.18, -0.16, -1)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in W.fibonacci(130):
        v = s * q[0] * 150 + u * q[1] * 160 + f * q[2] * 145
        fill(w, h + v, s * q[0] + u * q[1] + f * q[2], u + s * 0.01, (43, 16, 43), COAT if q[1] > 0.45 or q[2] < -0.35 else W.BLUE, "that is his head", 446, 1130)
    for e in (-1, 1):
        fill(w, h + f * 158 + s * e * 56 + u * 26, f, u, (26, 16, 34), COAT, "that is his head", 446, 1130)
        for i in range(5):
            fill(w, h + f * 162 + s * e * (18 + 26 * i) - u * (34 - 5 * i * (i > 2)), f, s * e + u * 0.2, (22 - 3 * i, 14, 25), COAT, "that is his head", 446, 1130)
    for i in range(18):                                                      # he has got a tape measure
        a = math.tau * i / 18
        fill(w, P(math.cos(a) * 190, 500 + 10 * math.sin(a), -110 + 170 * math.sin(a)), P(math.cos(a), 0.7, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (40, 13, 58), W.BLUE if i % 2 else BELT, "a tape measure", 446, 1130)
    for i in range(9):
        fill(w, P(-170 - 5 * i, 440 - 46 * i, -420 - 60 * math.sin(i * 0.35)), -Z, UP, (38, 12, 42), W.BLUE if i % 2 else BELT, "a tape measure", 446, 1130)
    for e, pts in ((1, [P(520, 330, -60), P(800, 420, -260), P(700, 610, -480)]), (-1, [P(-520, 330, -60), P(-800, 120, -240), P(-690, -60, -500)])):
        tube(w, pts, [98, 82, 62], COAT, "his arms", 10, 52, lambda t, g: W.BLUE if t > 1.75 else COAT)
        ball(pts[-1] + W.unit(pts[-1] - pts[-2]) * 50, 56, W.BLUE, "his arms", 32, 14)
    for i in range(6):                                                       # and he got a cloth
        for j in range(5):
            q = P(560 - 52 * i, 640 - 52 * j - 5 * i * i * 0.6, -570 - 34 * math.sin(i * 0.9 + j * 0.5))
            fill(w, q, -Z + X * 0.4 * math.cos(i * 0.9 + j * 0.5), UP, (49, 12, 49), W.BLUE if i in (0, 5) or j in (0, 4) or (i + j) % 3 == 0 else BELT, "he got a cloth", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(210 * e, -560, 0), P(250 * e, -700, -60), P(250 * e, -800, -80)], [120, 104, 84], COAT, "his legs", 11, 50, lambda t, g: W.BLUE if t > 1.6 else COAT)
        ball(P(250 * e, -826, -170), (76, 44, 124), BELT, "his legs", 40, 15)
    bc = P(-360, -760, -650)                                                 # it was his jam
    for i in range(-4, 5):
        for k in range(-3, 4):
            if abs(i) == 4 and abs(k) == 3:
                continue
            fill(w, bc + P(54 * i, 0, 50 * k), UP, X, (50, 40, 46), W.BLUE if abs(i) == 4 or abs(k) == 3 else BELT, "it was his jam", 446, 1130)
    for m in range(5):
        r = 78 if m < 4 else 62
        for i in range(12):
            a = math.tau * i / 12
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, P(-700, -780, -420) + v * r + UP * 46 * m, v, UP, (math.tau * r / 12 * 0.92, 15, 43), W.BLUE if m in (0, 4) else BELT, "it was his jam", 446, 1130)
    def fly(c, f, u, k):
        f = W.unit(f); u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
        for (d, R) in ((0, P(50, 42, 42)), (-78, P(66, 46, 48)), (62, P(30, 34, 40))):
            for q in W.fibonacci(26 if d else 18):
                fill(w, c + (f * (d + q[0] * R[0]) + u * q[1] * R[1] + s * q[2] * R[2]) * k, f * q[0] + u * q[1] + s * q[2], f + u * 0.01, (28 * k, 16, 28 * k), W.BLUE if d == -78 and abs(q[0]) < 0.2 else FLY, "seven of them", 446, 1130)
        for e in (-1, 1):
            ball(c + (f * 78 + s * e * 30 + u * 12) * k, 20 * k, BELT, "seven of them", 20, 12)
            d = W.unit(s * e * 0.75 - f * 0.65 + u * 0.18)
            for i in range(4):
                fill(w, c + u * 48 * k + d * (34 + 42 * i) * k, u, d, ((44, 62, 62, 40)[i] * k, 12, 39 * k), W.BLUE if i % 2 else FLY, "seven of them", 446, 1130)
            for j in range(3):
                d = W.unit(s * e + f * (0.6 * (j - 1)) - u * 0.5)
                fill(w, c + (d * 76 - u * 10) * k, u, d, (12, 12, 58 * k), FLY, "seven of them", 446, 1130)
                fill(w, c + (d * 112 - u * 38) * k, f, -u + d * 0.3, (12, 12, 44 * k), W.BLUE, "seven of them", 446, 1130)
    for (x, y, z, f, u) in ((-440, -690, -640, P(0.6, 0, -0.8), UP), (-250, -690, -690, P(-0.5, 0, -0.6), UP), (520, 250, -700, P(-0.8, 0.5, -0.2), P(0.3, 0.6, -0.7)), (-420, 330, -760, P(0.6, -0.5, -0.5), P(0.4, 0.7, -0.5)), (-840, 420, -260, P(-0.3, 0.8, -0.5), P(-0.6, 0.2, -0.6)), (880, -40, -330, P(0.5, -0.6, -0.5), P(0.5, 0.5, -0.6)), (330, -770, -760, P(0.4, 0, -0.7), UP * -1)):
        fly(P(x, y, z), f, u, 0.95)
    gc = P(700, -700, 170)                                                   # there was a giant on a hill
    top = sit(w, gc, W.unit(P(-0.4, 0, -0.9)), FLY, 3.6, ((0.6, 0.1), (0.4, 0.3)), part="a giant")
    for m in range(4):
        for i in range(-1, 2):
            fill(w, top + W.unit(P(-0.4, 0, -0.9)) * (118 - 14 * m) + P(0.9, 0, -0.4) * 44 * i - UP * (50 + 44 * m), P(-0.4, 0, -0.9), UP, (40, 14, 41), W.BLUE if (i + m) % 2 else FLY, "a giant", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 13):
            x, z = 62 * i, 62 * k
            q = P(x, -872 + 90 * math.exp(-((x - 700) ** 2 + (z - 170) ** 2) / 90000), z)
            if np.linalg.norm(q) < 1100 and (i + 2 * k) % 5:
                fill(w, q, UP, X, (58, 13, 58), W.BLUE if (i + k) % 4 == 0 else FLY, "the whole world", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it says seven", "seven of them", "limb", "he got a cloth", "a tape measure", "that is his head", "his arms", "it was his jam", "his legs", "it is a belt", "he made himself a belt", "a giant", "the whole world")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "belt": eye([-160, 60, -1180], [0, -40, -520], 84),
    "jam": eye([-420, -380, -1160], [-380, -680, -600], 86),
    "giant": eye([220, 120, -1140], [640, -240, 60], 92),
}
PARTS = {"nucleus": "Reels", "membrane": "Suits", "cytoplasm": ("Fly", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CombJelly", "Mass", 4), ("Haliclystus", "Space", 4), ("SpinyLobster", "Time", 4), ("Hammerhead", "Charge", 2), ("Squid", "Time", 2))]
HIVES = []
