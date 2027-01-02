"""It is a match and it is the last bit of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadabundle"
SEED = 3172
NAME = "She Was Only Allowed to Sell Them"
DESCRIPTION = "It was New Year and it was snowing and she had not got any shoes on. She did have, they were her mum's, and they came off when she ran across, and a boy had one of them and he said that he was going to use it for a cot. And nobody had bought any. She had not sold one all day. And she could not go home because he would hit her, and it was cold at home as well. So she sat down in a corner, where one house sticks out more than the other. And she thought, I could do one. Only one. And she did it on the wall. And there was a stove! With brass feet. And she put her feet out to it, and it went out, and it was a wall. And she did another one, and there was a goose, and it got down off the plate and it came to her with the fork still in it. And then it was a tree, with thousands of lights, and they all went up and up, and one fell. And her nan used to say that when a star falls down it is somebody. And the next one was her nan. And she did all of them, she did the whole bundle at once, so that it would not go out. And it was as light as day. And I do not like that one. I said, somebody should have bought one. And my mum said yes. And there is a man outside the bank with a dog, and she always stops, and she always says his name, it is Kevin. And I said, why do you always? And she said, you just said why."
SUBJECT = "The Little Match Girl by Hans Christian Andersen, New Year's Eve, burning matches, vision of a stove, roast goose, grandmother"
ORIGIN = {
    "maker": "a box with two hundred in, and nobody had bought any",
    "today": "it is the last bit of it",
    "needs": "somebody to stop",
}
FLAME, HAND, SNOW = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def flame(u, a, k):                                                      # it was as light as day
        t = u
        r = 500 * k * (math.sin(math.pi * min(1.0, 0.18 + 0.60 * t)) if t < 0.5 else math.sin(math.pi * 0.48) * (1 - (t - 0.5) / 0.52) ** 0.72)
        return P(math.cos(a) * r + 130 * max(0, t - 0.45) ** 1.3, -500 + 1390 * t, math.sin(a) * r)
    for m in range(24):
        t = (m + 0.5) / 24
        r = np.hypot(*(flame(t, 0, 1) - P(130 * max(0, t - 0.45) ** 1.3, 0, 0))[[0, 2]])
        n = max(4, round(math.tau * r / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n + 0.35 * t
            q = flame(t, a, 1.0)
            front = math.sin(a) < -0.30 and abs(math.cos(a)) < 0.86
            if front and 0.10 < t < 0.66 and q[1] < 380 + 120 * math.sin(5 * a):
                continue
            nn = W.unit(np.cross(flame(t + 0.01, a, 1) - q, flame(t, a + 0.02, 1) - q)); nn = nn if nn @ P(math.cos(a), 0, math.sin(a)) > 0 else -nn
            fill(w, q, nn, flame(t + 0.01, a, 1) - q, (60, 15, 54), W.BLUE if t < 0.12 or (i * 3 + m) % 11 == 0 else FLAME, "it was as light as day", 446, 1130)
    for k in range(9):                                                       # tongues of it
        a = math.tau * k / 9 + 0.3
        for i in range(9):
            t = 0.16 + 0.07 * i + 0.05 * (k % 3)
            q = flame(t, a + 0.09 * i, 1.12 + 0.05 * math.sin(i))
            fill(w, q, P(math.cos(a), 0.2, math.sin(a)), flame(t + 0.02, a + 0.09 * i + 0.03, 1.12) - q, (34 - 3 * i, 18, 82), W.BLUE if i > 6 else FLAME, "it was as light as day", 446, 1130)
    d = W.unit(P(-0.34, -0.92, -0.18)); s, b = W.tangent_pair(d)             # it is a match
    m0 = P(0, -470, 0)
    for i in range(8):
        for (n, al) in ((s, b), (-s, b), (b, s), (-b, s)):
            fill(w, m0 + d * (30 + 52 * i) + n * 44, n, d, (80, 16, 49), (W.BLUE if i < 3 else SNOW) if i % 2 or i < 3 else SNOW, "it is a match", 446, 1130)
    h = m0 + d * 330                                                         # and it was cold at home as well
    f = W.unit(P(0.25, 0.1, -1)); r = W.unit(np.cross(d, f)); f = np.cross(r, d)
    hold = "she had not sold one all day"
    palm = h + P(-330, -20, 60)
    palm = P(-560, -640, -110)
    tube(w, [P(-880, -550, 190), palm], [128, 142], HAND, hold, 13, 50, lambda t, g: W.BLUE if t < 0.25 else HAND)
    for (o, sp, L) in ((40, 0.0, 1.0), (-30, 0.0, 1.06), (-98, 0.0, 1.0), (-160, 0.0, 0.86)):     # fingers
        base = palm + P(70, o + 40, -70)
        tube(w, [base, base + P(150 * L, 30, -130), base + P(330 * L, 20, -120), base + P(400 * L, -6, 10)], [56, 52, 47, 38], HAND, hold, 9, 42, lambda t, g: W.BLUE if t > 2.6 and g % 2 else HAND)
    tube(w, [palm + P(20, 130, -40), palm + P(150, 190, -10), palm + P(290, 150, 40)], [60, 54, 42], HAND, hold, 9, 42, lambda t, g: W.BLUE if t > 1.75 and g % 2 else HAND)
    for i in range(16):                                                      # and a cuff with a hole in it
        a = math.tau * i / 16
        v = UP * math.cos(a) + W.unit(P(0.5, 0, 0.85)) * math.sin(a)
        for m in range(2):
            if (i, m) not in ((3, 0), (4, 0), (4, 1)):
                fill(w, P(-830 + 60 * m, -590 - 14 * m, 130 - 42 * m) + v * 178, v, X, (66, 24, 58), W.BLUE if i % 3 == 0 else SNOW, "it was cold at home as well", 446, 1130)
    c = P(720, -620, -330)                                                   # and there was a stove
    for j in range(8):
        ra = (120, 132, 132, 132, 132, 126, 104, 60)[j]
        for i in range(16):
            a = math.tau * i / 16
            v = P(math.cos(a), 0, math.sin(a))
            if j in (2, 3) and v @ W.unit(P(-0.7, 0, -0.7)) > 0.86:
                fill(w, c + UP * (-110 + 52 * j) + v * (ra - 34), v, UP, (40, 16, 44), FLAME, "a stove with brass feet", 446, 1130)
                continue
            fill(w, c + UP * (-110 + 52 * j) + v * ra, v, UP, (math.tau * ra / 16 * 0.92, 20, 49), W.BLUE if j in (0, 5) else SNOW, "a stove with brass feet", 446, 1130)
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        v = P(math.cos(a), 0, math.sin(a))
        tube(w, [c + v * 104 - UP * 130, c + v * 150 - UP * 180, c + v * 130 - UP * 232], [24, 20, 26], FLAME, "a stove with brass feet", 7, 34, lambda t, g: FLAME)
    rod(c + UP * 300, c + UP * 640, 58, SNOW, "a stove with brass feet", 48, 4)
    g0 = P(320, -760, -610); f = W.unit(P(-0.9, 0, -0.25)); s = np.cross(UP, f)                   # there was a goose with the fork still in it
    ball(g0 + UP * 60, (122, 82, 92), HAND, "a goose with the fork still in it", 34, 14, lambda q: W.BLUE if q[1] > 0.88 else HAND)
    for e in (-1, 1):
        T.limb(w, [g0 + s * e * 62 + UP * 10, g0 + s * e * 70 - UP * 50, g0 + s * e * 70 + f * 30 * e - UP * 92], 20, HAND, 30)
        T.limb(w, [g0 + s * e * 78 + UP * 80 - f * 40, g0 + s * e * 110 + UP * 110 - f * 100, g0 + s * e * 100 + UP * 140 - f * 150], 19, HAND, 32)
    rod(g0 + UP * 130 + f * 20, g0 + UP * 330 + f * 70, 15, W.BLUE, "a goose with the fork still in it", 38)
    for i in range(12):
        a = math.tau * i / 12
        v = P(math.cos(a), 0, math.sin(a))
        fill(w, g0 - UP * 104 + v * 138, UP - v * 0.4, v, (62, 14, 50), W.BLUE if i % 2 else SNOW, "a goose with the fork still in it", 446, 1130)
    tr = P(-690, 40, -300)                                                   # and then it was a tree, with lights
    for m in range(8):
        r = 210 - 25 * m
        n = max(4, round(math.tau * r / 58))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = P(math.cos(a), 0, math.sin(a))
            q = tr + UP * (62 * m) + v * r
            if np.linalg.norm(q) > 470:
                fill(w, q, v + UP * 0.7, UP - v * 0.6, (54, 14, 74), W.BLUE if (i + m) % 6 == 0 else SNOW, "a tree with thousands of lights", 446, 1130)
                if (i + m) % 2:
                    fill(w, q + v * 34 + UP * 34, v, UP, (18, 18, 36), FLAME, "a tree with thousands of lights", 446, 1130)
    for k in range(6):
        fill(w, tr + P(60 + 90 * k, 560 - 60 * k * 0.0 + 14 * k, 30 * k), Z, P(1, 0.2, 0), (20 + 2 * k, 14, 78), W.BLUE, "when a star falls it is somebody", 446, 1130)
    for i in range(10):
        a = math.tau * i / 10
        v = X * math.cos(a) + UP * math.sin(a)
        fill(w, tr + P(10, 548, 0) + v * (34 + 16 * (i % 2)), Z, v, (20, 16, 40 + 20 * (i % 2)), FLAME, "when a star falls it is somebody", 446, 1130)
    q0 = P(20, -850, -600)                                                   # she had not got any shoes on
    sit(w, q0 + UP * 90, P(-0.3, 0, -1), HAND, 1.25, ((0.7, 1.2), (0.6, 0.2)), "she had not got any shoes on")
    for k in range(9):
        fill(w, q0 + P(-190 + 16 * (k % 3), 6 + 15 * (k // 3), -60 + 30 * (k % 2)), UP, X + Z * 0.3 * math.sin(k), (13, 13, 82), FLAME if k % 2 else W.BLUE, "she had not got any shoes on", 446, 1130)
    for i in range(-15, 16):                                                 # and it was snowing
        for k in range(-14, 14):
            q = P(64 * i, 0, 64 * k)
            q[1] = -898 + 26 * math.sin(q[0] / 170) * math.cos(q[2] / 140)
            if np.linalg.norm(q) < 1105:
                fill(w, q, UP, X, (60, 14, 60), W.BLUE if (i + k) % 3 else SNOW, "it was snowing", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had not got any shoes on", "limb", "it is a match", "she had not sold one all day", "a goose with the fork still in it", "when a star falls it is somebody", "a stove with brass feet", "a tree with thousands of lights", "it was cold at home as well", "it was as light as day", "it was snowing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "girl": eye([80, -560, -1260], [20, -720, -520], 82),
    "hand": eye([-620, -240, -1160], [-360, -560, -100], 86),
    "stove": eye([420, 60, -1200], [560, -520, -360], 88),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Snowflake", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Walrus", "Mass", 1), ("Mammuthus", "Space", 2), ("Smilodon", "Time", 2), ("Goose", "Mass", 3), ("Megaloceros", "Charge", 2))]
HIVES = []
