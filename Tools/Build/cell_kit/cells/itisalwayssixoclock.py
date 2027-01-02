"""It is a teapot and there is somebody in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisalwayssixoclock"
SEED = 3148
NAME = "They Just Move Round When It Gets Dirty"
DESCRIPTION = "There is a big table and there are only three of them, and they are all squashed up at one corner. And they said, no room, no room! And there was lots of room. And it is because it is always six. He had a row with time, it was at a concert, and somebody said that he was murdering it. And so time was offended and it stopped at teatime, and it will not go on. And they do not have any time to wash up. So when it is dirty they move round one, and the one in front gets a clean one and everybody else gets the one that the last person had. And I asked what happens when they get back to the beginning. And so did she. And they changed the subject. And there is a dormouse, and they rest their elbows on it. And they pour a bit of tea on its nose. And his watch does not say what time it is, it says what day it is, and it is two days wrong, and he put butter in it. And it was the best butter. And she got cross and she went, and she looked back and they were putting it in the teapot. And real hat people did go funny. It was the stuff that they used to make the fur stick, it was mercury, and it got in them and it made them shake and it made them shy. And they did it for two hundred years. So that is not a joke. But the dormouse is. People really did use to keep one in a teapot, with some hay in."
SUBJECT = "The Mad Hatter's tea party, March Hare, dormouse in the teapot, stopped time, mercury poisoning in hatters"
ORIGIN = {
    "maker": "a row with time, and it was at a concert",
    "today": "he has nearly gone in",
    "needs": "somebody to do the washing up",
}
POT, GUEST, TABLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i, q in enumerate(W.fibonacci(420)):                                 # they were putting it in the teapot
        if q[1] > 0.40 or (q[2] < -0.45 and q[1] > -0.42 and abs(q[0]) < 0.72):
            continue
        fl = q[2] < 0.2 and int(q[0] * 6 + 30) % 3 == 0 and int(q[1] * 6 + 30) % 2 == 0
        fill(w, q * P(620, 520, 600), q / P(620, 520, 600), UP - q * q[1] + X * 0.01, (68, 17, 72), W.BLUE if q[1] < -0.86 or i % 13 == 0 else (TABLE if fl else POT), "it is a teapot", 446, 1130)
    for i in range(54):
        a = math.tau * i / 54
        o = P(math.cos(a), 0, math.sin(a))
        fill(w, o * 556 + UP * 226, UP + o * 0.5, o, (62, 24, 72), W.BLUE if i % 3 == 0 else POT, "it is a teapot", 446, 1130)
    tube(w, [P(-570, -160, -40), P(-740, -60, -70), P(-830, 140, -100), P(-950, 260, -110)], [112, 80, 58, 46], POT, "it is a teapot", 11, 48, lambda t, g: W.BLUE if t > 2.6 else POT)
    tube(w, [P(560, 170, 0), P(760, 220, 0), P(850, 20, 0), P(760, -200, 0), P(580, -250, 0)], [48, 46, 46, 46, 48], POT, "it is a teapot", 9, 48, lambda t, g: W.BLUE if int(t * 4) % 4 == 1 else POT)
    h = P(60, 540, -130); f = W.unit(P(-0.12, -0.16, -1)); s = X; u = W.unit(np.cross(f, s)); u = u if u[1] > 0 else -u      # there is a dormouse
    for q in W.fibonacci(130):
        fill(w, h + s * q[0] * 168 + u * q[1] * 140 + f * q[2] * 160, s * q[0] / 168 + u * q[1] / 140 + f * q[2] / 160, u + s * 0.01, (44, 15, 46), W.BLUE if q[2] > 0.55 and q[1] < 0 else GUEST, "there is somebody in it", 446, 1130)
    for e in (-1, 1):
        for i in range(-1, 2):
            fill(w, h + s * e * 86 + f * 146 + u * 24 + s * 30 * i, f + s * e * 0.4, s, (17, 15, 27), TABLE, "there is somebody in it", 446, 1130)
        ball(h + s * e * 128 + u * 128 - f * 10, (62, 62, 30), GUEST, "there is somebody in it", 32, 13, lambda q: W.BLUE if q[2] < -0.3 else GUEST)
        for k in range(4):
            fill(w, h + s * e * (150 + 34 * k) + f * 40 - u * (120 - 6 * k), f, s, (30, 26, 32), W.BLUE if k == 3 else GUEST, "there is somebody in it", 446, 1130)
        for k in range(3):
            d = W.unit(s * e + u * 0.22 * (k - 1) + f * 0.3)
            for i in range(3):
                fill(w, h + f * 156 - u * 34 + s * e * 30 + d * (30 + 48 * i), u, d, (11, 11, 44), W.BLUE, "there is somebody in it", 446, 1130)
    fill(w, h + f * 172 - u * 14, f, u, (32, 18, 26), TABLE, "there is somebody in it", 446, 1130)
    lc = P(420, 640, -330)                                                   # and that is the lid
    ln = W.unit(P(0.42, 0.80, -0.42)); la, lb = W.tangent_pair(ln)
    for m in range(5):
        r = 30 + 48 * m
        n = max(6, round(math.tau * r / 50))
        for i in range(n):
            g = math.tau * i / n
            v = la * math.cos(g) + lb * math.sin(g)
            fill(w, lc + v * r - ln * 5 * m * m, ln + v * 0.24 * m, v, (math.tau * r / n * 0.92, 16, 46), W.BLUE if m == 4 or m == 2 and i % 2 else POT, "the lid", 446, 1130)
    ball(lc + ln * 56, 40, W.BLUE, "the lid", 26, 13)
    for (x, dm, hat, fz) in ((-560, TABLE, 1, 0.62), (600, GUEST, 0, -0.70)):    # they were all squashed up
        c = P(x, -800, -560)
        f = W.unit(P(fz, 0, 0.42)); s = np.cross(UP, f)
        man(w, c, UP, f, dm, 2.8, ((0.9, 1.25), (0.8, 0.8)), 0.1, part="there are only three of them")
        for m in range(6):
            for i in range(11):
                g = math.tau * i / 11
                v = f * math.cos(g) + s * math.sin(g)
                r = 84 + 8 * m
                fill(w, c + UP * (370 - 42 * m) + v * r, v, UP, (math.tau * r / 11 * 0.91, 14, 40), W.BLUE if i == 0 or m == 5 else dm, "there are only three of them", 446, 1130)
        hd = c + UP * 2.8 * 184
        if hat:
            for m in range(5):
                for i in range(11):
                    g = math.tau * i / 11
                    v = f * math.cos(g) + s * math.sin(g)
                    r = 78 + 9 * m
                    fill(w, hd + UP * (66 + 40 * m) + v * r, v, UP, (math.tau * r / 11 * 0.92, 14, 38), W.BLUE if m == 0 else dm, "it is his hat", 446, 1130)
            for i in range(14):
                g = math.tau * i / 14
                v = f * math.cos(g) + s * math.sin(g)
                fill(w, hd + UP * 44 + v * 122, UP, v, (52, 14, 60), dm, "it is his hat", 446, 1130)
            fill(w, hd + UP * 130 + f * 112, f, UP, (66, 13, 52), W.BLUE, "it is his hat", 446, 1130)
        else:
            for e in (-1, 1):
                for i in range(7):
                    fill(w, hd + UP * (80 + 42 * i) + s * e * (30 + 6 * i) - f * (3 * i * i if e > 0 else 0), f, UP + s * e * 0.1, (46 - 4 * abs(i - 3), 16, 40), W.BLUE if 0 < i < 5 else dm, "a hare", 446, 1130)
    for i in range(-15, 16):                                                 # there is a big table
        for k in range(-7, 0):
            q = P(66 * i, -640, 66 * k - 230)
            if np.linalg.norm(q) < 1090 and abs(abs(q[0]) - 580) > 110:
                fill(w, q, UP, X, (62, 18, 62), W.BLUE if (i + k) % 2 else TABLE, "there is a big table", 446, 1130)
    for k in range(9):                                                       # and there was lots of room
        x = -400 + 100 * k; z = -640 - 70 * (k % 2)
        c = P(x, -600, z)
        if np.linalg.norm(c) > 1000:
            continue
        for m in range(3):
            for i in range(9):
                g = math.tau * i / 9
                v = P(math.cos(g), 0, math.sin(g))
                r = 24 + 9 * m
                fill(w, c + UP * 22 * m + v * r, v - UP * 0.3, UP, (math.tau * r / 9 * 0.92, 12, 21), W.BLUE if m == 2 else (POT if k % 2 else GUEST), "it gets dirty", 446, 1130)
        disc(c - UP * 20, UP, 46, W.BLUE, "it gets dirty", 26, 11)
    wc = P(-190, -470, -730)                                                 # and he put butter in it
    for i in range(16):
        g = math.tau * i / 16
        v = P(math.cos(g), math.sin(g), 0)
        fill(w, wc + v * 70, -Z, v, (27, 24, 27), GUEST, "it says what day it is", 446, 1130)
    disc(wc + Z * 6, -Z, 56, W.BLUE, "it says what day it is", 26, 11)
    fill(w, wc - Z * 14 - UP * 20, -Z, UP, (12, 12, 44), TABLE, "it says what day it is", 446, 1130)
    fill(w, wc - Z * 14 + UP * 24, -Z, UP, (12, 12, 52), TABLE, "it says what day it is", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -860, 64 * k)
            if np.linalg.norm(q) < 1105 and (i + k) % 3:
                fill(w, q, UP, X, (59, 12, 59), W.BLUE if (i * 2 + k) % 7 == 0 else GUEST, "the garden", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is somebody in it", "it says what day it is", "it is his hat", "a hare", "there are only three of them", "limb", "the lid", "it is a teapot", "it gets dirty", "there is a big table", "the garden")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mouse": eye([-120, 420, -1140], [60, 440, -120], 90),
    "watch": eye([-60, -300, -1220], [-60, -480, -560], 86),
    "above": eye([460, 980, -460], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Teapot", "membrane": "Shallibemother", "cytoplasm": ("Teacup", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cassida", "Mass", 3), ("Sloth", "Mass", 2), ("Panda", "Charge", 2), ("Aphrodita", "Space", 4), ("Peafowl", "Time", 4))]
HIVES = []
