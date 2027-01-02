"""There is a man going past and he is sat on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hechangedhismind"
SEED = 3214
NAME = "He Swapped Over Halfway"
DESCRIPTION = "He wanted to know what was in the castle. And there was a cannon, and he stood next to it, and when it went off he jumped on. He jumped on the ball. And he was going along, and he had got his hat on, and he thought, I can get in all right, but how am I going to get out. And there was one coming the other way. So he jumped off his one on to that one, and he went home. And that is true, because he said so. And another time his horse was drinking and drinking and it would not stop, and he looked round, and there was only the front half. And the water was just coming out of the back. And the other half was in a field with some lady horses. And he sewed it up with some twigs, and the twigs grew, and then he had got a tree to sit under. And he pulled his own self out of a swamp by his hair. And my uncle is like that. And he did not ever go in the navy. But he does the voices."
SUBJECT = "Baron Munchausen rides a cannonball over the fortress and swaps to one coming back, his half horse drinking at the fountain, pulls himself up by the hair"
ORIGIN = {
    "maker": "a man who says that it is true",
    "today": "there is another one coming the other way",
    "needs": "to know how he was going to get out again",
}
BALL, HIM, FORT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    go = W.unit(P(-0.86, 0.10, -0.50)); sd = W.unit(np.cross(UP, go)); uu = np.cross(go, sd)      # and there was a cannon, and he jumped on the ball
    for q in W.fibonacci(330):
        if q @ go > 0.80 or (q[2] < -0.42 and q @ go < 0.6 and abs(q[1]) < 0.55): continue
        fill(w, q * 476, q, W.tangent_pair(q)[0], (74, 18, 74), W.BLUE if abs(q @ sd) < 0.09 else BALL, "he jumped on the ball", 446, 1130)
    for i in range(130):                                                     # and he was going along
        g = i * W.GOLDEN; t = ((i * 0.7549) % 1); r = (430 - 300 * t) * (0.65 + 0.35 * ((i * 0.5698) % 1))
        p = -go * (420 + 640 * t) + (sd * math.cos(g) + uu * math.sin(g)) * r
        if 490 < np.linalg.norm(p) < 1112: fill(w, p, sd * math.cos(g) + uu * math.sin(g), go, (34 - 14 * t, 18, 110 - 40 * t), W.BLUE if i % 3 == 0 else BALL, "he was going along", 446, 1130)
    b0 = uu * 560 - go * 30                                                   # he had got his hat on
    for m in range(6):
        r = 150 - 6 * m + 16 * (m == 4)
        for i in range(14):
            a = math.tau * i / 14; v = go * math.cos(a) * 0.72 + sd * math.sin(a)
            fill(w, b0 + uu * (52 * m) + go * 9 * m + v * r, v, uu, (math.tau * r / 14 * 0.88, 16, 50), W.BLUE if i in (0, 1, 13) else HIM, "he wanted to know what was in the castle", 446, 1130)
    hd0 = b0 + uu * 385 + go * 74
    ball(hd0, (74, 84, 78), W.BLUE, "he had got his hat on", 36, 14)
    fill(w, hd0 + go * 92 - uu * 6, uu, go, (30, 26, 60), W.BLUE, "he had got his hat on", 446, 1130)
    for g in (-1, 1):
        for i in range(4): fill(w, hd0 + go * (80 - 10 * i) + sd * g * (26 + 26 * i) + uu * (-34 + 9 * i * i), go, sd * g + uu * 0.5 * i, (15, 14, 32), HIM, "he had got his hat on", 446, 1130)
        fill(w, hd0 + go * 72 + sd * g * 30 + uu * 26, go, sd, (18, 18, 20), FORT, "he had got his hat on", 446, 1130)
    for g in range(3):                                                       # a hat with three corners
        for i in range(-3, 4):
            a = math.tau * g / 3 + 0.0; o = go * math.cos(a) + sd * math.sin(a); t0 = np.cross(uu, o)
            p = hd0 + uu * (92 + 7 * (3 - abs(i))) + o * 62 + t0 * 32 * i
            if np.linalg.norm(p) < 1112: fill(w, p, o, t0, (56, 15, 31), W.BLUE if abs(i) == 3 else HIM, "he had got his hat on", 446, 1130)
    for g in (-1, 1):                                                        # legs
        l = [b0 + sd * g * 90 - uu * 10, sd * g * 420 + uu * 330 + go * 130, sd * g * 560 - uu * 40 + go * 60, sd * g * 540 - uu * 250 - go * 60]
        l = [p * max(1, 575 / np.linalg.norm(p)) for p in l]
        tube(w, l, [82, 76, 60, 56], W.BLUE, "he was sat on it", 10, 48, lambda t, k: HIM if t > 1.75 or k % 5 == 0 else W.BLUE)
        for i in range(4): fill(w, l[-1] - uu * 34 + go * (10 + 36 * i), uu, go, (74 - 8 * i, 44, 35), HIM, "he was sat on it", 446, 1130)
        for r in range(3):                                                   # coat tails
            for k in range(6):
                p = b0 - go * (120 + 52 * k) + sd * g * (50 + 40 * r) - uu * (10 + 4 * k * k * 0.6) + uu * 16 * math.sin(k + r)
                if 480 < np.linalg.norm(p) < 1112: fill(w, p, uu + sd * 0.3 * g, go, (38, 14, 50), W.BLUE if k == 5 else HIM, "he wanted to know what was in the castle", 446, 1130)
    T.limb(w, [b0 + uu * 250 + sd * 150, b0 + uu * 190 + sd * 260 + go * 80, b0 + uu * 330 + sd * 250 + go * 200], 44, HIM, 46)
    T.limb(w, [b0 + uu * 250 - sd * 150, b0 + uu * 150 - sd * 240 + go * 60, b0 + uu * 80 - sd * 120 + go * 190], 44, HIM, 46)
    c2 = P(560, 500, -560); g2 = W.unit(P(0.75, 0.15, 0.3))                   # there was one coming the other way
    ball(c2, 112, BALL, "there was one coming the other way", 64, 15, lambda q: W.BLUE if abs(q[1]) < 0.12 else BALL)
    for i in range(40):
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; x, y = W.tangent_pair(g2); p = c2 - g2 * (110 + 260 * t) + (x * math.cos(a) + y * math.sin(a)) * 92 * (1 - 0.7 * t)
        if 480 < np.linalg.norm(p) < 1112: fill(w, p, x * math.cos(a) + y * math.sin(a), g2, (20, 14, 62), W.BLUE if i % 3 else BALL, "there was one coming the other way", 446, 1130)
    for (x, z, r, H) in ((-300, 330, 130, 6), (300, 330, 130, 6), (-420, -140, 120, 5), (420, -140, 120, 5), (0, 60, 170, 6)):      # the castle
        for m in range(H + 1):
            n = round(math.tau * r / 62)
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n; p = P(x + math.cos(a) * r, -890 + 56 * m, z + math.sin(a) * r)
                if m == H and i % 2: continue
                if 480 < np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * r / n * 0.92, 32, 53), W.BLUE if (i + 2 * m) % 7 == 0 else FORT, "he wanted to know what was in the castle, and there it was", 446, 1130)
    for (x0, z0, x1, z1) in ((-300, 330, 300, 330), (-420, -140, -300, 330), (420, -140, 300, 330), (-420, -140, 420, -140)):
        L = math.hypot(x1 - x0, z1 - z0); n = int(L / 62); d = P((x1 - x0) / L, 0, (z1 - z0) / L)
        for i in range(3, n - 1):
            for m in range(4):
                if m == 3 and i % 2: continue
                p = P(x0, -890 + 56 * m, z0) + d * 62 * i
                if z0 == z1 == -140 and abs(p[0]) < 70 and m < 2: continue
                fill(w, p, np.cross(d, UP), UP, (58, 34, 53), W.BLUE if (i + m) % 6 == 0 else FORT, "he wanted to know what was in the castle, and there it was", 446, 1130)
    cn = P(660, -770, -380); d = W.unit(P(-0.75, 0.62, -0.1)); x, y = W.tangent_pair(d)               # there was a cannon
    for m in range(7):
        r = 62 - 3 * m + 12 * (m == 6)
        for i in range(10):
            a = math.tau * i / 10; v = x * math.cos(a) + y * math.sin(a); p = cn + d * 46 * m + v * r
            if np.linalg.norm(p) < 1112: fill(w, p, v, d, (math.tau * r / 10 * 0.92, 18, 43), W.BLUE if m in (0, 6) else BALL, "there was a cannon", 446, 1130)
    for g in (-1, 1):
        for i in range(14):
            a = math.tau * i / 14; p = cn + P(math.cos(a) * 92, -40 + math.sin(a) * 92, g * 92)
            if np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (30, 26, 39), W.BLUE if i % 4 == 0 else FORT, "there was a cannon", 446, 1130)
    h = P(-560, -740, -390)                                                  # there was only the front half
    beast(w, h, UP, W.unit(P(-0.6, 0, -0.5)), HIM, 1.5, legs=48, neck=(30, -8), ears=14, nose=34, tail=((-10, 0), (-12, 0)), horns=None, trim=W.BLUE, part="there was only the front half", head_turn=0.0)
    for i in range(26):
        t = (i * 0.7549) % 1; p = h + W.unit(P(0.6, 0, 0.5)) * (120 + 150 * t) + P(16 * math.sin(3 * i), -10 - 150 * t * t, 16 * math.cos(5 * i))
        if 480 < np.linalg.norm(p) < 1112: fill(w, p, P(math.sin(i), 0, math.cos(i)), UP, (15, 14, 48), FORT if i % 2 else W.BLUE, "the water was just coming out of the back", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 13):
            p = P(66 * i, -925, 66 * k)
            if np.linalg.norm(p) < 1112 and (i + k) % 4: fill(w, p, UP, X, (61, 14, 62), W.BLUE if (i * k) % 5 == 0 else FORT if k % 2 else HIM, "in a field with some lady horses", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got his hat on", "he was sat on it", "limb", "he wanted to know what was in the castle", "he jumped on the ball", "there was one coming the other way", "there was a cannon", "there was only the front half", "the water was just coming out of the back", "he was going along", "he wanted to know what was in the castle, and there it was", "in a field with some lady horses")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-980, 560, -640], [-60, 380, -60], 92),
    "fort": eye([260, -340, -1270], [0, -700, 0], 90),
    "other": eye([1060, 420, -560], [240, 160, -160], 96),
}
PARTS = {"nucleus": "Shattered", "membrane": "Weathercocks", "cytoplasm": ("Ash", "streams"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aphrodita", "Mass", 4), ("Pseudobiceros", "Time", 4), ("Gerris", "Charge", 4), ("Hydrochoerus", "Space", 4), ("Jacana", "Charge", 4))]
HIVES = []
