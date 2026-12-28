"""It is a box and he was told not to.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlythreedays"
SEED = 3128
NAME = "He Thought That It Had Been Three Days"
DESCRIPTION = "There were some boys and they had got a turtle and they were being horrible to it. So he made them stop, and he put it back in the sea. And it came back the next day and it said, get on. And there was a palace under there, and there was a princess and there were fish that danced. And he stayed for three days. And then he thought, my mum will be wondering. And she gave him a box. It was a nice black one with string on. And she said, never open that. And he got home, and it was his beach, but there was a road. And there was nobody that he knew. And he asked somebody, and they said, oh, him. That is an old story. He went out fishing and he did not come back, it was three hundred years ago. And so he sat on the sand. And he had only got the box. And it was his age! It was all in there, she had been keeping it for him. It came out like smoke. And she had told him not to, but she had not told him why. I think that you should always say why. And there is a shark that lives where it is nearly ice. And they looked at its eye and they could tell how old it was. And it was about that. It could have been swimming about when he went, and it is still going, very slowly, it does about one mile in an hour. And nobody has told it what year it is either. It is all right as long as you do not go home."
SUBJECT = "Urashima Taro, Dragon Palace, turtle ride, tamatebako box, three hundred years, Greenland shark"
ORIGIN = {
    "maker": "a princess, who had been keeping it safe for him",
    "today": "he has just undone the string",
    "needs": "him to have asked her what was in it",
}
LACQUER, SEA, STRING = W.TEAMS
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
    H = 545
    for s0 in range(4):                                                      # it is a box
        n = (Z * -1, X, Z, X * -1)[s0]
        a = np.cross(UP, n)
        for i in range(-9, 10):
            for j in range(11):
                y = -640 + 54 * j
                edge = j == 10 or abs(i) == 9
                wave = abs(j - 4 - 1.6 * math.sin(i * 0.7)) < 0.6
                fill(w, n * H + a * 57 * i + UP * y, n, a, (51, 12, 54), W.BLUE if edge and (i + j) % 2 else (STRING if wave else LACQUER), "it is a box", 446, 1130)
    for i in range(-8, 9):
        for k in range(-8, 9):
            fill(w, P(62 * i, -662, 62 * k), UP, X, (58, 10, 58), W.BLUE if (i + k) % 3 == 0 else LACQUER, "it is a box", 446, 1130)
    lc = P(560, 500, 330)                                                   # and that is the lid
    ln = W.unit(P(0.35, 0.30, -0.88)); la = W.unit(np.cross(Z, ln)); lb = np.cross(ln, la)
    for i in range(-6, 7):
        for k in range(-6, 7):
            q = lc + la * 58 * i + lb * 58 * k
            r = math.hypot(i, k)
            fill(w, q, ln, la, (54, 11, 54), W.BLUE if max(abs(i), abs(k)) == 6 else (STRING if 2.4 < r < 3.6 or r < 1 else LACQUER), "the lid", 446, 1130)
    for k in range(5):                                                       # it came out like smoke
        a0 = math.tau * k / 5
        pts = []
        for i in range(13):
            t = i / 12
            a = a0 + 2.6 * t
            r = 455 + 70 * math.sin(3 * t + k) + 90 * t
            pts.append(P(r * math.cos(a), 30 + 640 * t, r * math.sin(a)))
        for i in range(12):
            d = pts[i + 1] - pts[i]
            o = W.unit(P(pts[i][0], 0, pts[i][2]))
            for h in range(3):
                fill(w, (pts[i] + pts[i + 1]) / 2 + UP * (34 * (h - 1)) * (1.4 - i / 12), o, d, (30 - i, 12, np.linalg.norm(d) * 0.9), W.BLUE if h == 1 or i > 9 else SEA, "it was his age", 446, 1130)
        e = pts[-1]
        for i in range(8):
            g = 0.75 * i
            fill(w, e + P(-math.sin(a0 + 2.6), 0, math.cos(a0 + 2.6)) * 60 * math.sin(g) + UP * (60 - 60 * math.cos(g)) * 0.9, Z, UP, (34, 14, 32), SEA if i % 2 else W.BLUE, "it was his age", 446, 1130)
    for e in (-1, 1):                                                        # it had string on
        for i in range(12):
            g = math.tau * i / 12
            fill(w, P(150 * e + 120 * math.cos(g), -330 + 74 * math.sin(g) + 30 * e * math.cos(g), -610), -Z, P(-120 * math.sin(g), 74 * math.cos(g), 0), (36, 16, 54), W.BLUE if i % 4 == 0 else STRING, "string", 446, 1130)
        for i in range(7):
            fill(w, P(e * (40 + 24 * i), -390 - 44 * i, -612 - 9 * i), -Z, P(e * 0.5, -1, 0), (38, 14, 44), W.BLUE if i == 6 else STRING, "string", 446, 1130)
    ball(P(0, -340, -620), 46, STRING, "string", 28, 13)
    c = P(560, -770, -640)                                                   # and he got old
    f = W.unit(P(-0.80, 0, -0.35))
    man(w, c, UP, f, STRING, 2.0, ((0.95, 0.55), (0.95, 0.75)), 0.25, part="he sat on the sand")
    s = np.cross(UP, f)
    hd = c + UP * 2.0 * 184
    for m in range(6):
        for i in range(-1, 2):
            fill(w, hd + f * (62 - 5 * m) + s * (24 - 3 * m) * i - UP * (26 + 30 * m), f, UP, (22 - 2 * m, 12, 29), W.BLUE, "he sat on the sand", 446, 1130)
    for i in range(14):
        a = math.tau * i / 14
        v = P(math.cos(a), 0, math.sin(a))
        fill(w, hd + v * 74 + UP * 34, UP + v * 0.6, v, (30, 12, 52), STRING if i % 3 else W.BLUE, "he sat on the sand", 446, 1130)
    c = P(-560, -700, -560)                                                  # there was a turtle
    f = W.unit(P(0.72, 0.16, -0.62)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i, q in enumerate(W.fibonacci(120)):
        v = f * q[0] * 190 + s * q[2] * 158 + u * q[1] * (96 if q[1] > 0 else 34)
        fill(w, c + v, f * q[0] / 190 + s * q[2] / 158 + u * q[1] / 96, f + u * 0.01, (43, 16, 43), W.BLUE if q[1] < 0 or i % 6 == 0 else SEA, "a turtle", 446, 1130)
    ball(c + f * 252 + u * 34, (54, 46, 54), SEA, "a turtle", 28, 13)
    tube(w, [c + f * 170, c + f * 215 + u * 24], [40, 36], W.BLUE, "a turtle", 8, 30)
    for e in (-1, 1):
        ball(c + f * 284 + u * 52 + s * e * 30, 13, STRING, "a turtle", 14, 10)
        for (d, L, b) in ((110, 6, 0.35), (-130, 4, -0.7)):
            for i in range(L):
                fill(w, c + f * (d + b * 40 * i) + s * e * (160 + 40 * i) - u * 14 * i, u, s * e + f * b, (78 - 9 * i, 15, 38), W.BLUE if i == L - 1 else SEA, "a turtle", 446, 1130)
    c = P(300, 470, -650)                                                    # there is a shark and it is still going
    def spine(t):
        return P(-330 - 590 * t, 360 + 60 * math.sin(3 * t), -590 + 330 * t)
    pts = [spine(t) for t in np.linspace(0, 1, 12)]
    rad = [22, 56, 74, 82, 82, 76, 66, 54, 42, 31, 22, 15]
    for i in range(11):
        d = W.unit(pts[i] - pts[i + 1]); a = W.unit(np.cross(UP, d)); b = np.cross(d, a)
        r = (rad[i] + rad[i + 1]) / 2
        n = max(6, round(math.tau * r / 40))
        for k in range(n):
            g = math.tau * k / n
            v = a * math.cos(g) + b * math.sin(g)
            fill(w, (pts[i] + pts[i + 1]) / 2 + v * r, v, d, (math.tau * r / n * 0.92, 14, np.linalg.norm(pts[i] - pts[i + 1]) * 0.93), W.BLUE if v[1] < -0.55 else LACQUER, "it has not been told", 446, 1130)
    d = W.unit(pts[10] - pts[11])
    for e, L in ((1, 5), (-1, 3)):
        for i in range(L):
            fill(w, pts[11] - d * (20 + 26 * i) + UP * e * (24 + 36 * i), np.cross(UP, d), UP * e - d * 0.7, (46 - 7 * i, 14, 40), LACQUER if i % 3 else W.BLUE, "it has not been told", 446, 1130)
    for i in range(3):
        fill(w, pts[5] + UP * (92 + 28 * i) - d * 14 * i, np.cross(UP, d), UP, (70 - 18 * i, 14, 28), LACQUER, "it has not been told", 446, 1130)
    for e in (-1, 1):
        a = np.cross(UP, d) * e
        for i in range(4):
            fill(w, pts[3] + a * (84 + 34 * i) - UP * (30 + 18 * i) - d * 16 * i, UP, a - UP * 0.5, (56 - 10 * i, 14, 36), LACQUER if i < 3 else W.BLUE, "it has not been told", 446, 1130)
        fill(w, pts[1] + a * 66 + UP * 12, a, d, (17, 14, 17), STRING, "its eye", 446, 1130)
    for i in range(-15, 16):                                                 # it was his beach but there was a road
        for k in range(-14, 13):
            x, z = 62 * i, 62 * k
            q = P(x, -850 + 24 * math.sin((x + z * 0.5) / 74), z)
            if np.linalg.norm(q) < 1095 and (i * 3 + k) % 4:
                fill(w, q, UP + X * 0.3 * math.cos((x + z * 0.5) / 74), Z, (57, 13, 57), W.BLUE if math.sin((x + z * 0.5) / 74) > 0.55 else SEA if k > 3 else STRING, "his beach", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its eye", "he sat on the sand", "limb", "a turtle", "it has not been told", "string", "it was his age", "the lid", "it is a box", "his beach")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([520, -200, -1140], [440, -420, -560], 88),
    "turtle": eye([-620, -300, -1080], [-440, -560, -500], 88),
    "above": eye([360, 1000, -480], [0, 60, 0], 104),
}
PARTS = {"nucleus": "Goodboys", "membrane": "Lidwasloose", "cytoplasm": ("Seahorse", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AngelShark", "Time", 4), ("Cucumaria", "Charge", 4), ("Stingray", "Mass", 2), ("SpiderCrab", "Space", 4), ("EagleRay", "Mass", 2))]
HIVES = []
