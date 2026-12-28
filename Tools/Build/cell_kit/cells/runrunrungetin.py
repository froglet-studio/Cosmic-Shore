"""Run, run, run, run, get in!
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "runrunrungetin"
SEED = 3004
NAME = "There Are Four of Them in the Bath"
DESCRIPTION = "It is a bath with no taps, and there are four of them. And they all run. They have got shoes with nails in. And they push it as fast as they can, and then the first one gets in, and he folds his handles down, and then the next one gets in behind him, and the next, and the last one just has to jump. And if they do it wrong then they all sit on one another. And after that nobody does anything. You just put your head down. Only the front one can see, and he has got two bits of string. And the one at the back has got the brake, and he is not allowed to touch it. That is his job, not touching it. And it goes up the wall! In the corners it is right up on its side, and they are five times as heavy as they were, and nobody can lift their chin up. And then it is finished, and it was fifty seconds, and they won it by less than a blink. It was the running."
SUBJECT = "a four-man bobsleigh with its crew tucked in, high on the wall of an iced banked curve, pilot, brakeman, push start"
ORIGIN = {
    "maker": "four men with nails in their shoes",
    "today": "they are right up on the wall, and nobody can lift their chin up",
    "needs": "the one at the back to not touch it",
}
ICE, BATH, MEN = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    def way(t):                                                              # t goes once and a half round
        g = -0.90 + math.tau * 1.2 * t
        return P(850 * math.cos(g), 450 - 860 * t, 850 * math.sin(g))
    def frame(t):
        c = way(t)
        a = W.unit(way(t + 0.002) - way(t - 0.002))
        i = W.unit(-c * P(1, 0, 1))
        return c, a, W.unit(i - a * (i @ a))
    n = 106
    for m in range(n):                                                       # it goes up the wall, in the corners
        t = (m + 0.5) / n
        c, a, i = frame(t)
        u = np.cross(a, i)
        u = u if u[1] > 0 else -u
        long = np.linalg.norm(way(t + 0.5 / n) - way(t - 0.5 / n))
        for j in range(11):
            h = -0.55 + 2.35 * j / 10                                        # from flat, up the outside, and over
            q = c + i * 200 - i * 200 * math.sin(h) - u * 200 * math.cos(h) + u * 60
            nn = i * math.sin(h) + u * math.cos(h)
            sl = 47
            fill(w, q, nn, a, (sl * 0.95, 8, long * 0.94), BATH if j == 10 else (W.BLUE if m % 11 == 0 else ICE), "ice", 424, 1172)
        if m % 6 == 2:
            for k in range(5):
                fill(w, c - i * 58 - u * (170 + 52 * k) + i * 20 * k, i, u, (28, 28, 48), W.BLUE, "legs of it", 424, 1172)
    for s, (t, big) in enumerate(((0.20, 1.35), (0.45, 1.1))):               # it is a bath with no taps
        c, a, i = frame(t)
        u = np.cross(a, i)
        u = u if u[1] > 0 else -u
        up = W.unit(i * 0.80 + u * 0.60)                                     # they are right up on their side
        side = np.cross(a, up)
        c = c + i * 200 - i * 200 * 0.80 - u * 200 * 0.60 + u * 60 + up * 26
        f = lambda x, y, z: c + (a * x + up * y + side * z) * big
        for m in range(17):
            x = -250 + 33 * m
            nose = max(0.0, (m - 11) / 5.5)
            r = 86 * math.sqrt(max(0.05, 1 - nose ** 2))
            for j in range(11):
                g = math.pi * (j / 10 * 1.24 - 0.12) if m < 12 else math.tau * j / 11
                o = side * math.cos(g) - up * math.sin(g)
                k = math.tau * r / 18 if m < 12 else math.tau * r / 11
                fill(w, f(x, 92, 0) + o * r * big, o, a, (k * big * 0.93, 8.5 * big, 31 * big), W.BLUE if m in (3, 9) else BATH, "bath", 424, 1172)
        for e in (-1, 1):
            for m in range(9):
                fill(w, f(-190 + 48 * m, 0, 62 * e), up, a, (13 * big, 26 * big, 45 * big), W.BLUE, "runners", 424, 1172)
        for k in range(4):                                                   # and there are four of them in it
            x = 90 - 92 * k
            for q in W.fibonacci(34):
                vis = q @ a > 0.45 and abs(q @ up) < 0.55
                fill(w, f(x, 176 + (0 if k else 6), 0) + q * 43 * big, q, W.tangent_pair(q)[0], (24 * big, 13 * big, 24 * big), W.BLUE if vis else MEN, "heads", 424, 1172)
            for q in W.fibonacci(20):
                if q @ up > -0.2:
                    fill(w, f(x - 20, 112, 0) + q * 50 * big, q, W.tangent_pair(q)[0], (32 * big, 13 * big, 32 * big), MEN, "backs", 424, 1172)
        for k in range(26):                                                  # it is all going up behind them
            z = (k * 0.618) % 1
            fill(w, f(-300 - 230 * ((k * 0.7549) % 1), 20 + 110 * z * ((k * 0.7549) % 1), 150 * (((k * 0.5698) % 1) - 0.5)), up, a, (17, 17, 26), W.BLUE, "spray", 424, 1172)
    c, a, i = frame(0.012)                                                   # and these ones are still running
    for k in range(4):
        t = 0.035 + 0.012 * k
        c, a, i = frame(t)
        u = np.cross(a, i)
        u = u if u[1] > 0 else -u
        man(w, c + i * (120 + 70 * (k % 2)) - u * 118, u, a, MEN, 0.82, ((0.8, 0.0), (0.8, 0.0)), 1.0 * (-1) ** k, part="running")
    for k in range(20):                                                      # everybody has got a cow bell
        t = 0.30 + 0.034 * k
        c, a, i = frame(t)
        q = c * P(1.22, 1, 1.22) + UP * 80
        man(w, q, UP, i, (MEN, BATH, ICE)[k % 3], 0.62, ((0.3, 1.0), (0.4, 0.2)), hat=MEN, part="cow bells")
    for k in range(30):                                                      # there is snow, and trees with snow on
        g = math.tau * k / 30
        r = 690 + 60 * math.sin(5 * g)
        y = -800 + 40 * math.sin(3 * g)
        for m in range(4):
            ring(w, P(r * math.cos(g), y + 47 * m, r * math.sin(g)), UP, 54 - 14 * m, 8 - m, (7, 46), BATH if m < 3 else W.BLUE, "trees", 0.6)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "heads", "runners", "bath", "backs", "running", "spray", "ice", "legs of it", "cow bells", "limb", "trees")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-80, 640, -960], [0, 0, 60], 112),
    "corner": eye([60, 560, -330], [640, 200, 420], 96),
    "back": eye([820, 640, 560], [0, 0, 0], 108),
    "low": eye([-660, -420, -860], [0, 40, 0], 108),
}
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Pines", "cytoplasm": ("Flatout", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 2), ("Lantern", "Charge", 3))]
HIVES = []
